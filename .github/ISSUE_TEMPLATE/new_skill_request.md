---
name: New skill request
about: Propose a new skill (not an addition to an existing one)
title: "feat: new skill — "
labels: enhancement, new-skill
assignees: ""
---

## Proposed name

`<name>`

<!-- Lowercase a-z, numbers, and hyphens only. Must match the directory name under skills/. -->

## What it does

<!-- One paragraph. -->

## Use-when triggers

<!-- 6–12 phrases the user might say that should activate this skill. These will end up in SKILL.md frontmatter. -->

- "..."
- "..."
- "..."

## Chain rules

<!-- Which existing skills does this work with, and how? Which existing skills does it explicitly NOT replace? -->

- Chain with: ...
- NOT for: ... (use ... instead)

## Why this is a separate skill, not an addition to an existing one

<!-- Critical question. If it fits inside an existing skill as a new mode, it should. -->

## ImagineArt tools it uses

<!-- e.g. `generate_image`, `generate_video`, `create_ad`. Every tool must exist on the ImagineArt MCP today. -->

## Sketch of the SKILL.md

```yaml
---
version: 0.1.0
name: <name>
description: |
  ... Use when: ... NOT for: ...
---
```
