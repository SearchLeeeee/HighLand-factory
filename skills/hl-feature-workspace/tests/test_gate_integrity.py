"""Exercise gate decisions and failed writes through the public command path."""

import importlib.util
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

import pytest
import yaml


@pytest.fixture
def fw():
    path = Path(__file__).parents[1] / "scripts" / "feature_workspace.py"
    spec = importlib.util.spec_from_file_location("gate_integrity_workspace", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def workspace(tmp_path, fw):
    root = tmp_path / "workspace"
    feature_path = root / "initiative" / "feature" / "feature.yaml"
    feature_path.parent.mkdir(parents=True)
    feature = {
        "id": "I007-F01", "title": "Example", "leaf": True,
        "phase": "acceptance", "state": "completed", "wave": 1,
        "depends_on": [],
        "scope_gate": {"scores": [1] * 8, "hard_gates": [], "verdict": "leaf"},
        "acceptance": {"passed": True, "evidence": ["acceptance.md"]},
        "closure": {
            "canonical_docs": ["implementation/example.md"],
            "validation_evidence": ["validation.md"],
            "tombstone_target": "../../registry.yaml",
        },
        "consistency_matrix": {
            name: {
                "status": "aligned", "owner": "core",
                "source_refs": ["source.md"],
                "promotion_targets": ["implementation/example.md"],
            }
            for name in ("business", "architecture", "contract", "code", "testing")
        },
    }
    for name in ("acceptance.md", "validation.md", "source.md"):
        (feature_path.parent / name).write_text("Synthetic evidence\n", encoding="utf-8")
    fw.write_yaml(feature_path, feature)
    fw.write_yaml(root / "initiative" / "initiative.yaml", {
        "id": "I007", "state": "in-progress",
        "initial_decomposition": {"status": "completed", "feature_ids": ["I007-F01"]},
        "features": [{"id": "I007-F01", "manifest": "feature/feature.yaml"}],
    })
    registry = root / "registry.yaml"
    fw.write_yaml(registry, {
        "initiatives": [{"id": "I007", "manifest": "initiative/initiative.yaml"}],
    })
    return registry, feature_path


def transition(fw, workspace, *extra):
    registry, feature_path = workspace
    return fw.main([
        "transition", "--registry", str(registry), "--feature", str(feature_path),
        "--phase", "ready-to-merge", "--state", "ready",
        "--next-skill", "hl-wiki-merge", "--next-instruction", "Merge after preflight",
        *extra,
    ])


def test_new_inventory_requires_a_boundary_per_extra_leaf_and_a_high_risk_check(fw, workspace):
    registry, first_path = workspace
    parent_path = first_path.parents[1] / "initiative.yaml"
    parent = fw.load_yaml(parent_path)
    del parent["initial_decomposition"]
    second_path = first_path.with_name("second.yaml")
    parent["features"].append({"id": "I007-F02", "manifest": "feature/second.yaml"})
    fw.write_yaml(parent_path, parent)
    feature = fw.load_yaml(first_path)
    feature.update(phase="scope-gate", state="ready", next_action={"skill": "hl-feature-discuss", "instruction": "Discuss"})
    feature["scope_gate"].update(scores=[2, 2, 2, 2, 2, 1, 1, 1], acceptance_scenario="Import a saved report into an existing library.")
    fw.write_yaml(first_path, feature)
    feature["id"] = "I007-F02"
    gate = feature["scope_gate"]
    gate.update(scores=[2, 2, 2, 2, 2, 2, 1, 1], acceptance_scenario="Restore an entire library on a clean machine.")
    finalize = ["finalize-decomposition", "--registry", str(registry), "--initiative", "I007"]
    original = parent_path.read_bytes()
    for reason, check in [
        ("", "Check that the restored library opens."),
        ("Restoration also transfers the source library's decisions.", " "),
    ]:
        gate.update(split_reason=reason, risk_check=check)
        fw.write_yaml(second_path, feature)
        assert fw.main(finalize) == 1
        assert parent_path.read_bytes() == original
    gate["risk_check"] = "Interrupt a restore and verify the prior library is still usable."
    fw.write_yaml(second_path, feature)
    assert fw.main(finalize) == 0
    assert fw.main(["validate", "--registry", str(registry)]) == 0
    enter = ["transition", "--registry", str(registry), "--feature", str(first_path),
             "--phase", "discussion", "--state", "ready", "--next-skill", "hl-feature-discuss",
             "--next-instruction", "Discuss"]
    assert fw.main(enter) == 0
    first = fw.load_yaml(first_path)
    for invalid in [
        {"acceptance_scenario": ""},
        {"scores": [False] * 8},
        {"hard_gates": None},
        {"hard_gates": ["An independent authorization is required."]},
    ]:
        candidate = {**first, "scope_gate": {**first["scope_gate"], **invalid}}
        fw.write_yaml(first_path, candidate)
        assert fw.main(["validate", "--registry", str(registry)]) == 1


def test_existing_frozen_inventory_can_still_enter_discussion_and_refinalize(fw, workspace):
    registry, path = workspace
    parent_path = path.parents[1] / "initiative.yaml"
    feature = fw.load_yaml(path)
    feature.update(phase="scope-gate", state="ready", next_action={"skill": "hl-feature-discuss", "instruction": "Discuss"})
    feature["scope_gate"].update(scores=[2, 1, 1, 1, 1, 1, 1, 1], verdict="split-default", indivisibility_reason="Same delivery.")
    fw.write_yaml(path, feature)
    original = fw.load_yaml(parent_path)["initial_decomposition"]
    assert fw.main(["finalize-decomposition", "--registry", str(registry), "--initiative", "I007"]) == 0
    assert fw.load_yaml(parent_path)["initial_decomposition"] == original
    assert fw.main(["transition", "--registry", str(registry), "--feature", str(path),
                    "--phase", "discussion", "--state", "ready", "--next-skill", "hl-feature-discuss",
                    "--next-instruction", "Discuss"]) == 0


@pytest.mark.parametrize("passed", [False, "false", "true", 1, None])
def test_non_boolean_true_never_releases_ready_or_writes(fw, workspace, passed):
    _, path = workspace
    feature = fw.load_yaml(path)
    feature["acceptance"]["passed"] = passed
    fw.write_yaml(path, feature)
    before = path.read_bytes()
    assert transition(fw, workspace) == 1
    assert path.read_bytes() == before
    feature.update(phase="ready-to-merge", state="ready")
    assert fw.merge_readiness_errors(feature)


@pytest.mark.parametrize("field", ["acceptance", "closure"])
@pytest.mark.parametrize("evidence", [[], "acceptance.md", [""], [None], ["missing.md"], ["."]])
def test_malformed_or_missing_evidence_rejected_by_all_gate_entrypoints(fw, workspace, field, evidence):
    registry, path = workspace
    feature = fw.load_yaml(path)
    key = "evidence" if field == "acceptance" else "validation_evidence"
    feature[field][key] = evidence
    feature.update(phase="ready-to-merge", state="ready", next_action={"skill": "hl-wiki-merge", "instruction": "Merge"})
    fw.write_yaml(path, feature)
    before = path.read_bytes()
    assert fw.main(["validate", "--registry", str(registry)]) == 1
    assert fw.main(["merge-ready", "--feature", str(path)]) == 1
    assert transition(fw, workspace) == 1
    assert path.read_bytes() == before


def test_valid_ready_uses_manifest_relative_evidence_and_keeps_future_targets(fw, workspace, monkeypatch, tmp_path):
    registry, path = workspace
    monkeypatch.chdir(tmp_path)
    assert transition(fw, workspace) == 0
    assert fw.main(["validate", "--registry", str(registry)]) == 0
    assert fw.main(["merge-ready", "--feature", str(path)]) == 0
    assert not (path.parent / "implementation" / "example.md").exists()
    assert not list(path.parent.glob("*.tmp"))


def test_disjoint_feature_transitions_can_run_concurrently(fw, workspace):
    registry, first = workspace
    second = first.parent.parent / "second-feature" / "feature.yaml"
    second.parent.mkdir()
    feature = fw.load_yaml(first)
    feature["id"] = "I007-F02"
    for name in ("acceptance.md", "validation.md", "source.md"):
        (second.parent / name).write_bytes((first.parent / name).read_bytes())
    fw.write_yaml(second, feature)
    initiative_path = first.parent.parent / "initiative.yaml"
    initiative = fw.load_yaml(initiative_path)
    initiative["initial_decomposition"]["feature_ids"].append(feature["id"])
    initiative["features"].append({"id": feature["id"], "manifest": "second-feature/feature.yaml"})
    fw.write_yaml(initiative_path, initiative)
    control = registry.parent / ".factory"
    control.mkdir()
    fw.write_yaml(control / "factory.yaml", {"repo": {"mode": "mono", "code_path": "code", "wiki_path": "wiki"}})
    legacy = control / "factory-maintenance.lock"
    legacy.write_text("old project reservation\n", encoding="utf-8")
    authorities = {path: path.read_bytes() for path in (registry, initiative_path, legacy)}
    script = Path(fw.__file__)

    def advance(path):
        return subprocess.run([
            sys.executable, str(script), "transition", "--registry", str(registry),
            "--feature", str(path), "--phase", "ready-to-merge", "--state", "ready",
            "--next-skill", "hl-wiki-merge", "--next-instruction", "Merge after preflight",
        ], capture_output=True, text=True, timeout=30)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(advance, (first, second)))
    for result in results:
        assert result.returncode == 0, result.stdout + result.stderr
    assert all(fw.load_yaml(path)["state"] == "ready" for path in (first, second))
    assert all(path.read_bytes() == before for path, before in authorities.items())
    assert fw.main(["validate", "--registry", str(registry)]) == 0


