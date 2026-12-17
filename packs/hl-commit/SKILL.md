---
name: hl-commit
description: "Opt-in pack for git policy: repo-mode aware granular commits, one concern per commit, docs-before-code ordering, no unrelated dirty changes, and push only with explicit authorization. Enable with packs.enabled: [commit] and configure repo.* / project.language.commit; core skills work with this pack disabled."
---

# Commit (pack)

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

Use this pack for local staging and commits when `packs.enabled` includes `commit`.
The assigned delivery worker commits verified, in-scope changes at the [workflow checkpoints](../../skills/hl-workflow-governance/references/commit-boundaries.md) without asking for
separate authorization. Honor an explicit request to defer a commit. Push requires explicit
authorization covering the remote and branch.

## Step 0 — Resolve the work repo

1. Read `.factory/local.yaml`, use `factory resolve --work <work> --json`, then read the
   resolved Wiki home, applicable role memory and workflow profile. Reuse current results in
   a nested workflow. Before a user question apply the [shared questioning policy](../../skills/hl-workflow-governance/references/socratic-questioning.md).
2. Read `packs.enabled` from `.factory/factory.yaml`. When enabled, this pack owns commit
   packaging. When disabled, the workflow uses its normal project Git policy. To enable
   it, add `commit` to the list, run `factory upgrade --apply --work <work>` and check
   `factory doctor --work <work>`.
3. Require a passing doctor for this configuration and work repo before staging. If the
   machine config, profile or a required setting is missing, identify the key or failed
   check and route config or layout repairs to `$hl-factory-doctor`.

| Setting | Used for |
| --- | --- |
| `repo.mode`, `repo.wiki_path` | Locate the work repo in `mono` or `split` mode. |
| `repo.code_path` (mono), `repo.code_external` (split) | Locate the code checkout that owns the changes. |
| `repo.default_branch` | Identify the configured integration branch. Commit on the active task branch, including in a dedicated worktree. |
| `repo.commit.format`, `project.language.commit` | Write the subject and body in the configured format and language. |
| `security.forbidden_operations` | Enforce applicable path and content restrictions during staging. |
| `repo.remote` | Resolve the destination **only for an authorized push**. A local-only repository can stage and commit with this value empty. |

## Make a local commit

1. **Identify the change.** In each target repo inspect `git status --short -uall`, the
   working diff and any existing staged diff. Match changes to the task, owner and reviewed
   or tested sources. A revision plus relevant diff and new files normally identifies those
   sources. Follow the checkpoint's rules when acceptance explicitly needs an immutable source.
2. **Group and order.** Use one commit per concern. Follow the project's
   `<code_ai>/_blocks/commit-granularity.md`. Put constraints and contracts before dependent
   implementation, with config or cleanup before dependent content, removals before dependent
   additions and prerequisites before their consumers. Keep regression tests with their change
   and Wiki closure with its routing records. In split mode commit the Wiki and code in their
   respective repos. For five or more commits, show the grouping and proceed.
3. **Stage and inspect once per commit.** Stage explicit paths or attributable hunks. Inspect
   `git diff --cached` for scope, omissions, secrets and build or machine-local artifacts.
   Preserve pre-existing unrelated staged and unstaged work. Where both concerns touch the
   index, commit only the proven task scope or report the precise blocker. If staged content
   changes what was reviewed or tested, rerun the affected checks before committing.
4. **Commit and report.** Use a precise imperative subject of at most 72 characters. For
   `conventional` use `<type>(<scope>): <summary>` or `<type>: <summary>`; for `plain`
   use the summary. The [message guide](../../skills/hl-workflow-governance/references/commit-boundaries.md#write-messages-for-maintainers)
   covers the reason, change, verification and material gaps. Record each revision, scope,
   checks and remaining dirty paths in the existing handoff, pairing Wiki and code revisions
   when applicable. Skip empty checkpoints.

A failed required gate or hook blocks that delivery commit. Fix the cause or report it.
A hook bypass or a shared-history rewrite requires its own explicit authorization. If the
sandbox blocks a Git write, request access for the exact command. On resumption, check the
current diff and index before continuing.

## Push

Only after the user authorizes a push, resolve `repo.remote` and verify the intended commits,
source branch, destination branch and absence of unexpected changes. If the remote or target
is missing or outside the authorized scope, keep the commits local and identify what the
push needs. A worktree push must respect the Feature's merge boundary.

Use configured Git authentication. Retry a transient network error up to three times with a
short backoff. On a non-fast-forward rejection, report the divergence. Report the destination
and pushed revisions on success, or the still-local revisions and exact retry command on failure.
