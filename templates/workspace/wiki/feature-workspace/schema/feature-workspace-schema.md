# Feature 工作区数据与门禁规范

本文件是 `feature-workspace/` 的数据契约：字段含义、编号规则、状态枚举、拆分门槛
和合并条件。它不定义业务事实，业务事实以长期 Wiki 为准。

## 1. 权威边界

YAML manifest 只负责需求生命周期状态，不负责定义长期产品事实。

- 活动期间：Feature 文档描述待实现的变化，长期 Wiki 描述当前系统。
- 合并完成后：长期 Wiki 成为唯一权威。
- tombstone 只保存 ID、终态、来源关系、合并证据和长期文档路径。

任何 manifest 内容都不能在合并后覆盖长期 Wiki。

## 2. 稳定编号

### Initiative ID

格式 `I001`、`I002`。全局递增，使用后永不复用；下一个可用编号记录在
`registry.yaml` 的 `next_initiative_number`。

目录格式：

```text
initiative-i001-example
```

### Feature ID

格式 `I001-F01`、`I001-F02`。F 编号在所属 Initiative 内递增，使用后永不复用。

目录格式：

```text
feat-i001-f02-runner-isolation
```

Feature 被迁移到新 Initiative 时保留 `origin_feature_id`，不得通过重写历史编号
掩盖来源。

## 3. 生命周期字段

### phase

```text
intake
feasibility
scope-gate
discussion
implementation-docs
code-ai-profiles
implementation
review
acceptance
ready-to-merge
merged
```

### state

```text
not-started
in-progress
blocked
ready
completed
cancelled
superseded
```

`phase` 表示流程走到哪里，`state` 表示当前运行状态。Feature 被阻塞时保留原
phase，用 `state: blocked` 加 blocker 说明，不得用 `blocked` 覆盖阶段信息。

非终态 Feature 必须声明下一步：

```yaml
next_action:
  skill: hl-feature-discuss
  instruction: "继续完成该 Leaf Feature 的需求讨论"
```

状态只在技能边界更新，不记录单个问题的问答进度。正常情况每次只前进一个边界；
回退必须另行记录治理原因。

状态转换先验证内存中的候选结果，再原子替换 manifest。传入 `--registry` 时，须将候选
结果代入完整 registry 验证后才落盘；校验或写入失败不得改变原文件。`--dry-run` 使用
同一校验规则但不写入，不可把预览当作已转换。

### 3.1 Initiative 初始分解

Initiative 创建后、任何 Leaf 进入 `discussion` 前，必须先建立并封存初始 Feature
inventory：

```yaml
initial_decomposition:
  status: completed
  scope_policy: delivery-outcome
  feature_ids:
    - I001-F01
```

约束：

- `feature_ids` 记录封存时全部非终态初始 Leaf，必须非空、唯一且能在 Initiative
  内解析。
- 封存前每个初始 Feature 必须已有稳定 ID、`depends_on`、正整数 `wave` 和有效
  Scope Gate。
- `must-split` 不能进入完成态。沿实际交付边界拆分已登记项并标记 `superseded`，
  或先解决命中的阻塞条件。
- 使用 `feature_workspace.py finalize-decomposition` 写入完成态和新 inventory 的
  `scope_policy: delivery-outcome`。已封存且没有标记的 inventory 继续沿用旧校验。
- 后续讨论中新建的前置或相邻 Feature 不改写初始 inventory，但其自身仍须通过
  Scope Gate。
- 任何非终态 Feature 处于 `discussion` 或更后阶段时，缺失或无效的
  `initial_decomposition` 都是阻断错误。

## 4. Scope Gate

以一个具体的端到端验收场景为起点。整个 Initiative 可以由一个完整 F01 交付。
确定实际交付边界后再分配 F 编号。活动 Leaf 的 `scope_gate.acceptance_scenario`
记录可验证的交付结果。首个 F 之后的每个 F 还需用 `scope_gate.split_reason` 写明
独立交付价值、独立业务验收，或必须隔离的风险或授权。实现层、文件、角色、并行工作和
工作量作为 Leaf 内部安排。

### 八个评分维度

每项 0 至 3 分：

1. 业务闭环数量。
2. 涉及的实现领域数量。
3. 契约变化范围。
4. 数据模型与迁移复杂度。
5. 外部依赖。
6. 权限、敏感数据或资金风险。
7. 测试与验收矩阵。
8. 关键未知性。

