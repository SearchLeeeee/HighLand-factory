# HighLand-factory

## 实现编排边界

实现阶段主会话只负责编排、审核和调度。Quick、单功能、联调、返工、重构和交付均适用。明确授权实施时，按任务派发执行代理。调研、文件写入、命令、测试、浏览器、Git、状态和归档操作只交给相应执行者。主会话不得代写补丁或接管修复。缺少执行者时排队或重派，无法安排时保留断点，暂停受影响部分。独立评审和分离验收不得由实现者兼任。

主会话只保留目标与决策、关键契约、任务依赖、进度与阻塞、评审发现和验收证据位置。只对具体疑点定向只读抽查。执行者在回传前过滤日志和大段原文，只交付结论、风险、证据位置与下一步。以项目绑定工厂的 `skills/hl-workflow-governance/SKILL.md` 为准。仅有提示词约束时不得声称已完成权限隔离。


HighLand-factory 把需求讨论、实现、独立评审、验收和长期 Wiki 更新串成一套可执行的研发流程。工厂仓库提供引擎、技能和模板。项目事实、代码、验收证据和 Git 历史保存在各自的工作仓库。

## 快速开始

需要 Git 和 Python 3.10 或更高版本。先把工厂克隆到工作仓库以外的目录。

```bash
git clone https://github.com/SearchLeeeee/HighLand-factory.git
```

把下面这句话交给你的 AI agent，并替换其中的路径。已有项目请给出文档仓和代码仓的位置。[初始化引导](prompts/quickstart.md)

```text
读 <factory>/prompts/quickstart.md，带我初始化 <工作目录>。
```

引导会识别现有配置、补问缺失的决定，展示 dry-run 计划及已有文件将受的影响。确认后生成工作仓库，运行项目命令记录基线，再报告门禁结果。已初始化的仓库可直接从下表选择入口。

### 手动运行

在工厂目录运行 `./install/install.sh`，Windows 使用 `.\install\install.ps1`。安装脚本创建 Python 环境和 `bin/factory`（Windows 为 `bin\factory.cmd`）。默认链接核心技能和可选包，工作仓库通过 `packs.enabled` 选择实际启用的包。[技能与包目录](docs/skill-catalog.md)

选用对应的命令预览，核对目标后再去掉 `--dry-run` 执行。

| 项目情况 | 命令 |
| --- | --- |
| 新项目 | `factory init --work <新目录> --dry-run` |
| 已有项目 | `factory adopt --work <文档仓> --code <代码目录> --dry-run` |
| 已有工厂配置 | `factory doctor --work <工作目录>` |

`adopt` 要求两个目录已存在。代码在工作仓内使用 `mono`，外部代码仓使用 `split`。已有 Wiki 根目录使用自定义名称时传入 `--wiki <目录>`。项目答案可用 `--answers <文件>` 提供。[接管示例](examples/adopt-existing-project/README.md) · [初始化问卷与完成标准](docs/init-questionnaire.md)

## 一个需求怎么走

以“报表页导出当前筛选结果”为例，下载文件与当前视图的行列一致，就是一个可独立验收的交付结果。一个 Leaf Feature 可以交付整个 Initiative。只有存在另一个独立交付或验收目标，或需要隔离风险、授权时，才新增 Leaf。

| 阶段 | 从哪里进入 | 何时进入下一步 |
| --- | --- | --- |
| 可行性与拆解 | `$hl-feasibility-grill` | 确认可行范围，逐个候选执行 Scope Gate，登记依赖并封存清单。按需展示依赖并指出首个可讨论的 Leaf。 |
| 讨论与实施规格 | `$hl-feature-discuss I001-F01` | 复用已有决定，只确认真实取舍。执行者按授权记录规格和角色差异，门禁通过并准备进入实施时，提供可复制的提示词并停止。请新开会话粘贴提示词。 |
| 实现、评审与验收 | 编排会话运行 `$hl-feature-orchestrator I001-F01` | 主 agent 审批 owner 计划、组织独立评审，并按项目配置安排独立验收。证据齐备后，Leaf 进入 `ready-to-merge / ready`。 |
| 跨 Feature 集成 | `$hl-initiative-merge I001` | 所有活动 Leaf 就绪后，在新的集成证据目录验证跨 Feature 场景，登记 PASS 并检查 Initiative 的合并资格。 |
| 长期 Wiki 合并 | `$hl-wiki-merge` | 按项目要求取得合并授权，依赖在前，逐个 Leaf 更新权威文档和导航。全量 Wiki 校验通过后，保留原始资料、登记 `merged / completed` 并切换权威。 |

