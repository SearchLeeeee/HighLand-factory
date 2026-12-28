---
name: hl-feature-orchestrator
description: Coordinate an authorized registered Leaf through worker implementation, independent review, separate verification and acceptance. The coordinator never implements.
---

# Feature Orchestrator

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

## Step 0 — Load factory context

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

Resolve a unique registered Leaf from the explicit task or authorized handoff. Ask only if ambiguous. A worker checks binding and applicable recording continuity. After discussion or profile generation, start only in a new session initiated by the user. In the originating session, follow the [handoff procedure](../hl-feature-discuss/SKILL.md#handoff-prompt) and stop. Verify implementation authority before dispatching implementation.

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

Entering this skill means entering the code implementation environment, so set one session goal before dispatching any implementation subagent. Use the platform's goal mechanism when it provides one; otherwise state the objective as the first main-thread statement and keep it there. A todo list or a subagent task list is not a substitute for the goal.

- The objective is to advance this Feature to `ready-to-merge / ready`: implementation and documentation sync, fixed review, separated verification and acceptance all pass, the closure gate is satisfied, and the `ready-to-merge / ready` transition is recorded with a passing `factory gate workspace`.
- Write the objective that way. Do not set it as "write the code" or "finish the subagent tasks"; those are means, not the completion boundary.
- Keep one continuous goal for the whole session. Subagent completions, partial results, retries, ordinary test failures and review iterations are internal events, not goal changes.
- Update the existing goal state once when new evidence changes the status. Do not create a second goal, do not repeat a completed handoff, and do not declare the goal handed off while continuing to execute it.
- Emit one final handoff only when the workflow is complete, blocked, or needs a real user decision or authorization.
- Never mark the goal complete before the `ready-to-merge / ready` transition is recorded and the workspace gate passes.

## Worktree Mode (parallel development)

`$hl-feature-discuss` may have recorded a `worktree` parallel development choice in the workbench. That decision belongs to the implementation session and never changes lifecycle values.

1. Read the workbench `## Parallel development` section. If it records `worktree`, re-verify before creating anything: the Feature is still a Leaf with `code-ai-profiles / completed`, its dependencies are satisfied, no sibling it was compared against now overlaps its implementation file or contract scope, and those sibling Features are still active. If any check fails, report the change and ask whether to continue sequentially instead.
2. Confirm the code root and its owning repository: for `repo.mode: mono` the code root is `repo.code_path` inside `WORK_ROOT` and the owning repository is `WORK_ROOT` itself; for `split` it is the resolved `repo.code_external` and that directory is its own repository. The worktree isolates the code the Feature changes; wiki and feature-workspace files stay in `WORK_ROOT`.
3. Use these paths, derived from the stable IDs and never hand-picked:

   ```text
   worktree path: <WORK_ROOT>/.factory/worktrees/<feature-id-lowercase>
   branch:        feature/<feature-id-lowercase>
   ```

   The worktree belongs to the repository that owns the code root, but its path always sits under `WORK_ROOT/.factory/worktrees/`, so one convention covers both repository modes.

4. For `mono`, the worktree path is inside the work repository, so prove it is ignored before creating it: `git -C <WORK_ROOT> check-ignore -v .factory/worktrees/<feature-id-lowercase>`. If it is not ignored, stop and tell the user to add `.factory/worktrees/` to `.gitignore`, then retry. A worktree must never be committed as a nested tree. For `split`, the path is outside the code repository, so only confirm it is not inside that repository.
5. Create it from the owning repository, based on the branch that will receive the merge: `git -C <OWNING_REPO> worktree add <WORK_ROOT>/.factory/worktrees/<feature-id-lowercase> -b feature/<feature-id-lowercase> <repo.default_branch>`. If the branch already exists, stop and report it; do not reuse or force-create branches.
6. Report the actual worktree path to every implementation subagent as its implementation root, and keep allowed and forbidden file scopes relative to it. Lifecycle manifests, evidence and the workspace gate stay in `WORK_ROOT`; report the worktree revision and relevant diff/new files alongside the corresponding manifest and evidence in `WORK_ROOT`.
7. A worktree merge back to `repo.default_branch` is a separate operation that is offered only after the Feature reaches `ready-to-merge / ready`. Before that point, do not propose it, do not merge, and do not delete the branch. When the Feature is ready, ask the user explicitly whether to merge the worktree back; perform it only with that authorization, and when `workflow.merge_requires_authorization` is true treat an absent answer as no. Report the branch, the target branch and the resulting commit, and leave removing the worktree and branch to an explicit follow-up under `$hl-workflow-governance`'s `references/worktree-lifecycle.md`; that follow-up never silently deletes unmerged work.
8. On a blocked or abandoned worktree path, keep the worktree and branch as they are and report them; never silently delete unmerged work. A code merge into `repo.default_branch`, the `ready-to-merge / ready` lifecycle state and the long-term wiki authority merge remain three separate operations.

## Source Discovery

A discovery worker resolves the Leaf, owner map and relevant role entries from `code-ai/README.md`. Use project role definitions plus task deltas. Accept legacy profiles and plans; recover missing routing from applicable sources or report a blocking gap. Send only responsibility, scope, dependencies and unresolved risks to the coordinator.

## Preflight Gate

Before dispatching:

- Resolve the owning `feature.yaml`; reject Initiatives and non-Leaf containers.
- Require phase `code-ai-profiles` completed, a passing Scope Gate, no blocking child, and satisfied dependencies.
- Confirm the owner ids used by the profiles exist in the profile owners table and assigned implementation paths and contracts are independent. Owner IDs identify responsibility, not exclusion: sharing an owner ID alone does not require sequential work. Independent worktrees may modify independent implementation paths and contracts; coordinate shared work-root files and Git merge/index operations as necessary.
- Treat `wave` as a scheduling hint only; real parallelism requires satisfied dependencies and non-overlapping implementation file and contract scope, and it is not capped by a configured number.
- Workers consult relevant authority and check current dependencies, not an exhaustive startup bundle.
- Check required external-client access early enough to resolve preparation before its acceptance
  step. Prefer an existing compatible native client and synthetic endpoint; verify tool discovery
  or the smallest permitted read-only operation. Do not require a particular desktop application,
  GUI setup or client brand, and do not present an HTTP replay as native-client acceptance.
- Reuse the project's existing toolchain, caches, maintained synthetic test entry points and a
  healthy runtime whose ownership and configuration are known. Prepare missing prerequisites
  once; keep required data/state/process isolation and independent review/verification roles.
  Stable reusable harness code belongs in the project's maintained tests or operator tools;
  sensitive configuration, data and raw logs remain within the configured security boundary.

Use `<FACTORY_ROOT>/skills/hl-workflow-governance/references/execution-preparation.md` for this
preparation and each role handoff. Assign one preparer and cleanup owner in the existing plan;
check the required tool, temporary path and client before expensive work, only when relevant.
Carry already working entry points and their reuse conditions forward instead of rediscovering
them per worker. Safe verification preparation may overlap implementation/review; formal review
waits for stable sources and final acceptance waits for the required review to pass.

At startup or resumption, including direct requests and legacy handoffs, have that preparer
[group foreseeable permission questions](../hl-workflow-governance/references/execution-preparation.md#group-foreseeable-permission-questions)
through acceptance. Reuse explicit grants only while applicable. Workers report gaps to the
coordinator, who sends one itemized request if needed and follows up only on new or changed
needs. Continue independent work while awaiting decisions.

At session or role handoff, apply the same reference's continuity rules: retain the critical
conditions in the coordinator's judgement, not just a reader's file list; pass actual evidence
scope, continuation references and unverified work. If a selected source is replaced or recreated,
record old/new provenance, lost/preserved continuity and affected rows in the existing plan and
acceptance evidence. Recheck only the affected claims; never label capability in a new scenario
as continuation of the original chain without the required evidence. No acknowledgement turn or
additional approval is required for a source change within the existing authorized scope.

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

Verify each implementation step in place. Do not require a separate report after every step when the same worker continues an approved assignment. Use concise explicit checkpoints at planned milestones, multi-agent integration points, high-risk changes or material deviations. Record evidence in the normal handoff; deviations needing a product, contract, security or scope decision return to the user.

Review and verification use the same current plan to check approved scope, dependencies, integration and acceptance. Identify the approved plan together with the relevant source changes for each affected repository. A material plan or source change invalidates only affected conclusions; administrative or presentation changes do not automatically restart review. A separate snapshot or pre-review commit is not required by default.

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

Send one assignment per independent scope. Include objective, owner, allowed and excluded paths, contract dependencies, acceptance IDs and evidence location. A proposal for missing input is read-only until approval. A designated worker records the approved plan when required. Only workers execute the changes. Reject scope creep, reassign fixes, and use separate review and verification contexts.

## Monitoring and Stall Handling

Check progress at declared checkpoints, after validation commands, when dependencies complete, and when the main thread resumes.

Check first by reading available artifacts, messages, diffs or declared outputs. Do not interrupt an agent that shows visible progress.

Prefer completion notifications or a bounded result-aware wait over repeated fixed sleeps. If
polling is necessary, follow the existing task and its last known phase; do not start duplicate
builds, installs or environments. Apply the shared preparation reference's stall diagnosis before
retrying a failed command. A resource blocker alone is not a reason to replace a capable worker.

If no progress is visible, ask for a short status:

```text
Status check: I see no recent artifact or handoff. Are you working, blocked, waiting for approval, or uncertain about scope? Reply with current state, last completed step, blocker if any, and next intended action.
```

For an environment or approval blocker, keep the capable worker and usable output while the
designated preparer resolves the missing prerequisite. Replace a worker only when it is inactive,
repeatedly off-scope or unable to proceed after targeted clarification or repair. Stop its active
work first, summarize the failure mode and pass the approved scope, blockers and usable partial
output to the replacement. Re-plan only the affected work before editing, rather than repeating
the entire survey and preparation.

Never let two agents edit overlapping files at once. On handoff, state clearly that the previous subagent is no longer the active owner.

## Documentation and Contract Gate

Documentation precedes contract changes. Before any change to an API, schema, runtime protocol, state model, checkpoint behaviour, permission, safety boundary, plugin contract, file authority or cross-owner workflow:

1. Identify the authoritative wiki document.
2. Update or draft the decision, ADR, open question or contract document first.
3. Only then allow implementation against the updated documented contract.
4. If the decision is not clear enough to document, ask the user or record an open question instead of guessing.

The main agent owns this gate even when a subagent writes the draft.

## Review Gate

Use the [independent review receipt](../hl-feature-workspace/SKILL.md#independent-review-receipt) for governed Leaves. Dispatch the first review through handoff. Rework, resumption and legacy in-flight review require an executor to reopen review in-progress via transition. Reopening acceptance rotates the round, clears prior acceptance and requires renewed review of affected changes. Never rewrite completed historical acceptance.

The independent reviewer runs `review-source --feature FILE` before inspection. Review and verify the actual Feature worktree selected automatically under `.factory/worktrees/<feature-id-lowercase>` (tree root for split, `repo.code_path` inside it for mono). The digest binds its identity. Use the regular code root only without a Feature worktree. Stop on a mismatched or missing expected tree. Never merge to prepare review; merge-back requires ready status and separate authorization. Require the current `review_round`, source digest, distinct declared identities, explicit PASS and substantive findings in the same local review report. A stale receipt blocks advancement even if unaffected findings remain reusable. Reinspect the changed scope before renewing it. The coordinator checks actual independence and the decisive evidence. The optional strict snapshot below cannot replace this protocol.

For any code or behaviour change, run the fixed review gate before claiming completion:

`<code_ai>/review-agent.md`

Resolve it relative to `WORK_ROOT`. Do not replace it with a discovered profile. If it is unreadable and `workflow.review_required` is on, stop and report that the gate cannot run.

Give the review subagent:

- Affected owners
- Changed files
- Contract, API, schema, runtime, state and security implications
- Owner-specific review focus
- Validation already run
- Remaining risk areas
- The source identity and file scope: Git revision plus relevant diff/new files when uncommitted

Before review, identify the implementation and the design or acceptance sources needed to judge
the change. An existing commit normally identifies committed content sufficiently. Uncommitted
work may be reviewed using HEAD plus the relevant diff and new-file contents; retain the patch or
new-file content necessary to reconstruct that target when no commit identifies it. Keep those
sources stable during review. Missing source that prevents a reliable judgement blocks that part.

Before accepting the verdict, check whether the reviewed sources, contract or acceptance conditions
changed. Re-review affected findings and files. Unrelated commits, lifecycle/evidence updates and
non-semantic edits do not invalidate unchanged conclusions. Broaden review when the actual impact
crosses the prior boundary or cannot be bounded, rather than automatically restarting every check.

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

Classify acceptance criteria before implementation. An externally dependent or unprovable item needs an approved evidence mode or a scope decision. Unsupported API or contract conflicts pause the affected work and return to the workbench; keep the goal active. For visual or interaction criteria, require persistent evidence tied to the tested revision, route/state and viewport. Record why visual evidence is not applicable when the Feature has no visual/interaction impact.

For a design-backed criterion, review and verification compare the rendered page and observed interactions with the same approved Penpot version or export. Record the comparison in the existing criterion evidence. If a draft changed, carry its accepted version, covered states and main design destination into the merge handoff.

Evidence lands under `verification.evidence_root`, applicable baseline evidence is compared against `verification.baseline_evidence`, and every criterion is recorded as pass, fail, blocked or not verified. Each criterion needs sufficient applicable evidence, not necessarily a new execution. Record the source and conditions of reused evidence; rerun only what changed or remains unproven. Explicit acceptance requirements and safety boundaries are not relaxed.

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

Keep the goal set on entry active through the whole sequence: only the recorded `ready-to-merge / ready` transition completes it. A blocked or paused Feature keeps the same goal with the truthful blocked status instead of a second goal.

## Final Handoff

The visible handoff is the last step, not a substitute for lifecycle maintenance:

Assemble the acceptance checklist, reproducible steps and remaining-risk section before recording
acceptance completion under **Lifecycle Transitions**. Capture any verified observation that
would change a future task's actions in the owning task root under the
[Wiki memory rules](../hl-workflow-governance/references/wiki-memory.md#capture-at-work-time).
After the ready transition and its passing workspace gate, apply the
[Leaf delivery commit checkpoint](../hl-workflow-governance/references/commit-boundaries.md)
and report the revision or concrete commit blocker. If a required criterion, transition or gate
is outstanding, report the handoff as incomplete or blocked.

## Acceptance Checklist

Keep one criterion-to-evidence mapping. Link the owning requirement and actual outcome; show unmet criteria and limitations explicitly.

## Reproducible Acceptance Steps

Keep reproduction details with the evidence. Return the entry point and decisive observations.

## Final Response Order

State status, user-visible outcome, decisive results, remaining risks and any authorized next step. Keep the summary short unless detail is requested.
