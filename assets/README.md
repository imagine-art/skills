# Assets

Brand and demo assets for the repo. Not loaded by skills at runtime: only for the README, plugin manifests and marketplace listings.

## Files

| File | Used by | Notes |
|---|---|---|
| `logo.png` | `.codex-plugin/plugin.json` (`composerIcon`, `logo`), `.cursor-plugin/plugin.json` (`logo`) | The imagine-art GitHub organization avatar, 400×400 PNG |
| `demo.gif` | `README.md` top | Not added yet |
| `examples/` | `README.md` Examples | One real output per developer skill (app-icons, hero-images, game-sprites, store-screenshots, video-loops, voiceover, sfx) |

## Conventions

- **Logos and icons**: square PNG, 256×256 or larger.
- **Demo GIFs**: under 2 MB each, 8 to 15 seconds, looped.
- **Banner**: 1280×320 or 1920×480, the usual GitHub social-preview ratio.

## Known gaps

- No demo GIF yet; the README has a placeholder.
- No SVG icon; the Codex `composerIcon` uses the PNG logo.
