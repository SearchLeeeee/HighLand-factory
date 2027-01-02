# Feature 工作区使用手册

## 这套工作区解决什么问题

Feature 工作区管理「尚未进入长期文档」的需求。它重点解决三类问题：

- 原始需求过大，一次只能交付一部分，剩余事项散落在聊天和代码 TODO 里。
- 讨论或实现期间发现新边界，却没有形成可追踪的后续需求。
- 多个需求串行或并行推进，接手者无法快速判断进度和下一步动作。

这里保存的是需求从提出到合并期间的工作状态。功能完成并合并到长期 Wiki 后，长期
Wiki 重新成为唯一权威，本目录的材料降级为非权威历史。

## 权威边界

| 阶段 | 事实权威 |
| --- | --- |
| 需求定义期间 | 长期 Wiki 描述当前系统；本目录描述准备引入的变化。 |
| 验收完成但未合并 | 本目录是「待合并变化」的权威；长期 Wiki 仍是已落地系统的权威。 |
| 合并完成后 | 长期 Wiki 是业务、契约、实现、测试和运维的唯一权威。 |

本目录的任何内容都不能在合并后覆盖长期 Wiki。

## 目录结构

```text
feature-workspace/
  README.md                       # 本文件：使用手册
  registry.yaml                   # 全局登记：Initiative 列表 + feature tombstone
  migration-candidates.yaml       # 历史 deferred 候选项，需人工确认才能升级
  schema/feature-workspace-schema.md
  initiatives/
    initiative-i001-example/
      initiative.yaml             # Initiative manifest（无 README.md）
      features/
        feat-i001-f01-example/
          feature.yaml            # Leaf Feature manifest（含 closure 块）
          feasibility/            # 可选：可行性结论
          discussion/             # 需求讨论结论、测试场景、验收标准
          code-ai/                # 生成的 agent profiles
```

约定：

- 一个 Initiative 目录只有 `initiative.yaml` 和 `features/`，**没有** Initiative
  级的 `README.md`。Initiative 的说明写在 `initiative.yaml` 的字段里。
- 一个 Leaf Feature 目录只有 `feature.yaml` 和按需创建的阶段子目录。
- **闭环信息写在 `feature.yaml` 的 `closure:` 块里，不存在独立的
  `closure-manifest.yaml`。** 任何要求「另外建一个闭环清单文件」的说法都是过期
  约定。
- 目录名同时包含稳定 ID 和英文摘要，例如 `initiative-i001-example`、
  `feat-i001-f02-runner-isolation`。

## 核心概念

### Initiative

Initiative 表示一个完整业务目标，用 `I001`、`I002` 标识。它组织范围、子 Feature、
依赖与整体完成状态，但不直接进入代码实现。

### Leaf Feature

Leaf Feature 是一次可以完整讨论、实现和验收的最小业务闭环，例如 `I001-F02`。只有
Leaf Feature 能生成 Code AI profiles 并交给实现编排。

「完整」不是指实现原始愿景的全部能力，而是指 Feature 声明边界内的正常流程、失败
流程、数据与契约、交互、可观测性、测试和验收都已闭环。闭环必需项不得降级为 MVP、
TODO 或 deferred。

## 编号规则

- Initiative：`I001` 起，全局递增，使用后永不复用；下一个编号记在
  `registry.yaml` 的 `next_initiative_number`。
- Leaf Feature：`I001-F01` 起，在所属 Initiative 内递增，同样永不复用。
- 取消或被替代的需求保留原编号与终态记录，不允许回收编号给新需求。
- 迁移到新 Initiative 的 Feature 保留 `origin_feature_id`，不得改写历史编号。

## 标准工作流

### 1. 需求进入与初始分解

先为完整业务目标创建 Initiative（`initiative.yaml`）。
详细业务讨论以通过 Scope Gate 的 Leaf 为入口。

在任何详细讨论前必须完成初始分解：

1. 从一个具体的端到端验收场景出发。若能覆盖整个 Initiative 的交付结果，就保留一个完整的
   F01。只有额外项有独立交付价值、独立业务验收，或必须隔离风险或授权时才另建 Leaf。
   实现层、文件、角色、并行工作和工作量留在 Leaf 内安排。
2. 对各候选执行 Scope Gate。命中硬门槛时沿实际交付边界拆分，或先解决阻塞条件。
3. 确定实际边界后再分配稳定 F 编号，登记 `depends_on` 与 `wave`。
4. 每个活动 Leaf 写明 `scope_gate.acceptance_scenario`，首个 F 之后的每个 F
   还要写明 `scope_gate.split_reason`。
5. 所有初始活动 Feature 都可作为 Leaf 后，运行
   `feature_workspace.py finalize-decomposition` 封存 inventory。