def test_invalid_sibling_rejects_candidate_without_touching_any_manifest(fw, workspace):
    registry, path = workspace
    initiative_path = registry.parent / "initiative" / "initiative.yaml"
    initiative = fw.load_yaml(initiative_path)
    initiative["features"].append({"id": "I007-F02", "leaf": True, "phase": "intake", "state": "in-progress", "wave": 0})
    fw.write_yaml(initiative_path, initiative)
    before = {p: p.read_bytes() for p in (registry, path, initiative_path)}
    assert transition(fw, workspace) == 1
    assert all(p.read_bytes() == content for p, content in before.items())


def test_unregistered_candidate_cannot_claim_registry_validation(fw, workspace):
    registry, path = workspace
    other = path.with_name("unregistered.yaml")
    fw.write_yaml(other, fw.load_yaml(path))
    before = other.read_bytes()
    assert fw.main([
        "transition", "--registry", str(registry), "--feature", str(other),
        "--phase", "ready-to-merge", "--state", "ready",
        "--next-skill", "hl-wiki-merge", "--next-instruction", "Merge",
    ]) == 1
    assert other.read_bytes() == before


def test_dry_run_validates_same_candidate_without_writing(fw, workspace):
    _, path = workspace
    before = path.read_bytes()
    assert transition(fw, workspace, "--dry-run") == 0
    assert path.read_bytes() == before
    feature = fw.load_yaml(path)
    feature["acceptance"]["passed"] = False
    fw.write_yaml(path, feature)
    before = path.read_bytes()
    assert transition(fw, workspace, "--dry-run") == 1
    assert path.read_bytes() == before


