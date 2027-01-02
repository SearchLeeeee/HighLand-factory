import json
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.fixture
def receipt():
    return {
        "goal": "G1", "run": "R2", "flow": "implementation", "cleaner": "A", "reviewer": "B",
        "before": "audit#before", "after": "audit#after",
        "scopes": {"local": "audit#files", "remote": "audit#nas", "docker": "audit#containers"},
        "resources": [
            {"id": "local/tmp", "status": "removed", "evidence": "audit#absent"},
            {"id": "nas/port", "status": "released", "evidence": "audit#free"},
            {"id": "nas/volume", "status": "retained", "reason": "shared", "evidence": "audit#owner"},
        ],
        "reviewed": ["nas/port", "local/tmp", "nas/volume"], "unresolved": [], "report": "turn-42",
    }


def run(tmp_path, receipt, *args, flow="implementation"):
    path = tmp_path / "receipt.json"
    path.write_text(json.dumps(receipt), encoding="utf-8")
    script = Path(__file__).resolve().parents[1] / "goal_cleanup.py"
    return subprocess.run([sys.executable, "-I", "-B", str(script), "--record", str(path),
                           "--goal", "G1", "--run", "R2", "--flow", flow, *args], capture_output=True, text=True)


@pytest.mark.parametrize("flow", ["implementation", "rework", "merge", "integration"])
def test_report_required_for_final_pass(tmp_path, receipt, flow):
    receipt["flow"] = flow
    report = receipt.pop("report")
    result = run(tmp_path, receipt, "--pre-report", flow=flow)
    assert result.returncode == 0 and result.stdout.strip() == "PRE_REPORT"
    assert run(tmp_path, receipt, flow=flow).returncode == 1
    receipt["report"] = report
    result = run(tmp_path, receipt, flow=flow)
    assert result.returncode == 0 and result.stdout.strip() == "PASS"


@pytest.mark.parametrize("change", [
    {"goal": "G2"}, {"run": "R1"}, {"run": None}, {"flow": "merge"},
    {"reviewer": " a "}, {"after": "audit#before"},
    {"scopes": {"local": "files", "remote": "nas"}}, {"unresolved": ["unowned container"]},
    {"reviewed": ["local/tmp", "nas/port"]}, {"reviewed": ["nas/port"] * 3},
    {"reviewed": ["local/tmp", "nas/port", "nas/volume", "unknown"]},
    {"reviewed": None}, {"resources": {}}, {"report": " "},
])
def test_incomplete_receipt(tmp_path, receipt, change):
    receipt.update(change)
    assert run(tmp_path, receipt).returncode == 1


@pytest.mark.parametrize("change", [
    {"reason": " "}, {"id": "local/tmp"}, {"status": "pending"}, {"status": "stopped"}, {"evidence": None},
])
def test_incomplete_resource(tmp_path, receipt, change):
    receipt["resources"][-1].update(change)
    assert run(tmp_path, receipt, "--pre-report").returncode == 1


def test_empty_inventory_requires_explanation_and_review(tmp_path, receipt):
    receipt.update(resources=[], reviewed=[])
    assert run(tmp_path, receipt).returncode == 1
    receipt["empty_reason"] = "Read-only review with no temporary resources"
    assert run(tmp_path, receipt).returncode == 0
    del receipt["after"]
    assert run(tmp_path, receipt).returncode == 1
