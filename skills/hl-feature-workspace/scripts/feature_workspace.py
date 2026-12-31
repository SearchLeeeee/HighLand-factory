"""Governance gate for generic feature workspaces.

This script validates Initiative and Leaf Feature manifests and enforces the
scope-gate, discussion, consistency, closure, dependency, and merge-readiness
state machine, including retained merged-history routing. It is fully
project-agnostic: every workspace location is supplied through explicit
``--registry``, ``--feature``, and ``--initiative`` paths, and no product,
machine, or repository name is assumed.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from contextlib import contextmanager
import os
import re
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import quote

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "engine"))
from factorylib.workspaces import retained_registry_for  # noqa: E402
from factorylib.layout import build_layout  # noqa: E402

PHASES = [
    "intake",
    "feasibility",
    "scope-gate",
    "discussion",
    "implementation-docs",
    "code-ai-profiles",
    "implementation",
    "review",
    "acceptance",
    "ready-to-merge",
    "merged",
]
STATES = {
    "not-started",
    "in-progress",
    "blocked",
    "ready",
    "completed",
    "cancelled",
    "superseded",
}
CONSISTENCY_DIMENSIONS = ("business", "architecture", "contract", "code", "testing")
CONSISTENCY_STATUSES = {"pending", "in-progress", "aligned", "blocked"}
CONSISTENCY_ENFORCED_PHASES = set(PHASES[PHASES.index("implementation-docs"):])
DELIVERY_OUTCOME = "delivery-outcome"


def consistency_matrix_errors(
    feature: dict[str, Any],
    *,
    document_path: Path | None = None,
    workspace_root: Path | None = None,
    require_aligned: bool = False,
) -> list[str]:
    """Validate the five-party evidence matrix without changing lifecycle state."""
    matrix = feature.get("consistency_matrix")
    if not isinstance(matrix, dict):
        return ["consistency matrix is missing"]

    errors: list[str] = []
    missing = [name for name in CONSISTENCY_DIMENSIONS if name not in matrix]
    unexpected = sorted(set(matrix) - set(CONSISTENCY_DIMENSIONS))
    errors.extend(f"consistency matrix is missing {name}" for name in missing)
    errors.extend(f"consistency matrix has unexpected dimension {name}" for name in unexpected)

    for name in CONSISTENCY_DIMENSIONS:
        entry = matrix.get(name)
        if not isinstance(entry, dict):
            errors.append(f"consistency {name} entry must be a mapping")
            continue
        status = entry.get("status")
        if status not in CONSISTENCY_STATUSES:
            errors.append(f"consistency {name} has invalid status {status}")
        elif require_aligned and status != "aligned":
            errors.append(f"consistency {name} is not aligned")
        owner = entry.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            errors.append(f"consistency {name} has no owner")
        source_refs = entry.get("source_refs")
        if not isinstance(source_refs, list) or not source_refs or not all(isinstance(item, str) and item.strip() for item in source_refs):
            errors.append(f"consistency {name} has no source refs")
        else:
            for raw_ref in source_refs:
                if Path(raw_ref).is_absolute() or raw_ref.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:[\\/]", raw_ref):
                    errors.append(f"consistency {name} source ref must be relative: {raw_ref}")
                    continue
                if document_path is not None and workspace_root is not None:
                    resolved = (document_path.parent / raw_ref).resolve()
                    try:
                        resolved.relative_to(workspace_root.resolve())
                    except ValueError:
                        errors.append(f"consistency {name} source ref points outside workspace: {raw_ref}")
                        continue
                    if not resolved.is_file():
                        errors.append(f"consistency {name} source ref is missing: {raw_ref}")

        targets = entry.get("promotion_targets")
        if not isinstance(targets, list) or not targets or not all(isinstance(item, str) and item.strip() for item in targets):
            errors.append(f"consistency {name} has no promotion targets")
        elif any("feature-workspace" in item.replace("\\", "/").casefold() for item in targets):
            errors.append(f"consistency {name} promotion target must be long-term Wiki authority")

        if status == "blocked" and (not isinstance(entry.get("blocker"), str) or not entry.get("blocker", "").strip()):
            errors.append(f"consistency {name} blocked status has no blocker")

    return sorted(set(errors))


def allocate_initiative_id(registry: dict[str, Any]) -> str:
    number = int(registry.get("next_initiative_number", 1))
    used = {item.get("id") for item in registry.get("initiatives", [])}
    while f"I{number:03d}" in used:
        number += 1
    return f"I{number:03d}"


def allocate_feature_id(initiative: dict[str, Any]) -> str:
    number = int(initiative.get("next_feature_number", 1))
    initiative_id = initiative["id"]
    used = {item.get("id") for item in initiative.get("features", [])}
    while f"{initiative_id}-F{number:02d}" in used:
        number += 1
    return f"{initiative_id}-F{number:02d}"


def transition_feature(
    feature: dict[str, Any],
    *,
    phase: str | None = None,
    state: str,
    next_action: dict[str, str] | None = None,
    blocked_by: list[str] | None = None,
    initial_decomposition_complete: bool | None = None,
    initiative: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if state not in STATES:
        raise ValueError(f"invalid state: {state}")
    current_phase = feature.get("phase")
    target_phase = phase or current_phase
    if target_phase not in PHASES:
        raise ValueError(f"invalid phase: {target_phase}")
    if phase and PHASES.index(phase) < PHASES.index(current_phase):
        raise ValueError("phase regression requires a separately documented governance decision")
    if phase and PHASES.index(phase) > PHASES.index(current_phase) + 1:
        raise ValueError("phase transitions may advance only one skill boundary at a time")
    entering_discussion = (
        PHASES.index(current_phase) < PHASES.index("discussion")
        <= PHASES.index(target_phase)
    )
    if entering_discussion:
        entry_errors = discussion_entry_errors(feature, initiative)
        if entry_errors:
            raise ValueError("; ".join(entry_errors))
        if initial_decomposition_complete is not True:
            raise ValueError(
                "initiative initial decomposition must be completed before discussion"
            )
    if state not in {"completed", "cancelled", "superseded"} and not next_action:
        raise ValueError("nonterminal transition requires next_action")
    updated = copy.deepcopy(feature)
    updated["phase"] = target_phase
    updated["state"] = state
    if target_phase == "review" and state == "in-progress":
        updated["review_round"] = secrets.token_hex(16)
    if target_phase == current_phase == "acceptance" and state == "in-progress":
        # Rework during acceptance needs fresh independent review before closure.
        updated["review_round"] = secrets.token_hex(16)
        updated.pop("acceptance", None)
    if next_action is None:
        updated.pop("next_action", None)
    else:
        updated["next_action"] = next_action
    if blocked_by:
        updated["blocked_by"] = list(blocked_by)
    else:
        updated.pop("blocked_by", None)
    return updated


def legacy_scope_inventory(initiative: dict[str, Any]) -> bool:
    inventory = initiative.get("initial_decomposition")
    return (
        isinstance(inventory, dict)
        and inventory.get("status") == "completed"
        and "scope_policy" not in inventory
    )


def scope_verdict(scores: list[int], hard_gates: list[str], *, legacy: bool = False) -> str:
    if (
        not isinstance(scores, list)
        or len(scores) != 8
        or any(type(score) is not int or not 0 <= score <= 3 for score in scores)
    ):
        raise ValueError("scope scores must contain eight values from 0 through 3")
    if not isinstance(hard_gates, list) or not all(
        isinstance(gate, str) and gate.strip() for gate in hard_gates
    ):
        raise ValueError("scope hard_gates must be a list of non-empty split reasons")
    if hard_gates:
        return "must-split"
    if not legacy:
        return "leaf"
    total = sum(scores)
    if total <= 8:
        return "leaf"
    if total <= 13:
        return "split-default"
    return "must-split"


def discussion_entry_errors(feature: dict[str, Any], initiative: dict[str, Any] | None = None) -> list[str]:
    """Return fail-closed errors for a Feature entering discussion."""
    errors: list[str] = []
    if feature.get("leaf") is not True:
        errors.append("feature is not a confirmed leaf")
    gate = feature.get("scope_gate")
    if not isinstance(gate, dict):
        errors.append("scope_gate is missing")
        return errors
    legacy = legacy_scope_inventory(initiative or {})
    scores = gate.get("scores")
    hard_gates = gate.get("hard_gates", [] if legacy else None)
    try:
        expected = scope_verdict(scores, hard_gates, legacy=legacy)
    except ValueError as exc:
        errors.append(str(exc))
        return errors
    if gate.get("verdict") != expected:
        errors.append("scope_gate verdict mismatch")
        return errors
    if expected == "must-split":
        errors.append("scope_gate requires splitting before discussion")
    elif expected == "split-default":
        reason = gate.get("indivisibility_reason")
        if not isinstance(reason, str) or not reason.strip():
            errors.append(
                "split-default scope_gate requires a written indivisibility_reason before discussion"
            )
    elif not legacy:
        fields = ["acceptance_scenario"]
        if sum(scores) >= 14:
            fields.append("risk_check")
        inventory = (initiative or {}).get("initial_decomposition")
        ids = inventory.get("feature_ids") if isinstance(inventory, dict) else None
        if isinstance(ids, list) and ids and feature.get("id") != ids[0]:
            fields.append("split_reason")
        for field in fields:
            if not isinstance(gate.get(field), str) or not gate[field].strip():
                errors.append(f"scope_gate requires a written {field}")
    return errors


def initial_decomposition_errors(
    initiative: dict[str, Any],
    *,
    required: bool = False,
) -> list[str]:
    """Validate the Initiative's frozen initial Leaf Feature inventory."""
    features = initiative.get("features", [])
    discussion_started = any(
        feature.get("state") not in {"completed", "cancelled", "superseded"}
        and feature.get("phase") in PHASES
        and PHASES.index(feature["phase"]) >= PHASES.index("discussion")
        for feature in features
    )
    decomposition = initiative.get("initial_decomposition")
    if isinstance(decomposition, dict) and "scope_policy" in decomposition:
        if decomposition["scope_policy"] != DELIVERY_OUTCOME:
            return ["initial decomposition has an unknown scope_policy"]
        required = required or decomposition.get("status") == "completed"
    if not required and not discussion_started:
        return []

    if not isinstance(decomposition, dict) or decomposition.get("status") != "completed":
        return ["initial decomposition is not completed"]

    feature_ids = decomposition.get("feature_ids")
    if (
        not isinstance(feature_ids, list)
        or not feature_ids
        or not all(isinstance(item, str) and item for item in feature_ids)
    ):
        return ["initial decomposition has no feature_ids"]
    if len(feature_ids) != len(set(feature_ids)):
        return ["initial decomposition contains duplicate feature_ids"]

    by_id = {feature.get("id"): feature for feature in features}
    errors: list[str] = []
    for feature_id in feature_ids:
        feature = by_id.get(feature_id)
        if feature is None:
            errors.append(f"initial decomposition references unknown feature {feature_id}")
            continue
        if feature.get("state") in {"completed", "cancelled", "superseded"}:
            continue
        errors.extend(
            f"{feature_id}: {error}" for error in discussion_entry_errors(feature, initiative)
        )
    return sorted(set(errors))