### 阈值

下表适用于 `delivery-outcome`，以未命中硬门槛为前提。

| 总分 | verdict | 处理 |
| --- | --- | --- |
| 0–13 | `leaf` | 可以作为 Leaf Feature 进入讨论。 |
| 14–24 | `leaf` | 在 `scope_gate.risk_check` 简述具体的追加验收。 |

`leaf: true` 只是 manifest 声明，不能覆盖 Scope Gate。Feature 进入 `discussion`
及以后阶段时，校验必须按适用策略重新计算 verdict 并拒绝 `must-split`。
已封存且没有标记的旧 inventory 继续使用旧分档：0–8 分为 `leaf`，9–13 分为
`split-default` 且须有非空 `indivisibility_reason`，14–24 分为 `must-split`。

### 结构性硬门槛

命中任意一项时，任何分数都判为 `must-split`。按实际交付边界拆分，或先解决阻塞条件。

- 同时包含多个可以独立产生价值的业务闭环。
- 同时重定义多个尚未明确的核心契约。
- 把安全边界（权限、机密、资金或生产写操作）与普通产品行为绑在一次实现里。
- 存在一个未验证依赖，失败后会推翻整体方案。
- 无法用一组连贯的端到端验收场景证明完成。

## 5. Initiative 爆炸复核

该复核不是每次 Scope Gate 的固定步骤。首次完成 Feature 拆分后，只有出现以下信号
才触发：

- 多个相互独立的业务目标。
- 多条基本互不依赖的交付路线。
- 超过八个 Leaf Feature。
- 超过四个执行 Wave。
- 后续发生重大范围扩张。

拆分时把原 Initiative 标记 `superseded`，用 `split_into` 指向新的扁平 Initiative
ID。禁止建立多层嵌套编号。

## 6. 讨论中发现新范围

所有新增范围必须归入以下四类之一：

| 分类 | 处理方式 |
| --- | --- |
| 当前闭环必需 | 纳入当前 Feature 并重新评分 |
| 需要独立交付或隔离的前置依赖 | 写明拆分原因，创建阻塞 Feature，当前项暂停 |
| 有独立用途或业务验收的相邻增强 | 写明拆分原因，创建非阻塞 Feature，当前项继续 |
| 新业务目标 | 创建新的 Initiative |

没有稳定 ID、状态和回链的 TODO 或 deferred 不构成有效交接；需要留档的先写入
`migration-candidates.yaml`。

## 7. 依赖与 Wave

`depends_on` 是真实依赖，`wave` 是排期建议。

依赖项处于 `completed`，或处于 `ready-to-merge/ready` 且验收通过、闭环完整时才算
满足。取消或 `superseded` 不会自动释放依赖，必须更新依赖指向或重新作出业务决策。

同一 Wave 不代表一定可以并行；执行前还要检查 owner、文件范围和共享契约是否冲突。
满足条件即可并发，不设数量上限。默认在 `main` 分支开发，只有用户明确要求时才新建 worktree。

用户的隔离开发要求记录在讨论 workbench 中，不新增 `phase`、`state` 或 manifest 字段，
不改变生命周期规则。worktree 不早于 `ready-to-merge/ready` 合回 `repo.default_branch`。

## 8. Manifest 引用

`registry.yaml` 通过相对路径引用 `initiative.yaml`，`initiative.yaml` 继续引用各
个 `feature.yaml`。校验和进度报告必须递归解析这些引用，不能只看 registry 的表面
内容。

引用项的 ID 必须与被引用文件内部 ID 完全一致。路径缺失、ID 不匹配、重复编号、
悬空依赖或依赖环均属阻断错误。

## 9. 闭环与合并条件

闭环信息写在 `feature.yaml` 的 `closure:` 块里；不存在独立的闭环清单文件。

验收通过记录在顶层 `acceptance:`，闭环记录在 `closure:`，两者不可互换：

```yaml
acceptance:
  passed: true
  evidence:
    - evidence/acceptance.md
closure:
  canonical_docs:
    - implementation/example.md
  validation_evidence:
    - evidence/workspace-validation.md
  tombstone_target: ../../initiative.yaml
```

