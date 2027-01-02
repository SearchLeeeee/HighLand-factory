---
name: hl-initiative-merge
description: Use when an Initiative's active Leaf Features are all ready. Runs the governed cross-Feature integration acceptance in one immutable evidence root, registers the result, then hands off to an authorized semantic wiki merge.
---

# Initiative Integration And Merge

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

On an initialized work repo run `factory resolve --work <WORK_ROOT> --json`, read `<wiki>/README.md` first, then the current responsibility’s page in `<role_memory>/` if present. Use the returned paths and follow `<FACTORY_ROOT>/skills/hl-workflow-governance/references/wiki-memory.md` for role routing and task experience.

## Decision guidance

Use the shared decision policy in `skills/hl-workflow-governance/references/socratic-questioning.md`. Ask only about consequential unresolved choices.

Use this skill once the active Leaves are ready. It owns Initiative integration evidence and the
handoff of an authorized merge scope to `$hl-wiki-merge`.
Start the [resource cleanup procedure](../hl-workflow-governance/references/resource-cleanup.md)
before provisioning. Cover integration even when no merge follows. Track rework and
authorized merges separately under the same objective.

Read before acting: `<feature_workspace>/README.md` and
`schema/feature-workspace-schema.md`; `$hl-feature-workspace`; `$hl-workflow-governance` with its
`references/entry-point.md`; `$hl-wiki-merge`; the Initiative manifest, every active Feature
manifest, their required `context_refs`, and any existing integration handoff.

On a fresh continuation, resolve the registered Initiative and use the read-only
recording lookup in `hl-feature-progress/SKILL.md` with that Initiative ID. Seal its
enrollment at final Initiative workflow closure.

The lifecycle state machine is the only authority for lifecycle changes. Use
`feature_workspace.py`; never hand-edit `phase`, `state`, acceptance, closure or
`integration_testing` fields.

## Step 0 — Load factory context

1. Read `<work>/.factory/local.yaml`. If missing or unreadable, stop and tell the user to run
   `$hl-factory-init` (or `factory init`); never guess a path or interpreter.
2. Resolve `FACTORY_ROOT` (`factory_root`), `PYTHON` (`python`), and `WORK_ROOT` (the git
   top-level, or the directory containing `.factory/`).
3. Read `<workflow_profile>` under `WORK_ROOT`. It defines language, layout,
   owners, commands, verification evidence root, gate switches and security boundaries. If it is
   missing or unreadable, stop and tell the user to run `$hl-factory-doctor`.
4. Run gates through the engine, not by composing paths:
   `factory gate workspace --work <WORK_ROOT>` and `factory gate wiki --work <WORK_ROOT>`.
5. Take the evidence root, integration-required switch, verification-separate switch and merge
   authorization policy from the profile / `.factory/factory.yaml`. Never assume them.
6. If the profile or config contradicts the request, route to `$hl-workflow-governance` instead of
   improvising.

Fail closed: missing config, missing profile, a failing gate, or an unresolved language policy
stops the skill with one concrete repair instruction.

For nested skills within the same session, reuse already loaded context and applicable successful
doctor/gate results. Re-run after relevant configuration, source or lifecycle changes; skill entry
alone does not invalidate them. This does not replace independent judgement or any required gate.

## Fixed Boundary

Keep these states separate and never report one as another:

1. **Feature acceptance** — one Leaf Feature's implementation, review, verification and closure.
2. **Initiative integration acceptance** — one immutable cross-Feature run proving the dependency
   chain, shared contracts, negative paths, safety boundaries and required user-visible behaviour.
3. **Wiki merge** — a semantic authority switch performed only after Initiative merge readiness,
   the required authorization, affected-MOC updates and the full long-term wiki validator.

A passing Feature is not an Initiative integration pass. An integration pass is not a wiki merge.

## Phase A: Intake And Freeze

Use Step 0's workspace gate and the current manifests to inspect Leaf readiness and the
Initiative integration result.

