---
name: hl-feature-discuss
description: Resolve material decisions for a registered Leaf, record the specification and prepare a copyable prompt for the user to start implementation in a new session.
---

# Feature Discuss

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

## Step 0 — Load factory context

Use `factory_root` from the work repo's `.factory/local.yaml` to read the
[shared startup procedure](../../docs/skill-contract.md#3-skill-step-0-mandatory-preamble)
in that checkout. Require a passing doctor including the workspace validator. Read these project settings:

- `project.language.docs` — language of the implementation documents you will write. Never hardcode one.
- the owners table — the real implementation domains of this project.
- the commands table — the only commands you may cite as verification.
- `workflow.scope_gate.*`, `workflow.review_required`, `workflow.verification_separate`.

## Purpose

Prepare one dependency-ready Leaf using the existing decomposition or the single-Feature compatibility path. Retain stable IDs, dependency checks, safety boundaries and the user's actual authorization.

## Discussion Mode

Apply [decision guidance](../hl-workflow-governance/references/socratic-questioning.md). Use code and real data to check premises, infer safe defaults and inherit applicable decisions. Ask only where the answer changes outcomes. Group independent questions or honor the requested pace. Do not require a mode selector, a complete question inventory or ceremonial closing approval.

## Parallel Development Mode

Use serial execution on `main` by default. When parallel delivery matters, verify dependencies and file and contract disjointness. Plan worktree isolation only on [explicit user request](../hl-workflow-governance/SKILL.md#implementation-authority). Record a decision once and reassess only changed conditions.

## Workspace Rules

Use the registered Leaf path; do not invent a parallel location:

```text
<feature_workspace>/initiatives/initiative-iNNN-<initiative-slug>/features/feat-iNNN-fNN-<feature-slug>/
```

- Directory names are lowercase kebab-case and carry both the stable ID and a short summary.
- The authoritative identifiers, numbering rules and directory format are defined in `<feature_workspace>/schema/feature-workspace-schema.md`; read it before creating anything and never restate a conflicting rule.
- During discussion maintain only the workbench:

```text
feat-<slug>/
  discussion/
    workbench.md
```

- Create only necessary task material within authorization. Respect a discussion-only request.

## Phase Gate Rules

Record discussion, specification and routing completion at the existing boundaries. Proceed within previously authorized scope once material choices are settled. If scope is discussion-only or requires approval, pause at that boundary. The assigned worker records the following:
- For visible behavior use [frontend design](../hl-workflow-governance/references/frontend-page-design.md) proportionally. Reuse applicable designs and precise criteria.
- Summarize behavior added, preserved, removed, or degraded relative to the current system. A high-impact removal or degradation requires explicit per-item confirmation, even in batch review; do not bury it in blanket acceptance of recommendations.
- For behavior, contract, or compatibility changes, use `<current topic index linked from the Wiki home>` to identify relevant current authority documents and check them for semantic conflict. Resolve or explicitly route any conflict before implementation documents and profiles are produced. Do not scan unrelated wiki areas.
At discussion wrap-up in either mode, derive the acceptance scope, required test cases and observable pass/fail criteria from confirmed requirements, existing system behavior and project constraints. Incorporate any acceptance requirements the user has already stated. If a check exposes a material unresolved product requirement, resolve or explicitly defer that requirement before closing the discussion.

- Classify visual/interaction impact when deriving the criteria. When in scope, require persistent evidence tied to the tested build, route/state, and viewport. When not applicable, record why.
- For external dependencies or uncertain outcomes, [check acceptance feasibility](../hl-workflow-governance/references/execution-preparation.md#check-acceptance-feasibility). Resolve material choices about evidence and uncontrollable events at this boundary. Record the passing scenario, permitted alternatives and remaining gaps with the criterion.
- [Group foreseeable permission questions](../hl-workflow-governance/references/execution-preparation.md#group-foreseeable-permission-questions). In discussion-only scope, flag future needs without seeking execution authority.

### Workbench save timing

A worker records material decisions and exceptions once at wrap-up or an actual save boundary. Preserve existing references; avoid duplicating criteria or tracking resolved questions individually.

### Session boundary

Use [handoff](#handoff-prompt) after validating the package.

## Discussion Workbench

Use `discussion/workbench.md` as a short decision record. Include changed and preserved behavior, approval for material removals, relevant source checks, scope, visual impact, blockers and links to the specification. Omit empty headings. Explicitly identify unconfirmed decisions.

## Question Loop

Verify uncertain facts. Ask only about consequential choices with no applicable answer. Honor one-at-a-time discussion when requested.

## Batch Review Loop

If requested, group independent choices and store the outcomes once. Never assume silence means approval.

## Implementation Documents Phase

Before creating documents, initialize the feature manifest `consistency_matrix` with all five required dimensions: `business`, `architecture`, `contract`, `code`, `testing`. For each dimension record a real owner, relative `source_refs` that exist, and long-term wiki `promotion_targets`; use `pending` or `in-progress` while evidence is missing. Persist that manifest change through `$hl-feature-workspace` and re-run `factory gate workspace --work <WORK_ROOT>`; stop if it fails. The matrix is a lifecycle gate, not a conclusion to infer later.

Within the authorized scope, organize the specification by actual ownership, with one source for each criterion.

- Purpose and scope.
- Confirmed behaviour.
- Inputs, outputs, and user/system flows.
- Data contracts, API contracts, or state transitions where relevant.
- Files or modules likely to change, if known.
- Cross-domain dependencies.
- Edge cases and failure behaviour.
- Required test cases: normal flow, edge cases, failure paths, regression checks.
- Acceptance criteria as observable pass/fail outcomes.
- For affected pages, include the agreed design reference and its covered states in the owning frontend criterion. For skipped or uncovered states, specify the agreed written behavior and visual checks.
- Test and verification expectations, citing only commands from the profile commands table.
- Open questions explicitly deferred out of implementation.

Give each acceptance criterion a stable ID in its owning implementation document. That entry is the current executable criterion. The workbench retains the decision and, once the document exists, refers to the criterion by ID and relative path. Use the same ID in plans and role handoffs.

Keep each document authoritative for its own domain; do not paste the workbench into every document.

## Code AI Profile Phase

After the documents are ready, record `implementation-docs / completed` through `$hl-feature-workspace` with `--next-skill hl-feature-profile-generate`, and run `factory gate workspace --work <WORK_ROOT>`. On PASS, immediately follow `$hl-feature-profile-generate` in this same session. Honor documents-only scope. Otherwise continue without another confirmation or user invocation. Do not maintain a second set of profile-generation rules here.

If required inputs are missing, a gate fails, or an unresolved requirement changes the confirmed scope or acceptance criteria, repair or route that specific gap before generating profiles. Ask only for the unresolved decision when user input is needed; do not replace the removed phase confirmation with a generic permission question.

The worker writes a compact `code-ai/README.md` routing index. Reuse common roles, with task-specific deltas and acceptance links only where needed.

## Quality Bar

Check the registered Leaf, relevant decisions, authoritative specification, acceptance IDs, evidence boundaries and executable owner routing. Apply the project gates. Omit duplicate role files.

Do not finish with chat discussion only when the user asked for durable files.

## Feature Workspace Protocol

**Required sub-skill:** `$hl-feature-workspace`. It is the only lifecycle state machine and the only schema gate.

At skill start, resolve the parent Initiative. If feasibility was skipped, record the skip reason.

For new intake or unfinished initial decomposition, complete these steps before creating a
workbench or asking any detailed business question:

1. For new intake, start with one concrete end-to-end acceptance scenario. One complete `F01` may cover the whole Initiative. Add a Leaf for independent delivery value, distinct business acceptance, or necessary risk or authorization isolation. Keep implementation layers, files, roles, parallel tasks and size-driven work inside the Leaf.
2. Run Scope Gate for every candidate. A hard gate yields `must-split` at any score and requires splitting along an actual delivery boundary or resolving the blocker first. With no hard gates, every score yields `leaf`. At 14–24, write a short `scope_gate.risk_check` describing concrete additional acceptance.
3. Once the boundaries are clear, allocate stable F IDs and record `depends_on` plus `wave`. Record `scope_gate.acceptance_scenario` for each active Leaf and `scope_gate.split_reason` for every additional F after the first.
4. Run `finalize-decomposition` through `<FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py`.
5. After workspace validation, apply the [initial decomposition commit checkpoint](../hl-workflow-governance/references/commit-boundaries.md#when-to-commit)
   and select the first dependency-ready Leaf as the sole discussion target.

For a completed inventory, verify the specified Leaf, its admissible Scope Gate under the recorded
policy (or legacy rules without a marker), satisfied dependencies and required context. Keep the
specified eligible Leaf as the target. Only a registered, admissible Leaf from a completed
inventory may enter discussion, and that transition must pass the registry-backed workspace gate.

When discussion discovers new scope, classify it before continuing:

- current-loop required: absorb the work and rerun Scope Gate;
- prerequisite requiring separate delivery or isolation: record the split reason, create a blocking Feature, and block the current Leaf;
- adjacent enhancement with distinct acceptance or delivery value: record the split reason and create a non-blocking Feature with a stable ID;
- new business goal: create a new Initiative.

Naked TODO, deferred prose and unregistered "future support" are invalid handoffs. After initial decomposition, review Initiative explosion only when explosion signals exist — not on every question.

Update `feature.yaml` only at skill boundaries: start, blocked or split, discussion complete, documents complete, profiles complete. Do not write question-level status. Before profiles, verify that the feature is still a complete Leaf, required tests and acceptance criteria exist, and no blocking child remains.

Transitions go through the state machine, never by hand-editing `phase`/`state`:

```bash
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py transition \
  --feature <feature_workspace>/initiatives/<initiative>/features/<feature>/feature.yaml \
  --phase <phase> --state <state> \
  --next-skill <skill> --next-instruction "<instruction in project.language.docs>" \
  --registry <registry>
```

Then re-run `factory gate workspace --work <WORK_ROOT>`. Never report a transition as successful from prose alone.

## Handoff Prompt

Respect discussion-only, planning-only, documents-only and explicit pause boundaries. Report missing inputs or failed gates as blockers. After `code-ai-profiles / completed` and a passing workspace gate, have the delivery worker complete the applicable commit checkpoint before handing off.

For every transition to implementation, tell the user to open a new session in the project and paste the following prompt. Always provide one fenced, copyable prompt per Leaf in the reply. Stop the current session here. Never invoke the orchestrator, start implementation, open a session or transfer control automatically, even with compact context, prior authorization or available transfer tools.

Fill in actual values from the validated package and conversation. Leave no placeholders or references to chat history.

- Include `$hl-feature-orchestrator` followed by the full registered Leaf ID, project name, work root, code and Feature paths, objective and dependencies. Directly request implementation, review and acceptance through `ready-to-merge / ready` with a passing workspace gate.
- Include the separate Ready notice and mandatory cleanup, independent recheck, user report and final cleanup validation before Goal completion.
- Unless the user opts out, include this explicit request in the copyable prompt in the user's language, naming the actual Leaf and delivery scope: "Before dispatching implementation, reuse this Leaf's active session Goal or create one covering the full delivery requested here." Keep this request in the prompt for the new session only.
- Specify development on `main` unless the user explicitly requested a dedicated worktree for this Leaf. In that case cite the request, path, Feature branch and the code repository's local `repo.default_branch` (normally `main`). If implementation uses that worktree, explicitly request merging only this Leaf's accepted code into that branch after ready, the passing gate and the delivery commit. Respect any narrower user instruction. Exclude push, publication and Wiki merge.
- The request takes effect when the user sends it in the new session. Omit the prior session's discussion-only scope, boilerplate approval questions and lists of permissions never requested. Carry forward applicable grants and their sources, limits, refusals, pending decisions and concrete safety constraints.
- Cite the revision or documented exception, workspace gate result and paths to the manifest, workbench, owning specifications, criteria and profile index. Include decisions, deferred questions and the parallel development choice. For uncertain criteria give the first unresolved prerequisite and what to check before committing to that path.
- Preserve any authorized recording using the [handoff procedure](../hl-workflow-governance/references/execution-preparation.md), including its first-line marker.
