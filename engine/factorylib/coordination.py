"""Read-only metadata and task selection for the coordinator adapter."""
from __future__ import annotations

import hashlib
from pathlib import Path
import re
import subprocess

from . import config, util
from .layout import build_layout


def require_binding(work: Path, *, explicit: bool = False) -> None:
    root = config.load_local(work).get("factory_root")
    if not root and explicit:
        raise util.FactoryError("Coordinator requires an explicit project binding.")
    if root and Path(root).expanduser().resolve() != util.FACTORY_ROOT.resolve():
        raise util.FactoryError("Factory checkout mismatch. Run resolve with the engine in .factory/local.yaml.")


def identity(root: Path, settings: dict) -> dict:
    """Resolve diagnostics only. The restricted coordinator never invokes Git."""
    revision = None
    if (root / ".git").exists():
        try:
            result = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
                capture_output=True, text=True, timeout=5, check=False,
            )
            if result.returncode == 0 and re.fullmatch("[a-f0-9]{40,64}", result.stdout.strip()):
                revision = result.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass
    recording = root / "engine/factorylib/flow_recording.py"
    workspace = root / "skills/hl-feature-workspace/scripts/feature_workspace.py"
    def supports(path: Path, marker: str) -> bool:
        return path.is_file() and marker in path.read_text(encoding="utf-8")
    return {
        "revision": revision,
        "version": (root / "VERSION").read_text(encoding="utf-8").strip() if (root / "VERSION").is_file() else None,
        "engine_root": str(util.FACTORY_ROOT),
        "matches_engine": root.resolve() == util.FACTORY_ROOT.resolve(),
        "enabled_packs": (settings.get("packs") or {}).get("enabled", []),
        "capabilities": {
            "debug_flow_lookup": supports(recording, "flow_scopes.lookup("),
            "handoff": supports(workspace, 'add_parser("handoff"') or supports(workspace, "add_parser('handoff'"),
            "coordinator": (root / "engine/coordinator.py").is_file(),
        },
        "enforcement": "policy-only",
    }


def _read(path: Path, root: Path) -> bytes:
    target = path.resolve(strict=True)
    if not target.is_relative_to(root) or not target.is_file() or target.stat().st_size > 2_000_000:
        raise ValueError("Invalid task file")
    return target.read_bytes()


def _mapping(data: bytes) -> dict:
    result = util.load_yaml_text(data.decode("utf-8-sig"))
    if not isinstance(result, dict):
        raise ValueError("Invalid task record")
    return result


def _entry(entries: list, task: str) -> dict:
    matches = [item for item in entries if item["id"] == task]
    if len(matches) != 1:
        raise ValueError("Unknown or ambiguous task")
    return matches[0]


def _member(parent: Path, entry: dict, filename: str) -> Path:
    rel = Path(entry["manifest"])
    if rel.anchor or ".." in rel.parts or rel.name != filename:
        raise ValueError("Invalid manifest")
    return parent / rel


def _feature(root: Path, parent: Path, entries: list, task: str) -> tuple[dict, bytes | None]:
    entry = _entry(entries, task)
    if "manifest" not in entry:
        return entry, None  # Inline archive or tombstone. Never a writable task.
    data = _read(_member(parent, entry, "feature.yaml"), root)
    record = _mapping(data)
    if record["id"] != task or record["initiative_id"] != task.split("-")[0]:
        raise ValueError("Stale feature link")
    return record, data


PREVIOUS = {"implementation": "code-ai-profiles", "review": "implementation",
            "acceptance": "review", "ready-to-merge": "acceptance"}


def snapshot(work: Path, task: str | None, intent: str | None) -> dict:
    """Return only bounded structured fields. Never relay instructions or file bodies."""
    for name in ("factory.yaml", "local.yaml"):
        _read(work / ".factory" / name, work)
    require_binding(work, explicit=True)
    layout = build_layout(work, config.load_config(work), config.load_local(work))
    result = {"role": "coordinator", "host_enforcement": "policy-only", "executed": False}
    if not task:
        if intent:
            raise ValueError("Missing task")
        registry = _mapping(_read(layout.registry, work))
        result["initiative_count"] = len(registry["initiatives"])
        return result
    if re.fullmatch(r"I[0-9]{3,9}-F[0-9]{2,9}", task):
        parent = task.split("-")[0]
        registry_bytes = _read(layout.registry, work)
        registry = _mapping(registry_bytes)
        registry_root = layout.registry.parent
        retained = False
        if not any(item["id"] == parent for item in registry["initiatives"]) and layout.retained_registry:
            registry_root = layout.retained_registry.parent
            registry = _mapping(_read(layout.retained_registry, work))
            retained = True
        initiative = _member(registry_root, _entry(registry["initiatives"], parent), "initiative.yaml")
        initiative_bytes = _read(initiative, work)
        manifest = _mapping(initiative_bytes)
        if manifest["id"] != parent:
            raise ValueError("Stale initiative link")
        record, data = _feature(work, initiative.parent, manifest["features"], task)
        phase, state = record["phase"], record["state"]
        if "review_round" in record:
            value = record["review_round"]
            if not isinstance(value, str) or not re.fullmatch("[a-f0-9]{32}", value):
                raise ValueError("Invalid review round")
            result["review_round"] = value
        archived = retained or data is None or phase in {"merged", "closed"} or bool(record.get("retained_source"))
        result["archived"] = archived
        digest = None
        if not archived:
            parts = "".join(hashlib.sha256(blob).hexdigest() for blob in (registry_bytes, initiative_bytes, data))
            digest = hashlib.sha256(parts.encode("ascii")).hexdigest()
        if intent:
            if (archived or PREVIOUS.get(intent) != phase or state not in {"completed", "in-progress"}
                    or phase == "code-ai-profiles" and state != "completed"
                    or record.get("leaf") is False or record.get("blocked_by") or record.get("blocking_children")
                    or manifest.get("state") in {"blocked", "completed", "cancelled", "superseded"}):
                raise ValueError("Task unavailable")
            for dep in record.get("depends_on", []):
                item, _ = _feature(work, initiative.parent, manifest["features"], dep)
                if item["state"] != "completed" and (item["phase"], item["state"]) != ("ready-to-merge", "ready"):
                    raise ValueError("Unmet dependency")
    elif re.fullmatch(r"quick-[0-9]{8}-[0-9]{3,9}", task):
        paths = [layout.quick_workspace / group / (task + ".md") for group in ("active", "completed", "escalated")]
        files = [path for path in paths if path.is_file()]
        if len(files) != 1:
            raise ValueError("Unknown or ambiguous Quick")
        data = _read(files[0], work)
        digest = hashlib.sha256(data).hexdigest()
        header, body, _ = data.replace(b"\r\n", b"\n").split(b"---\n", 2)
        if header.strip():
            raise ValueError("Invalid Quick record")
        record = _mapping(body)
        phase, state = "quick", record["status"]
        result["archived"] = files[0].parent.name != "active"
        allowed = {"ready-for-implementation": {"implementation"}, "implementing": {"review"},
                   "verification": {"acceptance"}}
        if intent and (result["archived"] or record.get("scope_verdict") != "lightweight"
                       or intent not in allowed.get(state, set())):
            raise ValueError("Quick unavailable")
    else:
        raise ValueError("Invalid task")
    if record["id"] != task or not all(re.fullmatch("[a-z][a-z0-9-]{0,47}", x) for x in (phase, state)):
        raise ValueError("Invalid state")
    result.update(task=task, expected_phase=phase, expected_state=state, expected_digest=digest)
    if intent:
        result.update(intent=intent, authorization="executor-must-verify", kind="proposal")
    return result