For a recorded PASS, compare the evidence against the actual current sources, build, criteria,
dependency scope and required execution conditions. When it still covers the merge scope and
`initiative-merge-ready` passes, continue at Phase D. For a partially closed batch, route
resumption to the Wiki closure gate with the existing evidence and scope. Return changed or
uncovered integration inputs to this phase before proceeding.

Once the active Leaves pass their readiness checks, create the integration handoff only if it is
missing. Reuse the existing handoff and preserve earlier evidence and receipts on repair or retry.

```bash
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py initiative-integration-handoff --registry <registry> --initiative <Ixxx> --output <initiative-dir>/integration-testing/integration-test-handoff.md
```

Identify the required criteria and sources before testing. Apply `$hl-workflow-governance`'s
minimum sufficient verification rules; preserve required cross-Feature execution and safety checks,
without repeating unrelated Leaf checks, provisioning or evidence certification. No new mode or
approval process is needed.

- Capture the registry/manifest revision or working-tree identity, the build identity, the runtime
  configuration identity, the state-store identity, and external-dependency session identity where
  applicable.
- Define the acceptance matrix before executing anything. Each row names the user trigger, the
  path actually exercised, the expected durable result, the evidence artefact, and whether it
  blocks PASS.
- Derive rows from the confirmed acceptance contract, preserving any same-object, same-artifact,
  same-session or continuous-sequence condition across rows. Check those links before permitting
  historical evidence reuse. Separate successful capability runs cannot replace an explicitly
  required connected execution; keep the unsatisfied link unverified or blocked unless an
  authorized re-scope changes the original contract.
- At intake, reconcile the handoff's critical conditions, actual evidence scope and continuation
  entries with the current contracts. Missing original state is a gap, not permission to silently
  substitute a newly seeded scenario. On a source change, record the reason, old/new provenance,
  retained/lost continuity and affected rows in the existing plan/handoff and result mapping.
  Preserve unaffected results and judge the replacement against the original criterion. Apply
  `execution-preparation.md` under the governance references; routine source changes within scope
  add no user approval, while actual criterion/permission changes keep their existing boundary.
- Classify every criterion as required for PASS, optional diagnostic, or unavailable external
  observation. Do not silently change a required criterion after a failure.
- A material re-scope of one criterion is a formal decision: the owner authorizes it, the
  authorization is quoted in the frozen run identity, the withdrawn wording is named, the row is
  marked `RE-SCOPED` with the new wording, and the result is reported as a pass of the new wording
  only. Never present a re-scoped row as a pass of the original criterion, and never let one
  decision relax its neighbours — unmentioned rows keep their wording or become `BLOCKED`.
- Revising a Feature's acceptance contract needs authorization covering that change; reuse an
  existing authorization when it already covers it. Update the Feature's testing or acceptance documents with a dated note naming the authorization and the
  disproving run, keep the original verdict visible and mark the row `REVISED`, and leave the
  lifecycle YAML alone. The earlier acceptance evidence is stale against the revised criterion and
  the revised row stays unverified until something re-executes it on the new contract.
- Define baseline semantics once. When a clean-state run is required, record the pre-run state,
  preserve only explicitly required configuration, establish and verify the clean baseline once,
  and do not repeat destructive resets inside the same run. A reset invalidates prior evidence; it
  does not repair it.
- After a fix or evidence gap, preserve prior observations and identify the changed source and
  affected rows. Re-execute those rows and any dependent cross-Feature path. Unchanged rows remain
  usable when their relevant source, runtime, fixtures and criterion conditions are still
  applicable; record their provenance rather than re-stamping them as newly executed. Broaden the
  run if real compatibility impact cannot be bounded. Rows explicitly requiring the same artifact,
  session or clean-state sequence must still satisfy that requirement together.
- Give the integration result its own run record, distinct from Leaf evidence. Reference applicable
  Leaf results where useful, but execute the required cross-Feature path; Leaf success alone cannot
  replace it. Do not overwrite failure facts. Note non-semantic corrections without recreating a run.
- Inspect the decisive artifacts and inherited claims needed for the current decision. Use targeted
  sampling or checks where the actual risk needs them; do not re-prove every unchanged source claim
  or hash the whole repository merely because it came from another agent or phase.
