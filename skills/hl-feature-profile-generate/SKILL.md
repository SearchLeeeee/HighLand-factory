---
name: hl-feature-profile-generate
description: Prepare minimal task routing using shared project roles and the authoritative Leaf specification.
---

# Feature Profile Generate

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

## Step 0 — Load factory context

Use `factory_root` from the work repo's `.factory/local.yaml` to read the
[shared startup procedure](../../docs/skill-contract.md#3-skill-step-0-mandatory-preamble)
in that checkout. Require a passing doctor including the workspace validator. Read these project settings:

- `project.language.docs` — language of the generated index and profile prose. Never hardcode one.
- the owners table — owner ids, titles, owned paths, profile paths. Profiles and owner-boundary text must match it.
- the commands table — the only commands a profile may cite. Never invent a command.
- `workflow.review_required`, `workflow.verification_separate`, `security.sensitive_classes`.

## Purpose

Compose by reference. Use project owner profiles and a single task-specific routing index.

## Inputs

These must already exist, normally produced by `$hl-feature-discuss`:

- `<feature_workspace>/initiatives/<initiative>/features/<feature>/discussion/workbench.md` — confirmed conclusions, domain classification, test cases, acceptance criteria
- `<feature_workspace>/initiatives/<initiative>/features/<feature>/<domain>/*.md` — domain implementation documents

Before generating anything, verify:

- the owning `feature.yaml` carries a complete five-dimension `consistency_matrix`;
- every dimension has a legal status, a real owner, relative `source_refs` that exist, and long-term wiki `promotion_targets`;
- the workbench summarizes added, preserved, removed or degraded behavior and individually confirms any high-impact removal;
- for behavior, contract or compatibility changes, the relevant current authority documents from `<current topic index linked from the Wiki home>` were checked for semantic conflict and any conflict has a recorded resolution or route;
- the workbench marks visual/interaction impact and, when applicable, names persistent evidence bound to build, route/state and viewport;
- The workspace gate passes for these inputs. Use the applicable Step 0 result or the discussion
  coordinator's result after `implementation-docs / completed`. If inputs changed since that
  check, run `factory gate workspace --work <WORK_ROOT>` for the current inputs.

If the documents are missing or lack executable acceptance criteria, return to the discussion or
documents phase. Repair missing or invalid matrix entries through `$hl-feature-workspace`.
Supported `pending` and `in-progress` statuses are valid while implementation evidence is outstanding.

## Output Structure

Use `code-ai/README.md` as the executable assignment index. Keep existing valid role files and references. Do not issue a new role file unless the project contract needs it or the role has substantial unique instructions. For a required compatibility file, generate a thin link to the same source.

## Generation Flow

Identify required owners, allowed paths, exclusions, dependency order, evidence references and acceptance IDs. Reuse the shared project policy, coding discipline, review and verification rules. Add a separate reading assignment only for a concrete unresolved question. No duplicate implementation plan for a simple assignment.

On initial generation or direct resumption, cite the sources of current permissions, limits and exclusions in `code-ai/README.md`. Distinguish grants, refusals, requests awaiting a reply and questions not yet asked. Leave follow-up to the [shared question process](../hl-workflow-governance/references/execution-preparation.md#group-foreseeable-permission-questions) without requesting approval during generation.

## Profile Template

For each needed role, reference its shared authority and record only its scope, relevant source, constraints, expected outcome, verification and handoff. Keep references relative to the file.

## Role Differences

Discovery is read-only. Implementation workers own changes and self-tests. Independent reviewers use the following checks once per applicable review.

For registered Leaves, route the reviewer to the [independent review receipt](../hl-feature-workspace/SKILL.md#independent-review-receipt) before inspection. Preserve the project review report body and its current YAML receipt together.

Review checklist:

1. Read the feature profile, domain documents and relevant authority documents — including the behavior-change summary, any resolved authority conflict, and acceptance criteria.
2. Read the generic constraints: `<code_ai>/review-agent.md` and the affected owner profile's review focus.
3. Read the current canonical implementation plan and verify the reviewed work matches its approved scope, dependencies and integration points.
4. Check the target Git revision, relevant diff/new files and source scope. The orchestrator checks affected-source freshness before accepting the report. Separate hashes, receipts, freeze commits or clones are not defaults; never claim review of different or unidentified changes.
5. Check the change against business requirements and acceptance criteria, including any individually confirmed high-impact behavior loss.
6. Check that the handoff captures material observations and whether a README needs syncing. Do not require fixed source-file headers or per-file notes.
7. Check test coverage including negative and guardrail cases, that verification commands were actually run, that any required visual/interaction evidence is bound to build/state/viewport, and that `security.sensitive_classes` boundaries are preserved.

The output follows the format in `<code_ai>/review-agent.md`, including the doc-sync review. Findings must be actionable: file or area, why, required fix.

**Verification agent profile** — judges independently, separate from the implementer: use the same current plan and cover every criterion with sufficient applicable evidence. Execute missing or affected configured checks and independently assess the source/conditions of any reused results; do not accept the implementer's self-assessment as proof. Reuse suitable environments and caches, isolate state/data/processes as required, and do not default to fresh clones, all-command reruns or layered hashes. Apply `<FACTORY_ROOT>/skills/hl-workflow-governance/references/execution-preparation.md`: safe preparation may start early, final acceptance waits for required review to pass, and prepared resources are not acceptance evidence. Record actual results, limits, provenance and documentation sync in the existing handoff. Repair gaps locally, preserve failure facts and stop at the delivery boundary; no extra configuration or approval process.

## Quality Gate

Check links and owner boundaries. Each task must be executable using its shared profile and deltas. Link `<code_ai>/_blocks/coding-discipline.md` for implementation and review. Confirm independent staffing, acceptance coverage and the authoritative review gate. Apply `project.language.docs` to generated content.

## Orchestration Boundary

Profiles describe owner scope only. The implementation plan, preflight, goal and lifecycle state belong to `$hl-feature-orchestrator` and the generic flow. Until work is complete, a handoff may only report `in-progress`, `blocked` or `not verified`.

## Relationship to Other Skills

`$hl-feature-discuss` owns the discussion phase and the domain implementation documents. When documents are complete and the workspace gate passes, it invokes this skill automatically in the same session. Existing authorization covering delivery includes role routing; do not request document approval, another phase confirmation or a separate user invocation. A direct invocation may resume generation from existing valid inputs. Honor an explicit documents-only scope or pause instruction. Do not maintain two sets of profile-generation rules across skills.

## Session Boundary

For both nested and resumed generation, follow the [new-session handoff](../hl-feature-discuss/SKILL.md#handoff-prompt). Return the prompt to the user and stop before implementation. Never transfer control automatically.

- When the profiles pass the quality gate, this skill records `code-ai-profiles / completed`
  through `$hl-feature-workspace` with `--next-skill hl-feature-orchestrator` and an instruction
  naming the Feature root and objective. Run `factory gate workspace --work <WORK_ROOT>` after
  the transition. If resuming a recorded completion, validate the current package and workspace
  gate before reusing that state.
- Return the validated result to the coordinator for the applicable commit and handoff under `$hl-feature-discuss`, `## Handoff Prompt`. Implementation, review and acceptance belong to separately assigned workers.
