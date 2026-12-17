---
name: hl-quick-change
description: Handle one bounded bugfix or detail adjustment with local, repeatable verification. Clarify material ambiguity and escalate when the change crosses a governed boundary.
---

# Quick Change

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

Use Quick for one bounded outcome that can be verified locally. That outcome may require edits
across files or modules.

## Load factory context

1. Use the work repository's Git top-level, or the directory containing `.factory/`, as `WORK_ROOT`.
   Read `.factory/local.yaml` and locate the configured factory and Python. If the file is missing
   or unreadable, direct the user to `$hl-factory-init`.
2. Run `factory resolve --work <WORK_ROOT> --json`. Read the resolved Wiki's `README.md` first, then
   the page for the current responsibility in `<role_memory>/`, if present. Follow the
   [Wiki memory routing reference](../hl-workflow-governance/references/wiki-memory.md).
3. Read the workflow profile for paths, language, `workflow.quick_change`, security, review and
   verification. Run `factory gate workspace --work <WORK_ROOT>` and
   `factory gate wiki --work <WORK_ROOT>`. If the profile or a required gate fails, stop with the
   concrete repair step. Use `$hl-factory-doctor` for a missing or unreadable profile.
4. If `workflow.quick_change` is disabled, route changes through Initiative intake with
   `$hl-feature-workspace` and `$hl-feature-discuss`. Route policy conflicts to
   `$hl-workflow-governance`.

Use the applicable parts of [execution preparation](../hl-workflow-governance/references/execution-preparation.md).
Debug recording defaults to off for each independent Quick request unless the opening request
enables it. Apply the reference's recording and sealing rules when enabled.

## Route the request

An analysis-only or history request stays read-only. For an explicit history lookup, resolve the
record ID under the active quick workspace's status directories or the configured read-only
`retained_quick_workspace`.

For a fix or adjustment, create one record under `<quick_workspace>/active/<id>.md` using
[the record template](references/quick-record-template.md). Keep the same ID throughout. Check the
observed behavior and the change's actual impact before editing.
Escalate when any of the following applies:

- The request combines independent outcomes or separately releasable changes.
- It changes a public or shared contract, requires data migration, or changes security, privacy,
  permissions, shared infrastructure, or a production write boundary.
- It changes lifecycle, workflow governance, or long-term authority rules.
- It requires Initiative-level integration testing, cannot be verified with repeatable local evidence,
  or leaves material behavior, compatibility or failure semantics unresolved after focused inquiry.

Read the Feature workspace's `README.md` and the receiving skill when escalating. Route technical or
value uncertainty to `$hl-feasibility-grill` first. Route an understood change beyond Quick's scope
to Feature intake and discussion. If scope grows during implementation, stop Quick implementation.
Record the trigger, the usable evidence, what remains and the next skill in the same record, set
`status: escalated` and `scope_verdict: escalate`, and move it to `escalated/`. The receiving
workflow owns Initiative and Feature state.

## Make and verify the change

A clear request to fix or adjust authorizes ordinary local implementation. If inspection leaves a
material ambiguity about behavior or authorization, ask the focused question needed to resolve it.
Follow the [shared questioning policy](../hl-workflow-governance/references/socratic-questioning.md)
when asking, and wait before taking a step that depends on the answer. Reuse settled decisions and
authorization. For frontend work, use an already confirmed design or sufficiently precise written
requirements. If a material design choice remains open, use the
[frontend design discussion](../hl-workflow-governance/references/frontend-page-design.md).

When the change fits Quick, set `scope_verdict: lightweight` and record the requested outcome,
the bounded change and what counts as passing. Add the actual checks, observed results and final
outcome as work proceeds. Add a transfer section only when there is a real handoff. Reuse relevant
preparation and evidence in that record. Quick records are process material and stay outside
default Wiki context, memory, indexes and MOC navigation.

Select checks based on the affected behavior and the configured verification policy. Use a repeatable
reproduction and regression check for a bug when available, or a repeatable targeted test, static
check or manual path suited to the change. Record the actual commands or steps, relevant environment,
and results, with log or screenshot references when needed. For a confirmed design, compare the
running page against the covered version, viewport and states. Run configured review and independent
verification when required, in the prescribed order. Apply broader configured checks when needed to
prove the outcome.

Keep insufficient or unsuccessful verification in `verification` or `blocked` and record the
specific result or blocker. After required verification passes, set `status: completed` and move the
record to `completed/`. Write terminal routing metadata before moving the file. Terminal records
take append-only corrections and evidence. Read older sections and any existing `Final State`
addendum as recorded, using the latest explicit correction when it supersedes earlier metadata.

## Deliver

If a lasting Wiki fact changed, record the fact and any candidate authority path in the same record.
For an accepted draft design, preserve its version and main design destination for the relevant
handoff, including on escalation. Run a user-authorized semantic Wiki merge through
`$hl-wiki-merge`; escalated requests use the Feature workflow's merge. A validation failure leaves
the staged evidence available for recovery.

Apply the
[Quick Change delivery commit checkpoint](../hl-workflow-governance/references/commit-boundaries.md)
after completion and report the revision or concrete blocker. Wiki merges, pushes, deletions and
heavy implementation retain their existing authorization boundaries.

Talk to the user in their language. Persist prose in `project.language.docs` when configured,
otherwise use the user's language. Keep IDs, keys, paths, status values and skill names in stable
ASCII form.