- Keep one criteria-to-result mapping, command exits and sufficient runtime/source identity in the
  normal evidence record. Use the smallest directory layout needed; no mandatory hash manifests,
  duplicate indexes, per-Feature directories or full log checksums. Keep raw logs separate from
  output directories test tools may clear. Layout guidance: `references/evidence-root-layout.md`.
- Record which observations are current-run evidence, historical capability evidence,
  replay/idempotency evidence, or diagnostic evidence. Only the categories the matrix allows may
  satisfy a criterion.

If a required Feature is not ready, required context is missing, or the handoff cannot be
generated, stop as blocked and report the exact gate. Do not begin exploratory acceptance.

## Phase B: One Integration Run

Execute only the matrix rows, and use the real user-facing or operator-facing path whenever a
criterion names one.

Evidence substitution rules:

- A lower-layer replay may diagnose a failure, but cannot prove a higher-layer entry path, user
  action, end-to-end persistence, or presentation criterion.
- A unit, contract or component test may support a shared contract, but cannot prove cross-Feature
  runtime behaviour.
- Reuse a prior result only after checking that the source, runtime, fixtures and criterion
  conditions relevant to the row remain applicable, and record the original execution provenance.
  Unrelated commits or evidence-only changes do not invalidate it. Cross-Feature runtime criteria
  still need actual cross-Feature evidence. When a comparison explicitly requires the same artifact,
  runtime or session, a mismatch invalidates that comparison; repair the affected rows rather than
  automatically repeating the entire matrix.
- When a required row cannot be executed inside the stated safety boundary, record `BLOCKED` with
  its smallest prerequisite and continue with the independent rows. Do not substitute a nearby
  environment (another port, a developer entry point, a mocked layer) for the named surface and call
  it a pass. A substitute run may be recorded as an explicitly optional diagnostic and can never
  flip a required row.
- A replay, retry or idempotency case proves replay behaviour only. It cannot prove first-run
  behaviour or clean-state ingestion.
- A state-store row, API response, log or internal projection is not presentation evidence.
  Required visual or interaction evidence must come from the required surface, be persisted, and be
  bound to the same run identity with viewport, route, timestamp and relevant state metadata.
- When a criterion spans layers, bind the evidence across layers with a correlation or run
  identifier. Never infer the missing layer from a neighbouring artefact.
- External dependencies must retain source, request scope, completion signal, session identity and
  error or degraded state. A healthy connection returning an empty, partial, stale or unknown-scope
  response is not proof of a complete empty result.
- If an external dependency is required by the criterion and its scope or completeness is unknown,
  the criterion fails or stays blocked. Do not change the product claim after the observation to
  obtain PASS.
- If the product contract explicitly permits degraded external state, record the
  implementation-path result and the external limitation as separate statuses instead of one
  unqualified PASS.
- Never perform irreversible or production-impacting actions unless the matrix explicitly
  authorizes them and the applicable safety policy permits them.

Use delegation for bounded evidence collection only. A delegated agent may inventory, run disjoint
tests, or draft evidence; it may not decide lifecycle state, register integration PASS, authorize a
merge, switch authority, or close the goal. The main session inspects material outputs and makes the
final gate decision.

Delegate bounded collection when it reduces coordination cost. Keep lifecycle and final acceptance
judgement in the main session; do not create additional workers or reports merely to repeat a
successful check. Reuse suitable runtime/dependency environments and caches. Prepare missing
prerequisites once in the role best placed to do it, rather than rebuilding the environment for
every worker.

Apply `<FACTORY_ROOT>/skills/hl-workflow-governance/references/execution-preparation.md`: assign
preparation/cleanup ownership, check cheap prerequisites before expensive execution and carry
known working entry points with their reuse conditions in the existing handoff. Reuse applicable
survey and preparation results; do not make each collector rediscover them. Safe independent
preparation may overlap, but no shared-state mutation may break the matrix's baseline or required
continuous sequence. A prepared runtime is not an integration PASS.

