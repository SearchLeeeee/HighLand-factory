# Execution Preparation And Handoff

Apply only sections needed by the current plan and criteria. Use project facts from the
workflow profile, local configuration, build inputs and formal task sources. Keep existing
authorizations and project/pack service controls. Use existing plans and handoffs, with no
new gate or report. Documentation-only work needs no application runtime.

## Check Acceptance Feasibility

At discussion wrap-up, start with the least certain outcome. Track gaps by concrete passing
scenario until the owning document assigns a stable criterion ID. Use that ID thereafter.
At implementation entry use the formal criteria and recheck only open or changed assumptions.

1. Identify the object, sample, window and inputs. Check who can trigger the operation,
   which deployed version and client support it, and where the linked result should appear.
   Flag missing functionality and user-only actions early. Service health alone proves neither.
2. Use existing evidence, then the smallest authorized read-only check that resolves a gap.
   Do not consume a one-use sample or perform a real write during discovery. Distinguish
   prerequisites already available from capability the implementation must add.
3. If success depends on an event nobody can force, decide the evidence path before waiting.
   Historical replay shows behavior on those inputs. A controlled trigger can prove a branch.
   Neither proves a new live event, and mocks alone cannot establish a real integration.
4. State when to stop, which substitute is permitted and what would remain unverified.
   Use an authorized fallback when its conditions hold. Resolve material ambiguity early.
   Changing a criterion or deferring a required check needs user agreement and updated
   formal criteria before claiming completion. Otherwise keep the gap open and continue
   independent work.

## Prepare Once For The Required Path

The coordinator assigns one role to prepare the required environment and identify who will clean
up each resource. Others consume that handoff rather than independently installing dependencies,
starting equivalent services or initializing the same store.

Before an expensive install, build or acceptance run:

1. Identify the required surface and isolation from the actual criteria. Select the project's
   supported executable, version and command from its existing configuration, lock files and
   maintained instructions; do not default to the first global executable on PATH.
2. Inspect the applicable existing toolchain, cache, build or runtime. Use the smallest checks that
   decide suitability: version/identity, required input changes, configuration, health, resource
   ownership and the client's actual tool discovery or permitted read-only operation. If a
   temporary/output directory is needed and access is uncertain, probe creation/readback/removal
   of a disposable file in the task-owned directory before a long run. Do not probe real data.
3. Repair only a missing or disproven prerequisite through the supported project setup path and
   existing authorization. Do not update locks, change acceptance surfaces, relax permissions or
   disable checks to obtain a successful preflight. Preparation cannot grant missing permission.
4. Put the useful outcome in the existing plan or handoff: configuration/command references,
   applicable source/build identity, prepared resources and owner, observed check result, remaining
   prerequisites and reuse limits. Include only facts the next role needs; omit inapplicable parts.
   No extra inventory, receipt, hash layer or mandatory preparation file is required.

Readiness checks never establish business acceptance.
Keep machine-private paths, endpoints, credentials and raw sensitive logs in the project's ignored
local configuration or permitted private handoff. Persist only allowed references and synthetic
evidence in versioned task documents.

### Group Foreseeable Permission Questions

The preparer checks permitted evidence through acceptance, including discussion and earlier
handoffs. Reuse valid grants within scope, never across Leaves. In the plan or handoff
distinguish unasked, pending, refused and granted items with source, scope, expiry and
remaining budget. Do not repeat pending or refused requests.

If needed, give the coordinator one itemized request covering all related decisions possible
now. List each shared dependency once with affected tasks, environments and shared limits.
Include probes needing consent, deployment, data transfer, costs and foreseeable options for
missing samples or services, resource conflicts, limited retries, retention and cleanup.
Give each trigger, target, effect and limit. Recommend the minimum and allow individual
changes or refusals in one reply. Keep unrelated requests, mandatory per-action confirmations
and host command reviews separate.

Ask again only for newly actionable gaps or changed scope. Check triggers and current
authority before acting. On revocation, expiry or budget exhaustion stop the affected
actions. Continue independent work.

## Reuse At The Appropriate Level

Reusing a toolchain or download cache does not imply reusing a build, running process or dataset.
The receiving role independently checks only the conditions relevant to the next operation:
use current observations from the handoff where applicable, rather than replaying every probe
merely to acknowledge receipt.

- Existing tools/caches remain usable while their configured versions and access remain suitable.
- A build remains usable when its source, dependencies and build inputs meet the criterion; a tag
  or unrelated HEAD change alone neither proves nor disproves that. Use existing revision/diff and
  build evidence rather than another build merely because the role changed.
