---
name: hl-factory-init
description: Use when a user wants to create a new HighLand-factory work repo or attach the factory to an existing project. Runs a guided conversation to determine requirements, architecture, verification, security, governance and agent policy, calls the deterministic `factory init`/`factory adopt` engine, and for adopt mode dispatches read-only code-analysis subagents to fill the long-term wiki baseline before declaring init complete. This is the only skill allowed to bootstrap a work repo.
---

# Factory Init

Apply `skills/hl-workflow-governance/SKILL.md` (Implementation authority). During implementation the main session only coordinates, audits and dispatches. Assign all commands, edits, verification and delivery operations below to scoped workers. Never take over when a worker is unavailable.

On an initialized work repo run `factory resolve --work <WORK_ROOT> --json`, read `<wiki>/README.md` first, then the current responsibility’s page in `<role_memory>/` if present. Use the returned paths and follow `<FACTORY_ROOT>/skills/hl-workflow-governance/references/wiki-memory.md` for role routing and task experience.

## Decision guidance

Use the shared decision policy in `skills/hl-workflow-governance/references/socratic-questioning.md`. Ask only about consequential unresolved choices.

## What this skill is for

Turn a project idea (or an existing code + docs pair) into a **valid HighLand-factory work repo**:

- one git repo, `code/`, `wiki/` and sibling `workspace/` (or `split` mode with an external code repo),
- `.factory/factory.yaml` project config + `.factory/local.yaml` machine config,
- a complete wiki authority skeleton, `feature-workspace/`, `quick-workspace/`, `code-ai/`,
- `<workflow_profile>` digest,
- `AGENTS.md` / `CLAUDE.md` agent entry,
- a green baseline and `factory doctor` PASS.

This skill is the **conversation**. The engine (`factory init` / `factory adopt`) is the **writer**. Never hand-create the skeleton: it drifts from templates and fails the doctor.

## Hard rules

1. Group related material questions: start from detected facts and the user's answer,
   clarify the need or premise, then examine the relevant evidence or consequence. Explain why it
   matters. Offer 2-3 options only for an actual decision; recommendations are conditional and
   separate from the neutral question. Follow the shared questioning policy for panel formatting.
2. Detect before asking. Inspect the existing directory, git remotes, package manifests, CI files, existing docs, and licenses; present the detection as a proposal to confirm.
3. Never silently skip a P0 item. If the user says "decide later", record it as an explicit assumption in `<init_record>` and tell them the consequence.
4. Never store secrets, tokens, account numbers or private keys in committed files. Only references and policy go into `factory.yaml`.
5. Do not implement product features during init. Init ends at a valid baseline; the first change goes through `$hl-feasibility-grill` or `$hl-quick-change`.
6. Do not create a placeholder Initiative "for the project". The feature workspace starts empty and valid.
7. Get one explicit confirmation for the Step 4 plan. Reuse it for apply, baseline checks and mechanical repairs within the approved scope. Seek additional authorization for material changes to the target, scope or risk.
8. For adopt mode, init is not complete until the code-analysis phase has filled the wiki baseline (see `references/adopt-code-analysis.md`). Analyze code read-only and write the Wiki baseline, including the resolved `<project_facts>` page.

## Step 0 — locate the factory

1. Find the factory checkout: `factory --version` works if the installer ran; otherwise read `factory_root` from the work repo `.factory/local.yaml` if it exists, or ask the user for the checkout path.
2. Read `<factory>/docs/init-questionnaire.md` — it is the authoritative question bank and definition of done.
3. Run `factory --version` and confirm it satisfies the intended engine range.
4. If `<work>/.factory/factory.yaml` already exists, stop: this repo is initialized. Route to `$hl-factory-doctor` (or ask whether they intend a forced re-init, which requires `--force`).

## Step 1 — choose the mode

Detect which situation applies and ask only when the mode or target remains ambiguous:

- **New project** — empty directory or a directory with only a README. Use `factory init --mode new`.
- **Adopt existing** — an existing docs/wiki repo plus an existing code repo (possibly two repos). Use `factory adopt --work <docs-repo> --code <code-repo>`. After the skeleton is valid, this mode also runs a read-only code-analysis phase that fills the long-term wiki baseline.
- **Attach** — already initialized; route to `$hl-factory-doctor`.

For adopt, establish a recoverable Git baseline. Reuse the known SHA or a snapshot that points to it. Record the branch, SHA and any snapshot used, and identify dirty content separately. Create a local tag or branch only when needed for retention or recovery and covered by the approved plan. Preserve existing authoritative content.

## Step 2 — interview (P0)

Cover applicable P0 items in the questionnaire. Reuse detected facts and earlier answers.
Summarize detected settings and safe defaults in the plan for one confirmation. Ask focused
questions only about unresolved decisions that affect the result. Ask P1 items when the user
chooses full mode or a P0 answer leaves a real gap.

## Step 3 — write the answers file

Write a temporary YAML file (outside the work repo, e.g. under the system temp dir) shaped like a partial `factory.yaml`:

```yaml
project:
  name: Example
  slug: example
  one_liner: ...
  stack: [...]
  language: {docs: zh-CN, code: en, commit: zh-CN}
  license: MIT
  visibility: private
repo:
  mode: mono
  default_branch: main
owners:
  - {id: core, title: Core, paths: [code]}
commands:
  test: [...]
  verify: [...]
verification:
  isolated_env: local
workflow:
  quick_change: true
security:
  forbidden_operations: [...]
  sensitive_classes: [...]
```