def test_direct_transition_cannot_bypass_ready_gate(fw, workspace):
    _, path = workspace
    feature = fw.load_yaml(path)
    feature["acceptance"]["passed"] = False
    fw.write_yaml(path, feature)
    before = path.read_bytes()
    with pytest.raises(ValueError, match="acceptance"):
        fw.apply_transition(path, phase="ready-to-merge", state="ready", next_action={"skill": "hl-wiki-merge", "instruction": "Merge"})
    assert path.read_bytes() == before


def test_replace_failure_preserves_original_and_cleans_temporary_file(fw, workspace):
    _, path = workspace
    before = path.read_bytes()
    with patch("os.replace", side_effect=OSError("synthetic replace failure")):
        with pytest.raises(OSError, match="synthetic replace failure"):
            fw.write_yaml(path, {"state": "ready"})
    assert path.read_bytes() == before
    assert not list(path.parent.glob("*.tmp"))


@pytest.mark.parametrize("section,value", [("acceptance", None), ("acceptance", []), ("closure", [])])
def test_malformed_gate_sections_return_errors_instead_of_crashing(fw, workspace, section, value):
    registry, path = workspace
    feature = fw.load_yaml(path)
    feature[section] = value
    feature.update(phase="ready-to-merge", state="ready", next_action={"skill": "hl-wiki-merge", "instruction": "Merge"})
    fw.write_yaml(path, feature)
    assert fw.main(["validate", "--registry", str(registry)]) == 1
    assert fw.main(["merge-ready", "--feature", str(path)]) == 1


def test_evidence_paths_cannot_escape_registry_workspace(fw, workspace, tmp_path):
    _, path = workspace
    outside = tmp_path / "outside.md"
    outside.write_text("Synthetic outside evidence", encoding="utf-8")
    feature = fw.load_yaml(path)
    feature["acceptance"]["evidence"] = ["../../../outside.md"]
    fw.write_yaml(path, feature)
    assert transition(fw, workspace) == 1
    feature["acceptance"]["evidence"] = [str(outside.resolve())]
    fw.write_yaml(path, feature)
    assert transition(fw, workspace) == 1


