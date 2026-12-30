# CLAUDE.md: ImagineArt Skills

## What this is

Skills that drive the [ImagineArt MCP](https://www.imagine.art/mcp?ref=github-skills) (`https://mcp.imagine.art`): social content, ads, brand kits, AI-answer visibility, quick edits, stories, short dramas, animation, music and voice, explainers, video remixes and flow canvases.

```
brand-kit        →  brand prompt block reused by social, social-plan, ads-create, make-asset
social-plan      →  plans the calendar, hands single pieces to social
ads-strategy     →  numbers and audits, hands creatives to ads-create
story            →  bible and sheets that short-drama shoots from
sound            →  scores and reads for story, explain and social
make-asset       →  one-shot recipes; other skills borrow its recipes (logo, thumbnail, talking avatar)
```

## Repository structure

```
skills/
├── README.md                          # public-facing description
├── INSTALL.md                         # human-facing install (4 options)
├── INSTALL_FOR_AGENTS.md              # agent-driven install runbook
├── CONTRIBUTING.md                    # PR workflow + checklist
├── CLAUDE.md                          # this file
├── COOKBOOK.md                        # end-to-end recipes
├── VERSION                            # repo-wide version
├── LICENSE
├── setup                              # bash, idempotent first-time install
├── .mcp.json                          # ImagineArt MCP for Claude Code and Codex
├── mcp.json                           # same server, Cursor's default file name
├── scripts/
│   └── update-check.sh                # opt-in version check
├── .claude-plugin/
│   ├── marketplace.json               # Claude Code marketplace
│   └── plugin.json
├── .codex-plugin/plugin.json          # Codex
├── .cursor-plugin/plugin.json         # Cursor
├── .github/
│   ├── workflows/validate-skills.yml  # CI: frontmatter, version sync, refs, orphans, MCP config
│   ├── ISSUE_TEMPLATE/
│   ├── pull_request_template.md
│   └── CODEOWNERS
├── skills/
│   └── <name>/
│       ├── SKILL.md
│       └── references/
├── evals/                             # dev-only test infrastructure
│   ├── README.md
│   └── scenarios.md
└── assets/                            # logo
    └── README.md
```

## MCP conventions

All skills route through the ImagineArt MCP tools. **Do not call the ImagineArt API directly with curl.** The MCP handles sign-in, the organization, uploads and progress cards.

- Sign-in: the agent's own MCP sign-in flow (in Claude Code, `/mcp`).
- Organization: generation tools are called with an empty `org_id`; the server uses the organization the user last worked in. The repo-owned skills instead have the user pick one with `select_organization` and pass it on every call.
- Plan first: every skill shows the plan and the asset count and generates only after a yes.
- Progress: generation tools return at once with a progress card that updates itself; skills do not poll `fetch_status` in a loop.
- Source of truth: the skill text mirrors the skill library the ImagineArt MCP serves (`get_skill_instructions`, `get_skill_file`). When the server's text changes, replace the files verbatim rather than editing them by hand.
- Repo-owned skills: app-icons, hero-images, game-sprites, store-screenshots, voiceover, sfx, video-loops and style-presets are written here, listed in `REPO_OWNED` in `scripts/sync-skills.py`, and never synced.

## The 300-line rule

Each `SKILL.md` should aim for under 300 lines. Skill files are loaded into the agent's context whenever the skill triggers; every line costs latency and tokens.

**The test:** if removing a section from `SKILL.md` would NOT break the agent's ability to decide what to do next, it belongs in `references/`. If it WOULD break decision-making, it stays.

**What stays in SKILL.md:** frontmatter (`version`, `name`, `description`), mode selection, routing to other skills, the rules that protect the user, and short pointers to `references/X.md`.

**What moves to references/:** platform specs and limits, evidence ledgers, recipes, step-by-step mode files, and anything an agent needs only after it has chosen a path.

## Self-contained skills

Each skill folder is **independent**. No `../` parent-directory references. Every file a skill's `SKILL.md` or references link to is inside that skill's `references/`, so each skill installs standalone. Shared docs such as `imagineart-tools.md` are copied into every skill that uses them. CI verifies self-containment on every PR.

## Version sync

A single repo-wide version must match every skill and plugin manifest:

- `VERSION`: the source of truth.
- `skills/*/SKILL.md`: `version:` in frontmatter (23 skills).
- `.claude-plugin/marketplace.json`: `plugins[0].version`.
- `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.cursor-plugin/plugin.json`: top-level `version`.

CI fails on any drift.

## Skill chaining

Skills hand off through the conversation, not hidden state.

- `brand-kit` returns a brand prompt block; later prompts in the session carry it.
- `social-plan` routes single pieces to `social`; `ads-strategy` routes creatives to `ads-create`.
- `story` builds the bible and sheets; `short-drama` reuses them for every episode and never redesigns a character.
- `make-asset` owns the recipes (logo, thumbnail, Instagram post, talking avatar) that other skills borrow.
- When a request spans skills ("brand us and plan our posts"), finish `brand-kit` first, then start the next skill.

## Adding a new skill

See [CONTRIBUTING.md](./CONTRIBUTING.md) → "Adding a new skill". TL;DR: new `skills/<name>/SKILL.md`, frontmatter with Use-when triggers and NOT-for boundaries, update `marketplace.json`, `setup` and `README.md`.

## Eval discipline (when running evals)

When data exists, record it here:

> **Key Decisions (Do Not Revisit Without Data)**
>
> [Empty for now. Each entry should be a defended choice: "X over Y because: Z% on metric M across N runs."]

Until then, treat any routing or default as conventional rather than empirical.

## Related projects

- [ImagineArt CLI](https://github.com/imagine-art/cli): `npx imagineart`.
- [Agent Skills spec](https://agentskills.io/specification.md): frontmatter format and validation.
