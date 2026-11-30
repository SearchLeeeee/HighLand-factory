# Quick Record Schema

每次 Quick Change 使用一个带 YAML frontmatter 的 Markdown 文件。记录用于还原变更、
验证和结果。Feature 工作区独立管理生命周期。

## Frontmatter

```yaml
---
id: quick-YYYYMMDD-###
title: ""
kind: bugfix
status: draft
created_at: "YYYY-MM-DDTHH:MM:SS+00:00"
updated_at: "YYYY-MM-DDTHH:MM:SS+00:00"
scope_verdict: pending
---
```

- `id` 与文件名一致。日期内三位序号递增，跨天从 `001` 开始，ID 不复用。
- `title` 概括改动。`kind` 为 `bugfix` 或 `adjustment`。
- `created_at`、`updated_at` 使用 ISO 8601。
- `status` 表示记录进度。有效值为 `draft`、`grilling`、
  `ready-for-implementation`、`implementing`、`verification`、`completed`、
  `escalated`、`blocked`。按实际进度更新，无需逐项经过。
- `scope_verdict` 为 `pending`、`lightweight` 或 `escalate`。
- 升级时添加 `escalation_reason` 和 `next_skill`，写明具体触发原因和接收技能。
- 仅在涉及长期 Wiki 交接时使用 `wiki_targets` 和 `wiki_merge_readiness`。候选路径
  未知时目标列表可为空。就绪值为 `ready`、`needs-target` 或 `blocked`。

## 正文

1. `Change` 记录请求的结果、实际范围和验收行为，按需补充影响结果的决定。
2. `Verification Evidence` 记录实际命令或可重复的手工步骤、预期和观察结果。
   按需补充环境、证据路径以及配置要求的审查或独立验证结果。按影响选择检查并
   遵循工作流配置。证据避开密钥、完整账号和私有端点。
3. `Outcome` 记录交付结果或具体验证阻塞。

发生真实交接、长期 Wiki 事实变动或升级时，分别补充 `Handoff`、`Wiki Fact` 或
`Escalation Handoff`。同会话直接完成的记录使用以上三节即可。

所需验证通过后设置 `status: completed` 并移入 `completed/`。升级时设置
`status: escalated`、`scope_verdict: escalate` 并移入 `escalated/`。移入终态前
写好终态字段。终态记录在 `Addenda` 中追加修正或新证据，按保留策略保存。

历史记录可继续定向读取。保留旧小节、旧 Wiki 元数据和已有的 `Final State`，无需
迁移或补填。若历史附记明确修正了早先字段，读取时以最新的明确修正为准。
