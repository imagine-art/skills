#!/usr/bin/env python3
"""Pick evenly spaced animation frames out of a folder of extracted video frames.

With --loop the frames come from one full cycle: the script finds where the motion first returns to
the opening pose, moving the same way, and leaves that repeated frame out so the loop does not stutter.

Usage: python3 pick_frames.py <frames folder> <output folder> --count 8 [--loop] [--min-cycle N]
Needs: Python 3.9+, Pillow
"""
import argparse, pathlib, shutil, sys

from PIL import Image, ImageChops, ImageStat

THUMB = (48, 48)
WINDOW = 3  # frames compared at each candidate: one pose alone can't tell a swing out from a swing back


def distance(a, b):
    """Mean difference per channel, 0 (same) to 255."""
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def find_cycle(thumbs, shortest):
    """Index of the frame where the motion starts over, or None when it never clearly does."""
    last = len(thumbs) - WINDOW
    if last < shortest:
        return None
    score = {i: sum(distance(thumbs[k], thumbs[i + k]) for k in range(WINDOW)) / WINDOW
             for i in range(1, last + 1)}
    lowest, highest = min(score[i] for i in range(shortest, last + 1)), max(score.values())
    # A repeat has to stand out from the rest of the motion. A still clip has no cycle to find.
    if highest < 0.5 or lowest > 0.4 * highest:
        return None
    # Near ties go to the earliest. Half a walk, with the legs swapped, should not count as one.
    limit = lowest + 0.05 * (highest - lowest)
    for i in range(shortest, last + 1):
        after = score.get(i + 1, score[i])
        if score[i] <= limit and score[i] <= score[i - 1] and score[i] <= after:
            return i
    return None


def spread(count, total, loop):
    """Evenly spaced indexes. A loop stops short of the frame that repeats the first."""
    if loop:
        return [i * total // count for i in range(count)]
    if count == 1:
        return [0]
    return [round(i * (total - 1) / (count - 1)) for i in range(count)]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pick evenly spaced animation frames from a folder of PNG files.")
    ap.add_argument("frames", type=pathlib.Path)
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--count", type=int, required=True, help="how many frames to keep")
    ap.add_argument("--loop", action="store_true", help="pick from one full cycle of the motion")
    ap.add_argument("--min-cycle", type=int, default=0,
                    help="shortest cycle to accept, in source frames (default: --count); raise it when a "
                         "walk is cut at half a cycle because both legs look alike")
    args = ap.parse_args(argv)

    paths = sorted(args.frames.glob("*.png"))
    if args.count < 1:
        sys.exit("--count must be 1 or more")
    if len(paths) < args.count:
        sys.exit(f"{args.frames} has {len(paths)} PNG frames, fewer than the {args.count} asked for")
    if args.out.is_dir() and any(args.out.glob("*.png")):
        sys.exit(f"{args.out} already has PNG files; use an empty folder so old frames don't mix in")

    total = len(paths)
    if args.loop:
        thumbs = []
        for path in paths:
            with Image.open(path) as im:
                thumbs.append(im.convert("RGB").resize(THUMB, Image.BOX))
        total = find_cycle(thumbs, max(args.count, args.min_cycle, 2))
        if total is None:
            sys.exit("No full cycle found: the motion never clearly returns to its first pose. Pick without "
                     "--loop, or make a clip where the action repeats.")
        print(f"Cycle: {total} frames, {paths[0].name} to {paths[total - 1].name}")

    args.out.mkdir(parents=True, exist_ok=True)
    picked = [paths[i] for i in spread(args.count, total, args.loop)]
    for i, path in enumerate(picked):
        shutil.copyfile(path, args.out / f"frame_{i:02d}.png")
    print(f"Picked {len(picked)}: " + ", ".join(p.name for p in picked))


if __name__ == "__main__":
    main()
