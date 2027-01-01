# Sprite pipeline

How generated images and clips become engine-ready sprites, sheets and tiles on this machine. The scripts
named here are in this skill's `scripts/` folder; they need Python 3.9+ with Pillow, run offline, and never
change their input. Call them by the skill folder's full path. Without Python, do the same steps by hand.

## Contents

- Frame counts
- Frames from a clip
- Keying, trimming and anchoring
- Packing a sheet
- Seamless tiles
- Engine notes
- Problems and fixes

## Frame counts

| Action | Frames | fps | Loops |
|---|---|---|---|
| Idle | 4 to 6 | 6 to 8 | yes |
| Walk | 8 | 10 to 12 | yes |
| Run | 6 to 8 | 12 to 14 | yes |
| Jump | 4 to 6 | 10 | no |
| Attack | 4 to 6 | 12 | no |
| Hurt, death | 3 to 6 | 8 to 10 | no |

Pixel art uses the low end. A looping action drops its last frame if it repeats the first.

## Frames from a clip

```bash
mkdir -p frames && ffmpeg -v error -i walk.mp4 -fps_mode passthrough frames/f_%04d.png
ls frames | wc -l
```

Pick N frames evenly, always keeping the first:

```bash
python3 <skill folder>/scripts/pick_frames.py frames picked --count 8 --loop
```

With `--loop` the frames come from one full cycle: the script finds the frame where the opening pose returns,
moving the same way, picks evenly before it and says which files it took. Leave `--loop` off for a jump,
attack or hurt. If it takes half a walk because both legs look alike, raise `--min-cycle`. If it finds no
cycle, the clip has none: look at the frames before you ask for another clip (a generation: ask).

## Keying, trimming and anchoring

Key out the flat background colour, then crop every frame to the same box so the character does not jitter.
With Python and Pillow:

```python
from PIL import Image
import sys, glob

key, tol = (255, 0, 255), 60          # key colour and tolerance

def keyed(r, g, b):
    near = abs(r-key[0]) + abs(g-key[1]) + abs(b-key[2]) < tol
    # edge pixels blended with magenta: red and blue both well above green
    spill = key == (255, 0, 255) and min(r, b) - g > 50 and min(r, b) > 110
    return near or spill

paths = sorted(glob.glob(sys.argv[1] + "/*.png"))
frames = []
for p in paths:
    im = Image.open(p).convert("RGBA")
    im.putdata([(r, g, b, 0 if keyed(r, g, b) else a) for r, g, b, a in im.getdata()])
    frames.append(im)
boxes = [f.getbbox() for f in frames if f.getbbox()]
box = (min(b[0] for b in boxes), min(b[1] for b in boxes),
       max(b[2] for b in boxes), max(b[3] for b in boxes))   # one box for all frames
for i, f in enumerate(frames):
    f.crop(box).save(f"{sys.argv[2]}/frame_{i:02d}.png")
```

The shared box keeps the feet on the same line (bottom anchor) and the body centred. The `spill` test
removes the pink edge pixels a magenta key leaves; for a green key, test `min(g - r, g - b) > 50` instead.
Look at the result on a checkerboard at 4x or more: if a fringe remains, raise `tol`, or run
`remove_background` on that one image (a generation: ask). Purple or pink parts of the character are why
the key colour must not appear in it.

## Packing a sheet

```bash
python3 <skill folder>/scripts/pack_sheet.py keyed art --name knight_walk --cell 64x64 --fps 10 --pixel
```

This writes `knight_walk_8f_64x64.png`, and a `.json` beside it with the frame size, columns, rows, count, fps
and loop. Every frame gets the same scale and stands on the bottom centre of its cell. `--pixel` is
nearest-neighbour scaling for pixel art; leave it off for painted art. Add `--once` for an action that does not
loop. Frames go left to right, top to bottom, at most 8 columns and 4096 px on a side. The script stops if the
frames differ in size: crop them to one shared box first.

## Seamless tiles

Check the seams; this changes nothing:

```bash
python3 <skill folder>/scripts/seamless_tile.py tile.png
```

If a seam shows, write a fixed copy at the project's tile size, with a 3 × 3 preview:

```bash
python3 <skill folder>/scripts/seamless_tile.py tile.png --out art/grass.png --size 64 --preview grass_3x3.png
```

It levels light that is stronger on one side, fades each edge into the opposite one and scales last. `--pixel`
keeps pixel art to its own colours, so it cannot level light: if it reports uneven light, make the tile again
(a generation: ask). Look at the preview for lines and for marks that repeat. A tile with large shapes, such
as bricks, can pass the check and still show a doubled shape where the edges meet.

## Engine notes

- **Godot:** a sheet goes in `res://` with `AnimatedSprite2D` + `SpriteFrames`, or `Sprite2D` with `hframes`
  and `vframes`. Turn on Nearest filter for pixel art. To write one Godot 4 `SpriteFrames` file with every
  action: `python3 <skill folder>/scripts/godot_frames.py art/knight_idle_4f_64x64.json
  art/knight_walk_8f_64x64.json --res res://art --prefix knight_ --out art/knight.tres`.
- **Unity:** import as Sprite (2D), Sprite Mode Multiple, slice by cell size; Filter Mode Point for pixel art.
- **Phaser:** `this.load.spritesheet(key, url, { frameWidth, frameHeight })`, then `anims.create` with the
  frame range and fps, all in the sheet's JSON.
- Keep the JSON beside the sheet only if the project's code reads it.

## Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| The character changes between poses | The sheet was not passed as `image_url`, or the style paragraph changed | Pass the sheet every time, paste the paragraph unchanged |
| Frames jitter in the game | Each frame cropped to its own box | Crop all frames to one shared box |
| The character walks out of frame | The clip prompt let it move | Add "stays in place, treadmill walk, camera locked" |
| Pink or green fringe | Key colour close to the character | Pick the other key colour, or raise the tolerance |
| Blurry pixel art | Smooth scaling | Scale down last, with nearest-neighbour |
| Visible lines in tiled ground | Seam not fixed | `seamless_tile.py` with `--out`, then look at the 3 × 3 preview |