Never put absolute machine paths or secrets in this file.

## Step 4 — plan and confirm

Run the dry-run and summarize:

```bash
factory init  --work <work> --answers <answers.yaml> --dry-run --json
factory adopt --work <docs-repo> --code <code-repo> --answers <answers.yaml> --dry-run --json
```

Summarize created files, existing files skipped and config warnings. The dry-run lists the renderer plan. Also disclose the project and machine config, state, init record and baseline writes, any missing ignore entries appended to `.gitignore`, and links the engine may append to existing Wiki navigation. In adopt mode, identify affected existing paths and the Wiki baseline additions. Include baseline checks, local Git setup and any needed local snapshot action. Get one explicit confirmation for the whole plan. If it looks wrong, fix the answers and preview the revised plan.

## Step 5 — apply

```bash
factory init  --work <work> --answers <answers.yaml>
factory adopt --work <docs-repo> --code <code-repo> --answers <answers.yaml>
```

Then immediately run:

```bash
factory doctor --work <work>
```

Doctor already runs the Wiki and workspace gates. Reuse those results while their inputs remain unchanged.

Repair loop: if a gate fails, fix configuration or the existing docs. Do not weaken the gate, do not hand-edit generated files. If the wiki gate fails because the existing wiki is incomplete, create the missing skeleton files from the factory template shape (the doctor will name the missing paths).

## Step 5b — Adopt code analysis (existing projects only)

Skip this step for greenfield `init`: there is no code to analyze.

For adopt, after apply and an initial doctor without blocking failures:

1. Read `references/adopt-code-analysis.md` completely.
2. Dispatch the analysis slices as **read-only subagents** — `repo-map`, `core-logic`, `data-contracts`, `operations`, `tests`, `security-privacy`, `domain-glossary`. Run them in parallel when the platform supports it. With one slot run assignments sequentially. Without worker capability, pause the dependent analysis.
3. Each subagent writes only `<work>/.factory/analysis/<slice>.md` and never edits code, wiki or git. If it cannot write files, it returns the fixed handoff and a designated documentation worker records it.
4. Synthesize the findings into the wiki baseline documents listed in the reference: `architecture/overview.md`, `domain/overview.md`, `implementation/overview.md`, `testing/overview.md`, `governance/runtime-and-operations.md`.
5. In the same pass update `<current topic index linked from the Wiki home>`, `<project_facts>`, all affected MOC links, and append the analysis summary to `<init_record>`.
6. Never invent behaviour: cite relative source paths, mark unknowns, record conflicts between README and code instead of repeating the README. Never write secrets or absolute machine paths.
7. Use `factory gate wiki --work <work>` when iterating on links. The final strict doctor covers both gates.
8. Report the documents written and the unknowns that need an owner decision in the handoff.

## Step 6 — green baseline

For every configured command, run it once from the correct directory and record date, environment, command, expected and observed result in `<baseline_evidence>`. Change `Status: pending` to `Status: passed` only when every configured build/test/verify command actually passes. If a command cannot run yet (greenfield), record that explicitly as a known gap and keep the status pending — doctor will keep warning.

## Step 7 — git and handoff

1. If the directory is not a git repo: `git init -b <default_branch>`.
2. Run `factory doctor --work <work> --strict` after baseline recording and local Git setup. A pending baseline or other strict failures leave initialization incomplete.
3. An initial local commit is optional. Push requires separate explicit authorization. Supply remote/push commands if relevant.
4. Produce a Chinese handoff prompt for the next session with the actual completion status. If initialization itself was
   the enrolled workflow, seal it here. The first independent product request starts with
   its own debug decision. Carry a marker only for an actual continuation of the originally
   enrolled scope, per `hl-workflow-governance/references/execution-preparation.md`.

```markdown
工作仓库 <path> 初始化状态为 <已完成 / 未完成及原因>（factory <version>，<mode>，<repo mode>）。

## 已确认
- 项目：<name>（<slug>）
- 代码：<code root>；Wiki：<wiki root>
- Owner：<ids>
- 门禁：<enabled gates>
- 基线：<passed / pending，原因>
- Wiki 基线（仅 adopt）：<analysis docs written>；未决未知：<items>

## 下一步
完成初始化后，请先从解析出的 Wiki 首页进入，按当前职责读角色记忆（如存在）和相关主题，然后使用 $hl-feasibility-grill 评估第一个需求，或使用 $hl-quick-change 处理一个边界明确的小改动。
任何实现前先运行 factory doctor --work <path>。
```

## Failure handling

- Config invalid: show the exact engine error and ask for the missing value.
- Template missing: the factory checkout is incomplete; tell the user to `git pull` the factory repo and rerun install.
- Existing files block the plan: report each path; for adopt this is expected. Never force unless the user explicitly says so after seeing the list.
- Gate fails: keep the gate enforced, report its exact failure and repair within approved scope. Ask only when a material decision or additional authorization is required.
- Interrupted run: inspect residual state before retrying. If config already exists, resume with `factory doctor` and the outstanding steps.

New projects use `factory.template: workspace-v2` with sibling Wiki and process roots. After init resolve paths and follow the generated home. Existing projects require an explicitly named semantic migration through `$hl-wiki-maintain`. Record accepted behavior in product topics and implementation observations in engineering topics. Code alone cannot establish a product promise.
