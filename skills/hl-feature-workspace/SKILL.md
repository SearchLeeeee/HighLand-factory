---
name: hl-feature-workspace
description: Use when a workflow skill needs to create, validate, transition, split, close or inspect an Initiative or Leaf Feature in the shared feature workspace. Wraps the single lifecycle state machine and its schema gate; it is the only skill allowed to change lifecycle state.
---

# Feature Workspace

On an initialized work repo use the current `factory resolve --work <WORK_ROOT> --json` binding. Consult `<wiki>/README.md` and the relevant page in `<role_memory>/` as needed. Follow `<FACTORY_ROOT>/skills/hl-workflow-governance/references/wiki-memory.md` for role routing and task experience.

## Questioning Style

Ask only about material unresolved choices. Use
`<FACTORY_ROOT>/skills/hl-workflow-governance/references/socratic-questioning.md`
(relative to the located factory checkout during bootstrap). Follow that shared policy for
chat, choice panels and workbench questions; preserve existing explicit authorization gates.

`<feature_workspace>/README.md` and `schema/feature-workspace-schema.md` are the workflow
authority. YAML manifests are lifecycle-state authority only; they never override product facts in
the long-term wiki.

Run `<FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py` through the Python
interpreter recorded in `.factory/local.yaml`, which must have PyYAML available. If the interpreter
cannot import `yaml`, stop and report the missing dependency instead of guessing manifest state. The
registry may reference Initiative and Feature manifests by relative path; validation and reporting
resolve those references recursively.

## Step 0 — Load factory context

1. Read `<work>/.factory/local.yaml`. If missing or unreadable, stop and tell the user to run
   `$hl-factory-init` (or `factory init`); never guess a path or interpreter.
2. Resolve `FACTORY_ROOT` (`factory_root`), `PYTHON` (`python`), and `WORK_ROOT` (the git
   top-level, or the directory containing `.factory/`).
3. Read `<workflow_profile>` under `WORK_ROOT`. It defines language, layout,
   owners, commands, the evidence root, gate switches and security boundaries. If it is missing or
   unreadable, stop and tell the user to run `$hl-factory-doctor`.
4. Run gates through the engine rather than composing paths:
   `factory gate workspace --work <WORK_ROOT>` (this runs `validate` against the registry) and
   `factory gate wiki --work <WORK_ROOT>`.
5. Take the scope-gate switches, review and verification policy, evidence
   root and the feature-workspace root from the profile. Pass the resolved `registry` directly to lifecycle commands.
6. If the profile or config contradicts the request, route to `$hl-workflow-governance` instead of
   improvising.

Fail closed: missing config, missing profile, a failing gate, or an unresolved language policy stops
the skill with one concrete repair instruction.

Within the same session, reuse already loaded context and successful doctor/gate results only
while the relevant configuration, manifests and checked sources are unchanged. Nested skill entry
alone does not require another run. A lifecycle or material change still requires its owning gate;
reusing preparation never replaces independent review or separated verification.

## Commands

```bash
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py validate --registry <registry>
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py report --registry <registry>
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py finalize-decomposition --registry <registry> --initiative <Ixxx>
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py merge-ready --feature <feature.yaml>
<PYTHON> <FACTORY_ROOT>/skills/hl-feature-workspace/scripts/feature_workspace.py initiative-merge-ready --registry <registry> --initiative <Ixxx>
```

Transition and integration commands take the same registry/feature/initiative arguments, plus
`--output` for the integration handoff and `--evidence` for the integration result.

The implementation coordinator decides and delegates. Only the assigned executor may run
mutating commands. Reuse valid entry checks. Run `validate` after manifest writes unless the
operation already checked the persisted registry and returned a successful receipt.

- For one delivery outcome use `register-single --registry R --title TITLE --owner OWNER
  --scenario SCENARIO --scores N N N N N N N N`. Pass every applicable `--hard-gate REASON`
  (refuses registration), and `--risk-check TEXT` for totals of 14 or more. The executor
  derives inputs from the decision already made. The single Leaf uses a generated compatibility
  Initiative and the normal integration PASS, merge authorization and retained history route.
- Use `summary --registry R --feature-id Ixxx-Fxx` for recorded status, combined registry/parent/Feature digest, five coverage
  signals and retained routing. Unknown evidence is not acceptance.
