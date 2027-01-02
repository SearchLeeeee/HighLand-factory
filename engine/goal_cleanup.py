"""Validate a cleanup receipt without mutating resources or calling host Goal APIs.

See skills/hl-workflow-governance/references/resource-cleanup.md. The independent
reviewer checks actual resource state and evidence. This gate checks the record.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Duplicate JSON key")
        obj[key] = value
    return obj


def required(obj, key):
    value = obj.get(key) if isinstance(obj, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected non-empty text for {key}")
    return value.strip()


def validate(record, goal, run, flow, pre_report):
    if (required(record, "goal") != goal or required(record, "run") != run
            or required(record, "flow") != flow):
        raise ValueError("Receipt does not match the requested goal, run and flow")
    if required(record, "cleaner").casefold() == required(record, "reviewer").casefold():
        raise ValueError("Independent reviewer required")
    if required(record, "before") == required(record, "after"):
        raise ValueError("Distinct before and after evidence required")
    for scope in ("local", "remote", "docker"):
        required(record.get("scopes"), scope)
    if record.get("unresolved") != []:
        raise ValueError("Expected an explicit empty unresolved list")

    resources = record.get("resources")
    reviewed = record.get("reviewed")
    if not isinstance(resources, list) or not isinstance(reviewed, list):
        raise ValueError("Expected resources and reviewed lists")
    if not resources:
        required(record, "empty_reason")
    ids = set()
    for resource in resources:
        identity = required(resource, "id")
        if identity in ids:
            raise ValueError("Duplicate resource ID")
        ids.add(identity)
        required(resource, "evidence")
        status = required(resource, "status")
        if status == "retained":
            required(resource, "reason")
        elif status not in ("removed", "released"):
            raise ValueError("Resource has no final disposition")
    if (len(reviewed) != len(ids) or not all(isinstance(i, str) for i in reviewed)
            or {i.strip() for i in reviewed} != ids):
        raise ValueError("Independent review must cover the exact inventory once")
    if not pre_report:
        required(record, "report")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--goal", required=True, help="Expected current Goal ID")
    parser.add_argument("--run", required=True, help="Expected current run ID")
    parser.add_argument("--flow", required=True, choices=("implementation", "rework", "merge", "integration"))
    parser.add_argument("--record", required=True, type=Path, help="UTF-8 JSON receipt")
    parser.add_argument("--pre-report", action="store_true",
                        help="Check before reporting. Cannot authorize Goal completion.")
    args = parser.parse_args()
    try:
        data = json.loads(args.record.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        validate(data, args.goal, args.run, args.flow, args.pre_report)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError):
        print("Cannot read cleanup receipt as JSON", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"Cleanup blocked: {exc}", file=sys.stderr)
        return 1
    print("PRE_REPORT" if args.pre_report else "PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
