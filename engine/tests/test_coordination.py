import hashlib
import json
import subprocess
import sys

import pytest
from factorylib import config, coordination, util


@pytest.fixture
def work(tmp_path):
    config.save_config(tmp_path, config.default_config())
    config.save_local(tmp_path, {"factory_root": str(util.FACTORY_ROOT)})
    ws = tmp_path / "wiki/feature-workspace"
    util.write_text(ws / "registry.yaml", "initiatives: [{id: I001, manifest: i/initiative.yaml}]")
    util.write_text(ws / "i/initiative.yaml", "id: I001\nfeatures: [{id: I001-F01, manifest: f/feature.yaml}]")
    util.write_text(ws / "i/f/feature.yaml",
                    "id: I001-F01\ninitiative_id: I001\nstate: in-progress\nphase: implementation\n"
                    "scope: " + "private" * 10000)
    return tmp_path


def run(work, *args):
    return subprocess.run([sys.executable, "-I", "-B", str(util.ENGINE_ROOT / "coordinator.py"), *args],
                          cwd=work, text=True, capture_output=True)


def test_restricted_handoff(work):
    def inventory():
        return {p: p.read_bytes() for p in work.rglob("*") if p.is_file()}
    before = inventory()
    assert json.loads(run(work, "summary").stdout)["initiative_count"] == 1
    result = run(work, "dispatch", "--task", "I001-F01", "--intent", "review")
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["intent"] == "review" and data["expected_phase"] == "implementation"
    assert data["kind"] == "proposal" and data["authorization"] == "executor-must-verify"
    ws = work / "wiki/feature-workspace"
    parts = "".join(hashlib.sha256(before[ws / path]).hexdigest()
                    for path in ("registry.yaml", "i/initiative.yaml", "i/f/feature.yaml"))
    assert data["expected_digest"] == hashlib.sha256(parts.encode("ascii")).hexdigest()
    assert not data["executed"] and data["host_enforcement"] == "policy-only"
    assert len(result.stdout) < 600 and "private" not in result.stdout
    assert inventory() == before


def test_inline_and_retained_history(work):
    ws = work / "wiki/feature-workspace"
    util.write_text(ws / "i/initiative.yaml",
                    "id: I001\nfeatures: [{id: I001-F01, phase: merged, state: completed}]")
    for retained in (False, True):
        if retained:
            settings = config.default_config()
            settings["workflow"]["retained_registry"] = "wiki/feature-workspace/registry.legacy.yaml"
            config.save_config(work, settings)
            (ws / "registry.yaml").rename(ws / "registry.legacy.yaml")
            util.write_text(ws / "registry.yaml", "initiatives: []")
        result = json.loads(run(work, "summary", "--task", "I001-F01").stdout)
        assert result["archived"] and result["expected_digest"] is None
        assert run(work, "dispatch", "--task", "I001-F01", "--intent", "review").returncode != 0


def test_review_round_proposal(work):
    path = work / "wiki/feature-workspace/i/f/feature.yaml"
    token = "ab" * 16
    util.write_text(path, path.read_text().replace("phase: implementation", "phase: review")
                    + "\nreview_round: " + token)
    result = json.loads(run(work, "dispatch", "--task", "I001-F01", "--intent", "acceptance").stdout)
    assert result["review_round"] == token and not result["executed"]


@pytest.mark.parametrize("intent, extra", [
    ("acceptance", ""), ("review", "blocked_by: [I001-F02]"),
    ("review", "blocking_children: [I001-F02]"), ("review", "depends_on: [I001-F02]"),
    ("review", "leaf: false"), ("review", "retained_source: {path: history}"),
])
def test_ineligible_dispatch(work, intent, extra):
    path = work / "wiki/feature-workspace/i/f/feature.yaml"
    util.write_text(path, path.read_text() + "\n" + extra)
    assert run(work, "dispatch", "--task", "I001-F01", "--intent", intent).returncode != 0


@pytest.mark.parametrize("args", [
    ("dispatch", "--intent", "review"), ("summary", "--task", "../feature.yaml"),
    ("summary", "--require-isolation"), ("summary", "--work", ".."), ("summary", "--role", "worker"),
    ("summary", "--command", "git status"), ("summary", "--task", "I001-F02"),
    ("dispatch", "--task", "I001-F01", "--intent", "write"), ("gate", "all"),
])
def test_reject_untrusted_requests(work, args):
    assert run(work, *args).returncode != 0


def test_stale_binding_and_escape(work):
    util.write_text(work / "wiki/feature-workspace/registry.yaml",
                    "initiatives: [{id: I001, manifest: ../initiative.yaml}]")
    assert run(work, "summary", "--task", "I001-F01").returncode != 0
    old = work / "alternate"
    config.save_local(work, {"factory_root": str(old)})
    assert run(work, "summary").returncode != 0
    assert not coordination.identity(old, {})["matches_engine"]
    with pytest.raises(util.FactoryError):
        coordination.require_binding(work)


def test_quick_summary(work):
    util.write_text(work / "wiki/quick-workspace/completed/quick-20261215-002.md",
                    "---\nid: quick-20261215-002\nstatus: completed\n---\nprivate")
    assert json.loads(run(work, "summary", "--task", "quick-20261215-002").stdout)["expected_state"] == "completed"
    assert run(work, "dispatch", "--task", "quick-20261215-002", "--intent", "implementation").returncode != 0


def test_legacy_capabilities(work):
    src = work / "skills/hl-feature-workspace/scripts/feature_workspace.py"
    util.write_text(src, 'data = {"handoff": None}')
    assert not coordination.identity(work, {})["capabilities"]["handoff"]
    util.write_text(src, 'subparsers.add_parser("handoff")')
    assert coordination.identity(work, {})["capabilities"]["handoff"]


def test_colocated_history(work):
    from factorylib.layout import build_layout
    settings = config.default_config()
    settings["workflow"]["retained_registry"] = "wiki/feature-workspace/registry.legacy.yaml"
    paths = build_layout(work, settings)
    assert paths.retained_registry == paths.registry.with_name("registry.legacy.yaml")
    settings["workflow"]["retained_registry"] = "wiki/feature-workspace/registry.yaml"
    with pytest.raises(util.FactoryError):
        build_layout(work, settings)
    settings["workflow"]["retained_workspace_root"] = "history"
    assert any("configure only one" in error for error in config.validate_config(settings)[0])
