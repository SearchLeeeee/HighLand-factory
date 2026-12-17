---
name: hl-factory-upgrade
description: Use when the factory checkout has been updated (git pull), when factory.doctor reports a version mismatch or generated-file drift, or when the user asks to upgrade the workflow of an existing work repo. Refreshes generated files safely, never overwrites project-owned documents, and finishes with doctor + gates.
---

# Factory Upgrade

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

On an initialized work repo run `factory resolve --work <WORK_ROOT> --json`, read `<wiki>/README.md` first, then the current responsibility’s page in `<role_memory>/` if present. Use the returned paths and follow `<FACTORY_ROOT>/skills/hl-workflow-governance/references/wiki-memory.md` for role routing and task experience.

## Decision guidance

Use the shared decision policy in `skills/hl-workflow-governance/references/socratic-questioning.md`. Ask only about consequential unresolved choices.

## What this skill is for

Keep an existing work repo in sync with a newer HighLand-factory checkout without losing project edits.

Upgrade touches **generated** artifacts only:

- `<workflow_profile>`
- `<code_ai>/_manifests/<owner>.yml`
- initial owner profiles (only if unchanged since generation)
- other files recorded in `.factory/state.json:generated_files`

Project-owned authority documents, discussion records, feature manifests, code and `.factory/factory.yaml` are never rewritten by upgrade.

## Step 0 — Load factory context

1. Read `<work>/.factory/local.yaml`. If missing, stop and route to `$hl-factory-init` (the work repo is not initialized) or ask the user to run `install` again.
2. Resolve `FACTORY_ROOT` (`factory_root`) and `PYTHON` (`python`), and confirm `factory --version` runs with that interpreter.
3. Read `<workflow_profile>`; if it is missing or unreadable, use `$hl-factory-doctor` to identify the cause.
4. Run `factory status --work <work>` before planning anything.

Handle missing or invalid machine configuration first. A missing or stale generated profile and a factory version mismatch are upgrade diagnoses. Follow the repair path below. Resolve unrelated blocking failures separately before applying the upgrade.

## Flow

1. Confirm the factory checkout is updated: `factory --version`, and check `git -C <factory> log -1`.
2. Check the version constraint. If it excludes the engine, ask the user to choose between using a compatible engine and deliberately updating the range. Then preview the generated changes:

```bash
factory status --work <work>
factory upgrade --work <work> --check --json
```

3. Explain the classification to the user:
   - `create`: new generated file from a newer template
   - `overwrite`: generated file unchanged since last generation; safe to refresh
   - `skip` with "locally modified": the project edited a generated file; upgrade will not touch it — decide whether to keep the edit or revert it
4. Apply within the authorized scope and verify with strict doctor, which runs both machine gates:

```bash
factory upgrade --work <work> --apply
factory doctor --work <work> --strict
```

5. If a locally modified generated file matters (for example an owner profile the project customized), record the decision: keep the local edit and mark the file as project-owned, or move the customization into `factory.yaml` and regenerate.

## Rules

- Never run upgrade with `--force` to blow through a locally modified file. `--force` is an init-time recovery flag, not an upgrade strategy.
- Never hand-edit `.factory/state.json`.
- Use the current doctor results to distinguish generated drift from unrelated blocking failures.
- If the new template set requires a config key that does not exist, the doctor will report it; add the key through `$hl-workflow-governance` (or by editing `factory.yaml` with the user) and rerun upgrade.
- Preserve unrelated dirty Git changes. The assigned delivery worker can commit verified changes within the upgrade scope without separate local commit approval, following [the shared commit rules](../hl-workflow-governance/references/commit-boundaries.md). Push requires separate explicit authorization.

## Handoff

Report: old version → new version, files refreshed, files skipped because locally modified, doctor result, gate result, and any follow-up decisions. Match the user's language.

Ordinary upgrade keeps the existing template layout, Wiki home and role memory. Only an explicit request naming an existing work repo for semantic migration routes to `$hl-wiki-maintain`. Preserve the registered process roots, including sealed history.
