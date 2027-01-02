---
name: hl-workflow-governance
description: Use when governing the feature workspace lifecycle rules, dependency and ready-to-merge gates, Initiative integration-test handoffs and results, merge eligibility, routing between workflow skills, or maintenance of the workflow itself.
---

# Workflow Governance

Use this skill to select the owner of a workflow action and to maintain shared rules.

## Step 0 — Load factory context

For a work repo, follow the [fresh-session entry](references/entry-point.md). Read policy
switches from the resolved workflow profile. Use the registry, current manifests and
required `context_refs` for lifecycle decisions. A missing required input or failed gate
blocks the dependent action. State the specific repair that will allow it to continue.

For maintenance of the factory checkout itself, start with the [change-surface index](references/workflow-contract.md#change-surface)
and the owning skill, script or template. Run work-repo gates against an applicable work repo
or fixture when the change affects those gates.

## Route the request

| Request | Owner and delivery boundary |
| --- | --- |
| Initialize, diagnose or upgrade a work repo | `$hl-factory-init`, `$hl-factory-doctor` or `$hl-factory-upgrade` respectively. |
| Evaluate a proposed capability | `$hl-feasibility-grill` confirms scope and hands off the first admissible Leaf after initial decomposition. |
| Register, split, transition or close a Feature | `$hl-feature-workspace` owns the state machine, registry-backed transitions and workspace gate. |
| Discuss one dependency-ready Leaf | `$hl-feature-discuss` owns confirmed conclusions and domain documents. After resolving material choices within authorization and passing the document gate, it invokes `$hl-feature-profile-generate` in the same session. Honor a documents-only scope or explicit pause. |
| Generate or resume profiles | `$hl-feature-profile-generate` owns the profiles, completion transition and post-write gate. For implementation, give the user the [new-session prompt](../hl-feature-discuss/SKILL.md#handoff-prompt) and stop. Never start or transfer automatically. |
| Implement a Leaf | In a restricted coordination context, `$hl-feature-orchestrator` owns the plan, review and acceptance through `ready-to-merge / ready`. |
| Integrate the Initiative | `$hl-initiative-merge` owns cross-Feature testing, registration of PASS and handoff of the eligible merge scope. |
| Promote staged knowledge to the Wiki | `$hl-wiki-merge` checks the applicable merge authority, updates canonical documents and affected MOCs, validates and closes each Feature in dependency order. |
| Bounded bugfix or detail adjustment | `$hl-quick-change` fixes and verifies an eligible change when enabled. Its hard gates route wider work to Feature intake. |
| Progress, blockers or a next-session prompt | `$hl-feature-progress` reads current state and formal references. |
| Why a current rule exists | `$hl-history-trace` traces a concrete question and canonical path in an isolated subagent. |
| Maintain or migrate a named project's Wiki | `$hl-wiki-maintain` owns current-Wiki organization and explicit migration. |
| Manual code, test and Wiki maintenance | `$hl-refactor` starts on explicit request after effective Initiatives and Leaves close. It scans, presents costed findings and implements the user's selection. |
| Retire a finished or residual worktree | Apply the [worktree cleanup conditions](references/worktree-lifecycle.md) at Leaf delivery or when reclaiming a worktree. Report the branch and blocker if it must be retained. |
| Change the workflow itself | Follow **Workflow maintenance** below. |

## Shared operating rules

- Ask about unresolved decisions. Follow the [questioning and save policy](references/socratic-questioning.md)
  for interactive questions, structured choices and batch review. Reuse explicitly sourced,
  applicable preferences within the Initiative. Carry explicit authorization across a session change only within the unchanged scope. A scope change or merge needs applicable authority.
- Size verification to the actual criterion and risk. Identify sources with a revision plus
  the relevant diff and new files, or use a stronger identity when the acceptance contract
  requires it. Preserve failures and valid unaffected results. Independent reviewers and
  verifiers assess applicability themselves. The coordinator decides final acceptance.
- Reuse passing checks for the same inputs and target. Run the required post-write gate
  after each lifecycle change. A full doctor can supply entry gate results when it actually
  ran them. Keep the same plan and evidence references across nested skills.
- Use the applicable section of the [execution and handoff procedure](references/execution-preparation.md)
  for acceptance feasibility, grouped permissions, resource reuse, evidence continuity,
  recovery and optional debug recording. Apply it at the point of need.
- Use the owning implementation document and its stable criterion ID for acceptance. Follow
  the [frontend design procedure](references/frontend-page-design.md) for page changes and the
  [Wiki memory procedure](references/wiki-memory.md) for project and role knowledge.
- At [commit checkpoints](references/commit-boundaries.md), dispatch a delivery worker to commit verified task changes
  locally and report the revision. Local staging and commit require no separate user approval.
  Every push requires explicit push authorization.

## Implementation authority

For implementation, rework, merge (including standalone code and Wiki merges) and
integration, apply the [resource cleanup procedure](references/resource-cleanup.md)
from first dispatch. Never complete the Goal until all applicable runs have passed
independent live rechecks, the user has received the cleanup report and the final
record checks pass. Preserve this requirement on resumption and direct entry.

Develop on local `main` in the owning repository. Create or reuse a dedicated worktree only
on the user's explicit request for this scope. Honor an existing request when resuming.
Parallelism, a recorded mode or an existing directory alone never grants that request.
Have a worker verify the repository, branch, worktrees and pending changes before edits.
If `main` is missing, occupied elsewhere or unsafe to enter, preserve existing work and
report the conflict before affected edits. Never force a switch, stash or discard changes.

During implementation the main session only coordinates, audits and dispatches. This applies to Quick, independent Features, Initiatives, integration, rework, maintenance and delivery. Even a single-line fix requires a worker. User authorization sets the delivery scope; it never turns the coordinator into an implementer.

- The coordinator selects owners, adjudicates contracts, approves scope, reviews decisive evidence and decides acceptance. Give each worker the outcome, allowed files, exclusions, dependencies, acceptance IDs, validation entry points, reusable resources, evidence destination and escalation conditions. That assignment suffices for bounded work. Never dispatch a ready-to-apply patch.
- Only assigned workers perform discovery at scale, implementation, document or evidence edits, tests, browser checks, deployments, Git operations and lifecycle writes. All executable instructions below and in linked procedures address those workers. Independent reviewers and verifiers never sign off their own implementation. Return defects to the original owner or a replacement; reassess affected evidence before final acceptance.
- Never grant the coordinator generic shell, patch, filesystem mutation, script execution or external write tools. It may request a narrow read-only excerpt, an evidence reference or an approved dispatch intent. Keep worker permissions scoped. Never pass shell text or arbitrary paths through an intent.
- When a worker stalls, recover the same task, queue it, release completed workers or reassign the remaining scope. With one slot, schedule distinct roles sequentially. Without a qualified executor pause only dependent work, report the missing capability and preserve the resume point. No direct takeover. On unauthorized changes stop affected delivery, preserve user changes and arrange independent inspection. Unknown attribution is unverified.
- Within an approved assignment, continue through local checks, repairs and documentation. Report once per milestone or handoff, with the change, result, evidence reference, remaining risk and next action. Escalate blockers, conflicting resources and decisions outside scope promptly. The coordinator consolidates user updates from existing evidence.
- Keep decisions, constraints, assignments, dependencies, blockers, findings and evidence pointers in the main session. Workers locate relevant sections via indexes, matching lines or focused diffs. Preserve originals, logs and screenshots at authorized locations. Return counts, exit status and evidence location for passing checks, or the first actionable error with relevant context. After truncation narrow the query and recover missing decisive output before judging. Use targeted excerpts to resolve disputes.
- Prefer completion signals over polling. After interruption or compaction, [resume on changed conditions](references/execution-preparation.md#resume-on-changed-conditions) with the same compact handoff.

### Host enforcement

The host must enforce tool isolation separately. Pin the trusted factory, project root and interpreter outside model control. For supported hosts expose only a fixed read-only adapter to `engine/coordinator.py` under isolated Python (`-I -B`), with `summary` or a validated task-specific `dispatch` intent. The adapter neither launches a worker nor authorizes a write. The host dispatches scoped workers independently. If isolation is unavailable, disclose policy-only operation; never claim technical enforcement from these instructions. Where technical isolation is required, use a separate restricted coordinator and execution environment or block that operation.

### Delivery routes

Use Quick for one locally provable adjustment within policy. For one independently deliverable outcome use a single Feature with a compatibility Initiative. Multiple independently accepted deliveries use an Initiative. Retain structural hard gates. Contract, privilege, migration or sensitive changes need explicit compatibility, rollback, authorization and focused checks. File counts and effort alone do not create separate deliveries.

## Workflow maintenance

1. Identify the owning surface, compatibility impact and what must happen on failure.
2. Change the procedure at its owner. Update entry links or handoffs when the owner or
   interface changes. Update generated work-repo guidance at its template source.
3. Lifecycle changes require the state machine, workspace README/schema, corresponding tests
   and workspace validation. Wiki merge-content changes require the Wiki validator's positive
   and negative tests and full Wiki validation. Keep the Wiki validator at the content boundary.
4. Preserve unrelated working changes. Follow the shared commit rules for verified work and
   the applicable authorization for merge, retention, authority switch and push.

Write skill instructions in English. Match the user's language in conversation and
`project.language.docs` in project documents. Preserve stable IDs, paths, enum values and skill names.