Disjoint file scopes are not enough when children share one host: they collide on runtime resources.
Partition ports, state-store paths, service names and log directories explicitly in each brief —
otherwise one child's cleanup tears down a sibling's service, and two children initialising the same
store contradict each other's evidence.

Treat a child's conclusion as a report to judge, not automatic authority. Read the relevant diff,
findings and decisive evidence, and use targeted sampling or reruns where a concrete risk warrants
it. Do not mechanically duplicate all checks, hashes or counts performed independently. Give each
child the relevant criterion text and map its actual results back to those criteria; do not infer
coverage from ids or totals alone. Final acceptance and lifecycle decisions remain in the main
session.

An interrupted child may leave its resources running or may already have completed cleanup.
Inspect the processes and temporary resources it actually owned before reusing them or reporting
cleanup. Stop only confirmed owned resources within the task's authorization; do not sweep or
modify unrelated host services. Inspect partial artifacts before re-dispatching and preserve valid
results rather than assuming nothing completed.

When delegated work moves a real secret out of the codebase (account id, token, key, credential),
require synthetic values in every fixture, comment and docstring, then grep the whole tree for the
real value and require zero hits before accepting. An agent asked to fix a leak will readily paste
the leaked value into a fixture as its expected constant, which converts a runtime leak into a
permanent one in history. Redaction is a multi-surface property, not a patch to one return value:
check every logging path and every passthrough structure, and re-grep the raw value before claiming
the evidence is sanitised.

## Pre-Flight And Verification Techniques

Classify environment blockers before freezing the matrix — port ownership, privilege escalation,
log readability, deployment-root existence — because a handful of read-only checks decides several
rows at once; a later blocker affects the rows that depend on it, not automatically the whole run.

Concrete recipes live in `references/preflight-and-verification.md`: dependency extras, proving a
failure is pre-existing, verifying a fix outside the frozen clone, mode-only version-control fixes,
harness availability before promising regeneration, line-ending churn from delegated edits,
read-only release trees, and cross-platform path casing.

When acceptance needs a real external client, check an existing compatible native client and its
required tools early; use the smallest permitted read-only discovery check. No particular GUI,
application or client brand is mandatory. Reuse maintained, sanitized synthetic harness entry
points from the project rather than rewriting one-off setup for each role. Keep reusable harness
code separate from sensitive configuration, runtime data and raw logs; preserve state isolation
and the original acceptance surface.

## Workflow Anti-Patterns

Before declaring PASS, check for these failure modes:

- Layer substitution: a lower-layer result reported as proof of a higher-layer workflow.
- Evidence borrowing: old, unrelated or differently configured evidence filling a current-run gap.
- Replay confusion: retry, duplicate or idempotency evidence reported as first-run evidence.
- Moving baseline: state reset, partially restored or changed until the result looks favourable.
- Unknown-state laundering: an external dependency's unknown scope, incomplete response or degraded
  status rewritten as success.
- Unbound visuals: screenshots or visual checks not tied to the tested build, state, route, viewport
  or run.
- Gate collapse: implementation acceptance, integration PASS, merge authorization, validator PASS
  and lifecycle closure reported as one action.
- Handoff loop: each subtask emits a new handoff while the same goal continues, creating
  contradictory intermediate "finished" states.

If any anti-pattern is present, keep the affected criterion failed or blocked, explain the evidence
gap, and continue only with a bounded repair or a fresh invalidated run.

## Goal And Handoff Discipline

Maintain one continuous goal: complete the current Initiative integration and, if authorized, merge
it. Subagent completion is an internal event, not a user-facing handoff.
Require independent live cleanup verification and both record checks for every
applicable flow before Goal completion. The required user-visible cleanup update
is progress within this goal and precedes the single final handoff.

- Do not emit a next-session handoff after every subtask, partial result, retry or diagnostic.
- Do not declare the goal handed off and then continue executing it under the same goal.
- Summarise subagent results into the current acceptance matrix and continue without changing goal
  state.
