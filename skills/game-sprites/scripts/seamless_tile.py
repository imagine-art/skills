#!/usr/bin/env python3
"""Measure the seams of a tile and, when asked, remove them.

A seam is the jump between opposite edges when the tile repeats. It is scored against the usual jump
between neighbouring pixels inside the tile, so a rough texture is not blamed for being rough.

Usage: python3 seamless_tile.py tile.png                         check only; exits with 1 if a seam shows
       python3 seamless_tile.py tile.png --out grass.png [--pixel] [--size 64] [--preview grass_3x3.png]
Needs: Python 3.9+, Pillow
"""
import argparse, pathlib, sys

from PIL import Image, ImageChops, ImageStat

# An edge shows when it is this many times the usual jump, and more than a couple of levels in absolute terms.
RATIO, FLOOR = 2.0, 2.0
TILT = 12.0  # levels between opposite sides: above this a blend would leave a visible stripe
BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)  # 4x4 ordered dither


def seam(im, vertical_edge):
    """(jump across the wrapped edge, usual jump) between the left and right edges, or top and bottom."""
    if not vertical_edge:
        im = im.transpose(Image.TRANSPOSE)
    width = im.width
    diff = ImageChops.difference(im, ImageChops.offset(im, 1, 0))  # column 0 meets the last column
    columns = [0.0] * width
    for band in diff.split():
        row = band.convert("F").resize((width, 1), Image.BOX)
        for x in range(width):
            columns[x] += row.getpixel((x, 0)) / len(diff.getbands())
    inside = sorted(columns[1:])
    return columns[0], inside[len(inside) // 2]


def shows(jump, usual):
    return jump > FLOOR and jump > RATIO * usual


def report(im):
    """Print both seams and return True when neither shows."""
    clean = True
    for label, vertical_edge in (("left/right", True), ("top/bottom", False)):
        jump, usual = seam(im, vertical_edge)
        bad = shows(jump, usual)
        clean = clean and not bad
        print(f"{label}: edge jump {jump:.1f}, usual {usual:.1f}: {'SEAM SHOWS' if bad else 'ok'}")
    return clean


def tilt(im, band):
    """How much lighter the left side is than the right, per channel."""
    left = ImageStat.Stat(im.crop((0, 0, band, im.height))).mean
    right = ImageStat.Stat(im.crop((im.width - band, 0, im.width, im.height))).mean
    # The two bands' middles are closer together than the tile is wide, so stretch to the full width.
    return [(a - b) * im.width / (im.width - band) for a, b in zip(left, right)]


def level(im, slopes):
    """Take out light that grows evenly from one side to the other, keeping the average."""
    bands = []
    for band, slope in zip(im.split(), slopes):
        ramp = Image.new("L", im.size)
        for x in range(im.width):
            change = slope * (x / (im.width - 1) - 0.5)
            ramp.paste(max(0, min(255, round(128 + change))), (x, 0, x + 1, im.height))
        bands.append(ImageChops.add(band, ramp, 1, -128))
    return Image.merge(im.mode, bands)


def blend_width(im, band, pixel):
    """Fade the last `band` columns into the first ones and cut them off. The new right edge was next to
    the cut, and the new left edge starts as the cut, so they meet as they did inside the tile."""
    width, height = im.size
    keep = width - band
    out = im.crop((0, 0, keep, height))
    tail = im.crop((keep, 0, width, height))
    mask = Image.new("L", (band, height))  # 255 shows the tail
    fade = [255 * (band - x) / (band + 1) for x in range(band)]
    fade[0] = 255
    for x in range(band):
        if pixel:  # choose one source per pixel, so no colour is added to the palette
            for y in range(height):
                shown = x == 0 or fade[x] / 255 > (BAYER[y % 4 * 4 + x % 4] + 0.5) / 16
                mask.putpixel((x, y), 255 if shown else 0)
        else:
            mask.paste(round(fade[x]), (x, 0, x + 1, height))
    out.paste(Image.composite(tail, im.crop((0, 0, band, height)), mask), (0, 0))
    return out


def blend(im, share, pixel):
    """Returns the blended tile, and whether its light was even enough for the blend to stay hidden."""
    even = True
    for _ in range(2):  # left/right, then the same on the turned image for top/bottom
        if shows(*seam(im, True)):
            band = max(1, round(im.width * share))
            slopes = tilt(im, band)
            if max(map(abs, slopes)) > TILT:
                if pixel:
                    even = False
                else:
                    im = level(im, slopes)
            im = blend_width(im, band, pixel)
        im = im.transpose(Image.TRANSPOSE)
    return im, even


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a tile for seams, and write a seamless copy with --out.")
    ap.add_argument("tile", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, help="write the seamless tile here (PNG)")
    ap.add_argument("--band", type=float, default=0.12, help="share of each side to blend (default 0.12)")
    ap.add_argument("--size", type=int, help="final side in px (default: the tile's own size)")
    ap.add_argument("--pixel", action="store_true", help="pixel art: no blended colours, nearest-neighbour scaling")
    ap.add_argument("--preview", type=pathlib.Path, help="also write the tile repeated 3 x 3")
    args = ap.parse_args(argv)
    if not 0.01 <= args.band <= 0.5:
        sys.exit("--band must be between 0.01 and 0.5")
    if args.size is not None and args.size < 1:
        sys.exit("--size must be 1 or more")
    if not args.out and (args.size or args.preview):
        sys.exit("--size and --preview need --out")

    with Image.open(args.tile) as opened:
        im = opened.convert("RGBA")
    if min(im.size) < 8:
        sys.exit("The tile must be at least 8 px on each side")
    print(f"{args.tile} ({im.width}x{im.height})")
    clean = report(im)
    if not args.out:
        sys.exit(0 if clean else 1)

    size = (args.size, args.size) if args.size else im.size
    im, even = blend(im, args.band, args.pixel)
    if im.size != size:
        # Scale a repeated copy and cut out the middle, so the new edges are mixed with their real neighbours.
        big = repeat(im).resize((size[0] * 3, size[1] * 3), Image.NEAREST if args.pixel else Image.LANCZOS)
        im = big.crop((size[0], size[1], size[0] * 2, size[1] * 2))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    im.save(args.out, "PNG")
    print(f"{args.out} ({im.width}x{im.height})")
    fixed = report(im)
    if not even:
        print("One side is lighter than the other, so a stripe will show. Make the tile again with even lighting.")
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        repeat(im).save(args.preview)
        print(f"{args.preview}: look for lines and for marks that repeat")
    sys.exit(0 if fixed and even else 1)


def repeat(im):
    sheet = Image.new("RGBA", (im.width * 3, im.height * 3))
    for i in range(9):
        sheet.paste(im, (i % 3 * im.width, i // 3 * im.height))
    return sheet


if __name__ == "__main__":
    main()