重大页面或交互变化需要设计决策时，在讨论阶段确认设计稿或记录跳过出稿的决定。若采用临时设计稿，合并方在写长期 Wiki 前先将已验收的改动合回主稿并核对。[前端设计讨论与交接](skills/hl-workflow-governance/references/frontend-page-design.md)

**本地提交无需另行授权。** 在交接或交付节点，主 agent 完成适用的评审和验证后，直接提交本次任务范围内的改动，报告 commit ID。**推送到远端前必须取得你的明确授权。** [提交节点与提交信息](skills/hl-workflow-governance/references/commit-boundaries.md)

**实施、返工、合并和联验均须完成资源清理与独立复查。** Leaf 进入 Ready 且工作区门禁通过后先通知用户。各执行者在任务中登记本地和远程资源，收尾时清理本次可安全回收的项目，独立复查者检查实际残留。向用户报告清理结果和保留原因后，执行者须通过[最终记录检查](engine/goal_cleanup.py)，主会话才能完成 Goal。检查器验证记录，实际环境由复查者核实。[资源清理与复查流程](skills/hl-workflow-governance/references/resource-cleanup.md)

### 其他入口

| 需求 | 用法 |
| --- | --- |
| 边界明确的小修复 | `$hl-quick-change 修复月末日期筛选差一天的问题`。界定范围、修复并做可重复验证。遇到迁移、共享契约、权限变化等硬门槛时升级到 Feature 流程。 |
| 查询进度或恢复会话 | `$hl-feature-progress` 从登记表和清单只读查询阻塞、可并行项与下一步，按需生成可复制的提示。 |
| 手动重构 | 所有有效 Initiative 闭环后发起 `$hl-refactor`。可扫描全项目或最近一次已完成 Initiative 的范围，列出成本与证据，按你选定的候选执行。 |
| 整理 Wiki 或追溯决策 | `$hl-wiki-maintain` 整理指定工作仓的当前 Wiki。`$hl-history-trace` 从具体权威文档和问题查找历史依据。 |
| 录制与复盘 | 每条新流程默认关闭 debug。开场明确开启后，交接沿用同一流程编号，结束后可用 `$hl-flow-eval` 复盘。[流程录制](docs/flow-eval.md) |

## 项目资料在哪里

`factory resolve --work <工作目录> --json` 返回该项目的真实路径，兼容旧布局和分仓项目。新项目默认将代码放在 `code/`、长期权威文档放在 `wiki/`、Feature 和维护记录放在 `workspace/`。

| 查什么 | 看哪里 |
| --- | --- |
| 项目配置、语言、命令、owner 和门禁策略 | `.factory/factory.yaml` 及生成的 `workflow_profile`。本机路径和运行环境保存在被 Git 忽略的 `.factory/local.yaml`。 |
| 当前业务事实、契约和运维知识 | 从 Wiki 首页进入对应权威文档。 |
| Feature 状态、依赖和关闭证据 | 从解析出的 `registry` 进入 Initiative、Leaf 清单及其正式引用。生命周期变更由 `feature_workspace.py` 执行。 |

`factory doctor --work <工作目录>` 默认检查配置、布局、生成物，以及 Wiki 和 Feature 工作区两项门禁。查看具体失败或验证刚改动的资料时，可单独运行 `factory gate wiki` 或 `factory gate workspace`，并传入相同的 `--work`。基线实测并记录后，用 `doctor --strict` 做最终检查，警告也会反映在退出码中。

## 升级与维护

更新工厂 checkout 后运行 `./install/upgrade.sh` 或 `.\install\upgrade.ps1` 刷新本机引擎和技能。需要一并更新工作仓库时，指定 `--work <目录> --apply-work-upgrade`，PowerShell 使用 `-Work <目录> -ApplyWorkUpgrade`。重新打开 agent 会话即可加载已链接的技能。[升级与漂移处理](docs/upgrade.md)

- [架构与设计决策](docs/architecture.md)
- [技能契约](docs/skill-contract.md) · [技能与可选包](docs/skill-catalog.md)
- [定制与维护](docs/customization.md) · [工作仓库模板](docs/workspace-template.md)
- [最小示例](examples/minimal/README.md) · [常见问题](docs/faq.md)

## License

[MIT](LICENSE)