- After approval use `handoff --registry R --feature F --to TARGET --expected-phase P
  --expected-state S --expected-digest SHA256`. Targets in order are implementation, review,
  acceptance and ready-to-merge. Keep formal implementation-evidence and review-evidence
  context refs. Check actual review and acceptance verdicts before requesting advancement.
  The command completes the previous step and enters the next in one replacement; its
  receipt includes the completed phase and persisted gate result. Use existing transition
  commands for same-phase rework, blocking and resumption. Do not regress phases.
- After interruptions, inspect the persisted summary before retrying. A .writing guard records
  the writer PID. Only reclaim a confirmed stale guard after checking disk state. Reconcile
  unpublished registration folders before retrying. Never overwrite an existing container.

### Correcting a ready Leaf

Only after explicit authorization, verify the delivery has not merged and inspect downstream usage.
For an active registered `ready-to-merge / ready` Leaf use `reopen --registry R --feature F
--expected-digest SHA256 --reason TEXT` with the approved summary digest and concrete defect.
This is the sole exception to forward-only changes. Existing Initiative integration or a
dependent past intake requires separate resolution. Preserve prior reports as history.
Reopen returns to `implementation / in-progress`, resets coverage, retires prior evidence
references and clears current review, acceptance and closure. Register new implementation and
review references, obtain a fresh independent review round and use a new local acceptance
report path for separate verification. Verify the persisted receipt before resuming.
Start a fresh [rework resource inventory](../hl-workflow-governance/references/resource-cleanup.md)
and require its own cleanup, independent recheck and report before Goal completion.

### Independent review receipt

The executor starts each review or re-review with `review / in-progress` through the
handoff (first entry) or same-phase transition (rework, resume, or legacy in-flight
review). This issues a fresh review_round. Reopening acceptance in-progress also
rotates the round and clears previous acceptance, so re-review the changed scope.
Legacy completed acceptance records are not rewritten.

Before inspection, the independent reviewer runs `review-source --feature FILE` and
copies its three fields verbatim into the YAML header of the existing local
`review-evidence` Markdown file. Keep one current reference and preserve earlier
findings separately or below the latest verdict. The source digest uses the bound code
checkout's tracked and non-ignored new file contents, excluding the Wiki and process
roots. The reviewer inspects the same checkout the executor used. Before merge,
`review-source` automatically selects the registered `.factory/worktrees/<feature-id-lowercase>`
under WORK_ROOT and verifies repository, branch and HEAD. Split uses the worktree root,
mono uses its configured code subdirectory. An unexpected tree, missing managed
branch checkout or different repository blocks review. Shared checkout is used only
without the managed worktree and branch. The digest covers that checkout's entire
configured code scope because an incomplete changed-file list can omit dependencies.
Re-review affected changes before refreshing the digest.

```markdown
---
feature_id: I007-F01
review_round: "<review-source value>"
source_digest: "<review-source value>"
implementer: "<implementation agent ID>"
reviewer: "<separate review agent ID>"
independent: true
verdict: PASS
---
Scope, decisive observations, findings and remaining limitations.
```

Use FAIL or BLOCKED for outstanding issues. The gate checks distinct declared
identities, explicit PASS, a nonempty report, the round and current source. This
declaration does not authenticate the reviewer. The coordinator verifies actual
role separation and findings before authorizing the handoff.

The generated integration handoff carries declared acceptance goals and required context, with
manifest/evidence links resolved relative to its output file. These are source navigation and
inherited criteria, not proof that integration or prior-chain continuation passed. Select actual
continuation identities and record source changes in the existing plan/result mapping.

Transitions validate the candidate before persistence. With `--registry`, validate the complete
registry with that candidate substituted before atomically replacing the manifest. Validation or
write failure leaves the original file unchanged; dry runs apply the same checks without writing.
`merge-ready --feature` checks the individual Leaf only and cannot replace workspace validation,
dependency checks, Initiative readiness or merge authorization.

Acceptance lives at top-level `acceptance`, not inside `closure`: `passed` must be boolean and
only `true` means passed. A passed acceptance requires a non-empty `evidence` list of existing
files. Closure requires `canonical_docs`, `validation_evidence` and `tombstone_target`; validation
evidence must be a non-empty list of existing files. Evidence paths are relative to the owning
manifest. Canonical promotion targets need not exist before merge. Do not reinterpret a string,
number, missing file or directory as proof of acceptance.

## Formal Context References

Use `context_refs` when a future session must inherit decisions or authority documents that the
lifecycle manifest does not contain.

