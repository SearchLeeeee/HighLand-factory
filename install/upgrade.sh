#!/usr/bin/env bash
# HighLand-factory upgrade (Linux / macOS)
#
# Run this after pulling a newer factory checkout. It refreshes the local engine,
# re-syncs the generic skills/packs into the agent skill roots, and optionally
# refreshes initialized work repos.
#
# Usage:
#   ./install/upgrade.sh                    # sync current checkout
#   ./install/upgrade.sh --pull             # git pull --ff-only, then sync
#   ./install/upgrade.sh --work ~/my-project
#   ./install/upgrade.sh --work ~/a --work ~/b --apply-work-upgrade
#   ./install/upgrade.sh --no-skills        # engine only (external skill manager)
#   ./install/upgrade.sh --skills-root ~/custom/skills --with-packs

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL_SCRIPT="$REPO_ROOT/install/install.sh"
FACTORY_CMD="$REPO_ROOT/bin/factory"
VENV_PYTHON="$REPO_ROOT/.venv/bin/python"
REFRESH_LOCAL="$REPO_ROOT/install/refresh_work_local.py"

PULL=""
NO_SKILLS=""
SKILLS_ROOT=""
FORCE=""
WITH_PACKS=""
NO_PACKS=""
APPLY_WORK_UPGRADE=""
WORK_PATHS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --pull) PULL="1"; shift ;;
    --work) WORK_PATHS+=("$2"); shift 2 ;;
    --apply-work-upgrade) APPLY_WORK_UPGRADE="1"; shift ;;
    --no-skills) NO_SKILLS="1"; shift ;;
    --skills-root) SKILLS_ROOT="$2"; shift 2 ;;
    --force) FORCE="1"; shift ;;
    --with-packs) WITH_PACKS="1"; shift ;;
    --no-packs) NO_PACKS="1"; shift ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -n "$WITH_PACKS" && -n "$NO_PACKS" ]]; then
  echo "--with-packs and --no-packs cannot be combined" >&2; exit 2
fi

step() { echo "[upgrade] $*"; }
warn() { echo "[upgrade] WARN: $*" >&2; }

step "Factory repo: $REPO_ROOT"

if [[ -n "$PULL" ]]; then
  step "git pull --ff-only"
  git -C "$REPO_ROOT" pull --ff-only
fi

if [[ -f "$REPO_ROOT/VERSION" ]]; then
  step "Version: $(tr -d '[:space:]' < "$REPO_ROOT/VERSION")"
fi

# Reuse the installer for venv, shims and skill/pack linking. It is idempotent and
# removes links that point into this checkout but whose source skill was deleted.
INSTALL_ARGS=()
[[ -n "$NO_SKILLS" ]] && INSTALL_ARGS+=("--no-skills")
[[ -n "$SKILLS_ROOT" ]] && INSTALL_ARGS+=("--skills-root" "$SKILLS_ROOT")
[[ -n "$FORCE" ]] && INSTALL_ARGS+=("--force")
[[ -n "$WITH_PACKS" ]] && INSTALL_ARGS+=("--with-packs")
[[ -n "$NO_PACKS" ]] && INSTALL_ARGS+=("--no-packs")

bash "$INSTALL_SCRIPT" "${INSTALL_ARGS[@]}"

if [[ ${#WORK_PATHS[@]} -eq 0 ]]; then
  step "No --work paths given. Agent links and engine are refreshed; work repos were not touched."
  step "Refresh a work repo with: install/upgrade.sh --work <path> [--apply-work-upgrade]"
  exit 0
fi

failed_work=0
for work_path in "${WORK_PATHS[@]}"; do
  if [[ ! -d "$work_path" ]]; then
    warn "work repo not found: $work_path"
    continue
  fi
  if [[ ! -f "$work_path/.factory/factory.yaml" ]]; then
    warn "$work_path is not an initialized work repo (missing .factory/factory.yaml); skipped"
    continue
  fi
  step "Refreshing work repo: $work_path"
  if ! "$VENV_PYTHON" "$REFRESH_LOCAL" "$work_path"; then
    warn "could not refresh local.yaml for $work_path"
    failed_work=$((failed_work + 1))
    continue
  fi

  step "Checking generated files: $work_path"
  if "$FACTORY_CMD" upgrade --work "$work_path" --check; then
    check_exit=0
  else
    check_exit=$?
  fi
  if [[ "$check_exit" -ne 0 && "$check_exit" -ne 1 ]]; then
    warn "upgrade check failed for $work_path (exit $check_exit)"
    failed_work=$((failed_work + 1))
    continue
  fi

  if [[ -n "$APPLY_WORK_UPGRADE" ]]; then
    if [[ "$check_exit" -eq 1 ]]; then
      step "Applying generated-file refresh: $work_path"
      "$FACTORY_CMD" upgrade --work "$work_path" --apply || {
        warn "upgrade apply failed for $work_path (exit $?)"
        failed_work=$((failed_work + 1))
        continue
      }
    else
      step "Already up to date: $work_path"
    fi
    "$FACTORY_CMD" doctor --work "$work_path" --strict || {
      warn "strict doctor failed for $work_path (exit $?)"
      failed_work=$((failed_work + 1))
    }
  elif [[ "$check_exit" -eq 1 ]]; then
    warn "generated files need refresh in $work_path; rerun with --apply-work-upgrade"
  fi
done

if [[ "$failed_work" -gt 0 ]]; then
  warn "$failed_work work repo upgrade(s) failed"
  exit 1
fi
step "Done."
step "Next: restart your agent session so it reloads the refreshed skills."
