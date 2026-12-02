# HighLand-factory 快速开始 Prompt

把这个文件交给 AI agent（例如 Claude Code、Codex、DSH 或 Gemini CLI），然后说：

> 读一下 <factory>/prompts/quickstart.md，按里面的步骤带我初始化工作仓库。

## 1. 找到并验证安装

优先从用户给出的路径、当前目录或已初始化仓库的 `.factory/local.yaml` 中查找
`factory_root`。以 `engine/factory.py`、`skills/` 和 `templates/` 核对 checkout。
需要 clone 时，从 [README](../README.md) 获取来源，选定工作仓库之外的目录。

确认 Git、Python 3.10+ 和适用的 shell 可用。先用当前平台的 shim 检查版本，
能输出版本就沿用。需要安装时运行对应脚本，再用同一个 shim 验证。

Windows（PowerShell 7+）：

```powershell
pwsh -File "<factory>/install/install.ps1"
& "<factory>/bin/factory.cmd" --version
```

macOS / Linux：

```bash
<factory>/install/install.sh
<factory>/bin/factory --version
```

如果第三方工具管理技能目录，安装时加 `-NoSkills` 或 `--no-skills`，
并按该工具的方式注册 `<factory>/skills`。未加入 PATH 时用完整的 shim 路径。
安装失败时报告实际错误和对应的修复方式。

## 2. 进入初始化技能

使用 [`hl-factory-init`](../skills/hl-factory-init/SKILL.md) 执行初始化，以
[初始化问卷](../docs/init-questionnaire.md) 为问题库和完成定义。技能未在当前会话
加载时，直接读取技能正文。接入已有代码时还需读取
[adopt 代码分析](../skills/hl-factory-init/references/adopt-code-analysis.md)。

先探测已有配置、仓库和项目资料。新建走 `factory init`，接入已有项目走
`factory adopt`，已初始化的仓库走 [`hl-factory-doctor`](../skills/hl-factory-doctor/SKILL.md)。
将已探测的事实和可安全使用的默认值汇总到计划中，只提问尚未解决的实质决策。
按技能预览并披露辅助写入，对初始化计划取得一次明确确认，再完成已授权步骤。
如果用户只要求判断 mono/split、评估是否适合 adopt 或诊断 doctor 报错，按该请求的范围处理。

没有子 agent 能力时，按技能在主会话逐项执行只读分析。缺少所需的执行或写入能力时，
先完成可做的步骤，再提供受阻命令供用户运行并请其返回结果。

## 3. 按实际状态交接

按 [初始化技能的交接模板](../skills/hl-factory-init/SKILL.md#step-7--git-and-handoff)
给出可复制的提示词，包含工作仓库路径、factory 版本、初始化模式、仓库模式、代码与
Wiki 路径、owner、门禁、基线与剩余缺口。接入已有项目时列明新增的 Wiki 基线和未决事项。
严格 doctor 通过后，下一会话从解析出的 Wiki 首页进入，并按当前职责阅读适用的角色记忆和主题。
新需求用 `$hl-feasibility-grill`，边界明确的小改动用 `$hl-quick-change`。
