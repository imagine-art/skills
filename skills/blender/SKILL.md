---
version: 0.3.0
name: blender
description: |
  Use Blender with ImagineArt: block out a scene and camera move and turn it into a finished video that follows it, render a 3D product or logo and its turntable, animate exact text and numbers, or make textures and backdrops for a Blender scene. Use when: "use Blender", "previs", "block out the shot", "3D render of my product", "turntable", "spin my logo in 3D", "count up to 1,000", "a 3D title", "texture for my model". NOT for: a video with no 3D layout to hold (use story or animation), or a motion film from one photo (use animation).
---

# Blender: 3D scenes, previs and exact motion, made into ImagineArt video

Use this when the user asks for Blender or for something only a 3D scene gives exactly: a camera move
planned shot by shot, a product or logo turned in 3D, a layout that must stay put across shots, or
text and numbers that must animate letter-perfect. You build and render the scene yourself with
Blender's Python API, then hand the renders to ImagineArt to make the finished look.

Blender gives the control: where things stand, how the camera moves, what the text says. ImagineArt
gives the look: materials, people, light and style. Keep each to its job. Do not try to model a
realistic person or a detailed set in Blender; block it out and let the video model render it.

For a video written from scratch with no layout to hold, load `/story` or `/animation` instead.

## Check your environment first

This skill runs code. Find a way to run Blender, in this order, and use the first that works:

1. `blender --version`. Run scripts with `blender -b --python scene.py -- <args>`.
2. Blender's Python module, with no install of Blender itself. The `bpy` wheel only installs on the
   Python version it was built for (Python 3.13 for Blender 5.x), so let `uv` fetch that Python:

   ```bash
   uv run --python 3.13 --with bpy python scene.py -- <args>
   ```

   Install `uv` with `pip install uv` if it is missing. The first run downloads about 400 MB and takes
   a few minutes; later runs start in seconds. In a code sandbox this is usually the only route, and it
   needs network access to PyPI.
3. Neither works: you cannot render here. Write the complete script, tell the user to run it in their
   own Blender (Scripting tab, Run Script) and to attach the render, then continue from Step 3. Or
   say in one line that rendering needs an agent that can run code: Claude Code, Cowork, Codex, Cursor,
   or claude.ai with code execution on.

Check `ffmpeg -version` too; you need it to cut and join clips. Never send a Blender job anywhere
else (another company's Blender workspace or GPU service). Render here or hand the script over.

## Pick the mode

| They said | Mode |
| --- | --- |
| "use Blender for the camera", "previs", "block out the shot", "same move every shot", "a fly-through" | **Previs to film** |
| "3D render of my product", "turntable", "spin my logo in 3D", "packshot" | **Product and logo** |
| "count up to 1,000", "animate this price", "kinetic text", "a 3D title" | **Exact text and numbers** |
| "texture for my model", "a backdrop for my scene", "an HDRI" | **Assets for Blender** |

Ask only when two genuinely fit. The script for every mode is in `references/blender-scripts.md`:
load it with `get_skill_file` before writing any Blender code, and start from its sections rather than
from memory, since Blender's API changes between versions.

## Step 1: plan, then show the plan

Write a short shot list: per shot, what is in the scene, the camera's start and end position, the
lens, the length in seconds and the frame. Say what Blender will render and what ImagineArt will make
from it, and how many generations that is. Wait for a yes before spending credits, as the hand-off rules
in `references/imagineart-tools.md` say.

## Step 2: build and render in Blender

Write one script per scene; it takes the output path after `--`. Render **previews first**: 480p,
Cycles on the CPU at 16 samples, no denoising. A 3-second preview takes under a minute. Workbench and
EEVEE need a GPU display driver and are slower than Cycles on the CPU in most sandboxes, so use Cycles
unless `blender --version` runs on a machine with a GPU (then set `cycles.device` to `GPU`).

Look at what you rendered before going on: pull the first, middle and last frame with ffmpeg into one
contact sheet and check the framing, the camera path and that nothing clips. Fix and re-render here;
re-rendering costs nothing, generating does.

## Step 3: hand the render to ImagineArt

Upload each render with `create_upload_link` (images, or video up to 100 MB). Then, by mode:

- **Previs to film.** `generate_video` with `model` "seedance-2.5" and the blockout clip as `video_url`,
  so the take follows its camera move and timing. Put the look in the images: a styled still of the
  first frame (see below) as the first `image_url`, then any character or product reference. Say in
  the prompt that only the motion comes from the reference: "Follow the camera movement, layout and
  timing of the reference video exactly. Grey boxes are placeholders: render them as <what each one
  is>." Match the clip's length and aspect ratio. Only models that take `video_url` can do this; the
  `generate_video` description lists them. If none fits, use the styled first frame as the single
  `image_url` and describe the camera move in the prompt instead.
- **Styled first frame.** `generate_image` with a rendered still as `image_url` and a prompt that keeps
  the composition: "Keep the exact composition, camera angle and positions. Render it as <the look>."
  This is the frame the user approves before any video is made.
- **Product and logo.** The render is the asset. For a richer look, restyle a still as above, keeping
  the product exact, then animate it with `generate_video`, the restyled still as the single `image_url`.
- **Exact text and numbers.** Keep the Blender render as it is: video models garble text. Generate the
  background or the scene behind it with ImagineArt, then composite the text on top with ffmpeg (or
  render the text over a transparent background and overlay it).
- **Assets for Blender.** `generate_image` makes the texture or backdrop (the prompts are in the
  reference file). Download it with `curl` and load it in the script. If the download is blocked, say
  so and give the user the image link to save next to the script.

## Step 4: put it together

Cut the clips with ffmpeg in your environment, on the shot list's timing, and add music from
`generate_music` if the user wants it. Without ffmpeg, use `render_edit`. Deliver:

- the finished video and each ImagineArt asset;
- the Blender scripts and the `.blend` files (save with `bpy.ops.wm.save_as_mainfile`), so the user can
  change a camera or a number and render again;
- one line on what to change in which script for the next version.