6. 只有第一个 dependency-ready 的 Leaf 才进入可行性讨论或需求讨论。

### 2. Scope Gate

Scope Gate 先看结构性硬门槛，再算八维复杂度分数。命中硬门槛时任意分数都是
`must-split`。没有硬门槛时所有分数都是 `leaf`，14–24 分须在
`scope_gate.risk_check` 简述具体的追加验收。`leaf: true` 不能替代 verdict。
新封存的 inventory 由命令写入 `initial_decomposition.scope_policy: delivery-outcome`。
已封存且没有该标记的 inventory 继续沿用旧校验。
评分维度、阈值和硬门槛见 `schema/feature-workspace-schema.md`。

### 3. 讨论需求

一次只讨论一个已登记、通过 Scope Gate 且 dependency-ready 的 Leaf Feature。父
Initiative 的 `initial_decomposition.status` 必须是 `completed`，否则先回到初始
分解。复用仍适用的决定，不强制用户选择讨论方式。并行前确认依赖、权限、契约和工作区隔离。
讨论中新发现的范围必须立即归类：

- 当前闭环必需：纳入当前 Feature 并重新评分。
- 需要独立交付或隔离的前置依赖：写明拆分原因，创建阻塞 Feature，当前项暂停。
- 有独立用途或业务验收的相邻增强：写明拆分原因，创建非阻塞 Feature，当前项继续。
- 新业务目标：创建新的 Initiative。

只写「未来支持某能力」或留 TODO 不算完成拆分。

按需集中询问，用户要求时逐题讨论。收尾、暂停或交接时合并保存实质决定、例外与风险到 `discussion/workbench.md`，沿用已有授权。
保存失败时不宣称已落盘，也不推进依赖该记录的阶段。

讨论结论要清楚列出行为新增、保留、移除或降级。高影响的用户可见移除/降级需逐项
确认。行为、契约或兼容性变化须从项目 Wiki 首页的权威来源说明找到相关现行权威并
核对语义冲突。新页面或实质交互变化需要设计讨论时，使用 Penpot MCP。已有精确要求的局部调整复用现有依据。缺少项目或画板时提示创建，也可选择跳过。将确认稿及其覆盖的页面状态交给前端实现，验收时在相应状态和 viewport 对照实测结果。无稿部分沿用文字验收标准。视觉或交互证据须关联实测版本、状态和 viewport。具体步骤由 `$hl-feature-discuss` 执行。

### 4. 生成实现资料

讨论结论、测试场景和验收标准确认后，才生成领域实现文档和 Code AI profiles。生成
前再次确认：仍是 Leaf、Scope Gate 仍通过、没有未处理的阻塞子项、验收可观察可判定。
只有在 Feature 涉及行为、契约或兼容性变化时才核对相关权威文档，不要求无差别扫描整份 Wiki。

按已有授权生成领域规格和角色索引。实现文档就绪后，通过状态机
记录 `implementation-docs / completed` 并运行 `gate workspace`；通过后在同一会话自动
调用 `$hl-feature-profile-generate`，无需用户再次确认文档、批准 profiles 阶段或另行调用。
缺失输入、门禁失败或新发现的未决需求须先修复或解决，不得跳过；只对具体未决事项提问。
用户限定只写文档或暂停时遵守。阶段分别登记，不额外要求用户批准。
按 `$hl-feature-discuss` 的交接规则提供写明项目、Leaf、实施任务和依据的可复制提示词。
当前会话到此停止，不自动转交或启动实施。用户在新会话实际发出的实施指令即为该 Leaf
的实施请求，无需因换会话再次确认。沿用适用的决定和授权，遵守明确限制及专项权限要求。

### 5. 实现、review、验收

实现编排只接受已完成 profiles 阶段的 Leaf Feature（`code-ai-profiles / completed`），
主会话遵守专职编排边界。实现期间发现新的业务
需求时，停止受影响工作并回到范围分类，不得用代码 TODO 代替正式 Feature。

实现、review 和验收共用一个交付目标。推进至 `ready-to-merge/ready`，工作区门禁通过后
先告知用户已 Ready，再检查本次实施产生的临时文件和资源，删除或释放可安全回收的项目并核实结果。
保留交付证据和仍在使用的资源。
完成交付提交。使用专属 worktree 开发时，继续按下文「隔离开发」完成本地代码合回。

实施、返工、合并和联验均须按 `$hl-workflow-governance` 的 `references/resource-cleanup.md`
持续登记本地及远程资源。最后一次操作后由独立复查者核对实际残留，包括已停止的容器。
预检通过后向用户报告实际清理结果及保留原因。无可清理项也要说明。
汇报后须通过最终收尾检查，才能完成 Goal。复查失败或存在未决项时保持 Goal 未完成。