def test_schema_closure_example_is_accepted_by_real_gate(fw, workspace):
    _, path = workspace
    schema = Path(__file__).parents[3] / "templates" / "workspace" / "wiki" / "feature-workspace" / "schema" / "feature-workspace-schema.md"
    examples = [yaml.safe_load(block) for block in re.findall(r"```yaml\s*\n(.*?)```", schema.read_text(encoding="utf-8"), re.DOTALL)]
    example = next(item for item in examples if isinstance(item, dict) and "acceptance" in item and "closure" in item)
    feature = fw.load_yaml(path)
    feature.update(example)
    for raw in example["acceptance"]["evidence"] + example["closure"]["validation_evidence"]:
        evidence = path.parent / raw
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text("Synthetic evidence for schema contract", encoding="utf-8")
    fw.write_yaml(path, feature)
    assert transition(fw, workspace) == 0


def test_integration_pass_rejected_before_write_when_leaf_not_ready(fw, workspace):
    registry, _ = workspace
    initiative_path = registry.parent / "initiative" / "initiative.yaml"
    handoff = initiative_path.parent / "handoff.md"
    result = initiative_path.parent / "result.md"
    handoff.write_text("Synthetic handoff", encoding="utf-8")
    result.write_text("Synthetic result", encoding="utf-8")
    initiative = fw.load_yaml(initiative_path)
    initiative["integration_testing"] = {"handoff": "handoff.md", "passed": False, "evidence": []}
    fw.write_yaml(initiative_path, initiative)
    before = initiative_path.read_bytes()
    command = ["initiative-integration-result", "--registry", str(registry), "--initiative", "I007", "--evidence", str(result)]
    assert fw.main(command) == 1
    assert initiative_path.read_bytes() == before
    assert transition(fw, workspace) == 0
    assert fw.main(command) == 0
    assert fw.main(["initiative-merge-ready", "--registry", str(registry), "--initiative", "I007"]) == 0


@pytest.mark.parametrize("inline_initiative", [False, True])
@pytest.mark.parametrize("missing", [None, "context", "matrix"])
def test_inline_records_obey_the_same_reference_gates(fw, workspace, inline_initiative, missing):
    registry, feature_path = workspace
    initiative_path = registry.parent / "initiative" / "initiative.yaml"
    base = registry.parent if inline_initiative else initiative_path.parent
    feature = fw.load_yaml(feature_path)
    feature.update(phase="ready-to-merge", state="ready", next_action={"skill": "hl-wiki-merge", "instruction": "Merge"})
    feature["acceptance"]["evidence"] = [(feature_path.parent / "acceptance.md").relative_to(base).as_posix()]
    feature["closure"]["validation_evidence"] = [(feature_path.parent / "validation.md").relative_to(base).as_posix()]
    for entry in feature["consistency_matrix"].values():
        entry["source_refs"] = ["missing.md" if missing == "matrix" else (feature_path.parent / "source.md").relative_to(base).as_posix()]
    if missing == "context":
        feature["context_refs"] = [{"path": "missing.md", "required": True}]
    initiative = fw.load_yaml(initiative_path)
    initiative["features"] = [feature]
    if inline_initiative:
        fw.write_yaml(registry, {"initiatives": [initiative]})
    else:
        fw.write_yaml(initiative_path, initiative)
    assert fw.main(["validate", "--registry", str(registry)]) == (0 if missing is None else 1)


@pytest.mark.parametrize("evidence_name", ["acceptance.md", "acceptance #1%2F.md", "acceptance ](draft).md"])
def test_generated_handoff_preserves_criteria_and_resolves_each_source_from_output(fw, workspace, evidence_name):
    registry, feature_path = workspace
    initiative_path = registry.parent / "initiative" / "initiative.yaml"
    constraint = initiative_path.parent / "constraints.md"
    constraint.write_text("Keep the original object and its recorded revision.", encoding="utf-8")
    initiative = fw.load_yaml(initiative_path)
    criterion = "Continue the original object at its exact recorded revision."
    initiative.update(goal="Continue the existing chain", acceptance_goals=[criterion])
    initiative["context_refs"] = [{"path": "constraints.md", "required": True}]
    fw.write_yaml(initiative_path, initiative)
    feature = fw.load_yaml(feature_path)
    if evidence_name != "acceptance.md":
        (feature_path.parent / "acceptance.md").rename(feature_path.parent / evidence_name)
    feature["acceptance"]["evidence"] = [evidence_name]
    feature["context_refs"] = [{"path": "source.md", "required": True}]
    fw.write_yaml(feature_path, feature)
    assert transition(fw, workspace) == 0
    output = initiative_path.parent / "integration-testing" / "run" / "handoff.md"
    assert fw.main([
        "initiative-integration-handoff", "--registry", str(registry),
        "--initiative", "I007", "--output", str(output),
    ]) == 0
    content = output.read_text(encoding="utf-8")
    assert criterion in content
    destinations = [urlsplit(target) for target in re.findall(r"\]\(<([^>]+)>\)", content)]
    assert len(re.findall(r"(?<!\\)\]\(", content)) == len(destinations)
    assert all(not target.fragment and not target.query for target in destinations)
    linked_paths = {(output.parent / unquote(target.path)).resolve() for target in destinations}
    assert {
        initiative_path.resolve(), feature_path.resolve(), constraint.resolve(),
        (feature_path.parent / "source.md").resolve(),
        (feature_path.parent / evidence_name).resolve(),
        (feature_path.parent / "validation.md").resolve(),
    } <= linked_paths
    assert all(path.is_file() for path in linked_paths)
    integration = fw.load_yaml(initiative_path)["integration_testing"]
    assert integration["passed"] is False
    assert integration["evidence"] == []


