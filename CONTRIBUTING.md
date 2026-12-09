# Contributing to ImagineArt Skills

Thanks for considering a contribution. This repo follows the [Agent Skills specification](https://agentskills.io/specification.md): every skill is one folder under `skills/` with a `SKILL.md` plus optional `references/` for on-demand details.

## Git workflow

All changes go through pull requests. No direct pushes to `main`.

```bash
# 1. Create a branch from main
git checkout main && git pull
git checkout -b <type>/<short-description>
# e.g. feat/social-threads-specs, fix/broken-reference, docs/cookbook-recipe

# 2. Make changes, commit with clear messages
git add -A
git commit -m "<type>: short summary of what changed

- Why this change is needed (not just what)
- Reference any test runs or eval results
- Note any breaking changes to the skill interface"

# 3. Push and open a PR
git push -u origin <branch-name>
gh pr create
```

### Branch naming

| Prefix | Use for |
|---|---|
| `feat/` | New capability (new skill, new mode, new reference) |
| `fix/` | Bug fix (wrong routing, broken reference link, version desync) |
| `refactor/` | Internal cleanup (no user-visible behavior change) |
| `docs/` | README, CONTRIBUTING, COOKBOOK, references-only updates |

### Commit messages

Follow [Conventional Commits](https://www.conventionalcommits.org/) so future release automation can read them:

- `feat(social): add Threads to the platform specs`
- `fix(make-asset): correct the thumbnail recipe frame`
- `docs: add a cookbook recipe for product shots`
- `refactor(story): move continuity rules into references/`

## PR checklist

Before merging, confirm:

1. **Frontmatter is valid.** YAML parses. `name` matches the directory exactly. `version` is set. `description` includes Use-when triggers and a NOT-for boundary, in at most 1,024 characters.
2. **Versions are in sync.** `VERSION`, every `skills/*/SKILL.md` `version:` field, `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `.cursor-plugin/plugin.json` all match.
3. **All references resolve.** Every `references/X.md` mentioned in `SKILL.md` or in another reference file exists in the same skill's bundle. No `../` parent-directory references: each skill must install standalone.
4. **No orphan reference files.** Every file in `skills/<name>/references/` is reachable from that skill's `SKILL.md`, directly or through another reference file.
5. **`marketplace.json` is up to date.** If you added or renamed a skill folder, update the `skills` array in `.claude-plugin/marketplace.json`.
6. **MCP config in sync.** `.mcp.json` (Claude Code, Codex) and `mcp.json` (Cursor) are identical.
7. **User-protecting rules unchanged or stricter.** Don't loosen rules like "plan first, spend second", "never invent proof", "nothing is published" or "real people only with consent" without an explicit reason in the PR description.
8. **Tool names are real.** Every ImagineArt tool a skill names (`generate_image`, `create_ad`, ...) must exist on the ImagineArt MCP today.
9. **Behavior change → docs change.** If you changed routing, defaults or chain semantics, the affected `SKILL.md`, `README.md` and `evals/scenarios.md` reflect it.

## Adding a new skill

A new skill is a new folder `skills/<name>/` containing `SKILL.md`. Follow the existing structure:

```yaml
---
version: 0.1.0
name: <name>
description: |
  <One paragraph: what it does with ImagineArt.> Use when: "<trigger phrase>", "<trigger phrase>", ... NOT for: <case A> (use <skill A>), <case B> (use <skill B>).
---

# <Title>

<One paragraph: what the skill makes.>

## Pick the mode from the request

| The user wants | Mode | Load |
|---|---|---|

## Rules that protect the user

- ...
```

Then:

1. Add the folder to the `skills` array in `.claude-plugin/marketplace.json` and to `SKILLS` in `setup`.
2. Update `README.md` with a row in the Skills table and Quick reference.
3. Add a scenario to `evals/scenarios.md`.
4. Open a `feat/` PR.

## Daily sync from the MCP server

The skill text is served by the ImagineArt MCP at `https://mcp.imagine.art`. The **Sync skills from MCP** workflow (`.github/workflows/sync-skills.yml`) checks it once a day, or on demand from the Actions tab. `scripts/sync-skills.py` fetches every skill and reference file with `get_skill_instructions` and `get_skill_file`, keeps each `SKILL.md` frontmatter, replaces only the body, and reapplies `overrides/*.patch`. The workflow then runs the `validate-skills.yml` checks through `scripts/run-validate-checks.py`. If they pass and anything changed, it commits "Sync skills from MCP" to the `bot/sync-skills` branch and opens or updates a PR to `main`. A person reviews and merges it like any other PR; the workflow never pushes to `main`.

- **Repo setting:** the bot opens PRs with the workflow's `GITHUB_TOKEN`, so *Settings → Actions → General → Allow GitHub Actions to create and approve pull requests* must be on for this repo (and allowed by the org). A PR opened this way does not trigger `validate-skills.yml`; the sync job runs the same checks before opening it.
- **Changing validate-skills.yml:** `run-validate-checks.py` replays its `run:` steps and stops with an error on anything else it does not support (`${{ }}`, `env:`, `shell:`, `if:`, other actions). If you add one of those, update the script too.
- **Edit skill text on the server**, not here: a direct edit under `skills/` is overwritten by the next sync. For a change the server must not get, add a patch to `overrides/` (`git diff > overrides/<name>.patch`). If a patch stops applying, the job fails until the patch is updated or removed.
- **A skill added or removed on the server** fails the job, because it needs frontmatter and a `marketplace.json` entry from a person.
- **Secrets:** `IMAGINE_CLIENT_ID` and `IMAGINE_REFRESH_TOKEN` hold a sign-in used only by this workflow. `SECRETS_PAT` is a fine-grained token with *Secrets: read and write* on this repo. The server rotates refresh tokens, so every run saves the new one back before doing anything else, and runs never overlap.
- **Re-auth if the chain breaks:** the job says "refresh token rejected" or "could not save the rotated refresh token". Run `python3 scripts/auth-once.py` with `gh` signed in as a repo admin, and sign in to ImagineArt in the browser tab it opens. It registers a fresh client and overwrites both secrets without printing them. Then re-run the workflow.

## Reference docs

If a section in `SKILL.md` would not break the agent's ability to decide what to do next, move it to `skills/<name>/references/`. The agent loads references on demand; `SKILL.md` is loaded whenever the skill triggers, so keep it lean.

Each skill bundles its own references. If two skills share a doc (many share `imagineart-tools.md`), keep separate copies: drift between skills is acceptable as long as each skill is internally consistent.

## License

By contributing, you agree your contribution is licensed under MIT.
