---
name: hl-feasibility-grill
description: Use when someone proposes a feature, capability, or change and wants its technical feasibility, implementation difficulty, downside, or go/no-go decision stress-tested before governed decomposition. Project-agnostic; every project fact comes from the work repo configuration and workflow profile.
---

# Feasibility Grill

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

## Step 0 — Load factory context

Use `factory_root` from the work repo's `.factory/local.yaml` to read the
[shared startup procedure](../../docs/skill-contract.md#3-skill-step-0-mandatory-preamble)
in that checkout. Require a passing doctor including the workspace validator. Read these project settings:

- `project.language.docs` — document language. Never hardcode one.
- `security.forbidden_operations` and `security.sensitive_classes` — the real risk boundary the proposal is tested against.
- `workflow.*` switches — which gates are actually enabled.
- the owners and commands tables — who owns which paths, and which commands exist to prove anything.

## Overview

Interrogate a proposed feature with strong technical skepticism before any product-style discussion. Stay at the level of feasibility, risk, tradeoff and recommendation. Do not design concrete implementation steps, APIs, schemas, code changes, tests, tickets or task breakdowns.

The goal is not to make the feature happen. The goal is to decide whether it should enter governed Initiative/Feature decomposition, be narrowed, be deferred, or be rejected.

This skill writes no implementation documents, no Code AI profiles, no long-term wiki authority changes and no project code. After a positive verdict, or an approved narrowing of scope, it hands off through the lifecycle state machine before any detailed product discussion.

## Operating Mode

Check premises first. Group only material unresolved choices. Honor individual questions on request.

If a question can be answered from the work repo — code root, long-term wiki, registered Feature manifests — read those sources instead of asking the user.

Use a strong review posture:

- Default to challenging feasibility and downside.
- Prefer exposing blockers, hidden coupling, operational risk and unacceptable assumptions.
- Say directly when something is not worth doing, too risky, or not feasible under current constraints.
- Do not soften a hard technical conclusion into vague caution.

Implementation-level detail is out of scope here. It is also out of scope to invent a workaround that makes a weak proposal look viable.

## Minimum Review Input

First use evidence already available. Ask only for essential information that cannot be obtained from it.

Minimum useful input:

- The problem the feature is meant to solve
- Target user or usage scenario
- Expected input/output, or the trigger timing
- An initial guess at the touched system boundaries
- Which entries it touches from `security.sensitive_classes` and `security.forbidden_operations` in Step 0 — those classes, not the skill's own list, define what counts as high risk here
- Whether it adds an irreversible write, a real-time dependency, or a change to a published contract

If the description is too vague, ask for the single most important missing item first.

## Discussion Scope

| Dimension | Discuss |
| --- | --- |
| Technical feasibility | Whether the existing architecture, data model, runtime boundaries, integrations and operational constraints can support the feature |
| Implementation difficulty | Complexity, coupling, migration burden, hidden dependencies, observability needs, testing difficulty |
| Negative impact | Performance, correctness, maintainability, workflow disruption, security and privacy exposure, deployment risk, future product constraints |
| Recommendation | Proceed, narrow, defer, replace with a simpler alternative, or reject |

Avoid these unless needed to judge feasibility:

- Function names, class names, endpoint shapes, table fields, code-level algorithms
- File-by-file implementation instructions
- Test code or test-suite commands
- Agent task breakdowns, sprint plans or change-request plans

## Question Format

Follow the [shared decision policy](../hl-workflow-governance/references/socratic-questioning.md). Explain the observed fact, trade-off and recommendation.

## Question Flow

Once the goal and decisive risks are known, return a verdict. Reopen only decisions affected by new evidence. No mandatory questionnaire or approval for an already authorized scope.

## Feasibility Verdicts

- **Feasible**: existing constraints appear compatible; remaining work is normal engineering risk.
- **Conditionally feasible**: possible only if specific assumptions, scope cuts, dependencies or data availability hold.
- **Risky**: possible, but likely to introduce disproportionate complexity, fragile behaviour or operational burden.
- **Not feasible**: cannot be built responsibly under the stated constraints.

Do not confuse difficulty with impossibility. Large refactors, migrations, cross-module changes or high implementation effort usually mean **Risky** or **Conditionally feasible**, not **Not feasible**.

Reserve **Not feasible** for hard blockers such as:

- Critical data does not exist and there is no reasonable source inside the project boundary.
- Required real-time, correctness or safety guarantees cannot be met inside the existing system boundary.
- A required external service, API, permission or integration is unavailable or too unreliable for the stated purpose.
- The feature would break a boundary listed in `security.forbidden_operations` or a core correctness guarantee, or destroy user trust.
- Complexity or cost is clearly disproportionate to value and cannot be reduced by scope cuts.

When the verdict is **Not feasible**, say so explicitly, give concrete reasons, and state what would have to change before it becomes feasible.

## Early Stop Rules

Stop asking questions when the evidence is already sufficient for a hard verdict.

- **Not feasible**: stop broad exploration; give the rejection rationale, the prerequisite changes required to revisit it, and the handoff prompt.
- **Risky** but scope reduction may save it: ask next for the smallest acceptable scope.
- **Conditionally feasible**: ask next whether the named conditions actually hold.
- If the user explicitly asks to continue after a verdict, continue from the verdict and do not re-litigate settled facts.

## Recommendation Rules

Prefer one of these forms:

- Proceed to product-level discussion as described.
- Proceed only after narrowing scope to a named boundary.
- Defer until a named prerequisite exists.
- Replace with a simpler alternative at the same product intent level.
- Do not proceed because it is not feasible or has unacceptable downside.

## Language Rules

- Match the user's language during the discussion.
- Use the user’s language for communication.
- Keep verdict labels ASCII: `Feasible`, `Conditionally feasible`, `Risky`, `Not feasible`.
- Any persisted document prose uses `project.language.docs` from Step 0; stable IDs, paths, YAML keys, lifecycle enums and skill names stay ASCII regardless of language.

## Persisted Decision Handoff

When this review writes tracked governance state, make the handoff self-contained and independent of the chat history.

- Persist titles, instructions and Markdown in the user's language; keep stable IDs, paths, YAML keys, lifecycle enums, skill names and verdict labels in their required ASCII form.
- If the conclusions constrain more than one Leaf Feature, write one initiative-level authority document at `<initiative-root>/feasibility/confirmed-constraints.md`. Do not hide shared conclusions inside whichever Leaf happens to be active.
- Keep confirmed conclusions, rejected directions, prerequisites, negative impacts and open questions clearly separated. Never promote a recommendation or a pending question into a confirmed constraint.
- Declare formal `context_refs` from the Initiative and from every affected active Leaf Feature through `$hl-feature-workspace`. Required references must resolve relative to the manifest that declares them.
- Keep a short Leaf-specific feasibility summary for its verdict and Scope Gate, referencing the initiative-level constraints instead of duplicating them.
- Use a compact resume prompt only when needed.
- Validate the complete registry after writing the authority document or any reference. A missing required context reference is a blocking handoff error.

## Post-verdict Initiative/Feature Transition

A positive verdict is a gate into governed decomposition, not a direct jump into detailed business discussion.

When feasibility and applicable execution authority are established, proceed within that scope. Respect any explicit review checkpoint. For a single outcome delegate `feature_workspace.py register-single --registry R --title TITLE --scenario SCENARIO --owner OWNER --scores N N N N N N N N` with eight scores and `--risk-check TEXT` when required. Preserve all hard gates. This compatibility path creates one Initiative and one Leaf; reuse that registration, verify its result and skip duplicate decomposition. For multi-delivery work:

1. Use `$hl-feature-workspace` to create the human-readable Initiative first.
   If this flow opened with a pending Initiative debug scope, bind its newly registered
   ID per `hl-workflow-governance/references/execution-preparation.md`. For a pending
   Leaf scope, bind the specific authorized Leaf after its registration.
2. Start with one concrete end-to-end acceptance scenario. Deliver the whole Initiative as one complete `F01` when the scenario covers its intended outcome. Add a Leaf for independent delivery value, distinct business acceptance, or necessary risk or authorization isolation. Keep implementation layers, files, roles, parallel tasks and size-driven work inside the Leaf.
3. Determine the actual boundaries with the shared eight-dimension Scope Gate before allocating stable F IDs and recording real `depends_on` relationships and `wave` values. Record `scope_gate.acceptance_scenario` for each active Leaf and `scope_gate.split_reason` for every additional F after the first.
4. A hard gate yields `must-split` at any score. Split along an actual delivery boundary or resolve the blocker first. With no hard gates, every score yields `leaf`. Totals of 14–24 require a short `scope_gate.risk_check` describing concrete additional acceptance.
5. Run `finalize-decomposition` through `<FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py`, then re-run `factory gate workspace --work <WORK_ROOT>`.
6. Apply the [initial decomposition commit checkpoint](../hl-workflow-governance/references/commit-boundaries.md#when-to-commit).
   Hand off the first dependency-ready Leaf to `$hl-feature-discuss` with the Initiative ID,
   Leaf ID and required prior constraints.

- `Not feasible`: stop broad exploration and state the prerequisite changes required before a new Initiative may be created.
- `Risky`: narrow the scope first and repeat the Scope Gate before creating or routing any Leaf.

## Final Handoff: Feature Dependency Topology and Prompt

Summarize the decision, constraints and next eligible Leaf. Use a dependency graph only when helpful. Transfer authorization and recording continuity via a compact prompt only for a real handoff.

## Feature Workspace Gate

**Required sub-skill:** `$hl-feature-workspace` whenever this review creates, splits, defers, rejects or hands off a tracked request.

- Review Initiative explosion only after initial decomposition and only when explosion signals exist; do not repeat it on every question. Supersede an exploded Initiative into new flat Initiative IDs.
- Record lifecycle state only when this skill starts, completes, blocks or splits. Do not record question-level progress.
- If the user skips feasibility, leave intake, initial decomposition and the mandatory per-Feature Scope Gates to `$hl-feature-discuss`; that skill must finish them before asking detailed business questions.
