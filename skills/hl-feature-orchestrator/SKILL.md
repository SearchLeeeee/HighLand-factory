---
name: hl-feature-orchestrator
description: Coordinate an authorized registered Leaf through worker implementation, independent review, separate verification and acceptance. The coordinator never implements.
---

# Feature Orchestrator

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

## Step 0 — Load factory context

For an automatic continuation, first apply the [goal decision](#goal) before repeating
entry work. Perform the startup checks once per target.

Use `factory_root` from the work repo's `.factory/local.yaml` to read the
[shared startup procedure](../../docs/skill-contract.md#3-skill-step-0-mandatory-preamble)
in that checkout. Require a passing doctor including the workspace validator. Read these project settings:

- the **owners table** — owner ids, titles, owned paths, profile paths. Owner selection and write-scope enforcement read from here, never from memory.
- the **commands table** — the only validation commands you may run or cite.
- `verification.baseline_evidence`, `verification.evidence_root`, `verification.isolated_env`.
- `workflow.review_required`, `workflow.verification_separate`, `workflow.merge_requires_authorization`.
- `repo.mode`, `repo.default_branch`, `repo.code_path`, `repo.code_external` — the code root and the branch a worktree merges back into.
- `security.forbidden_operations`, `security.sensitive_classes`.
- `packs.enabled` — whether to use the optional commit pack and whether remote verification or quality gates apply.

## Scope

Follow the [shared questioning policy](../hl-workflow-governance/references/socratic-questioning.md) for all user-facing questions.

Resolve a unique registered Leaf from the explicit task or authorized handoff. Ask only if ambiguous. A worker checks binding and applicable recording continuity. After discussion or profile generation, start only in a new session initiated by the user. In the originating session, follow the [handoff procedure](../hl-feature-discuss/SKILL.md#handoff-prompt) and stop.

The user's current explicit request to implement this Leaf satisfies the implementation check within scope, even if an earlier handoff or profile index recorded that request as outstanding at discussion time. Do not ask again because the session or phase changed. Preserve project rules, applicable grants, pauses, exclusions and pending decisions. Check any missing operation-specific permission separately.

The Feature's Code AI profiles live under its feature root:

```text
<feature_workspace>/initiatives/<initiative>/features/<feature>/code-ai/
```

The review gate is the fixed exception and is not discovered dynamically: `<code_ai>/review-agent.md`, resolved relative to `WORK_ROOT`. If it is not readable when review is required, stop and report that the review gate cannot run instead of substituting another review profile.

## Minimum Sufficient Verification

Apply `$hl-workflow-governance`'s minimum sufficient verification rules. Default to one identifiable
source target, applicable result/environment reuse, affected checks and risk-based sampling.
Independent judgement, actual acceptance, safety and authorization remain mandatory. Do not add
hash layers, freeze commits, clones, full reruns or proof-of-proof records without a concrete need;
repair gaps locally and stop at the stated delivery boundary. No extra mode or approval is needed.

## Goal

Before dispatching implementation, state one delivery objective and set the session Goal as described below.
Advance this Feature through implementation and documentation sync, fixed review,
separated verification, acceptance and closure to recorded `ready-to-merge / ready`
with a passing `factory gate workspace`, the delivery commit and, for worktree delivery,
the requested [local code merge](#local-code-merge). Include the [Ready notification, cleanup and report](#final-handoff) in the Goal. Keep that objective through retries and review.
Apply [resource cleanup](../hl-workflow-governance/references/resource-cleanup.md)
from first dispatch, including direct rework, reopened Leaves and standalone code merges.
Track each applicable flow. Require independent live rechecks and final validation
of the reported cleanup before Goal completion.

**Decide before ending the turn.** At the first obstacle, identify and record what can
still advance. Continue independent work and follow running jobs. If all remaining work
requires user input or external change, save the [resume point](../hl-workflow-governance/references/execution-preparation.md#resume-on-changed-conditions)
and give one handoff with progress, the gap and the event needed. Apply [Feature transitions](#lifecycle-transitions)
only under workspace rules and authority, independently of any host status. Report failed
writes and actual persisted state. Answer direct questions and act on new evidence.

**Check the host Goal before dispatch.** On Codex, call `get_goal`. Reuse a matching
active Goal. If the thread has no Goal or its Goal is complete, call `create_goal` with
the full objective when explicitly requested by the user, system or developer.
Honor an explicit standing user request in the active AGENTS.md instructions even
on direct entry. The user-sent [handoff prompt](../hl-feature-discuss/SKILL.md#handoff-prompt)
can also supply the request. Do not ask for confirmation. Respect current overrides.
Verify the returned status before dispatch. Never replace an
unfinished Goal or resume a paused or blocked one yourself.

If no explicit Goal request applies, the user opts out, the API is unavailable,
or creation fails, report the actual state and retain the main-thread objective.
For an active Goal, synchronize a blocked status at the first permitted turn.

- Codex requires the same impasse for at least three consecutive goal turns including
  the original turn, with no meaningful work possible. Set `blocked` as soon as eligible.
  Until then never claim or write that host status early or manufacture continuations.
- On unchanged automatic continuations, only check that the same obstacle persists from
  available context and perform any due status update. No probing, redispatch or reminders.
- Only the user or system can resume a host goal. Count again from the resumed turn.
  Pause only on explicit user request, report the returned status and stop. Mark complete
  only when the full objective is achieved and no required work remains.

## Worktree Mode (parallel development)

Apply the [branch rule](../hl-workflow-governance/SKILL.md#implementation-authority) even on direct entry.
Use the regular code root on `main` unless the user explicitly requested a dedicated worktree
for this Leaf. If an unrequested registered tree would redirect review, preserve it and resolve
the target mismatch before implementation. Only follow the steps below for a requested worktree.

1. Check the workbench `## Parallel development` section and the actual worktree registration. Before creating or reusing a worktree for implementation, apply [preflight](#preflight-gate) and recheck sibling activity and file and contract overlap. If parallel work is no longer safe, report the conflict and resolve the execution mode before proceeding.
2. Confirm the code root and its owning repository: for `repo.mode: mono` the code root is `repo.code_path` inside `WORK_ROOT` and the owning repository is `WORK_ROOT` itself; for `split` it is the resolved `repo.code_external` and that directory is its own repository. The worktree isolates the code the Feature changes; wiki and feature-workspace files stay in `WORK_ROOT`.
3. Use these paths, derived from the stable IDs and never hand-picked:

   ```text
   worktree path: <WORK_ROOT>/.factory/worktrees/<feature-id-lowercase>
   branch:        feature/<feature-id-lowercase>
   ```

   The worktree belongs to the repository that owns the code root, but its path always sits under `WORK_ROOT/.factory/worktrees/`, so one convention covers both repository modes.

4. For `mono`, the worktree path is inside the work repository, so prove it is ignored before creating it: `git -C <WORK_ROOT> check-ignore -v .factory/worktrees/<feature-id-lowercase>`. If it is not ignored, stop and tell the user to add `.factory/worktrees/` to `.gitignore`, then retry. A worktree must never be committed as a nested tree. For `split`, the path is outside the code repository, so only confirm it is not inside that repository.
5. Check `git -C <OWNING_REPO> worktree list --porcelain`. Reuse a dedicated worktree only when its repository, path, branch and recorded ownership match this Leaf. Stop and report mismatches, unexplained changes or competing use. Only for a new worktree with both path and branch free, run `git -C <OWNING_REPO> worktree add <WORK_ROOT>/.factory/worktrees/<feature-id-lowercase> -b feature/<feature-id-lowercase> <repo.default_branch>`. Never recreate a missing review target or force branch reuse.
6. Report the actual worktree path to every implementation subagent as its implementation root, and keep allowed and forbidden file scopes relative to it. Lifecycle manifests, evidence and the workspace gate stay in `WORK_ROOT`; report the worktree revision and relevant diff/new files alongside the corresponding manifest and evidence in `WORK_ROOT`.

### Local code merge

For a Leaf implemented in its dedicated worktree, dispatch the delivery worker after
`ready-to-merge / ready`, the passing workspace gate and the delivery commit.
Skip this step for non-worktree delivery.

1. Identify the accepted delivery commit from evidence. Check the local target (usually `main`)
   with `git -C <OWNING_REPO> merge-base --is-ancestor <accepted-commit> refs/heads/<repo.default_branch>`.
   On exit 0, report both revisions and skip the merge regardless of unrelated checkout changes.
   Retain any outstanding verification. Only exit 1 permits proceeding. Report other errors.
2. Check the explicit merge request against project restrictions, including
   `workflow.merge_requires_authorization`. Reuse the user's instruction to merge this Leaf
   from the submitted handoff. If missing, pause only the merge and report the gap.
3. Confirm the Feature tip matches the accepted commit and introduces only reviewed work.
   Locate and verify the checkout of `repo.default_branch`. Require both checkouts clean and idle.
   If the histories diverged, preflight without changing the target index or working tree using
   `git -C <OWNING_REPO> merge-tree --write-tree <target-commit> <accepted-commit>`.
   Proceed only on exit 0.
   On conflict or error, preserve both sides and report the diagnostic. Recheck both branches
   and tips for drift immediately before merging the accepted commit in the target checkout.
   Require exit 0 from the ancestry check after merging. Recheck affected behavior on divergence
   and report both branches and revisions.
4. On conflict, mismatch or failure, preserve the worktree and branch. Report the blocker.
   Once resolved, resume from the observed Git state without replaying the ready transition.

Keep blocked or abandoned worktrees intact. A local merge leaves the Leaf ready and
excludes push, Wiki authority changes and
[worktree cleanup](../hl-workflow-governance/references/worktree-lifecycle.md).

## Source Discovery

A discovery worker resolves the Leaf, owner map and relevant role entries from `code-ai/README.md`. Use project role definitions plus task deltas. Accept legacy profiles and plans; recover missing routing from applicable sources or report a blocking gap. Send only responsibility, scope, dependencies and unresolved risks to the coordinator.

## Preflight Gate

Before first implementation dispatch, or for changed conditions on resumption:

- Resolve the owning `feature.yaml`; reject Initiatives and non-Leaf containers.
- Require `code-ai-profiles / completed` for first entry, a passing Scope Gate, no blocking child and satisfied dependencies. Resume from the persisted phase without replaying earlier transitions.
- Confirm the owner ids used by the profiles exist in the profile owners table and assigned implementation paths and contracts are independent. Owner IDs identify responsibility, not exclusion: sharing an owner ID alone does not require sequential work. Independent worktrees may modify independent implementation paths and contracts; coordinate shared work-root files and Git merge/index operations as necessary.
- Treat `wave` as a scheduling hint only; real parallelism requires satisfied dependencies and non-overlapping implementation file and contract scope, and it is not capped by a configured number.
- Assign one existing worker to prepare and clean up. Before expensive work, have them
  [check acceptance feasibility](../hl-workflow-governance/references/execution-preparation.md#check-acceptance-feasibility)
  against the actual sample, running version, required client and triggering action. Use the
  smallest permitted probe. Prefer a compatible native client and synthetic endpoint for
  preparation. Require a particular desktop application, GUI setup or client brand only
  when the criterion specifies it. HTTP replay cannot establish native-client acceptance.
- For direct requests and legacy handoffs too,
  [group foreseeable permission questions](../hl-workflow-governance/references/execution-preparation.md#group-foreseeable-permission-questions)
  through acceptance. Workers send gaps to the coordinator for one itemized request. Reuse
  valid grants, revisit only new or changed needs and continue independent work.
- Reuse suitable tools, entry points and healthy resources with known ownership. Keep reusable
  harnesses in project tests or operator tools and private material inside its security boundary.
  Safe preparation can overlap implementation and review. Review requires stable sources,
  and final acceptance waits for review to pass.

At each handoff use the [delta and remaining work](../hl-workflow-governance/references/execution-preparation.md#hand-off-the-delta-and-remaining-work).
The coordinator must judge evidence scope and continuity. If a source changes, apply the shared
[source change rules](../hl-workflow-governance/references/execution-preparation.md#evidence-source-changes).
A recreated scenario alone cannot establish continuity.

## Main Agent Responsibilities

- Approve scope, dispatch qualified owners with non-overlapping writes and judge cross-owner contracts. Assign a worker for all documentation, integration, commands and state writes.
- Inspect decisive evidence via targeted read-only excerpts. Request independent review and separate verification before accepting delivery. Report actual state and risks.

Do not delegate final acceptance. Subagents produce owner work; the main agent decides whether it is integrated and acceptable.

## Feature Implementation Plan

For bounded single-owner work approve a short assignment in the existing task record. For cross-owner, contract, migration, schema, state or security changes dispatch a worker to persist one shared `code-ai/implementation-plan.md` using `<code_ai>/implementation-plan-template.md`. The owner investigates missing evidence. Reuse existing surveys; request proposals only for unresolved dependencies.

The plan must express the approved scope, owner/file boundaries, ordered work items, dependencies, expected results, verification/acceptance links and applicable risks or stop conditions. For parallel work, dependencies must be satisfied and both file and contract scopes must be non-overlapping. Put integration and verification checkpoints in the sequence; the main agent remains responsible for integration.

For frontend page items, give the owner the criterion that identifies the approved Penpot boards or export. Inspect that design before editing and reproduce its covered states following the [frontend page design rules](../hl-workflow-governance/references/frontend-page-design.md). Where there is no agreed mockup, implement from the existing domain document.

No implementation worker may edit files until the main agent has consolidated and approved the plan and assigned that worker a specific plan item. The approval is an orchestration gate, not an additional user-approval requirement. Escalate only when a product decision or authorization is needed, or when the plan would materially change scope, contract, security or ownership.

Treat the plan as the current execution authority, not a second lifecycle state. When a failed assumption or material change affects scope, files, dependencies, contract, tests or acceptance, stop the affected work, update the same plan, and approve the revised portion before continuing. Preserve unaffected plan items. Do not create per-worker copies.

The plan and role handoffs refer to acceptance criteria by ID and relative link to the owning implementation document. When an acceptance criterion changes with the required authorization, keep the ID or assign one if the active criterion has none. Update the decision in the workbench and the criterion in its owning document, then synchronize the affected plan, profiles, test selectors or assertions, and evidence mapping. Mark superseded wording and prior outcomes with their applicable revision in the existing revision history or evidence. Before resuming or closing the affected item, verify that its current instructions and test verdict use the same criterion and repeat only affected checks.

Verify each step in place. Review and verification use the same approved plan and applicable
source changes per repository to check scope, dependencies, integration and acceptance.
Reassess conclusions affected by material changes. A separate snapshot or pre-review commit
is optional unless required by the contract.

## Context Discipline

Follow [implementation authority](../hl-workflow-governance/SKILL.md#implementation-authority). Keep raw artifacts out of the main thread. A summary points to evidence, never substitutes for it. Review a precise excerpt or ask an independent agent to resolve disputes.

## Owner Selection

Use this order of authority:

1. An explicit user instruction naming a specific owner or profile.
2. Routing guidance in the feature `code-ai/README.md` when present and current.
3. The discovered profile's own content.
4. The owners table in `workflow-profile.md`, then the authority map and current decisions.

When an existing Code AI profile library under `<code_ai>/` contains a profile for the owner, reference it (`<code_ai>/<owner>-agent.md`) instead of restating its boundaries.

Do not select the reviewer from the feature worker set. Review always uses the fixed review profile.

If a task crosses owner boundaries, document or confirm the shared contract first, then dispatch in a safe order. Prefer one primary owner at a time unless files and contracts are clearly independent.

## Planning Dispatch Protocol

Send one [complete assignment](../hl-workflow-governance/SKILL.md#implementation-authority)
per independent scope. Keep proposals read-only until approval. Assign required plan writes
to a worker. Let a qualified owner carry implementation through checks, repairs, documentation
and evidence without per-step acknowledgements. Keep review and verification independent.
Each lifecycle boundary still requires its own decision.

## Monitoring and Stall Handling

Use completion signals at planned milestones, integration points and high-risk changes.
Handle material deviations immediately. Check existing messages, outputs and evidence first.
Only when an expected result is overdue with no visible progress, ask once for the last
completed step, blocker and next action. Never interrupt visible progress for status alone.

[Diagnose waiting or failure](../hl-workflow-governance/references/execution-preparation.md#diagnose-waiting-instead-of-repeating-work)
before retrying. Resolve uncertain writes by original receipt or persisted state first.
Use the [goal decision](#goal) when a prerequisite is missing. Keep capable owners while
the preparer resolves resource gaps. Replace only inactive, repeatedly off-scope or still
blocked workers after targeted repair or clarification. Stop prior writes and transfer
ownership explicitly, with approved scope, blockers and usable output. Never allow concurrent
writes to overlapping files. Replan only affected work.

## Documentation and Contract Gate

Documentation precedes contract changes. Before any change to an API, schema, runtime protocol, state model, checkpoint behaviour, permission, safety boundary, plugin contract, file authority or cross-owner workflow:

1. Identify the authoritative wiki document.
2. Update or draft the decision, ADR, open question or contract document first.
3. Only then allow implementation against the updated documented contract.
4. If the decision is not clear enough to document, ask the user or record an open question instead of guessing.

The main agent owns this gate even when a subagent writes the draft.

## Review Gate

Use the [independent review receipt](../hl-feature-workspace/SKILL.md#independent-review-receipt) for governed Leaves. Dispatch the first review through handoff. Rework, resumption and legacy in-flight review require an executor to reopen review in-progress via transition. Reopening acceptance rotates the round, clears prior acceptance and requires renewed review of affected changes. Never rewrite completed historical acceptance.

The independent reviewer runs `review-source --feature FILE` before inspection. Review and verify the actual Feature worktree selected automatically under `.factory/worktrees/<feature-id-lowercase>` (tree root for split, `repo.code_path` inside it for mono). The digest binds its identity. Use the regular code root only without a Feature worktree. Stop on a mismatched or missing expected tree. Never merge to prepare review. Require the current `review_round`, source digest, distinct declared identities, explicit PASS and substantive findings in the same local review report. A stale receipt blocks advancement even if unaffected findings remain reusable. Reinspect the changed scope before renewing it. The coordinator checks actual independence and the decisive evidence. The optional strict snapshot below cannot replace this protocol.

For any code or behaviour change, run the [fixed review gate](#scope) before claiming completion.
Give the reviewer the affected owners and files, owner-specific focus, contract, API, schema,
runtime, state and security implications, prior validation and remaining risks.

Before review, identify the implementation and the design or acceptance sources needed to judge
the change. An existing commit normally identifies committed content sufficiently. Uncommitted
work may be reviewed using HEAD plus the relevant diff and new-file contents; retain the patch or
new-file content necessary to reconstruct that target when no commit identifies it. Keep those
sources stable during review. Missing source that prevents a reliable judgement blocks that part.

Cover the agreed scope on first review. Consolidate findings from each round and flag urgent
blockers immediately. For a recurring defect, identify the violated rule and minimal counterexample,
then have the owner add a targeted regression check and fix the cause. Never cap review rounds
to force a pass.

Before accepting the verdict check for changes to sources, contract or acceptance conditions.
Re-review fixes, counterexamples and affected dependencies. Expand when impact crosses the prior
boundary or is uncertain, especially for permissions, shared contracts, state or persistence.
Unrelated edits preserve applicable conclusions but never waive a required current receipt.

The existing `scripts/review_snapshot.py` is an optional strict receipt tool for a concrete need to
bind exact committed file bytes. It still captures SHA-256 and rejects changes to its captured HEAD
or files; old receipts keep that meaning. Use it only for the necessary file set, keep its report
and receipt outside that set, and run its `verify` before relying on the strict receipt. Do not
require it for routine review, expand it to the whole repository, or create a clone/commit merely
to satisfy the helper. If that strict receipt becomes stale, determine the affected content and
renew only the needed evidence; do not discard unrelated valid conclusions.

When `packs.enabled` in `.factory/factory.yaml` contains `quality-gates`, the review input package must also include the quality evidence files under `packs.quality-gates.evidence_dir` (`quality-*.md`). When the pack is not enabled, the core review gate runs unchanged; never require the user to install the pack first.

Blocker findings must be fixed and re-reviewed. High-severity findings should be fixed and re-reviewed unless the user explicitly accepts the risk. Warnings and nits are surfaced in the final report.

## Acceptance and Verification Separation

When `workflow.verification_separate` is on, verification runs in a session separate from implementation, and the implementer never accepts its own work. Use `verification.isolated_env` for required isolation. Reuse suitable runtimes, dependencies and caches; isolate state, data and processes where needed. Role separation alone does not require another clone or a rebuilt environment. The verifier independently judges whether existing results apply and executes the missing or affected checks, rather than adopting the implementer's self-assessment. When separation is off, record that limitation; do not describe a self-check as independent verification.

Apply the evidence mode agreed at [preflight](#preflight-gate). Return unsupported API or contract conflicts to the workbench, pause affected work and apply the [goal decision](#goal). For visual or interaction criteria, require persistent evidence tied to the tested revision, route/state and viewport. Record why visual evidence is not applicable when the Feature has no visual/interaction impact.

For a design-backed criterion, review and verification compare the rendered page and observed interactions with the same approved Penpot version or export. Record the comparison in the existing criterion evidence. If a draft changed, carry its accepted version, covered states and main design destination into the merge handoff.

Record each criterion as pass, fail, blocked or not verified under `verification.evidence_root`.
Compare applicable `verification.baseline_evidence`. For reuse, state the claim proven and
check relevant version, dependencies, configuration, permissions, inputs, object and state.
Recheck changed or unproven paths. Preserve explicit evidence requirements and safety boundaries.

Git merge, `ready-to-merge / ready`, and long-term wiki authority merge are three separate operations. A git merge requires an explicit request; only `$hl-wiki-merge` changes long-term wiki authority.

## Lifecycle Transitions

Update the owning `feature.yaml` only through the state machine, never by hand-editing `phase`/`state`:

Dispatch a lifecycle worker for each approved boundary. Prefer `feature_workspace.py handoff --registry R --feature F --to TARGET --expected-phase P --expected-state S --expected-digest SHA256` using the digest from the approved summary for implementation, review, acceptance and ready-to-merge. Use registered transition for blockers, recovery or older bindings. Never advance without relevant evidence or a successful post-write check.

| Boundary | Phase | State |
| --- | --- | --- |
| Orchestration starts | `implementation` | `in-progress` |
| All approved owner implementation and validation complete | `implementation` | `completed` |
| Fixed review starts | `review` | `in-progress` |
| Review passes after required fixes and re-review | `review` | `completed` |
| Independent acceptance starts | `acceptance` | `in-progress` |
| All acceptance criteria pass and the handoff package is complete | `acceptance` | `completed` |
| Closure gate passes and the Feature is ready to merge | `ready-to-merge` | `ready` |

The final transition is mandatory. Do not leave a successfully implemented and accepted Feature at `code-ai-profiles / completed`, `implementation / completed` or `review / completed`.

At every transition:

1. Preserve all existing required `context_refs`.
2. Add formal references to new implementation, review, verification and acceptance evidence.
3. Set `next_action` to the next workflow skill and a concrete instruction.
4. Require a successful post-write workspace check. Reuse an equivalent receipt from handoff for identical inputs; otherwise the worker runs the workspace gate.
5. If it fails, repair the manifest before continuing; never report a transition as successful from prose alone.

If implementation, review or acceptance is incomplete, failed or not verified, keep the truthful current phase with `in-progress`. Use `blocked` only under the workspace rules. Never mark `acceptance / completed` while any required acceptance item is failing, blocked or unverified.

On interruption or uncertain write, have the worker inspect the persisted
`summary --registry R --feature-id ID` and reconcile the last receipt before any retry.
Never replay a completed transition. Apply the [goal decision](#goal) separately.

For explicitly authorized correction of an unmerged ready Leaf, follow
[the workspace reopen procedure](../hl-feature-workspace/SKILL.md#correcting-a-ready-leaf)
before edits. Check the persisted implementation state and use normal handoffs with
fresh review and separate acceptance. Preserve the prior reports.

## Final Handoff

The visible handoff is the last step, not a substitute for lifecycle maintenance:

Assemble the acceptance checklist, reproducible steps and remaining-risk section before recording
acceptance completion under **Lifecycle Transitions**. Capture any verified observation that
would change a future task's actions in the owning task root under the
[Wiki memory rules](../hl-workflow-governance/references/wiki-memory.md#capture-at-work-time).

1. Immediately after the recorded ready transition and its passing workspace gate, send a
   separate user-visible update that the Leaf is `ready-to-merge / ready`. Continue without
   waiting for a reply. Do not imply that a commit, merge or cleanup has finished.
2. Then dispatch the cleanup owner to reconcile the inventory and reclaim safe
   temporary files and idle task resources under the shared procedure.
3. Apply the [Leaf delivery commit checkpoint](../hl-workflow-governance/references/commit-boundaries.md)
   and complete the requested [local code merge](#local-code-merge) before reporting worktree
   delivery. Recheck deferred items after their last use. Separately reclaim eligible worktrees
   and branches only under [worktree cleanup](../hl-workflow-governance/references/worktree-lifecycle.md).
   A delivery blocker does not prevent independent cleanup.
4. After the last delivery operation, require the independent recheck and
   [validate, report and close](../hl-workflow-governance/references/resource-cleanup.md#validate-report-and-close)
   for all applicable flows. Include the revision or commit blocker, any outstanding
   merge and other unmet requirements in the report. Keep the Goal open on any gap.

## Acceptance Checklist

Keep one criterion-to-evidence mapping. Link the owning requirement and actual outcome; show unmet criteria and limitations explicitly.

## Reproducible Acceptance Steps

Keep reproduction details with the evidence. Return the entry point and decisive observations.

## Final Response Order

State status, user-visible outcome, decisive results, remaining risks and any authorized next step. Keep the summary short unless detail is requested.
