# Workflow Governance — Entry Point

Load factory context first: read `.factory/local.yaml`, then
`<workflow_profile>`. If either is missing, stop and route to `$hl-factory-init`
or `$hl-factory-doctor`; do not reconstruct values from memory, chat history or directory guesses.

This page is a fresh-session map. It does not restate every procedure. `$hl-workflow-governance`
owns routing and workflow maintenance; the skill named for the current action owns its detailed
steps; executable and schema authorities below own machine-enforced behavior.

## Fresh-session entry

At each new workflow's intake, debug defaults to off and requires an explicit opening
request. A current handoff continuing an enrolled workflow carries its existing flow ID.
For a registered task resumed without a marker, recover any existing enrollment with
the target-specific read-only lookup in `hl-feature-progress/SKILL.md`.
Apply [Cross-Session Continuity](execution-preparation.md#cross-session-continuity) through final closure.

1. Read `<feature_workspace>/README.md` and
   `<feature_workspace>/schema/feature-workspace-schema.md`.
2. Read `$hl-feature-workspace/SKILL.md` for lifecycle commands and the
   `$hl-workflow-governance/SKILL.md` for request routing and maintenance.
3. Run `factory gate workspace --work <WORK_ROOT>`. Use the registry and current manifests as
   lifecycle authority; narrative reports are not state.

## Route

Use `$hl-workflow-governance/SKILL.md`'s request table to select the owner: Feature workspace,
Feature discussion/orchestration, Initiative integration, wiki merge, history trace, Quick Change,
explicit manual refactoring, or workflow maintenance. Do not carry out a Feature transition in
the routing skill. `$hl-refactor` requires a user request and all effective Initiatives closed;
Initiative completion never invokes it automatically.

## Parallel work and coordination

Owner IDs identify responsibility; sharing an owner ID does not exclude parallel work. With
satisfied dependencies, independent worktrees may change independent implementation paths and
contracts. Coordinate changes to shared work-root files and Git merge/index operations as
necessary, and preserve existing lifecycle, review, verification and authorization gates.

## Shared invariants

- All workflow questions follow [Socratic questioning](socratic-questioning.md): grounded,
  neutral inquiry into concepts, assumptions, evidence, alternatives and consequences, with
  direct explicit authorization at existing permission gates. The same reference owns discussion
  save timing: accumulate answers in the conversation, then consolidate at wrap-up or before a
  required boundary, without routine per-answer file reads and writes.

- Use minimum sufficient verification: one identifiable source target, applicable evidence reuse,
  affected checks and risk-based sampling. Do not default to layered hashes, repeated freezes, fresh
  clones or full reruns. Repair evidence gaps locally, retain failure facts, and keep safety,
  independent judgement, machine gates and authorization. No new mode or approval is required.

- Reuse unchanged context and successful checks across nested skills in one session; reload and
  recheck affected inputs after changes. Reuse supported toolchains and suitable healthy test
  environments while preserving required state/session isolation. Check required external clients
  early, without mandating a product or GUI.
  Use [Execution Preparation And Handoff](execution-preparation.md) for preparation ownership,
  suitability checks, safe overlap and concise role handoffs; no separate environment report.
  Its cross-session rules carry critical constraints, evidence scope/continuation entries and
  unverified work; source changes update the existing plan/result mapping without a new approval.
- Inherit explicit same-Initiative discussion/handoff preferences from a current workbench, formal
  reference or handoff. Do not repeat a settled choice merely for a new Leaf; preference is not
  authorization. Profiles and their gate must complete before implementation handoff.
- Acceptance requires boolean `true` and actual evidence files; ready closure also requires actual
  validation evidence. Registry-backed transitions validate the full candidate before atomic
  replacement, leaving the original unchanged on rejection. Planned canonical targets may be absent.
- Plans and role handoffs link to the current Leaf acceptance criterion by ID. Synchronize the
  affected material and tests after a criterion change and before resuming or closing that item.
- At [workflow commit checkpoints](commit-boundaries.md), the coordinating agent commits the
  verified task scope locally without separate commit approval and carries the actual revisions forward.
- Integration matrices preserve confirmed same-object/artifact/session/sequence requirements;
  historical capability evidence cannot relax those conditions.

- Start Initiative intake with one concrete end-to-end acceptance scenario. One complete F01 can
  deliver the entire Initiative. Use the Scope Gate to resolve blockers and establish delivery
  boundaries before assigning F IDs, then register dependencies and waves and finalize before
  Leaf discussion.
- For Quick Change, define scope, fix and verify. Ask only about material ambiguities affecting
  implementation, acceptance or authorization. Update the Wiki when current authority needs to
  change.
- For page changes, use the [frontend page design rules](frontend-page-design.md) before settling implementation details. Carry any changed draft and its main board destination through the handoff so the merge owner can apply and verify the accepted design before writing the Wiki.
- After discussion approval, completed implementation documents lead automatically to Code AI
  profile generation in the same session, with no further phase confirmation. Preserve the
  state-machine boundaries, required inputs and workspace gate; honor explicit scope or pause
  instructions. Application-code implementation still starts in a new session after profiles.
- Dependencies count as satisfied only after acceptance and closure are complete.
- An Initiative merge requires every active Leaf ready, new Initiative integration evidence, a
  passing merge-ready gate, and the required authorization.
- Per Feature, merge semantic content, update affected MOCs, pass the full long-term wiki
  validator, retain the source, then switch authority and close the Feature.
- Before merging, scan the registered Initiative and each in-scope Leaf task root separately
  for experience using the `$hl-wiki-merge` preflight.
- Wiki content validation is not a lifecycle state. A failed validator keeps the Feature ready and
  blocks authority switch and closure.
- Keep future work and maintenance evidence in their registered process workspaces; keep the
  canonical wiki as current authority. Retained sources are history only. Resolve exclusions
  from the shared workspace registry, never a directory-name heuristic.
- Manual refactoring records its own candidates, user selection and evidence. It never reopens
  completed Initiatives, repeats their historical authority switch, or relaxes Quick Change's
  hard gates. Future workflow-rule improvements belong to a separate session.
- Before workflow maintenance, state compatibility and fail-closed behavior, update every owning
  surface, and keep generic documents free of project-specific facts.

Detailed worktree rules live in `references/worktree-lifecycle.md`.
Shared policy details and change-surface ownership live in
`references/workflow-contract.md`.

## Authorities

- Lifecycle state machine: `<FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py`
- Long-term Wiki validator: `<FACTORY_ROOT>/skills/hl-wiki-merge/scripts/validate_llm_wiki.py`
- Semantic merge workflow: `$hl-wiki-merge/SKILL.md`
- Provenance resolver: `<FACTORY_ROOT>/skills/hl-history-trace/scripts/trace_feature_history.py`
- Manual maintenance run: `<FACTORY_ROOT>/skills/hl-refactor/scripts/refactor.py`
- Process-workspace registry: `<FACTORY_ROOT>/engine/factorylib/workspaces.py`