实现完成后依次经过独立 review 和分离验收。只有顶层 `acceptance.passed` 为布尔值
`true`、验收证据存在，且 `closure:` 记录完整，Feature 才能进入 `ready-to-merge`。
验收与闭环字段见 schema；字符串 `"false"`、缺失文件或空证据列表都不能通过。
评审默认绑定现有 Git revision、相关 diff 与新增文件内容，采纳前核对受影响源码仍然
适用。不默认新增冻结提交、逐文件 snapshot 或 hash；有具体制品完整性或明确验收要求
时才增加。修复后复审限于改动和相关发现；源码变更只使受影响结论失效。

同一会话内嵌套技能可复用未变化的上下文及 doctor/gate 结果；配置、受验材料或生命周期
发生相关变化后，仍运行受影响的必要门禁。复用适用工具链、缓存和归属明确的健康环境，
独立角色不等于重建环境，所需的数据、状态和进程隔离仍须保持。验收依赖真实外部客户端
时尽早检查现成原生客户端可用性；把稳定的合成建样与验收入口维护在项目测试中，敏感
配置、数据与原始日志继续留在项目规定的边界内。

### 6. Initiative 合并屏障

一个 Initiative 的任何 Feature 都不能在其他活跃 Leaf 尚未达到
`ready-to-merge/ready` 时先行合并。所有未取消、未替代的 Leaf 必须先通过验收、
闭环和依赖 gate 并进入 ready；随后才按 `depends_on` 的拓扑顺序逐个合并到长期
Wiki。

合并前先检查 Initiative 级就绪，再产出 Initiative 级集成测试交接；集成测试覆盖
跨 Feature 链路、契约、负向路径和安全边界，证据必须落在 Initiative 目录内。集成
测试未通过时，屏障不放行。矩阵须继承原验收标准中的同一对象、制品、会话或连续操作
要求；不能把满足各段能力的不同运行拼成该连续链路通过。适用历史结果可支持其他未变
条件。实现与验收阶段可以并行，权威切换始终是一个可审计的收尾批次。

工具生成的集成交接会保留已登记验收目标、必需上下文及所属 manifest/证据链接，链接相对
交接文件解析。接手者仍须核对关键条件、证据的实际证明范围与接续入口，明确未验证项；
生成交接不代表集成已通过。来源替换或重建的连续性影响写回现有计划和验收结果。

### 7. 合并与保留历史

若本次验收包含新增或修改的临时 UI 稿，交接时须写明确认版本和目标主画板。写入长期 Wiki 前，先将已验收的改动合回 Penpot 主稿，对照确认稿核对受影响的页面状态与交互，并在合并记录中留下主画板链接。主稿有冲突或无法核对时，暂停 Wiki 合并。只引用现有设计或跳过出稿的任务照常合并。

合并到长期 Wiki 时必须：

1. 确认所有需要长期保存的事实都有明确的长期文档目标。
2. 把 Feature 记为 `merged/completed`，并在父 `initiative.yaml` 与全局
   `registry.yaml` 写入 tombstone 结构的历史路由记录。
3. 重新验证整个 Feature 工作区。
4. 保留完整 Feature 目录及其源文档，不删除、不移动、不截断；允许新增
   `RETAINED_HISTORY.md`、`history-route.yaml` 和 checksum 清单，并从 active
   manifest 的引用与默认发现链中移除。
5. 把保留资料视为历史 provenance：合并后的唯一现行权威是长期 Wiki；新
   Initiative/Feature 不得把它加入 `context_refs`。

tombstone 只用于历史追踪与定位长期文档，不表示源目录被删除。后续需求必须创建新
Feature 并从长期 Wiki 读取基线，不得继续修改或引用已合并资料来定义新事实。

## 顺序与并行

`depends_on` 表示真实依赖，`wave` 表示建议执行批次；编号不随排期变化。

同一 Wave 的 Feature 只有在以下条件同时满足时才能并行：

- 所有依赖已 `completed`，或处于 `ready-to-merge/ready` 且验收通过、闭环完整。
- 不存在阻塞子项。
- owner 责任明确；相同 owner ID 不阻止独立范围的并行。
- 允许修改的文件范围不重叠。
- 不会同时修改同一契约。

满足上述条件时，并行没有数量上限。被取消或被替代的前置需求不会自动解锁依赖。

### 隔离开发（git worktree）

默认在 `main` 分支开发。即使有可并行的 Leaf，也只在用户明确要求时新建 worktree。
讨论阶段只记录要求，不创建 worktree。续接已授权的专属 worktree 时，交接其路径和分支，实施前核对归属。

