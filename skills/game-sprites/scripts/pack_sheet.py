#!/usr/bin/env python3
"""Pack keyed animation frames into one sprite sheet, with a JSON file that says how to slice it.

Every frame is scaled by the same amount and stands on the bottom centre of its cell, so the character
keeps its size and its feet stay on one line.

Usage: python3 pack_sheet.py <frames folder> <output folder> --name knight_walk --cell 64x64 --fps 10 [--pixel] [--once]
Writes: knight_walk_8f_64x64.png and knight_walk_8f_64x64.json
Needs: Python 3.9+, Pillow
"""
import argparse, json, pathlib, re, sys

from PIL import Image

MAX_COLUMNS, MAX_SIDE = 8, 4096


def cell_size(text):
    match = re.fullmatch(r"([1-9]\d*)x([1-9]\d*)", text.lower())
    if not match:
        raise argparse.ArgumentTypeError(f"'{text}' is not a cell size such as 64x64")
    return int(match[1]), int(match[2])


def fit(size, cell):
    """The frame's size inside the cell. Small art only grows by whole steps, to keep its pixels square."""
    scale = min(cell[0] / size[0], cell[1] / size[1])
    if scale > 1:
        scale = int(scale)
    return max(1, round(size[0] * scale)), max(1, round(size[1] * scale))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pack animation frames into a sprite sheet and a JSON file.")
    ap.add_argument("frames", type=pathlib.Path)
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--name", required=True, help="asset and action, such as knight_walk")
    ap.add_argument("--cell", type=cell_size, required=True, help="cell size, such as 64x64")
    ap.add_argument("--fps", type=float, required=True)
    ap.add_argument("--columns", type=int, default=MAX_COLUMNS, help=f"most frames in a row (default {MAX_COLUMNS})")
    ap.add_argument("--pixel", action="store_true", help="pixel art: nearest-neighbour scaling, hard edges")
    ap.add_argument("--once", action="store_true", help="the action plays once (jump, attack), no loop")
    args = ap.parse_args(argv)

    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.name):
        sys.exit("--name takes letters, digits, - and _ only: it becomes a file name")
    if args.fps <= 0 or args.columns < 1:
        sys.exit("--fps and --columns must be above 0")
    frames = []
    for path in sorted(args.frames.glob("*.png")):
        with Image.open(path) as im:
            frames.append(im.convert("RGBA"))
    if not frames:
        sys.exit(f"No PNG frames in {args.frames}")
    sizes = {f.size for f in frames}
    if len(sizes) > 1:
        sys.exit(f"Frames have different sizes ({', '.join(f'{w}x{h}' for w, h in sorted(sizes))}). "
                 "Crop them all to one shared box first, or the character will jump about.")
    if all(f.getextrema()[3][0] == 255 for f in frames):
        print("Warning: no frame has a transparent pixel. Was the key colour removed?", file=sys.stderr)

    width, height = args.cell
    columns = min(args.columns, len(frames))
    rows = -(-len(frames) // columns)
    if max(columns * width, rows * height) > MAX_SIDE:
        sys.exit(f"The sheet would be {columns * width}x{rows * height}, over {MAX_SIDE} px on a side: "
                 "use a smaller cell, or other --columns")

    size = fit(frames[0].size, args.cell)
    left, top = (width - size[0]) // 2, height - size[1]
    sheet = Image.new("RGBA", (columns * width, rows * height))
    for i, frame in enumerate(frames):
        small = frame.resize(size, Image.NEAREST if args.pixel else Image.LANCZOS)
        sheet.paste(small, (i % columns * width + left, i // columns * height + top))

    args.out.mkdir(parents=True, exist_ok=True)
    base = f"{args.name}_{len(frames)}f_{width}x{height}"
    sheet.save(args.out / f"{base}.png")
    (args.out / f"{base}.json").write_text(json.dumps({
        "image": f"{base}.png", "name": args.name, "frameWidth": width, "frameHeight": height,
        "columns": columns, "rows": rows, "frameCount": len(frames), "fps": args.fps, "loop": not args.once,
    }, indent=2) + "\n")
    print(f"{args.out / base}.png: {len(frames)} frames, {columns}x{rows} cells of {width}x{height}")


if __name__ == "__main__":
    main()
