---
name: hl-feature-progress
description: Use when the user asks for feature progress, remaining work, blockers, parallelizable work, next actions, stale work, merge readiness, workspace maintenance instructions, or a copyable next-session prompt. Strictly read-only.
---

# Feature Progress

On an initialized work repo run `factory resolve --work <WORK_ROOT> --json`, read `<wiki>/README.md` first, then the current responsibility’s page in `<role_memory>/` if present. Use the returned paths and follow `<FACTORY_ROOT>/skills/hl-workflow-governance/references/wiki-memory.md` for role routing and task experience.

## Questioning Style

All user-facing questions must use Socratic questioning. Before asking, read
`<FACTORY_ROOT>/skills/hl-workflow-governance/references/socratic-questioning.md`
(relative to the located factory checkout during bootstrap). Follow that shared policy for
chat, choice panels and workbench questions; preserve existing explicit authorization gates.

Remain strictly read-only. Do not create, edit, transition, repair or delete workspace files. Work
correctly in a fresh session without relying on chat history.

## Step 0 — Load factory context

1. Read `<work>/.factory/local.yaml`. If missing or unreadable, stop and tell the user to run
   `$hl-factory-init` (or `factory init`); never guess a path or interpreter.
2. Resolve `FACTORY_ROOT` (`factory_root`), `PYTHON` (`python`), and `WORK_ROOT` (the git
   top-level, or the directory containing `.factory/`).
3. Read `<workflow_profile>` under `WORK_ROOT`. It defines language, layout,
   owners, commands, the evidence root, gate switches and security boundaries. If it is missing or
   unreadable, stop and tell the user to run `$hl-factory-doctor`.
4. For the configured registry, the read-only `report` command in the procedure below runs
   the workspace validator before producing any state. If reporting on a different registry,
   also require a current workspace gate for the configured registry.
5. Take the docs language, feature-workspace root and gate switches from the
   profile. Never assume them.
6. If the profile or config contradicts the manifests, report the contradiction instead of
   improvising a repair; repairs route to `$hl-workflow-governance` or `$hl-feature-workspace`.

A report may read state; it may never change it. A failing gate is reported verbatim, not worked
around.

## Reporting Procedure

1. Resolve the default registry at `<registry>`, unless the user supplies
   another feature-workspace path.
2. Read the workspace `README.md`, the registry, referenced Initiative manifests, referenced active
   Feature manifests, and `migration-candidates.yaml`.
3. Follow every formal `context_refs` entry declared by the target Initiative or Feature. Resolve
   each path relative to the manifest that declares it. Treat `required: true` references as
   blocking inputs.
4. Do not discover prior decisions by guessing sibling directories, filenames or chat context. If a
   required reference is missing, unreadable or not formally linked, report the handoff gap and do
   not invent the missing constraints.
5. Run the validating report once for the target registry:

```bash
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py report --registry <registry>
```

6. If validation fails, report the inconsistencies first. Do not infer replacement state from prose.
   After validation, when the request or next-session prompt has a concrete target, resolve its
   full registered ID and parent Initiative. For a short name such as F02, use the established
   Initiative or a unique applicable target; clarify the Initiative if the target is ambiguous.
   Run `factory debug flow lookup --work <WORK_ROOT> --registry <registry> --scope <full-ID>`.
   This read-only query returns the active recording's flow ID, authorized scope and records
   root, or `flow: null`. Use a match when routing that task or generating its continuation
   prompt. An ordinary progress read creates no event and starts, binds and seals no recording.
7. Separate formal Features from unclassified migration candidates.
8. Before reporting a Leaf discussion as the next action, verify the parent Initiative's
   `initial_decomposition.status: completed`, its frozen `feature_ids`, and each candidate's Scope
   Gate under the recorded scope policy. Completed inventories without a marker use legacy rules.
   For delivery-outcome scope, one complete F01 can cover the whole Initiative. A total of 14–24
   without a hard gate calls for the concrete additional acceptance in `scope_gate.risk_check`.
   If decomposition is incomplete, report the unmet gate, blocker resolution or split, or
   `finalize-decomposition` when the inventory is ready. Route only an admissible Leaf to discussion.
9. For active work, report the current skill and phase, state, remaining workflow stages, blockers,
   dependency-ready parallel work, next skill, target manifest, and required referenced inputs.
10. For merged work, report the tombstone and canonical long-term wiki targets as authority. Do not
    scan unreferenced retained source directories. Mention or read one only when the user explicitly
    asks for provenance or history; never use it as current requirements, `context_refs`, or input to
    new Initiative/Feature creation.
11. Explain maintenance ownership: name the workflow skill responsible for the next state change and
    the manifest it will maintain. Never recommend manual phase advancement.
12. State that `wave` is only a scheduling hint; parallel execution also requires completed
    dependencies and non-overlapping implementation file and contract scope. There is no numeric
    concurrency cap: report every dependency-ready, scope-disjoint Feature as parallelizable.
    A shared owner ID identifies responsibility and does not alone block parallel work; coordinate
    shared work-root files and Git merge/index operations as necessary.
    When a Feature's workbench records a `worktree` parallel development choice, report it as the
    recorded working mode, and report a worktree the Feature has not yet merged back as pending
    work rather than as a defect.

## Next-Session Prompts

When the user asks for a next-session prompt:

- When the target lookup recovers an enrollment, use its flow ID, WORK_ROOT and records root
  even in a fresh chat with no prior handoff. Include the `factory-flow` marker as the first line per
  `hl-workflow-governance/references/execution-preparation.md`.
- Generate it in the response; never persist prompt files.
- Include the Feature ID and title, current phase and state, next skill, target manifest, dependency
  status, and every required context reference as an explicit must-read path.
- Carry confirmed conclusions and prior constraints from the referenced authority documents. Keep
  open questions clearly separate; do not promote recommendations or pending questions into settled
  facts.
- State critical inherited conditions with their formal source sections, plus the actual scope,
  relevant identity and continuation/configuration entry of evidence needed next. Identify missing
  entries and required checks still unexecuted/unverified/blocked. Follow the cross-session rules in
  `<FACTORY_ROOT>/skills/hl-workflow-governance/references/execution-preparation.md`; do not create
  another prompt/report format or infer continuity from a rebuilt scenario or a previous PASS.
- Tell the next workflow skill to preserve split boundaries and to maintain the owning manifest.
- If formal references are incomplete, output a blocker prompt that requests the missing authority
  instead of pretending the handoff is complete.
- When the next skill is `hl-feature-orchestrator`, follow the same content rules as the startup
  prompt that `$hl-feature-discuss` emits at the `code-ai-profiles / completed` boundary: workspace
  paths, must-read documents and profiles, confirmed conclusions, deferred questions, the recorded
  parallel development choice, the target `ready-to-merge / ready`, and the prohibitions. Carry
  the recorded handoff commit or blocker where available. Do not infer permission to merge or
  push from a revision or invent a second prompt format.
- Produce one fenced, copyable prompt per requested Feature.

## Language

Match the user's language in the report. Use `project.language.docs` for any quoted document prose.
Keep IDs, keys, paths, lifecycle enums, skill names and verdict labels in their stable ASCII form.
Clearly label missing or inconsistent data as unknown rather than guessing.