def test_rendering_handoff_does_not_invent_predecessor_evidence(fw):
    content = fw.render_integration_handoff({"id": "I007", "features": [], "context_refs": None})
    assert "acceptance.md" not in content
    assert "All active Leaf Features are ready." not in content


def test_register_single_and_summary(fw, workspace, capsys):
    registry, _ = workspace
    command = ["register-single", "--registry", str(registry), "--title", "Example",
               "--scenario", "Read a note", "--owner", "core", "--scores", *(["2"] * 8)]
    original = registry.read_bytes()
    assert fw.main(command) == 1
    assert fw.main(command + ["--risk-check", "Read twice", "--hard-gate", "split"]) == 1
    assert registry.read_bytes() == original
    assert fw.main(command + ["--risk-check", "Read twice"]) == 0
    receipt = fw.task_summary(registry, "I001-F01")
    assert receipt["phase"] == "scope-gate"
    assert receipt["acceptance"] is None
    assert fw.main(["summary", "--registry", str(registry), "--feature-id", "I001-F01"]) == 0
    assert fw.validate_registry(fw.load_registry(registry)) == []


def handoff_command(fw, workspace):
    registry, path = workspace
    return ["handoff", "--registry", str(registry), "--feature", str(path),
            "--expected-digest", fw.task_digest(registry, path.parents[1] / "initiative.yaml", path),
            "--to", "ready-to-merge", "--expected-phase", "acceptance", "--expected-state", "completed"]


def test_handoff_optimistic_guard_and_replay(fw, workspace):
    registry, path = workspace
    command = handoff_command(fw, workspace)
    original = path.read_bytes()
    with fw.exclusive_writer(path):
        assert fw.main(command) == 1
        assert transition(fw, workspace) == 1
    assert fw.main(command + ["--expected-digest", "old"]) == 1
    assert path.read_bytes() == original
    assert fw.main(command) == 0
    assert fw.main(command) == 1
    receipt = fw.task_summary(registry, "I007-F01")
    assert receipt["state"] == "ready"
    assert receipt["acceptance"] is True
    assert set(receipt["coverage"].values()) == {"aligned"}


def test_handoff_missing_evidence_and_interrupted_replace(fw, workspace):
    _, path = workspace
    original = path.read_bytes()
    with patch.object(fw.os, "replace", side_effect=OSError("interrupted")):
        assert fw.main(handoff_command(fw, workspace)) == 1
    assert path.read_bytes() == original
    (path.parent / "acceptance.md").unlink()
    assert fw.main(handoff_command(fw, workspace)) == 1
    assert path.read_bytes() == original


def test_summary_recovers_committed_handoff_after_lost_receipt(fw, workspace):
    registry, path = workspace
    command = handoff_command(fw, workspace)
    with patch.object(fw, "task_summary", side_effect=OSError("receipt unavailable")):
        assert fw.main(command) == 1

    # A failed response can follow a successful write. Read the persisted verdict first.
    persisted = path.read_bytes()
    receipt = fw.task_summary(registry, "I007-F01")
    assert (receipt["phase"], receipt["state"], receipt["acceptance"]) == ("ready-to-merge", "ready", True)
    assert receipt["digest"] != command[command.index("--expected-digest") + 1]
    assert fw.main(command) == 1
    assert path.read_bytes() == persisted