def validate_dependency_graph(initiative: dict[str, Any]) -> list[str]:
    features = initiative.get("features", [])
    ids = [item.get("id") for item in features]
    errors: list[str] = []
    if len(ids) != len(set(ids)):
        errors.append("duplicate feature id")
    known = set(ids)
    graph: dict[str, list[str]] = {}
    for item in features:
        feature_id = item.get("id")
        dependencies = item.get("depends_on", [])
        graph[feature_id] = dependencies
        for dependency in dependencies:
            if dependency not in known:
                errors.append(f"{feature_id} has unknown dependency {dependency}")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            errors.append(f"dependency cycle contains {node}")
            return
        if node in visited:
            return
        visiting.add(node)
        for dependency in graph.get(node, []):
            visit(dependency)
        visiting.remove(node)
        visited.add(node)

    for feature_id in graph:
        visit(feature_id)
    return sorted(set(errors))


def evidence_errors(
    value: Any,
    label: str,
    *,
    document_path: Path | None = None,
    workspace_root: Path | None = None,
) -> list[str]:
    """Check evidence references; planned canonical targets are not evidence."""
    if not isinstance(value, list) or not value or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        return [f"{label} must be a non-empty list of file paths"]
    errors: list[str] = []
    for raw_path in value:
        if Path(raw_path).is_absolute() or raw_path.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:[\\/]", raw_path):
            errors.append(f"{label} path must be relative: {raw_path}")
            continue
        if document_path is None:
            continue
        resolved = (document_path.parent / raw_path).resolve()
        if workspace_root is not None:
            try:
                resolved.relative_to(workspace_root.resolve())
            except ValueError:
                errors.append(f"{label} path points outside workspace: {raw_path}")
                continue
        if not resolved.is_file():
            errors.append(f"{label} file is missing: {raw_path}")
    return errors


def acceptance_errors(feature: dict[str, Any], *, require_passed: bool = False) -> list[str]:
    acceptance = feature.get("acceptance")
    if "acceptance" not in feature and not require_passed:
        return []
    if not isinstance(acceptance, dict):
        return ["acceptance must be a mapping"]
    errors: list[str] = []
    if not isinstance(acceptance.get("passed"), bool):
        errors.append("acceptance passed must be boolean")
    if require_passed and acceptance.get("passed") is not True:
        errors.append("acceptance has not passed")
    if acceptance.get("passed") is True or require_passed:
        errors.extend(evidence_errors(
            acceptance.get("evidence"), "acceptance evidence",
            document_path=evidence_manifest_path(feature),
            workspace_root=Path(feature["_workspace_root"]) if feature.get("_workspace_root") else None,
        ))
        path = evidence_manifest_path(feature)
        history = feature.get("reopen_history")
        if history and path and not errors:
            if feature.get("phase") not in {"acceptance", "ready-to-merge", "merged"}:
                errors.append("reopened acceptance requires a new review first")
            try:
                old = {(path.parent / item).resolve() for record in history
                       for item in record["acceptance"]["evidence"]}
            except (TypeError, KeyError):
                return ["invalid reopen history"]
            for item in acceptance["evidence"]:
                report = (path.parent / item).resolve()
                if report in old or not report.is_relative_to(path.parent.resolve()):
                    errors.append("reopened acceptance requires new local evidence")
    return errors


def evidence_manifest_path(feature: dict[str, Any]) -> Path | None:
    raw_path = feature.get("_source_manifest_path") or feature.get("_container_manifest_path")
    return Path(raw_path) if raw_path else None


def merge_readiness_errors(
    feature: dict[str, Any],
    initiative: dict[str, Any] | None = None,
) -> list[str]:
    errors: list[str] = []
    errors.extend(consistency_matrix_errors(feature, require_aligned=True))
    if feature.get("leaf") is not True:
        errors.append("feature is not an implementation leaf")
    if feature.get("phase") != "ready-to-merge":
        errors.append("feature phase is not ready-to-merge")
    if feature.get("state") != "ready":
        errors.append("feature state is not ready")
    if feature.get("blocking_children"):
        errors.append("feature has a blocking child")
    errors.extend(acceptance_errors(feature, require_passed=True))
    closure = feature.get("closure")
    if not isinstance(closure, dict):
        closure = {}
        errors.append("closure must be a mapping")
    canonical = closure.get("canonical_docs")
    if not isinstance(canonical, list) or not canonical or not all(isinstance(item, str) and item.strip() for item in canonical):
        errors.append("closure has no canonical docs")
    errors.extend(evidence_errors(
        closure.get("validation_evidence"), "closure validation evidence",
        document_path=evidence_manifest_path(feature),
        workspace_root=Path(feature["_workspace_root"]) if feature.get("_workspace_root") else None,
    ))
    if not isinstance(closure.get("tombstone_target"), str) or not closure["tombstone_target"].strip():
        errors.append("closure has no external tombstone target")
    if initiative is not None:
        by_id = {item.get("id"): item for item in initiative.get("features", [])}
        for dependency in feature.get("depends_on", []):
            if not dependency_is_satisfied(by_id.get(dependency, {})):
                errors.append(f"dependency {dependency} is not completed or merge-ready")
    return errors


def dependency_is_satisfied(feature: dict[str, Any]) -> bool:
    """Return whether a feature can satisfy another feature's dependency."""
    if feature.get("state") == "completed":
        return True
    return not merge_readiness_errors(feature)


def ready_features(initiative: dict[str, Any]) -> list[str]:
    features = initiative.get("features", [])
    by_id = {item.get("id"): item for item in features}
    candidates = [
        item
        for item in features
        if item.get("state") == "ready"
        and all(
            dependency_is_satisfied(by_id.get(dependency, {}))
            for dependency in item.get("depends_on", [])
        )
    ]
    if not candidates:
        return []
    minimum_wave = min(item.get("wave", 0) for item in candidates)
    return sorted(item["id"] for item in candidates if item.get("wave", 0) == minimum_wave)


