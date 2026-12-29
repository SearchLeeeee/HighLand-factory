# Upgrade and Drift

## 1. Version pinning

`.factory/factory.yaml` pins a compatible engine range:

```yaml
factory:
  version: ">=0.1.0 <0.2.0"
```

`factory doctor` fails when the installed engine does not satisfy the range. Upgrade the range deliberately, not implicitly.

## 2. What counts as generated

`.factory/state.json:generated_files` records the SHA-256 of every file written by `factory init`/`upgrade`. A file is "generated" only if it is in that map.

- **Generated**: `<workflow_profile>`, `<code_ai>/<owner>-agent.md` (initial), `<code_ai>/_manifests/<owner>.yml`, plus template-rendered files.
- **Project-owned after init**: authority docs, discussion records, feature manifests, project facts, code.
- **Machine-owned**: `.factory/local.yaml`, `.factory/state.json`.

## 3. Normal upgrade

Use the platform-specific wrapper once. Include the pull switch only when updating the factory checkout is in scope. Omit the work and apply switches for a machine-only refresh.

```powershell
pwsh -File <factory>/install/upgrade.ps1 -Work <work> -ApplyWorkUpgrade
```

```bash
<factory>/install/upgrade.sh --work <work> --apply-work-upgrade
```

With the apply switch, the wrapper ends each successful work repo refresh with a strict doctor
check that includes the Wiki and workspace gates. If applying with `factory upgrade --apply`
directly, run `factory doctor --work <work> --strict` afterward. Resolve unrelated blocking
failures before applying. Version mismatch and generated-file drift follow the repair paths below.
Verified changes within the upgrade scope can be committed locally without separate approval.
Push requires separate explicit authorization.

The upgrade script (v0.1):

1. optionally runs `git pull --ff-only` with `-Pull` / `--pull`;
2. refreshes the factory venv and `bin/factory` shim;
3. re-links `skills/` and `packs/` into the detected agent skill roots, adds new
   links, removes links whose source skill was deleted, and leaves links owned by
   other managers untouched;
4. with `-Work` / `--work`, refreshes each initialized work repo's `local.yaml`
   using the engine installed in step 2. It updates the factory path, Python and
   platform while preserving other configured values, then runs `factory upgrade --check`.
   If these settings are already current, the existing file and its comments stay intact.
   With `-ApplyWorkUpgrade` / `--apply-work-upgrade`, it applies pending generated
   changes and runs strict doctor, including when generated files are already current.
   A failed check skips apply for that repo. Refresh, check, apply and strict doctor
   failures are reported per repo and cause a nonzero overall exit after processing
   the remaining repos.

Restart the agent session after the script so it reloads the refreshed skills. If
another tool manages your agent skill roots (for example a central skill manager),
run the script with `-NoSkills` / `--no-skills` and register `<factory>/skills` there
instead.

The Code AI maintenance, coding discipline, block index and implementation plan templates keep
their installed Markdown paths. Upgrade refreshes copies whose contents match the hashes
recorded by the factory. If the preview reports a customized or untracked copy of these rules,
reconcile it with the new template before resuming Code AI. Keep project-specific guidance
and remove any fixed five-field rule.
Updating `code-ai/implementation-plan-template.md` leaves existing Feature plans intact. Carry
applicable changes into the current plan at its next handoff.

In both workspace layouts, upgrade refreshes `code-ai/review-agent.md` and
`feature-workspace/README.md` only when their contents match the recorded factory hashes.
Edited or untracked copies retain their project rules. The updated guides defer local worktree
merge-back to Leaf delivery and honor an explicit merge request in the user's implementation prompt.

Classification:

| Action | Meaning | Safe? |
| --- | --- | --- |
| `create` | new generated file | yes |
| `overwrite` | generated file unchanged since last generation | yes |
| `skip` / "locally modified" | project edited a generated file | no — decide manually |
| `skip` / "exists" | init-time collision with an existing project file | expected |

## 4. Drift

Three kinds of drift are detected:

1. **Config ↔ digest drift** — `workflow-profile.md` hash differs from the recorded hash (`PROFILE_DRIFT`). Fix: edit `factory.yaml`, run `factory upgrade --apply`; never hand-edit the digest.
2. **Engine ↔ config drift** — version range mismatch (`FACTORY_VERSION`). Fix: upgrade the factory, or adjust the range with the user.
3. **Template ↔ work repo drift** — new template files, or changed generated files. Fix: `factory upgrade --check`, review, apply.

## 5. Locally modified generated files

If a project deliberately customizes a generated file (for example an owner profile):

1. Record the decision in `wiki/governance/` (why this file is project-owned).
2. Remove it from `state.generated_files` so future upgrades stop trying to refresh it (edit state only through the documented upgrade flow; never hand-edit casually).
3. Prefer moving the customization into `factory.yaml` and regenerating when possible.

## 6. Breaking upgrades

A breaking upgrade (schema change, removed config key, changed lifecycle enum) must ship:

- a `CHANGELOG.md` entry with the migration steps,
- a config migration in the engine (accept old key, warn, write new key),
- a doctor check that detects the old shape and prints the exact repair.

If the migration cannot be automated, the release notes must say so explicitly and the upgrade command must refuse rather than write a half-migrated repo.

## 7. Rollback

The work repo is git. Before a major upgrade, tag the current state:

```bash
git -C <work> tag pre-upgrade-<factory-version>
```

Rollback = restore the tag, then pin `factory.version` back to the previous range. `.factory/local.yaml` is gitignored; re-run `install` for the machine if the factory checkout changed.

## 8. Managed by an external skill manager

If agent skill roots are managed by another tool (for example a central agent-config
repository), do **not** let `install`/`upgrade` write the agent directories directly.
Register the factory once as an external skill root instead:

```yaml
# manager's source file
external_skill_roots:
  - id: highland-factory-skills
    root: ${FACTORY_ROOT}
    skills_subdir: skills
  - id: highland-factory-packs
    root: ${FACTORY_ROOT}
    skills_subdir: packs
```

```yaml
# manager's machine-local config (not committed)
vars:
  FACTORY_ROOT: /path/to/HighLand-factory
```

The manager junctions each `hl-*` skill into the agent roots and reads it in place, so
normal updates are:

```bash
git -C <factory> pull --ff-only
<factory>/install/upgrade.ps1 -NoSkills      # engine + venv only, agent dirs untouched
<manager>/tools/sync.ps1                     # only needed for added/removed/renamed skills
<manager>/tools/doctor.ps1                   # verify the agent sees the skills
```

Content-only changes are picked up immediately through the junction. Work-repo generated
files still upgrade with `install/upgrade.ps1 -Work <work> -ApplyWorkUpgrade` or
`factory upgrade --work <work> --apply`. Because every skill carries the `hl-` prefix, the
factory skills do not collide with skills managed elsewhere; retire old equivalents in the
manager whenever the project no longer needs them.

## Existing Wiki layout

Ordinary upgrade preserves the existing Wiki home, role memories and effective layout. A user who names an existing work repo for migration can run `$hl-wiki-maintain` for a staged semantic comparison with the old originals before switching. Preserve process roots, registries and sealed history. Use `factory resolve --work <work> --json` for the effective paths.