def test_handoff_requires_prior_evidence(fw, workspace):
    registry, path = workspace
    feature = fw.load_yaml(path)
    feature.update(phase="implementation", state="in-progress", next_action={"skill": "hl-feature-orchestrator"})
    fw.write_yaml(path, feature)
    command = ["handoff", "--registry", str(registry), "--feature", str(path),
               "--to", "review", "--expected-phase", "implementation", "--expected-state", "in-progress"]
    command.extend(["--expected-digest", fw.task_summary(registry, feature["id"])["digest"]])
    assert fw.main(command) == 1
    feature["context_refs"] = [{"kind": "implementation-evidence", "path": "source.md", "required": True}]
    fw.write_yaml(path, feature)
    assert fw.main(command) == 1
    command[-1] = fw.task_summary(registry, feature["id"])["digest"]
    assert fw.main(command) == 0
    assert fw.load_yaml(path)["phase"] == "review"


@pytest.mark.parametrize("change", ["registry", "initiative", "feature", "blocked", "failed"])
def test_no_stale_or_blocked_handoff(fw, workspace, change):
    registry, path = workspace
    command = handoff_command(fw, workspace)
    if change in {"blocked", "failed"}:
        feature = fw.load_yaml(path)
        if change == "failed":
            feature["acceptance"]["passed"] = False
        else:
            feature.update(state="blocked", next_action={"skill": "hl-feature-orchestrator"})
        fw.write_yaml(path, feature)
        command = handoff_command(fw, workspace)
        if change == "blocked":
            command[-1] = "blocked"
    else:
        target = {"feature": path, "registry": registry, "initiative": path.parents[1] / "initiative.yaml"}[change]
        target.write_bytes(target.read_bytes() + b"\n")
    original = path.read_bytes()
    assert fw.main(command) == 1
    assert path.read_bytes() == original


def test_retained_sibling_registry_protects_manifests_and_context(fw, workspace, monkeypatch):
    registry, path = workspace
    archive = registry.with_name("registry.legacy.yaml")
    archive.write_bytes(registry.read_bytes())
    monkeypatch.setattr(fw, "retained_registry_for", lambda _: archive)
    with pytest.raises(ValueError, match="read-only"):
        fw.apply_transition(path, state="completed")
    assert fw.validate_context_refs({"context_refs": [{"path": "initiative/feature/source.md"}]},
                                    document_path=registry, workspace_root=registry.parent,
                                    retained_roots=fw.retained_initiative_roots(archive))


def test_archive_record_is_read_only_and_rejects_stale_history(fw, workspace, capsys):
    registry, path = workspace
    parent = path.parents[1] / "initiative.yaml"
    fw.write_yaml(parent, {**fw.load_yaml(parent), "integration_testing": {
        "handoff": "feature/validation.md", "evidence": ["feature/acceptance.md"], "passed": True}})
    fw.write_yaml(path, {**fw.load_yaml(path), "phase": "merged", "state": "completed"})
    root = path.parent
    (root / "RETAINED_HISTORY.md").write_text("History", encoding="utf-8")
    fw.write_yaml(root / "history-route.yaml", {
        "feature_id": "I007-F01", "status": "retained-history", "authority": "non-authoritative",
        "routes": [{"source_refs": [{"path": "source.md"}]}], "canonical_targets": ["canonical.md"]})
    checks = [f"{fw.digest(p)}  {p.name}" for p in root.iterdir()]
    (root / "history-checksums.sha256").write_text("\n".join(checks), encoding="utf-8")
    original = parent.read_bytes()
    command = ["archive-record", "--initiative-manifest", str(parent), "--feature-id", "I007-F01",
               "--merge-evidence", "feature/validation.md"]
    assert fw.main(command) == 0
    assert "retained_source" in capsys.readouterr().out
    (root / "source.md").write_text("changed", encoding="utf-8")
    assert fw.main(command) == 1
    assert parent.read_bytes() == original


@pytest.fixture
def review_case(fw, workspace, tmp_path):
    root = tmp_path / "wiki" / "feature-workspace"
    root.parent.mkdir()
    workspace[0].parent.rename(root)
    registry = root / "registry.yaml"
    path = root / "initiative" / "feature" / "feature.yaml"
    config = tmp_path / ".factory" / "factory.yaml"
    config.parent.mkdir()
    fw.write_yaml(config, {"repo": {"mode": "mono", "code_path": "code"}})
    code = tmp_path / "code"
    code.mkdir()
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    source = code / "demo.py"
    source.write_text("version=1", encoding="utf-8")
    item = fw.load_yaml(path)
    item.update(phase="review", state="in-progress", next_action={"skill": "hl-feature-orchestrator"},
                context_refs=[{"path": "review.md", "kind": "review-evidence"}])
    fw.write_yaml(path, item)
    current = fw.apply_transition(path, state="in-progress", registry_path=registry, next_action=item["next_action"])
    report = path.parent / "review.md"
    metadata = dict(**fw.review_source(path, current), verdict="PASS", independent=True, reviewer="r", implementer="i")

    def write_report(**changes):
        report.write_text("---\n" + yaml.safe_dump({**metadata, **changes}) + "---\nVerified regression.\n", encoding="utf-8")

    def advance():
        return fw.main(["handoff", "--registry", str(registry), "--feature", str(path), "--to", "acceptance",
                        "--expected-phase", "review", "--expected-state", "in-progress",
                        "--expected-digest", fw.task_summary(registry, "I007-F01")["digest"]])

    return registry, path, source, write_report, advance


