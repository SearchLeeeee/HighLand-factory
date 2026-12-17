"""Isolated host adapter. Pin interpreter, flags, script and cwd outside model control.

Allow only summary [--task ID] and dispatch --task ID --intent PHASE. Dispatch
proposes a handoff to a separate executor, never a permission or a transition.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

if not sys.flags.isolated or not sys.dont_write_bytecode:
    sys.exit("Run the trusted coordinator adapter with python -I -B.")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from factorylib import coordination, util  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("action", choices=("summary", "dispatch"))
    parser.add_argument("--task")
    parser.add_argument("--intent", choices=("implementation", "review", "acceptance", "ready-to-merge"))
    parser.add_argument("--require-isolation", action="store_true")
    args = parser.parse_args()
    if args.require_isolation:
        parser.error("Host role isolation is not attested by this adapter.")
    if (args.action == "dispatch") != bool(args.intent):
        parser.error("Only dispatch requires --intent.")
    try:
        result = coordination.snapshot(Path.cwd().resolve(), args.task, args.intent)
    except (OSError, ValueError, TypeError, KeyError, IndexError, RuntimeError, AttributeError):
        # YAML parser errors can contain private snippets.
        print("Cannot resolve task. Executor must verify the bound checkout and registry.", file=sys.stderr)
        return 2
    util.print_json(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