- A running environment also needs the required configuration, health, known ownership and state.
  Preserve a required clean baseline, session identity or continuous sequence. Shared mutable
  state requires sequenced consumers or separate state/process resources as the contract demands.

The designated owner manages shared configuration, start/stop and baseline resets. Consumers
perform the test or business calls already authorized by the plan, respecting its state/isolation
conditions; normal consumption needs no extra owner handoff. A new role or session is not an
automatic teardown trigger. Transfer management ownership explicitly when it changes; check which resources
survived an interruption before continuing. Stop only confirmed task-owned resources when their
last required consumer has finished. For implementation, rework, merge and integration,
start the [resource inventory](resource-cleanup.md) before provisioning and carry it
through every worker handoff, independent recheck and Goal completion.

For each reused result, cite the criterion covered and why source, dependencies, permissions,
configuration, object and state still apply. Recheck changed conditions and dependent paths.
Keep unaffected results. Never reuse a stale verdict or skip a required fresh check.

## Overlap Preparation, Preserve Judgement Order

Source survey and safe prerequisite preparation may overlap when they do not change the same
files, resources or required state. A reviewer may read the contract and prepare checks early;
formal review judges the identified, stable implementation. A separate verifier may prepare
tools, permitted synthetic resources and a coverage plan while implementation/review proceeds,
but final acceptance starts only after required review passes. Preparation is never reported as
acceptance, and stale preparation is repaired before use. If even preparation would alter a
required baseline or interfere with another role, sequence or isolate it instead.
Warm only stable dependencies/caches or reuse an already suitable build. Do not produce the final
reviewed/accepted artifact from source inputs still being edited; wait for the relevant inputs to
stabilize, then build only what changed.

Use one canonical implementation plan. Reuse current source surveys and owner proposals for the
same scope; request only missing or changed input. Do not create an extra planning or confirmation
turn merely to change a role label. Every implementer still checks the approved plan and assigned
write scope before editing; missing authority, changed contracts and scope conflicts stop the
affected work. Independent review and separated verification remain independent roles.

## Hand Off The Delta And Remaining Work

Make one role handoff sufficient without the prior chat. Cite the current plan, source and
changes, actual commands, exit codes, evidence, reusable resources and cleanup owner.
State the critical conditions directly with their source sections, including required
object, artifact, session or sequence continuity. Separate confirmed constraints from proposals.
Link each relied-on result to its actual scope, source/run/version, reuse conditions and
continuation entry. Use allowed local references for private locations. Treat lost access,
unproven claims and missing checks as gaps. Give the next action and its prerequisites.

Dispatch the next permitted role when inputs, documentation, source stability and gates allow.
Use current reading notes to locate changed or uncertain parts. The receiver checks decisive
claims against manifests, contracts and original evidence. The coordinator retains cross-step
conditions. No acknowledgement turn, repeated inventory or duplicate report is needed.
After repair, re-review and re-verify affected findings and their dependent paths.

## Resume On Changed Conditions

Before pausing, save the phase, last verified result, outstanding checks, blocker, applicable
permissions and exact event that permits the next action in the existing handoff.
On return, compare the persisted summary and handoff with new input or receipts first.

- An unchanged automatic wake needs no redispatch, probe or reminder. If the user asks to
  continue and the condition may have changed, perform the smallest permitted check for it.
- Reconcile affected versions, authority, surviving resources, ownership and prior outcomes.
  Resume only work unlocked by the change. Preserve pending decisions and valid evidence.
- Keep a capable owner for continuing work. After a phase change, supply only the necessary
  roles with the compact handoff. Confirm the previous writer has stopped before transferring
  ownership. Avoid waking idle roles just to restore history.

## Cross-Session Continuity

Decide debug recording once, at intake for each independent workflow (including Quick
Change). Default to off, silently, even in the same chat, workspace or Initiative as a
recorded task. Only an explicit request from the user at that workflow's start authorizes
`factory debug flow start`. Choose a fresh flow ID. When the opening request omits debug,
use the ordinary workflow commands throughout; create no recording, emit no marker and
do not enable recording mid-flow. Prior chat instructions, old handoffs and open ledgers
are not preferences to inherit.