@pytest.mark.parametrize("values", [
    {"verdict": "FAIL"}, {"verdict": None}, {"reviewer": "I"}, {"independent": False},
    {"feature_id": "I007-F02"}, {"review_round": "earlier"}, {"source_digest": "old"},
])
def test_failed_or_unrelated_review_never_advances(fw, review_case, values):
    registry, path, _, write_report, advance = review_case
    write_report(**values)
    original = path.read_bytes()
    assert advance() == 1
    with pytest.raises(ValueError):
        fw.apply_transition(path, state="completed", registry_path=registry)
    assert path.read_bytes() == original


def test_review_round_restart_and_source_drift(fw, review_case):
    registry, path, source, write_report, advance = review_case
    report = path.parent / "review.md"
    report.write_text("FAIL", encoding="utf-8")
    assert advance() == 1
    write_report()
    current = fw.apply_transition(path, state="in-progress", registry_path=registry,
                                  next_action={"skill": "hl-feature-orchestrator"})
    assert advance() == 1
    write_report(**fw.review_source(path, current))
    source.write_text("version=2", encoding="utf-8")
    assert advance() == 1
    write_report(**fw.review_source(path, current))
    assert advance() == 0
    source.write_text("version=3", encoding="utf-8")
    with pytest.raises(ValueError, match="stale review"):
        fw.apply_transition(path, state="completed", registry_path=registry)


def test_resuming_blocked_acceptance_invalidates_old_verdicts(fw, review_case):
    registry, path, _, write_report, advance = review_case
    write_report()
    assert advance() == 0
    owner = {"skill": "hl-feature-orchestrator"}
    blocked = fw.apply_transition(path, state="blocked", registry_path=registry, next_action=owner)
    receipt = fw.task_summary(registry, blocked["id"])
    assert (receipt["phase"], receipt["state"]) == ("acceptance", "blocked")
    with pytest.raises(ValueError, match="resume"):
        fw.apply_transition(path, state="completed", registry_path=registry)

    resumed = fw.apply_transition(path, state="in-progress", registry_path=registry, next_action=owner)
    assert resumed["phase"] == "acceptance"
    assert resumed["review_round"] != blocked["review_round"]
    assert fw.task_summary(registry, resumed["id"])["acceptance"] is None
    with pytest.raises(ValueError, match="stale review"):
        fw.apply_transition(path, state="completed", registry_path=registry)
    write_report(**fw.review_source(path, resumed))
    completed = fw.apply_transition(path, state="completed", registry_path=registry)
    assert fw.main(handoff_command(fw, (registry, path))) == 1
    assert fw.load_yaml(path) == completed


@pytest.mark.parametrize("mode", ["mono", "split"])
def test_review_uses_managed_worktree_only(fw, review_case, tmp_path, mode):
    _, path, source, write_report, advance = review_case
    owner = tmp_path
    if mode == "split":
        owner = source.parent
        subprocess.run(["git", "init", "-q", str(owner)], check=True)
        fw.write_yaml(tmp_path / ".factory/factory.yaml", {"repo": {"mode": "split", "code_external": "code"}})
    fw._git(owner, "add", str(source))
    fw._git(owner, "-c", "user.name=Fixture", "-c", "user.email=test@example.test", "commit", "-qm", "baseline")
    feature = fw.load_yaml(path)
    tree = tmp_path / ".factory/worktrees/i007-f01"
    tree.mkdir(parents=True)
    with pytest.raises(ValueError, match="unregistered"):
        fw.review_source(path, feature)
    fw._git(owner, "worktree", "add", "-q", "-b", "feature/i007-f01", str(tree))
    modified = tree / source.relative_to(owner)
    modified.write_text("version=2", encoding="utf-8")
    record = fw.review_source(path, feature)
    write_report(**record)
    source.write_text("unrelated change", encoding="utf-8")
    assert record == fw.review_source(path, feature)
    modified.write_text("version=3", encoding="utf-8")
    assert record != fw.review_source(path, feature)
    assert advance() == 1
    fw._git(tree, "checkout", "-qb", "wrong")
    with pytest.raises(ValueError, match="wrong feature"):
        fw.review_source(path, feature)

