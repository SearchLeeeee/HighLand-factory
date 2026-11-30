# Quick Change Record Template

Use one Markdown record in the resolved quick workspace. Put these fields in YAML frontmatter.
Keep the title and prose in the profile's document language, or the user's language if unset.
Keep keys, IDs, paths, status and verdict values, and skill names in stable ASCII form.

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

## Change

Record the requested outcome, the bounded change, and the expected behavior. Record a material
decision or clarification here if one was needed.

## Verification Evidence

Record what actually ran, the expected and observed result, and any evidence reference needed to
reproduce it. Include relevant environment details and required review or independent verification
results when applicable.

## Outcome

Record what was delivered or what remains blocked, with a concrete reason.

Add the applicable section only if the work requires it:

- **Handoff** — Include the receiving session or role, stable source or design references, reusable
  evidence, and remaining work.
- **Wiki Fact** — Capture a lasting fact and the candidate authority path if known. Use
  `wiki_targets` and `wiki_merge_readiness` in frontmatter for a pending Wiki handoff.
- **Escalation Handoff** — State the trigger, usable evidence and the remaining scope. Set
  `escalation_reason` and `next_skill` in frontmatter.
- **Addenda** — Append corrections or new evidence after the record reaches a terminal directory.
