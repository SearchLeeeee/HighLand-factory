# Workflow Contract

Use the [entry point](entry-point.md) for work-repo context and the [routing table](../SKILL.md#route-the-request)
to select a skill. Apply the contract at the boundary that owns the result.

## Delivery boundaries

| Boundary | What must hold | Procedure |
| --- | --- | --- |
| Initiative → Leaf discussion | A complete inventory with stable IDs, admissible Scope Gates, declared dependencies and a dependency-ready Leaf. Validate older inventories under their recorded policy. | [Initiative intake and discussion gate](../../hl-feature-workspace/SKILL.md#initiative-intake-and-discussion-gate) |
| Discussion → profiles → implementation | Resolve material choices and respect the authorized scope. Validate documents and role routing. Provide a copyable prompt and stop. The user starts implementation in a new session. | [Discussion handoff](../../hl-feature-discuss/SKILL.md#handoff-prompt) · [Profile completion](../../hl-feature-profile-generate/SKILL.md#session-boundary) |
| Implementation → Leaf delivery | Required review, acceptance, evidence and closure precede `ready-to-merge / ready`. Keep one implementation goal through the workspace gate and verified cleanup. | [Lifecycle transitions](../../hl-feature-orchestrator/SKILL.md#lifecycle-transitions) |
| Leaf delivery → Initiative integration | All active Leaves are ready. Integration covers the cross-Feature criteria, including any required continuous sequence, in a new immutable evidence root. Register the passing result against the sources actually tested. | [Initiative integration](../../hl-initiative-merge/SKILL.md) |
| Integration → Wiki merge | The aggregate readiness gate covers the batch and merge authorization covers its scope when required. Each Leaf closes in dependency order after the semantic merge, affected MOC updates and full Wiki validation. On failure keep the Leaf ready and preserve its source. | [Wiki merge and registered closure](../../hl-wiki-merge/SKILL.md#registered-feature-closure-gate) |
| Quick Change or manual refactor → delivery | A Quick Change is locally repeatable within the hard gates. A refactor needs an explicit request, terminal Initiatives and user-selected changes. Both verify the affected behavior before closing. | [Quick Change](../../hl-quick-change/SKILL.md) · [Manual refactor](../../hl-refactor/SKILL.md) |

## Shared authorities

- [Resource cleanup](resource-cleanup.md) gates Goal completion across implementation,
  rework, merge and integration independently of lifecycle gates.
- [Questions and workbench persistence](socratic-questioning.md) cover interactive and batch
  modes, reuse of settled answers, save timing and decisions that need explicit user input.
- [Execution preparation and handoff](execution-preparation.md) covers source identity,
  independent verification, evidence reuse, changes to continuity and recording opt-in.
  Each Leaf criterion has one owning implementation document. Follow the [implementation plan](../../hl-feature-orchestrator/SKILL.md#feature-implementation-plan) when propagating a change to that criterion.
- [Frontend design](frontend-page-design.md) covers design discussion, acceptance of affected
  states and merging an accepted draft into the main design before the first canonical Wiki edit.
- [Commit checkpoints](commit-boundaries.md) specify local commits and message content.
  Commit verified work in scope without separate approval. Obtain explicit authorization for
  each push scope. Worktree merge-back and [worktree retirement](worktree-lifecycle.md) have
  their own readiness and authorization conditions.
- [Wiki memory](wiki-memory.md) and [history lookup](../../hl-history-trace/SKILL.md) distinguish
  current authority, task experience and retained provenance. Implementation and reporting use
  current manifests and canonical Wiki documents.

## Policy Values Read, Never Assumed

| Value | Read from | Effect |
| --- | --- | --- |
| `workflow.scope_gate.enabled` | `workflow-profile.md` | whether Scope Gate blocks discussion entry |
| `workflow.quick_change` | `workflow-profile.md` | whether the bounded quick-change path exists at all |
| `workflow.review_required` | `workflow-profile.md` | whether independent review is mandatory |
| `workflow.verification_separate` | `workflow-profile.md` | whether verification runs in a separate session |
| `workflow.merge_requires_authorization` | `workflow-profile.md` | whether merge needs explicit user authorization |
| `workflow.initiative_integration_required` | `workflow-profile.md` | project integration policy. The built-in `initiative-merge-ready` command always checks the registered PASS and local evidence. |
| `workflow.process_workspaces` | `workflow-profile.md` | explicit additional Wiki-relative process roots; built-in roots stay excluded |
| `verification.evidence_root` | `workflow-profile.md` | where immutable integration evidence is written |

Existing configuration may still include `workflow.scope_gate.split_default` for compatibility.
New templates omit it. It has no effect on delivery-outcome Scope Gates.

## Change Surface

| Concern | Authority to update and check |
| --- | --- |
| Lifecycle, intake, transitions and evidence-file validation | [State machine](../../hl-feature-workspace/scripts/feature_workspace.py), its tests, the workspace README/schema and affected skill. Registry-backed transitions validate the candidate before replacing the manifest. |
| Wiki inventory, reachability, semantic merge and retained-source routing | [Wiki merge](../../hl-wiki-merge/SKILL.md), its inventory and validator scripts and their tests. |
| History lookup | [History resolver](../../hl-history-trace/scripts/trace_feature_history.py) and tests. |
| Manual maintenance selection and recovery | [Refactor skill](../../hl-refactor/SKILL.md), run helper and tests. |
| Wiki process-workspace exclusions | [Shared resolver](../../../engine/factorylib/workspaces.py), layout generation and Wiki consumers. |
| Operator steps or handoff | The owning skill. Update the route, entry point or boundary above only when its interface changes. |
| Commit packaging | The generated `<code_ai>/_blocks/commit-granularity.md` and [optional commit pack](../../../packs/hl-commit/SKILL.md). |
| Actual project state | Current registry and Initiative/Leaf manifests. Mutate through the owning lifecycle command. |