def integration_testing_errors(initiative: dict[str, Any]) -> list[str]:
    integration = initiative.get("integration_testing")
    if not isinstance(integration, dict):
        return ["initiative integration testing handoff is missing"]
    handoff = integration.get("handoff")
    if not isinstance(handoff, str) or not handoff:
        return ["initiative integration testing handoff is missing"]
    manifest_path = initiative.get("_manifest_path")
    if manifest_path and not (Path(manifest_path).parent / handoff).is_file():
        return [f"initiative integration testing handoff is missing: {handoff}"]
    if integration.get("passed") is not True:
        return ["initiative integration testing has not passed"]
    evidence = integration.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        return ["initiative integration testing has no evidence"]
    if manifest_path:
        root = Path(manifest_path).parent
        missing = [item for item in evidence if not isinstance(item, str) or not (root / item).is_file()]
        if missing:
            return ["initiative integration testing evidence is missing: " + ", ".join(map(str, missing))]
    return []


def initiative_merge_readiness_errors(initiative: dict[str, Any]) -> list[str]:
    """Require full ready state plus passed Initiative integration testing before merge."""
    errors = integration_testing_errors(initiative)
    for feature in initiative.get("features", []):
        if feature.get("leaf") is not True or feature.get("state") in {"cancelled", "superseded"}:
            continue
        feature_errors = merge_readiness_errors(feature, initiative)
        if feature_errors:
            feature_id = feature.get("id", "<missing>")
            errors.extend(f"{feature_id}: {error}" for error in feature_errors)
    return errors


def render_integration_handoff(
    initiative: dict[str, Any], *, output_path: Path | None = None,
) -> str:
    def reference(raw_path: str, manifest: Path | None) -> str:
        if output_path is None or manifest is None:
            return f"`{raw_path}`"
        target = (manifest.parent / raw_path).resolve()
        relative = os.path.relpath(target, output_path.parent.resolve()).replace("\\", "/")
        label = raw_path.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
        return f"[{label}](<{quote(relative, safe='/')}>)"

    def required_context(document: dict[str, Any], manifest: Path | None) -> list[str]:
        return [
            f"  - {reference(ref['path'], manifest)}"
            for ref in document.get("context_refs") or []
            if isinstance(ref, dict) and ref.get("required") is True
            and isinstance(ref.get("path"), str)
        ]

    lines = [
        f"# {initiative['id']} Integration Test Handoff", "", "## Merge Gate", "",
        "Require all active Leaf Features ready. Integration testing must pass and record evidence before any Feature merge.",
        "Generating this handoff does not verify integration or continuation of a prior run.", "",
    ]
    manifest = Path(initiative["_manifest_path"]) if initiative.get("_manifest_path") else None
    if manifest is not None:
        lines.extend([f"- Initiative source: {reference(manifest.name, manifest)}", ""])
    if isinstance(initiative.get("goal"), str) and initiative["goal"].strip():
        lines.extend(["## Goal", "", initiative["goal"], ""])
    goals = initiative.get("acceptance_goals", [])
    if isinstance(goals, list) and goals:
        lines.extend(["## Inherited Acceptance Goals", ""])
        lines.extend(f"- {goal}" for goal in goals if isinstance(goal, str))
        lines.append("")
    refs = required_context(initiative, manifest)
    if refs:
        lines.extend(["- Required context:", *refs, ""])
    lines.extend(["## Included Features", ""])
    for feature in sorted(initiative.get("features", []), key=lambda item: item.get("id", "")):
        if feature.get("leaf") is not True or feature.get("state") in {"cancelled", "superseded"}:
            continue
        lines.extend([f"### `{feature['id']}` {feature.get('title', '')}", ""])
        feature_manifest = evidence_manifest_path(feature)
        if feature_manifest is not None:
            lines.append(f"- Source: {reference(feature_manifest.name, feature_manifest)}")
        lines.append(f"- Lifecycle: `{feature.get('phase', 'unknown')} / {feature.get('state', 'unknown')}`")
        refs = required_context(feature, feature_manifest)
        if refs:
            lines.extend(["- Required context:", *refs])
        dependencies = feature.get("depends_on", [])
        lines.append("- Dependencies: " + (", ".join(f"`{item}`" for item in dependencies) if dependencies else "none"))
        acceptance = feature.get("acceptance", {}).get("evidence", [])
        lines.append("- Acceptance evidence:")
        lines.extend(f"  - {reference(item, feature_manifest)}" for item in acceptance) if acceptance else lines.append("  - none recorded")
        validation = feature.get("closure", {}).get("validation_evidence", [])
        lines.append("- Closure validation:")
        lines.extend(f"  - {reference(item, feature_manifest)}" for item in validation) if validation else lines.append("  - none recorded")
        lines.append("")
    lines.extend(["## Required Evidence", "", "- End-to-end dependency-chain execution results.", "- Cross-Feature contract and boundary assertions.", "- Production-safety, redaction, and negative-path results where applicable.", "- Exact commands, environment identity, timestamps, and immutable evidence paths.", "- Preserve inherited linked object/artifact/session/sequence conditions and locate actual continuation state from the cited records. Missing entries remain unverified.", "- Record replaced evidence sources, retained/lost continuity and affected criteria in the existing plan/result mapping. A rebuilt scenario does not by itself prove continuation of the original chain.", "", "## Result", "", "Record PASS only through `initiative-integration-result` after every required test passes. A failure blocks all Feature merges for this Initiative.", ""])
    return "\n".join(lines)