```yaml
context_refs:
  - path: feasibility/confirmed-constraints.md
    kind: prior-constraints
    required: true
```

- Resolve `path` relative to the manifest that declares it.
- Keep every reference inside the feature-workspace root. Use relative paths only.
- Set `required: true` for prior constraints, accepted decisions, or other inputs without which the
  next workflow must not proceed.
- Put conclusions shared by several Leaf Features into one Initiative-level authority document and
  reference it from the Initiative and every affected active Leaf Feature; do not duplicate those
  conclusions per Feature.
- Keep confirmed conclusions separate from recommendations and open questions.
- Persist human-readable content in the configured document language (or the user's language when
  the profile leaves it open) while keeping IDs, keys, paths, lifecycle enums, skill names and
  verdict labels in their stable ASCII form.
- Do not persist next-session prompts; generate them from current manifests and formal references
  with `$hl-feature-progress`.
- Treat a malformed reference, a required missing file, or a path outside the workspace as a
  blocking validation error.
- Never put retained `merged/completed` Feature source documents into an active Initiative or
  Feature `context_refs`; they are provenance only and the validator rejects them. Use canonical
  long-term wiki authority instead.

## Initiative Intake And Discussion Gate

Start with one concrete end-to-end acceptance scenario for the Initiative. The whole Initiative
can be delivered as one complete F01 when that scenario covers its intended outcome. Add another
Leaf only for independent delivery value, distinct business acceptance, or necessary risk or
authorization isolation. Keep layers, files, roles, parallel tasks and size-driven work inside
the Leaf. Determine the actual boundaries before allocating stable F IDs and recording
`depends_on` and `wave`.

Run Scope Gate for each candidate. Record `scope_gate.acceptance_scenario` for every active Leaf
and `scope_gate.split_reason` for each additional F after the first. Any hard gate yields
`must-split` at any score. Split along an actual delivery boundary or resolve the blocker first.
With no hard gates, every score yields `leaf`. At 14–24, record a short `scope_gate.risk_check`
describing the concrete additional acceptance needed for the risks. At 0–13 no risk check is
required by the score.

When every initial active candidate is confirmed as a Leaf Feature, run `finalize-decomposition`.
It stamps `initial_decomposition.scope_policy: delivery-outcome` on the new inventory. Only then
route the first dependency-ready Leaf to the discussion skill.

The validator rejects active Features in `discussion` or a later phase when the Initiative
decomposition is incomplete, the Feature is not a Leaf, or the applicable Scope Gate fails.
Completed legacy inventories without the policy marker retain their prior validation.
Transitioning into discussion requires `--registry` so the state machine can verify the parent
Initiative gate.

When `workflow.scope_gate.enabled` is false, record the policy reason in the Initiative manifest and
still run the structural split checks: a candidate that spans several independently valuable loops
or redefines several core contracts must not enter discussion as one Feature.

Update lifecycle state only at skill boundaries: skill start, skill completion, blocked, scope split,
acceptance and merge. Do not write question-level progress.

Never:

- treat an Initiative as an implementable Leaf Feature;
- enter detailed discussion before the Initiative initial decomposition is finalized;
- retain a `must-split` candidate as a discussion target;
- defer a current-loop requirement as a naked TODO;
- bypass the scope gate because a feasibility review was skipped;
- delete staged Feature documents during or after merge; retain them as historical,
  non-authoritative material;
- let retained source documents or lifecycle YAML compete with the long-term wiki after merge.

Stop on duplicate IDs, dangling or cyclic dependencies, illegal lifecycle values, missing next
actions, or closure-gate failures.

## File I/O Routing

Lifecycle changes belong to this skill's state machine and must be invoked through the configured
Python interpreter; never edit `phase` or `state` with generic write operations. Run `validate` after
each write without a persisted gate receipt. Manifest prose may be edited directly, but a
change that alters lifecycle meaning must go through a transition command instead.

After an authorized semantic merge and full Wiki gate, prepare the retained marker and semantic
route, finalize the historical manifest, then run the existing hl-history-trace checksum command.
Use `archive-record --initiative-manifest I --feature-id ID --merge-evidence RELATIVE_FILE`
to derive the external routing entry from the sealed files and integration PASS. It only emits
a candidate. The assigned executor applies it at the authorized switch, then validates the
registry, retained routing and Wiki. Missing or stale evidence prevents generating a record.
