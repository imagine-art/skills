## What

<!-- One paragraph: what this PR does. -->

## Why

<!-- One paragraph: why this is needed. Reference issues with `Closes #N`. -->

## Changes

<!-- Bullet list of specific files / behaviors changed. -->

-

## Type

- [ ] `feat:` — new capability
- [ ] `fix:` — bug fix
- [ ] `refactor:` — internal cleanup, no behavior change
- [ ] `docs:` — README / CONTRIBUTING / COOKBOOK / references-only

## Testing

<!-- How you verified this works. Paste relevant agent output or the scenarios from evals/scenarios.md you ran. -->

- [ ]
- [ ]

## PR checklist

- [ ] Frontmatter parses; `name` matches the skill directory; `version` set; `description` includes Use-when triggers and a NOT-for boundary.
- [ ] Versions in sync across `VERSION`, all `skills/*/SKILL.md` frontmatters, `marketplace.json`, and the 3 plugin manifests (CI verifies).
- [ ] Every `references/X.md` link resolves inside the same skill; no orphan reference files; no `../` parent-dir references.
- [ ] If a skill folder was added or renamed, `marketplace.json` and `setup` reflect it.
- [ ] If user-facing behavior changed, `SKILL.md`, `README.md` and `evals/scenarios.md` reflect it.
- [ ] Every ImagineArt tool named in the docs exists on the MCP today.

## Breaking changes

<!-- None / describe what breaks. If yes, this is a `feat!:` (or `fix!:`) commit. -->
