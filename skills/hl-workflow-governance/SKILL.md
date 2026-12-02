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
| Discuss one dependency-ready Leaf | `$hl-feature-discuss` owns confirmed conclusions and domain documents. After discussion approval and the document gate, it invokes `$hl-feature-profile-generate` in the same session. Honor a documents-only scope or explicit pause. |
| Generate or resume profiles | `$hl-feature-profile-generate` owns the profiles, completion transition and post-write gate. The coordinating session hands off one implementation prompt. |
| Implement a Leaf | In a new session, `$hl-feature-orchestrator` owns the plan, review and acceptance through `ready-to-merge / ready`. |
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
  applicable preferences within the Initiative. A new session, change of scope or merge uses its own authorization boundary.
- Size verification to the actual criterion and risk. Identify sources with a revision plus
  the relevant diff and new files, or use a stronger identity when the acceptance contract
  requires it. Preserve failures and valid unaffected results. Independent reviewers and
  verifiers assess applicability themselves. The coordinator decides final acceptance.
- Reuse passing checks for the same inputs and target. Run the required post-write gate
  after each lifecycle change. A full doctor can supply entry gate results when it actually
  ran them. Keep the same plan and evidence references across nested skills.
- For environment preparation, debug recording, changes of evidence source and cross-session
  continuity, use the [execution and handoff procedure](references/execution-preparation.md).
  It defines when to recheck a source, reuse a runtime or seal a recording.
- Use the owning implementation document and its stable criterion ID for acceptance. Follow
  the [frontend design procedure](references/frontend-page-design.md) for page changes and the
  [Wiki memory procedure](references/wiki-memory.md) for project and role knowledge.
- At [commit checkpoints](references/commit-boundaries.md), commit verified task changes
  locally and report the revision. Local staging and commit require no separate user approval.
  Every push requires explicit push authorization.

## Tiered delegation

The main session owns intent, scope, authority, lifecycle decisions, integration PASS,
commit and push, and final acceptance. Use an available lower-cost tier for bounded
inventory, reference searches, local checks or mechanical edits. Specify the paths, write
scope, acceptance criteria and handoff. Parallel work needs disjoint files and contracts.
If the tier is unavailable, use an allowed alternative or do the work in the main session.
Inspect delegated findings and decisive evidence and rerun checks where a concrete risk warrants it.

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
