#!/usr/bin/env python3
"""Write one Godot 4 SpriteFrames resource from the sheets pack_sheet.py made.

Usage: python3 godot_frames.py art/knight_idle_4f_64x64.json art/knight_walk_8f_64x64.json \\
           --res res://art --prefix knight_ --out art/knight.tres
Assign the .tres to an AnimatedSprite2D: its animations are named idle and walk.
Needs: Python 3.9+
"""
import argparse, json, pathlib, sys


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write a Godot 4 SpriteFrames resource from packed sheets.")
    ap.add_argument("sheets", type=pathlib.Path, nargs="+", help="JSON files written by pack_sheet.py")
    ap.add_argument("--res", required=True, help="the folder the sheets are in, as Godot sees it: res://art")
    ap.add_argument("--prefix", default="", help="cut from the front of each name: knight_ makes knight_walk walk")
    ap.add_argument("--out", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)
    if not args.res.startswith("res://"):
        sys.exit("--res must start with res://")
    folder = args.res if args.res == "res://" else args.res.rstrip("/") + "/"

    textures, regions, animations, names = [], [], [], set()
    for number, path in enumerate(args.sheets, 1):
        info = json.loads(path.read_text())
        name = info["name"].removeprefix(args.prefix)
        if not name or name in names:
            sys.exit(f"{path}: the animation name '{name}' is empty or used twice; check --prefix")
        names.add(name)
        textures.append(f'[ext_resource type="Texture2D" path={json.dumps(folder + info["image"])} id="{number}"]\n')
        width, height, frames = info["frameWidth"], info["frameHeight"], []
        for i in range(info["frameCount"]):
            x, y = i % info["columns"] * width, i // info["columns"] * height
            regions.append(f'[sub_resource type="AtlasTexture" id="{number}_{i}"]\n'
                           f'atlas = ExtResource("{number}")\nregion = Rect2({x}, {y}, {width}, {height})\n')
            frames.append(f'{{\n"duration": 1.0,\n"texture": SubResource("{number}_{i}")\n}}')
        animations.append(f'{{\n"frames": [{", ".join(frames)}],\n"loop": {json.dumps(info["loop"])},\n'
                          f'"name": &{json.dumps(name)},\n"speed": {float(info["fps"])}\n}}')

    steps = len(textures) + len(regions) + 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(f'[gd_resource type="SpriteFrames" load_steps={steps} format=3]\n\n' + "".join(textures)
                        + "\n" + "\n".join(regions) + f'\n[resource]\nanimations = [{", ".join(animations)}]\n')
    print(f"{args.out}: {', '.join(sorted(names))}")


if __name__ == "__main__":
    main()
