# Icon audit

A read-only check of icons a project already has. It finds the files the project points to, compares
their size and transparency with `references/icon-sizes.md`, and lists the exact paths that need
attention. It never writes, renames, deletes or generates anything, and it needs no ImagineArt tools
and no credits.

## Run it

`scripts/audit_icons.py` sits in this skill's folder. It needs only Python 3.8 or later and its
standard library (no Pillow):

```bash
python3 <skill folder>/scripts/audit_icons.py <project folder>
python3 <skill folder>/scripts/audit_icons.py <project folder> --json
```

The project folder defaults to the current folder. Exit status is 0 when nothing needs attention,
1 when something does, and 2 when the path is not a folder. If Python is not installed, do the same
checks by hand with the local tools in `references/imagineart-tools.md` (`sips -g pixelWidth
-g pixelHeight -g hasAlpha`, `magick identify`, or Pillow), still without changing any file.

## What it looks for

| Platform | Found by | Checked |
|---|---|---|
| iOS | every `AppIcon.appiconset/` folder | `Contents.json` exists and parses; every slot names a file and that file exists; each image is a PNG at the slot's size × scale (1024 × 1024 for the single-size icon); no transparent pixels |
| Android | every `res/` folder with `mipmap-*` | legacy `ic_launcher` / `ic_launcher_round` at 48/72/96/144/192 px and present in mdpi to xxxhdpi; adaptive layers at 108/162/216/324/432 px; `<background>`, `<foreground>` and `<monochrome>` in `mipmap-anydpi-v26/ic_launcher.xml` point to files that exist |
| Google Play | `play-store-icon.png`, `ic_launcher-web.png` | 512 × 512 PNG, opaque, at most 1024 KB |
| Web | `manifest.json` / `*.webmanifest`, `<link rel="icon">`, `<link rel="apple-touch-icon">` and `<link rel="manifest">` in HTML | every referenced file exists; size matches the declared `sizes`; apple-touch and maskable icons are opaque; a maskable icon is not also `"any"` |
| Expo | `app.json`, `app.config.json` | `icon`, `ios.icon`, `android.adaptiveIcon.*` and `web.favicon` point to files that exist; the main icon is 1024 × 1024 and opaque |

Folders such as `node_modules`, `.git`, `Pods`, `build` and `dist` are skipped. Root-relative web paths
(`/icon-192.png`) are looked up next to the file that names them, then in `public/`, `static/`, `web/`,
`www/` and the project root. External URLs and paths filled in by a template or bundler are listed as
not verified, not as broken.

Transparency is read from the pixels of PNG files (alpha channel, palette and colour-key `tRNS`) and
from the alpha flag of WebP. A PNG saved with an alpha channel whose pixels are all opaque passes.
For GIF, ICO and interlaced PNG the transparency is listed as not verified.

## The report

Three lists, each line with the platform, the path and what was found:

- **Needs attention:** missing files, broken references in `Contents.json`, the adaptive-icon XML, a
  manifest, an HTML `<link>` or the Expo config, sizes that do not match, and transparency in an icon
  that must be opaque.
- **Passed:** every check that was run and was fine.
- **Could not be verified:** things the script cannot decide from the files, such as whether the
  subject sits inside the Android adaptive safe zone (inner 66 of 108 dp) or the maskable safe zone
  (centre circle of 80%), vector drawables, and external URLs. Look at those images yourself.

`--json` prints the same three lists as `attention`, `passed` and `unverified`.