def render_progress(registry: dict[str, Any]) -> str:
    snapshot = copy.deepcopy(registry)
    lines = ["# Feature Progress", ""]
    for initiative in sorted(snapshot.get("initiatives", []), key=lambda item: item["id"]):
        lines.append(
            f"## {initiative['id']} {initiative.get('title', '')} "
            f"[{initiative.get('state', 'unknown')}]"
        )
        decomposition = initiative.get("initial_decomposition")
        if (
            initiative.get("state") not in {"completed", "cancelled", "superseded"}
            and (
                not isinstance(decomposition, dict)
                or decomposition.get("status") != "completed"
            )
        ):
            lines.append(
                "- Next: $hl-feature-workspace - complete the initial Feature "
                "inventory, Scope Gates, dependencies, Waves, and finalize-decomposition"
            )
        for feature in sorted(initiative.get("features", []), key=lambda item: item["id"]):
            lines.append(
                f"- {feature['id']} {feature.get('title', '')}: "
                f"{feature.get('phase', 'unknown')} / {feature.get('state', 'unknown')}"
            )
            next_action = feature.get("next_action")
            if next_action:
                lines.append(
                    f"  Next: ${next_action.get('skill', 'unspecified')} - "
                    f"{next_action.get('instruction', 'no instruction')}"
                )
        ready = ready_features(initiative)
        if ready:
            lines.append(f"- Ready in parallel: {', '.join(ready)}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data or {}


def write_yaml(path: Path, value: dict[str, Any]) -> None:
    """Replace a UTF-8 manifest atomically; failed writes leave the original intact."""
    text = yaml.safe_dump(value, sort_keys=False, allow_unicode=True, default_flow_style=False)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def write_feature(path: Path, feature: dict[str, Any]) -> None:
    write_yaml(path, feature)


def retained_initiative_roots(registry: Path) -> tuple[Path, ...]:
    return tuple(
        (registry.parent / entry["manifest"]).resolve().parent
        for entry in load_yaml(registry).get("initiatives", [])
        if entry.get("manifest")
    )


def apply_transition(
    feature_path: Path,
    *,
    state: str,
    phase: str | None = None,
    next_action: dict[str, str] | None = None,
    blocked_by: list[str] | None = None,
    initial_decomposition_complete: bool | None = None,
    registry_path: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Apply a governance-checked lifecycle transition and persist it to disk.

    Validate the candidate, including the full registry when supplied, before
    replacing the original. Dry runs make the same decision without writing.
    """
    for parent in feature_path.resolve().parents:
        enclosing_registry = parent / "registry.yaml"
        if enclosing_registry.is_file():
            archive = retained_registry_for(enclosing_registry)
            if archive == enclosing_registry or (
                archive and archive.parent == parent
                and any(feature_path.resolve().is_relative_to(root) for root in retained_initiative_roots(archive))
            ):
                raise ValueError("the retained Feature workspace is read-only")
    feature = load_yaml(feature_path)
    initiative = None
    if phase == "discussion" and feature.get("phase") in PHASES[:PHASES.index("discussion")]:
        if registry_path is None:
            raise ValueError("--registry is required when entering discussion")
        registry = load_registry(registry_path)
        initiative = next(
            (parent for parent in registry["initiatives"]
             if any(child.get("id") == feature.get("id") for child in parent.get("features", []))),
            None,
        )
        if initiative is None:
            raise ValueError("feature is not registered under an Initiative")
        errors = initial_decomposition_errors(initiative, required=True)
        if errors:
            raise ValueError("; ".join(errors))
        initial_decomposition_complete = True
    updated = transition_feature(
        feature,
        phase=phase,
        state=state,
        next_action=next_action,
        blocked_by=blocked_by,
        initial_decomposition_complete=initial_decomposition_complete,
        initiative=initiative,
    )
    if registry_path is not None:
        registry = load_registry(registry_path, overrides={feature_path.resolve(): updated})
        registered = any(
            Path(initiative.get("_manifest_path", registry_path)).resolve() == feature_path.resolve()
            or any(
                item.get("_source_manifest_path")
                and Path(item["_source_manifest_path"]).resolve() == feature_path.resolve()
                for item in initiative.get("features", [])
            )
            for initiative in registry.get("initiatives", [])
            if not initiative.get("_retained")
        )
        if not registered:
            raise ValueError("transition target is not registered in the supplied registry")
        errors = validate_registry(registry)
    else:
        candidate = {**updated, "_source_manifest_path": str(feature_path)}
        errors = acceptance_errors(candidate)
        if updated.get("phase") == "ready-to-merge":
            errors.extend(merge_readiness_errors(candidate))
    if errors:
        raise ValueError("; ".join(sorted(set(errors))))
    check_review_boundary(feature_path, feature, updated)
    if not dry_run:
        with exclusive_writer(feature_path.resolve()):
            if load_yaml(feature_path) != feature:
                raise ValueError("feature changed during transition")
            write_feature(feature_path, updated)
    return updated


def retained_merged_feature_root(path: Path, workspace_root: Path) -> Path | None:
    """Return the retained merged Feature root containing path, if any.

    Retained sources remain on disk for provenance but are deliberately excluded
    from active context discovery. A merged/completed feature manifest marks that
    authority boundary.
    """
    workspace = workspace_root.resolve()
    current = path.resolve() if path.is_dir() else path.resolve().parent
    while True:
        try:
            current.relative_to(workspace)
        except ValueError:
            return None
        manifest_path = current / "feature.yaml"
        if manifest_path.is_file():
            manifest = load_yaml(manifest_path)
            if manifest.get("phase") == "merged" and manifest.get("state") == "completed":
                return current
        if current == workspace:
            return None
        current = current.parent


def validate_context_refs(
    document: dict[str, Any],
    *,
    document_path: Path,
    workspace_root: Path,
    retained_roots: tuple[Path, ...] = (),
) -> list[str]:
    refs = document.get("context_refs", [])
    if refs is None:
        return []
    if not isinstance(refs, list):
        return ["context refs must be a list"]

    errors: list[str] = []
    seen: set[str] = set()
    workspace = workspace_root.resolve()
    for index, ref in enumerate(refs):
        label = f"context ref #{index + 1}"
        if not isinstance(ref, dict):
            errors.append(f"{label} must be a mapping")
            continue
        raw_path = ref.get("path")
        if not isinstance(raw_path, str) or not raw_path.strip():
            errors.append(f"{label} has missing path")
            continue
        required = ref.get("required", False)
        if not isinstance(required, bool):
            errors.append(f"{label} required must be boolean")
            continue
        if raw_path in seen:
            errors.append(f"{label} duplicates path {raw_path}")
            continue
        seen.add(raw_path)

        relative = Path(raw_path)
        if relative.is_absolute():
            errors.append(f"{label} path must be relative: {raw_path}")
            continue
        resolved = (document_path.parent / relative).resolve()
        try:
            resolved.relative_to(workspace)
        except ValueError:
            errors.append(f"{label} points outside workspace: {raw_path}")
            continue
        if any(resolved.is_relative_to(root) for root in retained_roots) or retained_merged_feature_root(resolved, workspace_root) is not None:
            errors.append(
                f"{label} points into retained merged Feature source: {raw_path}; "
                "use canonical long-term wiki authority instead"
            )
            continue
        if required and not resolved.is_file():
            errors.append(f"{label} required file is missing: {raw_path}")
    return sorted(set(errors))


def load_registry(
    path: Path, *, overrides: dict[Path, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    retained = retained_registry_for(path)
    retained_roots = ()
    if retained and retained != path.resolve() and retained.parent == path.resolve().parent:
        retained_roots = retained_initiative_roots(retained)
    registry = _load_registry(path, overrides, retained_roots=retained_roots)
    if retained and retained != path.resolve():
        archive = _load_registry(retained, None)
        terminal = {"completed", "cancelled", "superseded"}
        for initiative in archive["initiatives"]:
            if initiative.get("state") not in terminal or any(
                feature.get("state") not in terminal
                for feature in initiative.get("features", [])
            ):
                raise ValueError(f"retained Initiative {initiative.get('id')} still has active work")
            initiative["_retained"] = True
        if registry["next_initiative_number"] < archive["next_initiative_number"]:
            raise ValueError("active registry would reuse a retained Initiative number")
        registry["initiatives"] = archive["initiatives"] + registry["initiatives"]
        registry["feature_tombstones"] = archive.get("feature_tombstones", []) + registry.get("feature_tombstones", [])
    return registry


def _load_registry(
    path: Path, overrides: dict[Path, dict[str, Any]] | None, *, retained_roots: tuple[Path, ...] = (),
) -> dict[str, Any]:
    def read_document(document_path: Path) -> dict[str, Any]:
        candidate = (overrides or {}).get(document_path.resolve())
        return copy.deepcopy(candidate) if candidate is not None else load_yaml(document_path)

    registry = read_document(path)
    root = path.parent
    resolved_initiatives: list[dict[str, Any]] = []
    for entry in registry.get("initiatives", []):
        initiative_path = root / entry["manifest"] if entry.get("manifest") else path
        initiative = read_document(initiative_path) if entry.get("manifest") else copy.deepcopy(entry)
        initiative["_manifest_path"] = str(initiative_path)
        initiative_context_errors = validate_context_refs(
            initiative, document_path=initiative_path, workspace_root=root, retained_roots=retained_roots,
        )
        if initiative_context_errors:
            initiative["_context_ref_errors"] = initiative_context_errors
        if initiative.get("id") != entry.get("id"):
            initiative["_reference_error"] = "initiative id does not match registry entry"
        resolved_features: list[dict[str, Any]] = []
        for feature_entry in initiative.get("features", []):
            if feature_entry.get("manifest"):
                feature_path = initiative_path.parent / feature_entry["manifest"]
                feature = read_document(feature_path)
                feature["_source_manifest_path"] = str(feature_path)
                if feature.get("id") != feature_entry.get("id"):
                    feature["_reference_error"] = "feature id does not match initiative entry"
            else:
                feature_path = initiative_path
                feature = copy.deepcopy(feature_entry)
                feature["_container_manifest_path"] = str(initiative_path)
            feature["_workspace_root"] = str(root)
            feature_context_errors = validate_context_refs(
                feature, document_path=feature_path, workspace_root=root, retained_roots=retained_roots,
            )
            if feature_context_errors:
                feature["_context_ref_errors"] = feature_context_errors
            resolved_features.append(feature)
        initiative["features"] = resolved_features
        resolved_initiatives.append(initiative)
    registry["initiatives"] = resolved_initiatives
    return registry


def merged_routing_errors(feature: dict[str, Any]) -> list[str]:
    """Validate the retained-history routing record for a merged Feature."""
    if feature.get("phase") != "merged":
        return []
    errors: list[str] = []
    if feature.get("state") != "completed":
        errors.append("merged Feature state is not completed")
    if feature.get("_source_manifest_path"):
        errors.append("merged Feature source remains actively referenced by manifest")
    canonical = feature.get("canonical_docs")
    if not isinstance(canonical, list) or not canonical or not all(isinstance(item, str) and item for item in canonical):
        errors.append("merged routing record has no canonical docs")
    elif any("feature-workspace/" in item.replace("\\", "/").casefold() for item in canonical):
        errors.append("merged canonical docs must not point into feature-workspace history")
    evidence = feature.get("merge_evidence")
    if not isinstance(evidence, list) or not evidence or not all(isinstance(item, str) and item for item in evidence):
        errors.append("merged routing record has no merge evidence")
    retained = feature.get("retained_source")
    required = ("path", "marker", "route", "checksum_manifest")
    if not isinstance(retained, dict):
        errors.append("merged routing record has no retained source metadata")
        return errors
    for key in required:
        if not isinstance(retained.get(key), str) or not retained[key]:
            errors.append(f"merged retained source has no {key}")

    container = feature.get("_container_manifest_path")
    workspace_raw = feature.get("_workspace_root")
    if container and workspace_raw and not any(error.startswith("merged retained source has no") for error in errors):
        base = Path(container).parent.resolve()
        workspace = Path(workspace_raw).resolve()
        source_root = (base / retained["path"]).resolve()
        try:
            source_root.relative_to(workspace)
        except ValueError:
            errors.append("merged retained source points outside workspace")
            return errors
        if not source_root.is_dir():
            errors.append("merged retained source directory is missing")
            return errors
        for key in ("marker", "route", "checksum_manifest"):
            target = (source_root / retained[key]).resolve()
            try:
                target.relative_to(source_root)
            except ValueError:
                errors.append(f"merged retained source {key} points outside retained root")
                continue
            if not target.is_file():
                errors.append(f"merged retained source {key} is missing")
    return errors


def validate_registry(registry: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    initiatives = registry.get("initiatives", [])
    initiative_ids = [item.get("id") for item in initiatives]
    if len(initiative_ids) != len(set(initiative_ids)):
        errors.append("duplicate initiative id")
    for initiative in initiatives:
        initiative_id = initiative.get("id", "<missing>")
        if not re.fullmatch(r"I\d{3,}", str(initiative_id)):
            errors.append(f"{initiative_id}: invalid initiative id")
        if initiative.get("_reference_error"):
            errors.append(f"{initiative_id}: {initiative['_reference_error']}")
        for context_error in initiative.get("_context_ref_errors", []):
            errors.append(f"{initiative_id}: {context_error}")
        if initiative.get("state") not in STATES:
            errors.append(f"{initiative_id}: invalid initiative state {initiative.get('state')}")
        errors.extend(
            f"{initiative_id}: {error}"
            for error in validate_dependency_graph(initiative)
        )
        errors.extend(
            f"{initiative_id}: {error}"
            for error in initial_decomposition_errors(initiative)
        )
        feature_ids = {item.get("id") for item in initiative.get("features", [])}
        for feature in initiative.get("features", []):
            feature_id = feature.get("id")
            if not re.fullmatch(rf"{re.escape(str(initiative_id))}-F\d{{2,}}", str(feature_id)):
                errors.append(f"{feature_id}: invalid feature id or parent")
            if feature.get("_reference_error"):
                errors.append(f"{feature_id}: {feature['_reference_error']}")
            for context_error in feature.get("_context_ref_errors", []):
                errors.append(f"{feature_id}: {context_error}")
            phase = feature.get("phase")
            state = feature.get("state")
            if phase not in PHASES:
                errors.append(f"{feature_id}: invalid phase {phase}")
            if state not in STATES:
                errors.append(f"{feature_id}: invalid state {state}")
            terminal = state in {"completed", "cancelled", "superseded"}
            if not terminal and feature.get("leaf") is not True:
                errors.append(f"{feature_id}: active implementation item must be a leaf")
            if not terminal and not feature.get("next_action"):
                errors.append(f"{feature_id}: missing next_action")
            wave = feature.get("wave")
            if not terminal and (not isinstance(wave, int) or wave < 1):
                errors.append(f"{feature_id}: wave must be a positive integer")
            for blocker in feature.get("blocking_children", []):
                if blocker not in feature_ids:
                    errors.append(f"{feature_id}: unknown blocking child {blocker}")
            if phase in PHASES[PHASES.index("discussion"):] and not terminal:
                errors.extend(
                    f"{feature_id}: {error}"
                    for error in discussion_entry_errors(feature, initiative)
                )
            if phase in CONSISTENCY_ENFORCED_PHASES and not terminal:
                manifest_path = evidence_manifest_path(feature)
                workspace_path = Path(feature["_workspace_root"]) if feature.get("_workspace_root") else None
                errors.extend(
                    f"{feature_id}: {error}"
                    for error in consistency_matrix_errors(
                        feature,
                        document_path=manifest_path,
                        workspace_root=workspace_path,
                    )
                )
            if phase == "ready-to-merge":
                errors.extend(f"{feature_id}: {error}" for error in merge_readiness_errors(feature, initiative))
            elif phase != "merged":
                errors.extend(f"{feature_id}: {error}" for error in acceptance_errors(feature))
            if phase == "merged":
                errors.extend(f"{feature_id}: {error}" for error in merged_routing_errors(feature))
    return sorted(set(errors))


HANDOFFS = {
    "implementation": ("code-ai-profiles", "Assign the approved work to an executor."),
    "review": ("implementation", "Assign independent review."),
    "acceptance": ("review", "Assign separate verification."),
    "ready-to-merge": ("acceptance", "Check integration and merge authority."),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@contextmanager
def exclusive_writer(path: Path):
    # One manifest, not a project lease. Never delete a competing writer's guard.
    guard = path.with_name("." + path.name + ".writing")
    try:
        stream = guard.open("x", encoding="ascii")
    except FileExistsError as exc:
        raise ValueError(f"writer exists: {guard}; verify owner and disk state before recovery") from exc
    try:
        with stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        guard.unlink(missing_ok=True)


def checked_registry(path: Path, overrides=None):
    registry = load_registry(path, overrides=overrides)
    errors = validate_registry(registry)
    if errors:
        raise ValueError("; ".join(errors[:4]))
    return registry


def task_digest(registry: Path, parent: Path, feature: Path) -> str:
    parts = "".join(digest(p) for p in (registry, parent, feature))
    return hashlib.sha256(parts.encode("ascii")).hexdigest()


def task_summary(registry_path: Path, feature_id: str) -> dict[str, Any]:
    """Report the recorded verdict, never infer acceptance from a file's existence."""
    for parent in checked_registry(registry_path)["initiatives"]:
        for item in parent["features"]:
            if item["id"] != feature_id:
                continue
            path = evidence_manifest_path(item)
            matrix = item.get("consistency_matrix", {})
            return {
                "id": feature_id, "phase": item["phase"], "state": item["state"],
                "digest": task_digest(registry_path, Path(parent["_manifest_path"]), path) if path else None,
                "archived": bool(parent.get("_retained") or item["phase"] == "merged"),
                "acceptance": item.get("acceptance", {}).get("passed"),
                "coverage": {name: matrix.get(name, {}).get("status", "unknown")
                             for name in CONSISTENCY_DIMENSIONS},
                "route": item.get("retained_source", {}).get("route"),
                "evidence_count": len(item.get("acceptance", {}).get("evidence") or []),
            }
    raise ValueError(f"unknown feature: {feature_id}")


def _git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
    if result.returncode:
        raise ValueError("cannot verify repository for review")
    return result.stdout.decode("utf-8").rstrip("\r\n")


def _review_checkout(layout, repo, feature_id):
    if not re.fullmatch(r"I\d{3,}-F\d{2,}", feature_id):
        raise ValueError("invalid review feature")
    split = repo.get("mode") == "split"
    owner = layout.code if split else layout.work
    if Path(_git(owner, "rev-parse", "--show-toplevel")).resolve() != owner:
        raise ValueError("wrong code repository root")
    relative = layout.code.relative_to(owner)
    candidate = layout.work / ".factory" / "worktrees" / feature_id.lower()
    if candidate.resolve() != candidate:
        raise ValueError("linked worktree path is not permitted")
    branch = "refs/heads/feature/" + feature_id.lower()
    registered = _git(owner, "worktree", "list", "--porcelain", "-z").split("\0\0")
    paths = [Path(row.split("\0", 1)[0][9:]).resolve() for row in registered if row.startswith("worktree ")]
    if candidate in paths or candidate.exists():
        if candidate not in paths or not candidate.is_dir():
            raise ValueError("missing or unregistered feature worktree")
        common = ("rev-parse", "--path-format=absolute", "--git-common-dir")
        if (Path(_git(candidate, "rev-parse", "--show-toplevel")).resolve() != candidate
                or Path(_git(candidate, *common)).resolve() != Path(_git(owner, *common)).resolve()
                or _git(candidate, "symbolic-ref", "HEAD") != branch):
            raise ValueError("wrong feature worktree repository or branch")
        tree = candidate
        identity = (branch, _git(candidate, "rev-parse", "HEAD"))
    else:
        if _git(owner, "for-each-ref", "--format=%(refname)", branch):
            raise ValueError("feature branch exists without its expected worktree")
        tree = owner
        identity = ("shared", _git(owner, "symbolic-ref", "HEAD"))
    code = tree / relative
    if code.resolve() != code or not code.is_dir() or Path(_git(code, "rev-parse", "--show-toplevel")).resolve() != tree:
        raise ValueError("wrong code directory in review checkout")
    excluded = [] if split else [tree / p.relative_to(owner) for p in (layout.process_root, layout.wiki)]
    if not split:
        excluded.append(tree / ".factory" / "worktrees")
    return code, excluded, (*identity, str(tree), relative.as_posix())


def review_source(path, feature):
    """Fingerprint actual code bytes, including additions, independent of Git staging."""
    if not feature.get("review_round"):
        raise ValueError("start a fresh review round with transition --phase review --state in-progress")
    for work in path.resolve().parents:
        config = work / ".factory" / "factory.yaml"
        if config.is_file():
            settings = load_yaml(config)
            layout = build_layout(work, settings)
            break
    else:
        raise ValueError("no project binding for review source")
    if not path.resolve().is_relative_to(layout.feature_workspace):
        raise ValueError("review source outside bound project or missing code checkout")
    code, excluded, identity = _review_checkout(layout, settings["repo"], feature["id"])
    result = subprocess.run(
        ["git", "-C", str(code), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "."],
        capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError("cannot enumerate bound code checkout")
    fingerprint = hashlib.sha256()
    fingerprint.update(json.dumps(identity).encode("utf-8") + b"\0")
    count = 0
    for raw in sorted(set(result.stdout.split(b"\0")) - {b""}):
        p = code / raw.decode("utf-8")
        if p.is_symlink() or not p.resolve().is_relative_to(code):
            raise ValueError("unsupported linked source in review scope")
        if any(p.is_relative_to(folder) for folder in excluded):
            continue
        if not p.exists():
            continue
        if not p.is_file():
            raise ValueError("nested repository requires separate source verification")
        fingerprint.update(raw + b"\0" + digest(p).encode("ascii"))
        count += 1
    if not count:
        raise ValueError("empty code review scope")
    return {"feature_id": feature["id"], "review_round": feature["review_round"],
            "source_digest": fingerprint.hexdigest()}


def check_review_boundary(path, feature, updated):
    leaving = feature["phase"] == "review" and (
        updated["phase"] == "acceptance" or updated["state"] == "completed")
    closing = feature["phase"] == "acceptance" and (
        updated["phase"] == "ready-to-merge" or updated["state"] == "completed")
    if not leaving and not closing:
        return
    if feature.get("state") == "blocked" or feature.get("blocked_by"):
        raise ValueError("resume the blocked phase before advancing")
    if closing and "review_round" not in feature and feature.get("state") == "completed":
        return  # Already completed legacy acceptance, subject to all existing closure checks.
    refs = [r["path"] for r in feature.get("context_refs", []) if r.get("kind") == "review-evidence"]
    if len(refs) != 1 or evidence_errors(refs, "review", document_path=path, workspace_root=path.parent):
        raise ValueError("one current local review-evidence file is required")
    report = path.parent / refs[0]
    lines = report.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("review evidence requires a YAML verdict header")
    end = lines.index("---", 1)
    metadata = yaml.safe_load("\n".join(lines[1:end]))
    if not isinstance(metadata, dict) or not any(line.strip() for line in lines[end + 1:]):
        raise ValueError("review evidence has no verdict or findings")
    if metadata.get("verdict") != "PASS" or metadata.get("independent") is not True:
        raise ValueError("independent review PASS is required")
    identities = [metadata.get(k) for k in ("implementer", "reviewer")]
    if not all(isinstance(v, str) and v.strip() for v in identities) or len({v.strip().casefold() for v in identities}) != 2:
        raise ValueError("reviewer and implementer must be distinct")
    if any(metadata.get(k) != v for k, v in review_source(path, feature).items()):
        raise ValueError("stale review evidence: check feature, round and current code")


def reopen_candidate(feature, parent, args):
    """Retire the previous verdicts without rewriting any evidence files."""
    if (feature["phase"], feature["state"]) != ("ready-to-merge", "ready"):
        raise ValueError("reopen requires a ready-to-merge / ready Leaf")
    if not args.reason.strip():
        raise ValueError("reopen requires a correction reason")
    if parent["state"] != "in-progress" or parent.get("integration_testing"):
        raise ValueError("resolve inactive Initiative or existing integration before reopening")
    for other in parent["features"]:
        if (feature["id"] in other.get("depends_on", [])
                and other["state"] not in {"cancelled", "superseded"}
                and other["phase"] not in {"intake", "feasibility", "scope-gate"}):
            raise ValueError(f"resolve active dependent {other['id']} before reopening")
    candidate = copy.deepcopy(feature)
    record = {"reason": args.reason.strip(), "digest": args.expected_digest,
              "review_round": candidate.pop("review_round", None),
              "acceptance": candidate.pop("acceptance"), "closure": candidate.pop("closure")}
    history = candidate.setdefault("reopen_history", [])
    if not isinstance(history, list):
        raise ValueError("invalid reopen history")
    history.append(record)
    for ref in candidate.get("context_refs", []):
        if ref.get("kind") in {"implementation-evidence", "review-evidence", "acceptance-evidence"}:
            ref["kind"] = "historical-" + ref["kind"]
    for item in candidate["consistency_matrix"].values():
        item["status"] = "in-progress"
    candidate.update(phase="implementation", state="in-progress", next_action={
        "skill": "hl-feature-orchestrator",
        "instruction": "Correct the recorded defect and repeat independent review and separate acceptance.",
    })
    return candidate


def handoff(args):
    path, registry = args.feature.resolve(), args.registry.resolve()
    if not path.is_relative_to(registry.parent) or path == registry:
        raise ValueError("handoff requires an active workspace feature manifest")
    with exclusive_writer(path):
        original = digest(path)
        feature = load_yaml(path)
        reopening = args.command == "reopen"
        if not reopening:
            previous, instruction = HANDOFFS[args.to]
            state = feature["state"]
            if (feature["phase"], state) != (args.expected_phase, args.expected_state):
                raise ValueError("stale phase or state")
            if feature["phase"] != previous or state not in {"completed", "in-progress"}:
                raise ValueError("handoff requires the adjacent unblocked stage")
            if previous == "code-ai-profiles" and state != "completed":
                raise ValueError("profiles must be complete")
        if feature.get("blocked_by") or feature.get("blocking_children"):
            raise ValueError("unresolved blockers")
        current = checked_registry(registry)
        parents = [p for p in current["initiatives"] if not p.get("_retained")
                   and any(f.get("_source_manifest_path") and
                           Path(f["_source_manifest_path"]).resolve() == path for f in p["features"])]
        if len(parents) != 1:
            raise ValueError("expected exactly one active registered feature")
        parent = parents[0]
        source = Path(parent["_manifest_path"])
        if args.expected_digest != task_digest(registry, source, path):
            raise ValueError("stale handoff digest")
        baseline = digest(registry), digest(source)
        by_id = {f["id"]: f for f in parent["features"]}
        if not all(dependency_is_satisfied(by_id[d]) for d in feature.get("depends_on", [])):
            raise ValueError("unsatisfied dependency")
        if reopening:
            candidate = reopen_candidate(feature, parent, args)
        else:
            if previous in {"implementation", "review"}:
                kind = previous + "-evidence"
                refs = [r["path"] for r in feature.get("context_refs", []) if r.get("kind") == kind]
                errors = evidence_errors(refs, kind, document_path=path, workspace_root=registry.parent)
                if errors:
                    raise ValueError("; ".join(errors))
            terminal = args.to == "ready-to-merge"
            done = transition_feature(feature, state="completed")
            candidate = transition_feature(
                done, phase=args.to, state="ready" if terminal else "in-progress",
                next_action={"skill": "hl-initiative-merge" if terminal else "hl-feature-orchestrator",
                             "instruction": instruction},
            )
        checked_registry(registry, {path: candidate})
        check_review_boundary(path, feature, candidate)
        if digest(path) != original or task_digest(registry, source, path) != args.expected_digest:
            raise ValueError("feature changed during handoff")
        write_feature(path, candidate)
        if load_yaml(path) != candidate or baseline != (digest(registry), digest(source)):
            raise ValueError("handoff readback mismatch; inspect disk before retry")
        receipt = task_summary(registry, candidate["id"])
        if (receipt["phase"], receipt["state"]) != (candidate["phase"], candidate["state"]):
            raise ValueError("registry changed during handoff; inspect disk before retry")
        if reopening:
            return {**receipt, "reopened": True, "workspace": "valid"}
        return {**receipt, "completed": previous, "workspace": "valid"}


def register_single(args):
    """Publish one normal Leaf and its compatibility container by updating the index last."""
    registry = args.registry.resolve()
    with exclusive_writer(registry):
        original = digest(registry)
        number = allocate_initiative_id(checked_registry(registry))
        fid = number + "-F01"
        if not all(s.strip() for s in (args.title, args.owner, args.scenario)):
            raise ValueError("title, owner and scenario are required")
        gate = dict(scores=args.scores, hard_gates=args.hard_gate, acceptance_scenario=args.scenario,
                    verdict=scope_verdict(args.scores, args.hard_gate))
        if args.risk_check:
            gate["risk_check"] = args.risk_check
        folder = registry.parent / "initiatives" / f"initiative-{number.lower()}-single"
        if not folder.resolve().is_relative_to(registry.parent):
            raise ValueError("initiative outside workspace")
        child = folder / "features" / f"feat-{fid.lower()}-single" / "feature.yaml"
        manifest = folder / "initiative.yaml"
        feature = dict(id=fid, initiative_id=number, title=args.title, owner=args.owner,
                       leaf=True, phase="scope-gate", state="ready", wave=1, depends_on=[],
                       scope_gate=gate, context_refs=[],
                       next_action=dict(skill="hl-feature-discuss", instruction="Resolve material decisions."))
        parent = dict(id=number, title=args.title, state="in-progress", next_feature_number=2,
                      acceptance_scenario=args.scenario, goal=args.title,
                      initial_decomposition=dict(status="completed", feature_ids=[fid], scope_policy=DELIVERY_OUTCOME),
                      features=[dict(id=fid, manifest=child.relative_to(folder).as_posix())])
        raw = load_yaml(registry)
        raw["next_initiative_number"] = int(number[1:]) + 1
        raw.setdefault("initiatives", []).append(dict(id=number, manifest=manifest.relative_to(registry.parent).as_posix()))
        checked_registry(registry, {registry: raw, manifest: parent, child: feature})
        folder.mkdir(parents=True, exist_ok=False)
        child.parent.mkdir(parents=True)
        write_yaml(child, feature)
        write_yaml(manifest, parent)
        checked_registry(registry, {registry: raw})
        if digest(registry) != original:
            raise ValueError("registry changed; reconcile unpublished container before retry")
        write_yaml(registry, raw)
        return task_summary(registry, fid)


def archive_record(args):
    """Build a candidate external record only. Never authorize or switch the authority."""
    parent_path = args.initiative_manifest.resolve()
    parent = load_yaml(parent_path)
    errors = integration_testing_errors({**parent, "_manifest_path": str(parent_path)})
    if errors:
        raise ValueError("; ".join(errors))
    entry, = [f for f in parent["features"] if f["id"] == args.feature_id]
    path = (parent_path.parent / entry["manifest"]).resolve()
    root = path.parent
    if not root.is_relative_to(parent_path.parent) or root == parent_path.parent:
        raise ValueError("retained source must be inside the initiative")
    feature = load_yaml(path)
    if (feature["id"], feature["phase"], feature["state"]) != (args.feature_id, "merged", "completed"):
        raise ValueError("retained feature is not finalized")
    for item in root.rglob("*"):
        if not item.resolve().is_relative_to(root):
            raise ValueError("retained file outside source")
    route = load_yaml(root / "history-route.yaml")
    if (route.get("feature_id") != args.feature_id or route.get("status") != "retained-history"
            or route.get("authority") != "non-authoritative" or not route.get("routes")):
        raise ValueError("invalid retained route")
    if not (root / "RETAINED_HISTORY.md").is_file():
        raise ValueError("missing retained history marker")
    for row in route["routes"]:
        refs = [ref["path"] for ref in row["source_refs"]]
        if evidence_errors(refs, "history source", document_path=path, workspace_root=root):
            raise ValueError("invalid history source")
    checksum = root / "history-checksums.sha256"
    lines = checksum.read_text(encoding="utf-8").splitlines()
    expected = [f"{digest(p)}  {p.relative_to(root).as_posix()}" for p in sorted(root.rglob("*"))
                if p.is_file() and p.name != checksum.name]
    if sorted(lines) != sorted(expected):
        raise ValueError("incomplete or stale history checksums")
    evidence = list(dict.fromkeys(parent["integration_testing"]["evidence"] + args.merge_evidence))
    errors = evidence_errors(evidence, "merge evidence", document_path=parent_path, workspace_root=parent_path.parent)
    record = dict(id=args.feature_id, title=feature.get("title"), depends_on=feature.get("depends_on", []),
                  phase="merged", state="completed", canonical_docs=route["canonical_targets"],
                  merge_evidence=evidence, retained_source=dict(path=root.relative_to(parent_path.parent).as_posix(),
                  marker="RETAINED_HISTORY.md", route="history-route.yaml", checksum_manifest=checksum.name))
    errors.extend(merged_routing_errors(record))
    if errors:
        raise ValueError("; ".join(errors))
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and report generic feature workspaces.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    review = subparsers.add_parser("review-source")
    review.add_argument("--feature", type=Path, required=True)
    record = subparsers.add_parser("archive-record")
    record.add_argument("--initiative-manifest", type=Path, required=True)
    record.add_argument("--feature-id", required=True)
    record.add_argument("--merge-evidence", action="append", required=True)
    summary = subparsers.add_parser("summary")
    summary.add_argument("--registry", type=Path, required=True)
    summary.add_argument("--feature-id", required=True)
    reopen = subparsers.add_parser("reopen")
    reopen.add_argument("--registry", type=Path, required=True)
    reopen.add_argument("--feature", type=Path, required=True)
    reopen.add_argument("--expected-digest", required=True)
    reopen.add_argument("--reason", required=True)
    hand = subparsers.add_parser("handoff")
    hand.add_argument("--registry", type=Path, required=True)
    hand.add_argument("--feature", type=Path, required=True)
    hand.add_argument("--to", choices=HANDOFFS, required=True)
    hand.add_argument("--expected-phase", required=True)
    hand.add_argument("--expected-state", required=True)
    hand.add_argument("--expected-digest", required=True)
    single = subparsers.add_parser("register-single")
    single.add_argument("--registry", type=Path, required=True)
    for field in ("title", "owner", "scenario"):
        single.add_argument("--" + field, required=True)
    single.add_argument("--scores", nargs=8, type=int, required=True)
    single.add_argument("--hard-gate", action="append", default=[])
    single.add_argument("--risk-check")
    for command in ("validate", "report"):
        child = subparsers.add_parser(command)
        child.add_argument("--registry", type=Path, required=True)
    merge_parser = subparsers.add_parser("merge-ready")
    merge_parser.add_argument("--feature", type=Path, required=True)
    initiative_merge_parser = subparsers.add_parser("initiative-merge-ready")
    initiative_merge_parser.add_argument("--registry", type=Path, required=True)
    initiative_merge_parser.add_argument("--initiative", required=True)
    handoff_parser = subparsers.add_parser("initiative-integration-handoff")
    handoff_parser.add_argument("--registry", type=Path, required=True)
    handoff_parser.add_argument("--initiative", required=True)
    handoff_parser.add_argument("--output", type=Path, required=True)
    result_parser = subparsers.add_parser("initiative-integration-result")
    result_parser.add_argument("--registry", type=Path, required=True)
    result_parser.add_argument("--initiative", required=True)
    result_parser.add_argument("--evidence", action="append", required=True)
    decomposition_parser = subparsers.add_parser(
        "finalize-decomposition",
        description="Freeze the initial dependency-ready Leaf Feature inventory before discussion.",
    )
    decomposition_parser.add_argument("--registry", type=Path, required=True)
    decomposition_parser.add_argument("--initiative", required=True)
    transition_parser = subparsers.add_parser(
        "transition",
        description="Apply a governance-checked lifecycle transition to a feature manifest.",
    )
    transition_parser.add_argument("--feature", type=Path, required=True)
    transition_parser.add_argument("--state", required=True)
    transition_parser.add_argument("--phase", default=None)
    transition_parser.add_argument("--next-skill", default=None)
    transition_parser.add_argument("--next-instruction", default=None)
    transition_parser.add_argument("--blocked-by", nargs="*", default=None)
    transition_parser.add_argument("--registry", type=Path, default=None)
    transition_parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    return _dispatch(args)


def _dispatch(args: argparse.Namespace) -> int:
    registry = getattr(args, "registry", None)
    if registry and args.command in {
        "initiative-integration-handoff", "initiative-integration-result",
        "finalize-decomposition", "transition", "handoff", "reopen", "register-single",
    } and retained_registry_for(registry) == registry.resolve():
        print("ERROR: the retained registry is read-only", file=sys.stderr)
        return 1

    if args.command in {"summary", "handoff", "reopen", "register-single", "archive-record", "review-source"}:
        try:
            if args.command == "review-source":
                receipt = review_source(args.feature, load_yaml(args.feature))
            elif args.command == "archive-record":
                receipt = archive_record(args)
            elif args.command == "summary":
                receipt = task_summary(args.registry, args.feature_id)
            elif args.command in {"handoff", "reopen"}:
                receipt = handoff(args)
            else:
                receipt = register_single(args)
            print(json.dumps(receipt, ensure_ascii=False))
            return 0
        except (ValueError, OSError, KeyError, TypeError, yaml.YAMLError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1

    if args.command in {"initiative-integration-handoff", "initiative-integration-result"}:
        raw_registry = load_yaml(args.registry)
        entry = next((item for item in raw_registry.get("initiatives", []) if item.get("id") == args.initiative), None)
        if entry is None or not entry.get("manifest"):
            print(f"ERROR: unknown initiative {args.initiative}", file=sys.stderr)
            return 1
        manifest_path = args.registry.parent / entry["manifest"]
        initiative = load_yaml(manifest_path)
        if args.command == "initiative-integration-handoff":
            output = args.output.resolve()
            try:
                relative_output = output.relative_to(manifest_path.parent.resolve())
            except ValueError:
                print("ERROR: handoff output must stay inside the initiative directory", file=sys.stderr)
                return 1
            resolved_registry = load_registry(args.registry)
            resolved_initiative = next(
                item for item in resolved_registry.get("initiatives", []) if item.get("id") == args.initiative
            )
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(render_integration_handoff(resolved_initiative, output_path=output), encoding="utf-8")
            initiative["integration_testing"] = {"handoff": relative_output.as_posix(), "passed": False, "evidence": []}
            handoff_ref = {"path": relative_output.as_posix(), "kind": "integration-test-handoff", "required": True}
            refs = initiative.setdefault("context_refs", [])
            if not any(ref.get("path") == handoff_ref["path"] for ref in refs if isinstance(ref, dict)):
                refs.append(handoff_ref)
            write_yaml(manifest_path, initiative)
            print(f"wrote integration handoff: {output}")
            return 0
        integration = initiative.get("integration_testing")
        if not isinstance(integration, dict) or not integration.get("handoff"):
            print("ERROR: generate the initiative integration handoff first", file=sys.stderr)
            return 1
        evidence = []
        for raw_path in args.evidence:
            candidate = Path(raw_path).resolve()
            try:
                evidence.append(candidate.relative_to(manifest_path.parent.resolve()).as_posix())
            except ValueError:
                print("ERROR: integration evidence must stay inside the initiative directory", file=sys.stderr)
                return 1
            if not candidate.is_file():
                print(f"ERROR: integration evidence is missing: {candidate}", file=sys.stderr)
                return 1
        integration.update({"passed": True, "evidence": evidence})
        initiative["integration_testing"] = integration
        candidate_registry = load_registry(args.registry, overrides={manifest_path.resolve(): initiative})
        candidate_initiative = next(
            item for item in candidate_registry.get("initiatives", []) if item.get("id") == args.initiative
        )
        errors = validate_registry(candidate_registry)
        errors.extend(initiative_merge_readiness_errors(candidate_initiative))
        if errors:
            for error in sorted(set(errors)):
                print(f"ERROR: {error}", file=sys.stderr)
            return 1
        write_yaml(manifest_path, initiative)
        print(f"recorded integration testing PASS for {args.initiative}")
        return 0

    if args.command == "finalize-decomposition":
        raw_registry = load_yaml(args.registry)
        entry = next(
            (
                item
                for item in raw_registry.get("initiatives", [])
                if item.get("id") == args.initiative
            ),
            None,
        )
        if entry is None or not entry.get("manifest"):
            print(f"ERROR: unknown initiative {args.initiative}", file=sys.stderr)
            return 1
        manifest_path = args.registry.parent / entry["manifest"]
        raw_initiative = load_yaml(manifest_path)
        registry = load_registry(args.registry)
        initiative = next(
            item
            for item in registry.get("initiatives", [])
            if item.get("id") == args.initiative
        )
        active_features = [
            feature
            for feature in initiative.get("features", [])
            if feature.get("state") not in {"completed", "cancelled", "superseded"}
        ]
        record = {
            "status": "completed",
            "feature_ids": sorted(feature["id"] for feature in active_features),
        }
        if not legacy_scope_inventory(initiative):
            previous = initiative.get("initial_decomposition")
            if previous is not None and not isinstance(previous, dict):
                print("ERROR: initial decomposition must be a mapping", file=sys.stderr)
                return 1
            record["scope_policy"] = (previous or {}).get("scope_policy", DELIVERY_OUTCOME)
        initiative["initial_decomposition"] = record
        errors = validate_registry(registry)
        errors.extend(
            f"{args.initiative}: {error}"
            for error in initial_decomposition_errors(initiative, required=True)
        )
        if not active_features:
            errors.append(f"{args.initiative}: initial decomposition has no active Feature")
        if errors:
            for error in sorted(set(errors)):
                print(f"ERROR: {error}", file=sys.stderr)
            return 1
        raw_initiative["initial_decomposition"] = record
        write_yaml(manifest_path, raw_initiative)
        print(
            f"finalized initial decomposition for {args.initiative}: "
            + ", ".join(record["feature_ids"])
        )
        return 0

    if args.command == "initiative-merge-ready":
        registry = load_registry(args.registry)
        initiatives = {item.get("id"): item for item in registry.get("initiatives", [])}
        initiative = initiatives.get(args.initiative)
        if initiative is None:
            print(f"ERROR: unknown initiative {args.initiative}", file=sys.stderr)
            return 1
        errors = validate_registry(registry) + initiative_merge_readiness_errors(initiative)
        if errors:
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
            return 1
        print(f"initiative {args.initiative} is ready for ordered feature merges")
        return 0

    if args.command in {"validate", "report"}:
        registry = load_registry(args.registry)
        errors = validate_registry(registry)
        if errors:
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
            return 1
        if args.command == "report":
            print(render_progress(registry), end="")
        else:
            print("feature workspace is valid")
        return 0

    if args.command == "transition":
        next_action: dict[str, str] | None = None
        if args.next_skill or args.next_instruction:
            if not (args.next_skill and args.next_instruction):
                print(
                    "ERROR: --next-skill and --next-instruction must be provided together",
                    file=sys.stderr,
                )
                return 1
            next_action = {"skill": args.next_skill, "instruction": args.next_instruction}
        try:
            updated = apply_transition(
                args.feature,
                state=args.state,
                phase=args.phase,
                next_action=next_action,
                blocked_by=args.blocked_by,
                registry_path=args.registry,
                dry_run=args.dry_run,
            )
            if args.dry_run:
                print(
                    yaml.safe_dump(
                        updated, sort_keys=False, allow_unicode=True, default_flow_style=False
                    ),
                    end="",
                )
        except (ValueError, OSError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        print(
            f"{'would transition' if args.dry_run else 'transitioned'} {args.feature.name}: "
            f"phase={updated.get('phase')} state={updated.get('state')}"
        )
        if args.registry is not None:
            print("feature workspace is valid")
        return 0

    feature = load_yaml(args.feature)
    feature["_source_manifest_path"] = str(args.feature)
    errors = merge_readiness_errors(feature)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("feature is ready to merge")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