- Emit one final handoff only when the workflow is complete, blocked, or needs a real user decision
  or authorization.
- Update the existing goal state once when new evidence changes the status; do not create a second
  goal or repeat a completed handoff.
- When waiting on agents, report meaningful changes only; do not narrate unchanged polling.
- A user decision is needed only for a material scope or criterion choice, or explicit merge
  authorization. Tooling retries and ordinary test failures are handled inside the current goal.

## Phase C: Register The Integration Result

After every required matrix row passes, inspect the evidence root and run:

```bash
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py initiative-integration-result --registry <registry> --initiative <Ixxx> --evidence <initiative-relative-evidence-file>
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py initiative-merge-ready --registry <registry> --initiative <Ixxx>
```

The evidence file must exist inside the Initiative directory, be immutable for this run, and
include:

- run identity and exact environment;
- the Feature and dependency chain covered;
- the acceptance matrix with per-row pass, fail or blocked status;
- exact commands and timestamps;
- cross-Feature contract assertions;
- negative-path and safety/redaction results;
- external source, scope, completion and completeness semantics where applicable;
- visual or interaction evidence references and viewport metadata where required;
- unresolved operational follow-ups that do not change the gate result.

If a required row is failed, blocked or unbound, do not register the result. Keep the Initiative
integration gate failed or blocked and preserve the evidence.

After registration and the passing merge-ready check, apply the
[Initiative integration commit checkpoint](../hl-workflow-governance/references/commit-boundaries.md).
Reconcile deferred Leaf commits in the affected code and Wiki repos under the same checkpoint
rules. Carry their revisions, or the remaining concrete blockers, into the Wiki handoff.

## Phase D: Authorized Wiki Merge

When `workflow.merge_requires_authorization` is true, present the concrete merge scope and
validation result and obtain explicit authorization for any scope that existing authorization
does not cover. Give `$hl-wiki-merge` the Initiative root, in-scope Leaf roots, applicable
aggregate gate result with its bound inputs, evidence and authorization. Include accepted UI
draft versions and their main Penpot destinations. Wiki owns batch preflight, per-Leaf checks,
canonical apply, validation and closure.

Never combine integration PASS registration, merge authorization, semantic content merge, validator
execution and lifecycle closure into one unreviewed action.

## Completion And Blocked Reports

After the last operation, [validate, report and close](../hl-workflow-governance/references/resource-cleanup.md#validate-report-and-close).
On blocked or failed runs reclaim idle resources, preserve evidence and carry forward
outstanding items. Integration PASS alone never closes the Goal.

The final report distinguishes:

- Feature gates: ready, or missing with the exact gate.
- Initiative integration: PASS, FAIL or BLOCKED, with one evidence root.
- Wiki merge: not started, in progress or completed, with the validator result.
- Code and Wiki revisions for the verified delivery, including any previously deferred Leaf
  work and the reason for each outstanding in-scope change.
- External operational follow-ups.
- The exact next action, only if one is genuinely required.

For a blocked run, preserve the goal as blocked and state the smallest prerequisite that would
allow resumption. Do not create a generic handoff while still performing the same work.

Give each prerequisite only the owner can clear as a recommendation, not a menu: the exact command
or action, why it beats the alternatives, and what the gate looks like if they skip it. Arrive at a
scope decision with a recommended choice and its trade-offs already weighed; a list of open options
hands the analysis back to the user, who asked for a decision. Say which residual risks the
recommendation accepts and record each accepted risk next to the relaxed criterion.

Never:

- treat a feasibility review as a substitute for integration acceptance;
- use old evidence to cover an unverified current criterion;
- use a lower-layer replay to claim a higher-layer path, or replay evidence to claim first-run
  behaviour;
- repeat baseline resets without invalidating and restarting the run;
- claim visual or interaction acceptance without persistent, run-bound evidence;
- reinterpret an external unknown, partial, stale or degraded result after the fact to obtain PASS;
- let an agent register PASS or authorize a merge;
- mark wiki authority switched before validator PASS;
- emit repeated handoffs while the same goal is still active.
