"""Refresh machine paths in an initialized work repo's local config."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from factorylib.commands import _build_local
from factorylib.config import config_path, local_path, save_local
from factorylib.util import require_yaml


def main(work: Path) -> int:
    if not config_path(work).is_file():
        print(
            f'[install] WARN: {work} is not initialized yet; run: factory init --work "{work}"',
            file=sys.stderr,
        )
        return 0

    path = local_path(work)
    defaults = _build_local(None)
    if path.exists():
        yaml = require_yaml()
        try:
            existing = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        except (yaml.YAMLError, OSError, UnicodeError):
            print(f"[install] Cannot read existing local config: {path}", file=sys.stderr)
            return 1
        if not isinstance(existing, dict):
            print(f"[install] Local config must contain a YAML mapping: {path}", file=sys.stderr)
            return 1
        refreshed = existing.copy()
        for key in ("factory_root", "python"):
            current = existing.get(key)
            if not isinstance(current, str) or Path(current) != Path(defaults[key]):
                refreshed[key] = defaults[key]
        refreshed["platform"] = defaults["platform"]
        if refreshed == existing:
            print(f"[install] Local config already current: {path}")
            return 0
    else:
        refreshed = defaults

    try:
        save_local(work, refreshed)
    except OSError:
        print(f"[install] Cannot write local config: {path}", file=sys.stderr)
        return 1
    print(f"[install] Refreshed {path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: refresh_work_local.py WORK")
    sys.exit(main(Path(sys.argv[1])))
