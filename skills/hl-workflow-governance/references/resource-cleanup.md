# Resource cleanup before Goal completion

Apply this procedure from the first dispatch through the **last** operation in each
implementation, rework, merge (standalone code, worktree or Wiki) and integration run.
It applies to the delivery objective even without a host Goal. Ready, integration PASS,
a clean Git status, a merge or a successful commit never satisfies this condition.
Keep lifecycle and acceptance records unchanged by cleanup.

## Track each run

- Assign a unique run ID before dispatch. Keep it on continuation of the same run.
  Never reuse a prior run ID or receipt for a new attempt under the same Goal and flow.
- Name a cleanup owner and a separate verifier who did not perform the cleanup. Reuse
  qualified workers. Include inventory, safe removal, independent live verification and
  a user-visible report in the objective and assignments. Keep one Goal across nested
  work. Track each applicable flow separately, including retries and interrupted workers.
- Before creating resources, capture a scoped baseline on each host. Give workers
  distinct locations or labels. Record host/context, stable ID or resolved path, owner,
  creation evidence, consumers and retention needs as resources appear. Include child
  and tool-created artifacts. Return changes and evidence pointers at each handoff.
  Keep secrets out of records. Preserve this inventory across interruptions.
- Reconcile worker records against live state before cleanup. Inspect task paths in
  work and code roots, their parent and configured temp locations, including ignored
  and untracked files, remote/NAS staging paths, processes, listeners, leases, browser
  sessions and every Docker context used. Inspect stopped containers too, along with
  images, networks, volumes and mounts. Names and timestamps alone cannot prove ownership.
  Recover missing baselines from reliable prior evidence or flag the gap.

## Remove and independently recheck

1. After a Leaf reaches Ready and passes its workspace gate, **notify the user first**
   as specified in [Final Handoff](../../hl-feature-orchestrator/SKILL.md#final-handoff).
   For all flows, clean idle resources even on failure or interruption. Preserve required
   continuity until the last consumer finishes. Revisit deferred items after delivery,
   conflict resolution, validation, retries and any later work that can create residue.
2. Within authorization, delete disposable files and directories after checking resolved
   boundaries and links, release leases, close task sessions and stop owned processes.
   Remove disposable containers, then unused task-only images, networks and volumes
   after checking references and persistent data. Stopping a container does not remove
   it. Never prune globally, sweep by prefix, force removal or delete shared data.
   Apply [worktree retirement](worktree-lifecycle.md) separately.
3. Preserve deliverables, evidence, user and shared resources and documented required
   retention. Record the actual basis, owner and any handoff or expiry. A deletion
   failure, missing access, unknown ownership or pending consumer without a confirmed
   transfer is unresolved. Preserve the item and block completion, even when its removal
   needs approval. Continue other safe work.
4. A different worker performs a fresh read-only inventory on the same hosts and
   contexts. Compare baseline, pre-cleanup inventory, worker records and live results.
   Check each identity, absence or release, retained justification, and **unlisted**
   leftovers. Confirm processes/listeners and leases are released and removed Docker
   objects are absent. A failed query is not an empty result. Preserve observations,
   timestamps and verifier identity. Return discrepancies for correction and repeat
   affected checks. Require this review even when no resources were created.

## Validate, report and close

Have a worker maintain a UTF-8 JSON record per run and flow under
`cleanup/<run-id>/<flow>.json` in an authorized durable evidence location outside scratch,
sealed integration evidence and archived Feature trees. Use fresh run IDs on rework or
rerun. Carry previous outstanding items forward. Record paths in the session handoff.

| Field | Required value |
| --- | --- |
| `goal`, `flow` | Host Goal ID or stable session and objective reference when unavailable. Use `implementation`, `rework`, `merge` or `integration` for the flow. |
| `run` | Current run ID from the assignment, matching the record directory. |
| `cleaner`, `reviewer` | Distinct, traceable worker identities. |
| `before`, `after` | Distinct references to the pre-cleanup inventory with baseline and the independent live recheck. |
| `scopes` | Object with `local`, `remote` and `docker` evidence references. Explain any unused scope. |
| `resources` | Array of objects with unique `id`, `status` (`removed`, `released` or `retained`) and `evidence` reference. Include `reason` for every retained item. Supply top-level `empty_reason` for an empty array. |
| `reviewed`, `unresolved` | Array of independently checked IDs covering exactly the inventory and a separate array of outstanding issues, empty to pass. |
| `report` | After sending, reference the visible update by message ID or session, turn and timestamp. |

Run both checks for **every** applicable record. Supply the expected objective, run ID and flow
from the assignment independently of the record.

1. Before reporting, dispatch a worker to run
   `<PYTHON> -I -B <FACTORY_ROOT>/engine/goal_cleanup.py --goal <ID> --run <RUN_ID> --flow <FLOW> --record <PATH> --pre-report`.
   Require exit 0 with `PRE_REPORT` and inspect the evidence. The checker validates the record structure.
   The coordinator must verify actual scope, independent observations and completeness.
2. Send a user-visible progress update with scope, removals, releases, counts, retained
   items and reasons, residual issues and the independent verdict. Explicitly report
   zero actions. Combine flows in one update if appropriate. On failure report the
   blocker and resume point without claiming success.
3. After the successful update, have the worker record its reference and rerun the
   same command **without** `--pre-report`. Confirm exit 0 with `PASS`, unchanged reviewed facts
   and actual delivery of the matching message before marking the Goal complete.
   Never substitute the planned final reply for this update.

Missing evidence, unavailable verification, failed checks, unreported changes or
unresolved residue prohibit completion. Resume from the inventory, recheck any changes
and repeat reporting and validation as needed. Apply the host's blocked-status rules.
Do not replay successful lifecycle writes. Only the coordinator may close the Goal
after all other delivery requirements also hold.