`acceptance.passed` 必须是布尔值；只有 `true` 表示通过，字符串或数字不能代替。
验收通过时 `acceptance.evidence`、就绪时 `closure.validation_evidence` 必须是非空相对
路径列表，指向相对于所属 manifest 存在的实际文件；缺失文件、空列表或目录不能作为
通过证据。`canonical_docs` 是长期 Wiki 提升目标列表，在合并前可尚未创建，不对目标
提前作存在性要求；`tombstone_target` 是非空的外部路由目标。示例中的证据文件须由实际
验收产生，字段齐全不代表业务验收已经通过。

`merge-ready --feature` 只检查该叶自身条件，不替代完整工作区验证、依赖与 Initiative
合并屏障，也不代替独立评审、分离验收或合并授权。

Feature 进入合并前必须满足：

- 是 Leaf Feature。
- phase 为 `ready-to-merge`，state 为 `ready`。
- 验收通过，且 `closure:` 中记录了长期文档目标与验证证据。
- 所有前置依赖已满足：`completed`，或 `ready-to-merge/ready` 且验收/闭环完整。
- Initiative 内所有未取消、未替代的 Leaf 已先进入 `ready-to-merge/ready`。
- Initiative 级集成测试交接已产出，且集成测试通过、证据位于 Initiative 目录内。
- 没有阻塞子项。
- tombstone 目标已在父 `initiative.yaml` 或全局 `registry.yaml` 中登记。

满足后才允许按依赖拓扑逐个合并。合并成功后保留 tombstone，并保留完整的 staged
Feature 目录作为历史、非权威 provenance；保留目录不得继续被 active manifest 引用，
不进入默认发现或报告，也不得成为新行动的 `context_refs`。长期 Wiki 是唯一现行
权威，后续变化必须创建新 Feature。

## 10. 保留历史的读取规则

合并降级时允许在保留目录中新增路由材料，但不得改写原始结论正文：

- `RETAINED_HISTORY.md`：声明非权威、隔离读取与 canonical authority 边界。
- `history-route.yaml`：按语义主题路由到相对源文件、heading 和 canonical 目标。

外部 merged/tombstone 记录必须包含：

```yaml
canonical_docs:
  - implementation/example.md
merge_evidence:
  - integration-testing/evidence/example.md
retained_source:
  path: features/feat-i001-f02-example
  marker: RETAINED_HISTORY.md
  route: history-route.yaml
```

`canonical_docs` 不能指向 `feature-workspace` 历史材料；权威文档不得写入 I/F 编号、
retained 路径或反向历史链接。历史审计必须带着具体问题、由新起的隔离 session
完成 tombstone 定位、route 读取、checksum 校验和窄范围阅读；主线只接收精简结论。

## 11. 历史内容迁移

旧文档中的 MVP、v1、TODO、deferred 或 future extension 不能自动视为正式需求。

先写入 `migration-candidates.yaml`，保留来源文件和原始语义，再由人工分类为
`accepted-feature`、`rejected`、`duplicate` 或 `informational-boundary`。只有
`accepted-feature` 才进入正式 Initiative/Feature 工作区。


## 执行代理与兼容路径

独立功能由执行代理调用 `feature_workspace.py register-single`，通过兼容 Initiative 承载单 Leaf。保留原编号、依赖、集成、合并和归档契约，八维评分和结构性门禁仍生效。旧记录按原规则读取。代理以 `handoff` 提交目标阶段、预期原状态和已审核快照的 `--expected-digest`，支持 implementation、review、acceptance 与 ready-to-merge；保留中间阶段语义。退回、阻塞和恢复沿用 `transition`。只接受满足原证据和写后校验要求的回执。使用 `summary` 按需查询当前状态和引用。

### 已就绪 Leaf 的纠错

仅经明确授权、确认尚未合并后，执行者可用 `reopen --registry R --feature F --expected-digest SHA256 --reason TEXT` 重开已登记的活动 `ready-to-merge / ready` Leaf。摘要来自获批的 summary，原因写明具体缺陷。已有联验记录或依赖该项的下游已越过准入阶段时先解决冲突。普通 transition 仍禁止倒退。

重开写入 `implementation / in-progress`，五维状态改为 in-progress。`reopen_history` 逐次保存原因、先前摘要、评审轮次、验收和闭环依据。原有实施、评审和验收引用转为历史引用，保留原件。确认写后门禁通过，再登记本轮实施和评审材料，按原流程重新独立评审和分离验收。新验收报告必须另用本 Leaf 下的文件，旧验收路径不可再次作为通过依据。