选择 worktree 时：

- 实现阶段在 `<WORK_ROOT>/.factory/worktrees/<feature-id 小写>`（例如
  `.factory/worktrees/i001-f01`）创建或复用已核实的专属 worktree，分支名为
  `feature/<feature-id 小写>`，从将接收合并的分支 `repo.default_branch` 建立。代码
  仓库归属按 `repo.mode` 确定：`mono` 时代码根是 `WORK_ROOT` 内的
  `repo.code_path`，归属仓库就是 `WORK_ROOT`；`split` 时代码根是解析后的
  `repo.code_external`，它本身就是独立仓库。
- `mono` 模式下 worktree 路径在工作仓库内，`.factory/worktrees/` 必须已被
  `.gitignore` 忽略，worktree 目录里的代码不得以嵌套目录形式被提交；`split` 模式
  下该路径在代码仓库之外，只需确认它不在代码仓库内。
- worktree 隔离的是代码。Feature manifest、证据、工作区 gate 仍然在 `WORK_ROOT`，
  生命周期状态只有一个来源。
- 使用专属 worktree 开发时，在实施提示词中写明将本 Leaf 验收通过的代码合回代码仓库的
  本地 `repo.default_branch`（通常为 `main`）。按项目规则核对用户实际发出的指令及限制。
  指令已明确要求本次合回时，无需再次询问。
- 仅在 `ready-to-merge/ready`、工作区门禁通过且交付提交完成后，按
  `$hl-feature-orchestrator` 的本地代码合回步骤执行并验证。缺少适用授权时暂停合回并说明原因。
  合回后 Leaf 保持 ready，不推送、不合并长期 Wiki。

## 维护剩余工作

不要用散落的 Markdown TODO 维护剩余工作：

- 新需求从一个端到端验收场景开始，确定交付边界后分配 F 编号，再登记初始 inventory、
  依赖、Wave 和逐项 Scope Gate。
- 拆分先确定新增 Leaf 的交付边界，再分配 F 编号并记录拆分理由、依赖、Wave 和下一步。
  讨论前必须解决所有 `must-split`。
- 阻塞：保留原 phase，把 state 改为 `blocked` 并写明 blocker。
- 恢复：移除已解决的 blocker，指定下一步负责的环节。
- 取消：保留编号并记录原因。替代：使用 `superseded` 并记录替代编号。
- 验收：记录通过或失败证据。合并：记录长期文档路径与合并证据。
- 历史 deferred：先写入 `migration-candidates.yaml`，人工确认后才能升级为正式
  需求。

状态只由流程技能在阶段边界更新；人工修正 YAML 后必须运行共享校验，不要手工把
phase 推到后续阶段。

## 隔离规则

- 本目录默认排除在长期搜索、派生索引、Graph、MOC、长期记忆和知识发现之外。
- 长期 Wiki 的 MOC、阅读路径和权威地图不链接本目录内的任何文件。
- 只有明确的 Initiative/Feature 请求、交接或审计请求才能定向读取。
- 本目录中的 I/F 编号、retained 路径和反向历史链接不得写进长期权威文档。
- 需要历史溯源时，另起隔离 session 按 tombstone 定向查找，只把精简结论带回主线。


## 执行代理与兼容路径

独立功能由执行代理调用 `feature_workspace.py register-single`，通过兼容 Initiative 承载单 Leaf。保留原编号、依赖、集成、合并和归档契约，八维评分和结构性门禁仍生效。旧记录按原规则读取。代理以 `handoff` 提交目标阶段、预期原状态和已审核快照的 `--expected-digest`，支持 implementation、review、acceptance 与 ready-to-merge；保留中间阶段语义。退回、阻塞和恢复沿用 `transition`。只接受满足原证据和写后校验要求的回执。使用 `summary` 按需查询当前状态和引用。

### 已就绪 Leaf 的纠错

仅经明确授权、确认尚未合并后，执行者可用 `reopen --registry R --feature F --expected-digest SHA256 --reason TEXT` 重开已登记的活动 `ready-to-merge / ready` Leaf。摘要来自获批的 summary，原因写明具体缺陷。已有联验记录或依赖该项的下游已越过准入阶段时先解决冲突。普通 transition 仍禁止倒退。

重开写入 `implementation / in-progress`，五维状态改为 in-progress。`reopen_history` 逐次保存原因、先前摘要、评审轮次、验收和闭环依据。原有实施、评审和验收引用转为历史引用，保留原件。确认写后门禁通过，再登记本轮实施和评审材料，按原流程重新独立评审和分离验收。新验收报告必须另用本 Leaf 下的文件，旧验收路径不可再次作为通过依据。
