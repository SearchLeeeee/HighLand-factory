# Workflow Governance — Entry Point

Use this page when starting or resuming work in an initialized work repo.

1. Follow the [shared startup procedure](../../../docs/skill-contract.md#3-skill-step-0-mandatory-preamble)
   in the factory checkout. When resuming, reuse current paths and applicable checks.
2. Find the owner in [Route the request](../SKILL.md#route-the-request). Use the owner's entry
   checks. For lifecycle work, read the resolved feature-workspace README and schema, the
   target manifests, and their required references. Use the workspace gate for that registry.
   Reuse a current pass from a full doctor or calling skill covering those exact inputs.
3. When resuming a registered task without its recording marker, use the target-specific
   read-only lookup in `$hl-feature-progress`. Each new workflow starts with debug off unless
   the user explicitly opts in at intake. An enrolled continuation keeps its existing flow ID.
   [Cross-session continuity](execution-preparation.md#cross-session-continuity)
4. Continue from the latest validated boundary. Check the source and conditions of inherited
   evidence, reuse settled decisions within their scope, and address the outstanding items.
   For parallel work, check dependencies, file and contract overlap, and worktree isolation.
   Coordinate writes to shared manifests and Git indexes even when code paths are independent.

The [workflow contract](workflow-contract.md) maps policy questions to their authorities.
The [commit checkpoints](commit-boundaries.md) define which verified work to commit locally.
Push requires explicit user authorization.
