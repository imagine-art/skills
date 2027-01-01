#!/usr/bin/env python3
"""Run the game-sprites scripts on small generated images.

Usage: python3 scripts/test_game_sprites.py   (needs Pillow)
"""
import json, math, pathlib, random, subprocess, sys, tempfile, unittest

from PIL import Image, ImageDraw

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "skills/game-sprites/scripts"


class ScriptTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)

    def run_script(self, name, *args, code=0):
        r = subprocess.run([sys.executable, SCRIPTS / f"{name}.py", *map(str, args)], cwd=self.dir,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def open(self, path):
        with Image.open(self.dir / path) as im:
            return im.convert("RGBA")


class PickFrames(ScriptTest):
    def clip(self, total, position):
        (self.dir / "clip").mkdir()
        for i in range(total):
            im = Image.new("RGB", (96, 96), "magenta")
            x = position(i)
            ImageDraw.Draw(im).rectangle((x, 30, x + 20, 90), fill="navy")
            im.putpixel((0, 0), (i, 0, 0))  # tells frames with the same pose apart
            im.save(self.dir / f"clip/f_{i:04d}.png")

    def picked(self):
        return [self.open(p).getpixel((0, 0))[0] for p in sorted((self.dir / "out").glob("*.png"))]

    def test_loop_takes_one_full_swing_without_the_repeat(self):
        # Starting mid-swing, the box passes the same spot at frame 12, going the other way.
        self.clip(60, lambda i: round(38 + 30 * math.sin(2 * math.pi * i / 24)))
        out = self.run_script("pick_frames", "clip", "out", "--count", 8, "--loop")
        self.assertIn("Cycle: 24 frames", out)
        self.assertEqual(self.picked(), [0, 3, 6, 9, 12, 15, 18, 21])

    def test_half_a_walk_is_not_a_cycle(self):
        (self.dir / "clip").mkdir()
        for i in range(50):  # the near and far leg swap places after 10 frames
            im = Image.new("RGB", (96, 96), "magenta")
            reach = 20 * math.sin(2 * math.pi * i / 20)
            ImageDraw.Draw(im).line((48, 40, 48 + reach, 90), fill="#223355", width=7)
            ImageDraw.Draw(im).line((48, 40, 48 - reach, 90), fill="#446688", width=7)
            im.save(self.dir / f"clip/f_{i:04d}.png")
        self.assertIn("Cycle: 20 frames", self.run_script("pick_frames", "clip", "out", "--count", 8, "--loop"))

    def test_no_repeat_is_refused_instead_of_guessed(self):
        self.clip(30, lambda i: 2 * i)
        self.assertIn("No full cycle", self.run_script("pick_frames", "clip", "out", "--count", 4, "--loop", code=1))
        self.assertFalse((self.dir / "out").exists())

    def test_still_clip_has_no_cycle(self):
        self.clip(30, lambda i: 10)
        self.run_script("pick_frames", "clip", "out", "--count", 4, "--loop", code=1)

    def test_one_shot_action_keeps_first_and_last(self):
        self.clip(11, lambda i: 2 * i)
        self.run_script("pick_frames", "clip", "out", "--count", 3)
        self.assertEqual(self.picked(), [0, 5, 10])

    def test_too_few_frames_and_used_folder_stop(self):
        self.clip(3, lambda i: 2 * i)
        self.assertIn("fewer than", self.run_script("pick_frames", "clip", "out", "--count", 8, code=1))
        self.run_script("pick_frames", "clip", "out", "--count", 3)
        self.assertIn("already has", self.run_script("pick_frames", "clip", "out", "--count", 2, code=1))


class PackSheet(ScriptTest):
    def frames(self, count, size=(100, 200), folder="frames"):
        (self.dir / folder).mkdir(exist_ok=True)
        for i in range(count):
            im = Image.new("RGBA", size)
            im.paste((10 + i, 0, 0, 255), (size[0] // 4, 0, size[0] * 3 // 4, size[1]))
            im.save(self.dir / folder / f"frame_{i:02d}.png")

    def pack(self, *args, **kw):
        return self.run_script("pack_sheet", "frames", "art", "--name", "knight_walk", "--cell", "64x64",
                               "--fps", 10, *args, **kw)

    def test_grid_order_anchor_and_json(self):
        self.frames(10)
        self.pack("--pixel")
        sheet = self.open("art/knight_walk_10f_64x64.png")
        self.assertEqual(sheet.size, (512, 128))
        for i in range(10):  # left to right, then down; the feet on the bottom row of every cell
            x, y = i % 8 * 64, i // 8 * 64
            self.assertEqual(sheet.getpixel((x + 32, y + 63)), (10 + i, 0, 0, 255))
            self.assertEqual(sheet.getpixel((x + 2, y + 63))[3], 0)
        info = json.loads((self.dir / "art/knight_walk_10f_64x64.json").read_text())
        self.assertEqual((info["columns"], info["rows"], info["frameCount"], info["loop"]), (8, 2, 10, True))

    def test_wide_frame_keeps_its_shape_and_stands_on_the_ground(self):
        self.frames(1, size=(200, 100))
        self.pack()
        left, top, right, bottom = self.open("art/knight_walk_1f_64x64.png").getbbox()
        self.assertEqual((top, bottom), (32, 64))
        self.assertAlmostEqual((left + right) / 2, 32, delta=1)

    def test_small_pixel_art_grows_by_whole_steps(self):
        self.frames(1, size=(20, 20))
        self.pack("--pixel")
        self.assertEqual(self.open("art/knight_walk_1f_64x64.png").getbbox()[1::2], (4, 64))

    def test_mixed_sizes_and_oversize_sheets_stop(self):
        self.frames(2)
        Image.new("RGBA", (50, 50)).save(self.dir / "frames/frame_09.png")
        self.assertIn("shared box", self.pack(code=1))
        self.frames(8, folder="big")
        self.assertIn("4096", self.run_script("pack_sheet", "big", "art", "--name", "a", "--cell", "1024x1024",
                                              "--fps", 8, code=1))

    def test_godot_resource_slices_every_frame(self):
        self.frames(10)
        self.pack()
        self.run_script("pack_sheet", "frames", "art", "--name", "knight_jump", "--cell", "64x64", "--fps", 12, "--once")
        self.run_script("godot_frames", "art/knight_walk_10f_64x64.json", "art/knight_jump_10f_64x64.json",
                        "--res", "res://art/", "--prefix", "knight_", "--out", "art/knight.tres")
        text = (self.dir / "art/knight.tres").read_text()
        self.assertIn('path="res://art/knight_walk_10f_64x64.png"', text)
        self.assertIn('[sub_resource type="AtlasTexture" id="1_9"]\natlas = ExtResource("1")\n'
                      "region = Rect2(64, 64, 64, 64)", text)
        self.assertIn('"loop": true,\n"name": &"walk",\n"speed": 10.0', text)
        self.assertIn('"loop": false,\n"name": &"jump",\n"speed": 12.0', text)
        self.assertIn("load_steps=23 ", text)


class SeamlessTile(ScriptTest):
    def tile(self, pixel=False):
        """Noise over a slope: rough inside, with opposite edges far apart."""
        rnd = random.Random(1)
        im = Image.new("RGB", (96, 80))
        for y in range(80):
            for x in range(96):
                v = 40 + x + y // 2 + rnd.randint(-6, 6)
                im.putpixel((x, y), (v // 40 * 40, 90, 30) if pixel else (v, v, 60))
        im.save(self.dir / "tile.png")

    def test_check_finds_the_seam_and_changes_nothing(self):
        self.tile()
        before = (self.dir / "tile.png").read_bytes()
        self.assertEqual(self.run_script("seamless_tile", "tile.png", code=1).count("SEAM SHOWS"), 2)
        self.assertEqual([p.name for p in self.dir.iterdir()], ["tile.png"])
        self.assertEqual((self.dir / "tile.png").read_bytes(), before)

    def test_fixed_tile_passes_its_own_check(self):
        self.tile()
        self.run_script("seamless_tile", "tile.png", "--out", "out.png", "--size", 64, "--preview", "p.png")
        self.assertEqual(self.open("out.png").size, (64, 64))
        self.assertEqual(self.open("p.png").size, (192, 192))
        self.assertNotIn("SEAM", self.run_script("seamless_tile", "out.png"))

    def test_light_that_changes_across_the_tile_is_levelled(self):
        # A blend alone would hide the edge but leave a stripe where light meets dark.
        self.tile()
        self.run_script("seamless_tile", "tile.png", "--out", "out.png")
        out = self.open("out.png").convert("L")
        columns = list(out.resize((out.width, 1), Image.BOX).tobytes())
        self.assertLess(max(columns) - min(columns), 15)

    def test_pixel_art_gains_no_colours(self):
        rnd = random.Random(1)
        im = Image.new("RGB", (64, 64))
        for i in range(64 * 64):
            # Flat blocks with one odd column and row at the far edges
            edge = i % 64 == 63 or i // 64 == 63
            im.putpixel((i % 64, i // 64), (90, 60, 30) if edge else rnd.choice([(40, 120, 40), (50, 130, 50)]))
        im.save(self.dir / "tile.png")
        self.run_script("seamless_tile", "tile.png", code=1)
        self.run_script("seamless_tile", "tile.png", "--out", "out.png", "--pixel", "--size", 32)
        colours = lambda path: {c for _, c in self.open(path).getcolors(10000)}
        self.assertLessEqual(colours("out.png"), colours("tile.png"))

    def test_uneven_pixel_art_is_reported_not_passed(self):
        self.tile(pixel=True)
        self.assertIn("even lighting", self.run_script("seamless_tile", "tile.png", "--out", "out.png", "--pixel", code=1))

    def test_seamless_input_is_left_as_it_is(self):
        im = Image.new("RGB", (64, 64))
        for i in range(64 * 64):
            x, y = i % 64, i // 64
            v = round(120 + 50 * math.sin(2 * math.pi * x / 64) + 50 * math.cos(2 * math.pi * y / 64))
            im.putpixel((x, y), (v, v, v))
        im.save(self.dir / "tile.png")
        self.run_script("seamless_tile", "tile.png", "--out", "out.png")
        self.assertEqual(self.open("out.png").tobytes(), self.open("tile.png").tobytes())


if __name__ == "__main__":
    unittest.main()