def reopen_command(fw, registry, path):
    return ["reopen", "--registry", str(registry), "--feature", str(path),
            "--expected-digest", fw.task_summary(registry, "I007-F01")["digest"],
            "--reason", "The product entry point was never tested."]


def test_reopen_guards_and_write_failure(fw, workspace):
    registry, path = workspace
    assert fw.main(reopen_command(fw, registry, path)) == 1
    assert transition(fw, workspace) == 0
    command = reopen_command(fw, registry, path)
    original = path.read_bytes()
    assert fw.main(command[:-1] + [" "]) == 1
    assert fw.main(command + ["--expected-digest", "stale"]) == 1
    with fw.exclusive_writer(path):
        assert fw.main(command) == 1
    with patch.object(fw.os, "replace", side_effect=OSError("interrupted")):
        assert fw.main(command) == 1
    with pytest.raises(ValueError, match="regression"):
        fw.apply_transition(path, phase="implementation", state="in-progress",
                            registry_path=registry, next_action={"skill": "hl-feature-orchestrator"})
    assert path.read_bytes() == original
    parent = path.parents[1] / "initiative.yaml"
    initiative = fw.load_yaml(parent)
    fw.write_yaml(parent, {**initiative, "integration_testing": {"passed": True}})
    assert fw.main(reopen_command(fw, registry, path)) == 1
    sibling = path.parent / "other.yaml"
    fw.write_yaml(sibling, {**fw.load_yaml(path), "id": "I007-F02", "depends_on": ["I007-F01"],
                            "phase": "implementation", "state": "in-progress", "wave": 2})
    initiative["features"].append({"id": "I007-F02", "manifest": "feature/other.yaml"})
    initiative["initial_decomposition"]["feature_ids"].append("I007-F02")
    fw.write_yaml(parent, initiative)
    assert fw.main(reopen_command(fw, registry, path)) == 1
    assert path.read_bytes() == original


def test_reopen_retires_prior_verdicts_and_requires_fresh_review_and_acceptance(fw, review_case):
    registry, path, _, write_report, advance = review_case

    def send(target):
        state = fw.task_summary(registry, "I007-F01")
        return fw.main(["handoff", "--registry", str(registry), "--feature", str(path),
                        "--expected-phase", state["phase"], "--expected-state", state["state"],
                        "--expected-digest", state["digest"], "--to", target])

    write_report()
    assert advance() == 0
    assert send("ready-to-merge") == 0
    old = fw.load_yaml(path)
    command = reopen_command(fw, registry, path)
    assert fw.main(command) == 0
    assert fw.main(command) == 1
    reopened = fw.load_yaml(path)
    assert (reopened["phase"], reopened["state"]) == ("implementation", "in-progress")
    assert all(item["status"] == "in-progress" for item in reopened["consistency_matrix"].values())
    for key in ("acceptance", "closure", "review_round"):
        assert key not in reopened
        assert reopened["reopen_history"][0][key] == old[key]
    assert reopened["context_refs"][0]["kind"] == "historical-review-evidence"
    assert send("review") == 1
    reopened["context_refs"].extend([
        {"path": "source.md", "kind": "implementation-evidence"},
        {"path": "new-review.md", "kind": "review-evidence"}])
    fw.write_yaml(path, reopened)
    assert send("review") == 0
    report = path.parent / "new-review.md"
    previous = (path.parent / "review.md").read_text(encoding="utf-8")
    report.write_text(previous, encoding="utf-8")
    assert advance() == 1
    current = fw.load_yaml(path)
    report.write_text(previous.replace(old["review_round"], current["review_round"]), encoding="utf-8")
    assert advance() == 0
    assert send("ready-to-merge") == 1
    current = fw.load_yaml(path)
    current.update(acceptance=old["acceptance"], closure=old["closure"],
                   consistency_matrix=old["consistency_matrix"])
    with pytest.raises(ValueError, match="new local evidence"):
        fw.checked_registry(registry, {path: current})
    (path.parent / "new.md").write_text("Verified through product entry point", encoding="utf-8")
    current["acceptance"] = {"passed": True, "evidence": ["new.md"]}
    current["closure"]["validation_evidence"] = ["new.md", "new-review.md"]
    fw.write_yaml(path, current)
    assert send("ready-to-merge") == 0
    assert fw.task_summary(registry, "I007-F01")["acceptance"] is True