For opted-in work on a registered Initiative or Leaf, pass `--scope <full-ID>` at start,
using the canonical work root and registry. Bind to the requested Leaf when the request
covers that Leaf alone. An Initiative enrollment covers its registered children. If formal
registration comes after intake, declare `--pending-scope initiative` or `feature` at
start and use `factory debug flow bind` with the same recording coordinates as soon as
the authorized ID is registered. Ordinary unscoped tasks use the original start command.

On a fresh continuation resolve the target using the validated registry. Read
`factory debug flow lookup --work <WORK_ROOT> --registry <registry> --scope <full-ID>`
and reuse its flow ID and records root on a match. A lookup recovers the opening
authorization for that scope. Only link a parent event when a specific handoff
supplies it, since parallel branches can share a recording. If the result is null, continue
with the ordinary commands unless a current handoff explicitly continues an unscoped
recording. On conflict or ambiguous identity, resolve the actual task before writing
debug events. A recovered parent recording stays open across individual Leaf completions.

When continuing the same opted-in work (including a child dispatch or its current
`factory-flow <id> <phase>` handoff), use the existing flow ID and write evidence through
`factory debug flow` from the agreed work root. Read `<FACTORY_ROOT>/docs/flow-eval.md`
for syntax. Every participating client or role uses the same flow ID and records root.
Use `begin/end` at meaningful phase or task boundaries, `run` around actual tests,
builds and gates, and `note` for consequential decisions, blockers, retries, deliveries
and handoffs. Attach the actual deliverable with `--artifact` at first delivery and on
revision. Include the upstream event via `--parent` when one is provided. Record observed
results as they occur. Flag a missed recording in the usual handoff.

Prepend `factory-flow <same-id> <next-phase>` **inside** each copyable or authorized
dispatched prompt continuing the work, including child tasks and parallel roles. Carry
the common WORK_ROOT, any explicit `--records` location, and the dispatch or handoff
event number. Tell the receiver to continue recording with `factory debug flow` using
its own role label. Scope propagation to the selected workflow; the audit is read-only.

At final completion or cancellation of the enrolled workflow, the designated delivery worker
finishes its outstanding evidence and runs `factory debug flow seal` for that ID. Use
`--incomplete` if the workflow truly ended with unfinished steps. A phase end, pause
or same-workflow handoff is not final closure. Drop the recording coordinates at the
workflow boundary; a handoff suggesting a separate next task carries no debug marker.

Carry the [existing handoff](#hand-off-the-delta-and-remaining-work) across sessions even
when debug is off. [Resume only affected work](#resume-on-changed-conditions).

## Evidence Source Changes

If the selected evidence/state becomes unavailable, or work switches to a recreated scenario,
reset baseline, different artifact or session, preserve the old observations and record the change
where that work is already tracked:

- Identify the reason and old/new source, with only the identities needed to judge applicability.
- Explain which continuity conditions remain proven or were lost, and the affected criteria/rows.
  Same labels, manually reused IDs or the same code do not by themselves establish state lineage.
- Update the relevant assumption/decision and revision in the existing plan when its selected
  source changes, and synchronize the acceptance/result mapping. Keep unaffected valid results.
  Do not rewrite the original run or carry its PASS onto an unproven changed claim.
- Judge the new evidence against the original criterion. A fresh scenario may prove capability;
  it proves continuation only with the required lineage and linked conditions. A different physical
  instance can qualify when that lineage is demonstrated and the criterion permits it. Keep a
  missing required connection unverified/blocked and execute only the affected missing path.

The coordinator and independent verifier assess that impact; neither a replacement source nor
the implementer's summary grants acceptance. Source changes within existing authorized scope do
not require another user approval. If the goal, acceptance condition or permission must change,
use the existing decision/authorization boundary, retaining any authorization that already covers
it. Continue independent work and preserve the existing lifecycle owner and gates; add no status,
source registry, hash requirement or extra report.

## Diagnose Waiting Instead Of Repeating Work

Prefer completion notifications or a bounded wait that wakes on a result. Otherwise check
the existing task at intervals appropriate to its phase and expected duration. Preserve
project/tool timeouts. Never duplicate a running task or extend a wait without progress.
Requested wait duration does not measure idle time. A timeout cannot establish success.

For a write with an uncertain outcome, look up the original request ID and receipt before
retrying. If the effect remains unknown, stop that path until duplication can be ruled out.
At a stall, preserve the last output and distinguish environment, access and fixture failures
from product defects. Retry only after a relevant change or for a distinct, bounded diagnostic
purpose within authorization. If inputs, failure and hypothesis are unchanged, identify what
would change the result and continue independent work.
