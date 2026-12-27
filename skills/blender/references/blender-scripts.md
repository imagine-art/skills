# Blender scripts

Tested on Blender 5.3 through `uv run --python 3.13 --with bpy` and on the `blender` binary. Write
`base.py` once next to your scripts; every scene script starts with the same three lines that import it
and then reads its arguments from `ARGS` (whatever follows `--` on the command line).

```bash
uv run --python 3.13 --with bpy python previs.py -- out/shot1        # or: blender -b --python previs.py -- out/shot1
```

Units are metres and degrees, Z is up, and the camera looks along +Y from negative Y in every script.

## Contents

- base.py
- Previs to film
- Product and logo
- Exact text and numbers
- Assets for Blender
- Check a render
- Prompts for ImagineArt assets

## base.py

The helpers every script uses. `box` takes the full size and the centre of its base, so a box at
`(x, y, 0)` stands on the ground. `key` keyframes location or rotation at a frame; pass `linear=True` for
constant speed (a car, a turntable), leave it off for the eased start and stop a camera operator gives.

```python
import bpy, math, sys
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def reset(width=854, height=480, fps=24, seconds=3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, height, 100
    sc.render.fps, sc.frame_start, sc.frame_end = fps, 1, round(fps * seconds)
    return sc


def material(name, color, roughness=0.5, metallic=0.0, image=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if image:
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(image)
        m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def box(name, location, size, color=(0.7, 0.7, 0.7)):
    """size is the full width, depth and height in metres; location is the centre of the base."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(location[0], location[1], location[2] + size[2] / 2))
    o = bpy.context.object
    o.name, o.scale = name, size
    o.data.materials.append(material(name, color))
    return o


def ground(size=40, color=(0.5, 0.5, 0.5)):
    bpy.ops.mesh.primitive_plane_add(size=size)
    o = bpy.context.object
    o.name = "ground"
    o.data.materials.append(material("ground", color, roughness=0.9))
    return o


def sky(color=(0.6, 0.7, 0.9), strength=1.0, hdri=None):
    w = bpy.data.worlds.new("world")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    if hdri:
        env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdri)
        w.node_tree.links.new(env.outputs["Color"], bg.inputs["Color"])


def sun(elevation=50, azimuth=30, energy=4.0):
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(90 - elevation), 0, math.radians(azimuth)))
    bpy.context.object.data.energy = energy


def area(location, energy=500, size=3):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.data.energy, light.data.size = energy, size
    aim(light, (0, 0, 0.5))
    return light


def aim(obj, point):
    """Point obj (a camera or light) at a fixed point; keyframe the empty it tracks to move the aim."""
    bpy.ops.object.empty_add(location=point)
    target = bpy.context.object
    target.name = obj.name + "_target"
    c = obj.constraints.new("TRACK_TO")
    c.target = target
    return target


def camera(location, look_at, lens=35):
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.object
    cam.data.lens = lens
    bpy.context.scene.camera = cam
    return cam, aim(cam, look_at)


def key(obj, frame, location=None, rotation=None, linear=False):
    """Keyframe location (metres) and/or rotation (degrees) at frame. linear=True for constant speed."""
    if location is not None:
        obj.location = location
        obj.keyframe_insert("location", frame=frame)
    if rotation is not None:
        obj.rotation_euler = [math.radians(a) for a in rotation]
        obj.keyframe_insert("rotation_euler", frame=frame)
    if linear and obj.animation_data and obj.animation_data.action:
        for fc in fcurves(obj.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def fcurves(action):
    if hasattr(action, "fcurves"):
        return action.fcurves
    return [fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]


def cycles(sc, samples=16, transparent=False, exact_colors=False):
    """exact_colors keeps brand hex colours and white text as given instead of Blender's filmic look."""
    sc.render.engine = "CYCLES"
    if exact_colors:
        sc.view_settings.view_transform = "Standard"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = samples > 32
    sc.cycles.device = "CPU"
    sc.render.film_transparent = transparent


def render_video(sc, path):
    s = sc.render.image_settings
    s.media_type = "VIDEO"
    s.file_format = "FFMPEG"
    sc.render.ffmpeg.format, sc.render.ffmpeg.codec = "MPEG4", "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.filepath = path
    bpy.ops.render.render(animation=True)


def render_frames(sc, folder):
    """PNG frames with alpha, for overlays: folder/0001.png ..."""
    s = sc.render.image_settings
    s.media_type = "IMAGE"
    s.file_format, s.color_mode = "PNG", "RGBA"
    sc.render.filepath = folder.rstrip("/") + "/"
    bpy.ops.render.render(animation=True)


def render_still(sc, path, frame=1):
    sc.frame_set(frame)
    s = sc.render.image_settings
    s.media_type = "IMAGE"
    s.file_format = "PNG"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)
```

## Previs to film

A street blockout: four buildings, a car driving through and a person standing, with a camera that
cranes up and drifts right while its aim follows the action. Replace the boxes and keys with the shot
list's. One box per thing that matters to the shot, sized right: a person is 0.5 x 0.5 x 1.8, a car
1.8 x 4.2 x 1.4, a door 1 x 0.1 x 2.1, a storey 3 high. Colour each placeholder differently so the prompt
can name it ("the red box is a vintage taxi"). It writes `out.blend`, `out_first.png` (frame 1, for the
styled first frame) and `out.mp4` (the motion reference).

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *

out = ARGS[0]
sc = reset(width=854, height=480, seconds=5)
ground()
sky()
sun(elevation=35, azimuth=-40)
for i, (x, h) in enumerate([(-6, 6), (-2, 9), (3, 5), (7, 8)]):
    box(f"building_{i}", (x, 10, 0), (3, 3, h))
car = box("car", (0, -2, 0), (1.8, 4.2, 1.4), color=(0.9, 0.3, 0.2))
hero = box("person", (2, 1, 0), (0.5, 0.5, 1.8), color=(0.2, 0.4, 0.9))

key(car, 1, location=(0, -6, 0))
key(car, sc.frame_end, location=(0, 6, 0), linear=True)

cam, target = camera((-8, -10, 1.6), look_at=(0, 0, 1), lens=28)
key(cam, 1, location=(-8, -10, 1.6))
key(cam, sc.frame_end, location=(6, -7, 3.5))
key(target, 1, location=(0, -4, 0.8))
key(target, sc.frame_end, location=(1, 3, 1))

cycles(sc, samples=16)
save(out + ".blend")
render_still(sc, out + "_first.png", frame=1)
render_video(sc, out + ".mp4")
```

- **Lens:** 24 to 28 wide and dramatic, 35 natural, 50 to 85 close and flat.
- **Moves:** key the camera and its `target`. A push-in moves the camera toward the target; an orbit
  keys the camera around it; a crane raises the camera's Z; a pan keys only the target.
- **Length:** match the video model's durations (5 or 10 seconds for most); `reset(seconds=...)`.
- **Frame:** 854 x 480 is 16:9; use 480 x 854 for 9:16 and 480 x 480 for 1:1.

## Product and logo

Imports a model (`.glb`, `.gltf`, `.obj`, `.fbx`, `.stl`) or an SVG logo (extruded and stood upright),
scales it to fit a 1 m cube on the ground, lights it with three soft area lights and spins it once.
Writes `out.blend`, `out_still.png` and `out.mp4`. With `--transparent` the floor only catches shadows
and the spin is written as PNG frames with transparency in `out/` instead of `out.mp4` (video files
cannot carry it), to lay over any ImagineArt backdrop as in Exact text and numbers.

```bash
uv run --python 3.13 --with bpy python turntable.py -- product.glb out/turntable
uv run --python 3.13 --with bpy python turntable.py -- logo.svg out/logo --transparent
```

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *

model, out = ARGS[0], ARGS[1]
transparent = "--transparent" in ARGS
sc = reset(width=720, height=720, seconds=4)
before = set(bpy.data.objects)
ext = os.path.splitext(model)[1].lower()
if ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=model)
elif ext == ".obj":
    bpy.ops.wm.obj_import(filepath=model)
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=model)
elif ext == ".stl":
    bpy.ops.wm.stl_import(filepath=model)
elif ext == ".svg":
    bpy.ops.import_curve.svg(filepath=model)
    for o in set(bpy.data.objects) - before:
        o.data.extrude = 0.01
        o.rotation_euler[0] = math.radians(90)
imported = [o for o in set(bpy.data.objects) - before if o.type in ("MESH", "CURVE")]

bpy.ops.object.empty_add(location=(0, 0, 0))
pivot = bpy.context.object
for o in set(bpy.data.objects) - before - {pivot}:
    if o.parent is None:
        o.parent = pivot

bpy.context.view_layer.update()
corners = [o.matrix_world @ Vector(c) for o in imported for c in o.bound_box]
lo = Vector([min(c[i] for c in corners) for i in range(3)])
hi = Vector([max(c[i] for c in corners) for i in range(3)])
scale = 1.0 / max(hi - lo)
pivot.scale = (scale,) * 3
pivot.location = (-(lo.x + hi.x) / 2 * scale, -(lo.y + hi.y) / 2 * scale, -lo.z * scale)
bpy.ops.object.empty_add(location=(0, 0, 0))
spin = bpy.context.object
pivot.parent = spin

ground(color=(0.92, 0.92, 0.92)).is_shadow_catcher = transparent
sky(color=(0.95, 0.95, 0.95), strength=0.6)
area((2, -2, 2.5), energy=300)
area((-2.5, -1, 1.5), energy=120)
area((0, 2.5, 2), energy=200)
camera((0, -2.6, 0.9), look_at=(0, 0, 0.45), lens=50)
key(spin, 1, rotation=(0, 0, 0))
key(spin, sc.frame_end + 1, rotation=(0, 0, 360), linear=True)

cycles(sc, samples=16, transparent=transparent, exact_colors=ext == ".svg")
save(out + ".blend")
render_still(sc, out + "_still.png", frame=1)
if transparent:
    render_frames(sc, out)
else:
    render_video(sc, out + ".mp4")
```

- The user's product photo is not a 3D model. Without a model file, block the product out of boxes and
  cylinders for the layout only, and let ImagineArt render it from the photo (Previs to film).
- Previews render at 720 x 720 and 16 samples (about 2 minutes for 4 seconds on a laptop CPU). A finished
  packshot wants `samples=128` and 1080 x 1080 or larger, which takes much longer: render the still first.
- Logo colours come from the SVG's fills and stay exact (`exact_colors`). A thicker logo: raise `extrude`.
- A `.glb` saved with Draco compression does not import through the `bpy` module. Use the `blender`
  binary, or ask for the file exported without compression.

## Exact text and numbers

A number counting up with an ease-out, as 9:16 PNG frames with transparency for an overlay. The text is
rebuilt every frame by a frame-change handler, so it is exactly what you format. Edit `prefix` and
`suffix` for a currency or unit. Text is created lying flat, so the script stands it up to face the
camera; `text.data.size` is its height in metres, and 0.6 fits about 15 characters across a 9:16 frame.

```bash
uv run --python 3.13 --with bpy python counter.py -- 0 1000 out/counter
```

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *

start, end, out = float(ARGS[0]), float(ARGS[1]), ARGS[2]
prefix, suffix = "", " credits"
sc = reset(width=1080, height=1920, seconds=3)

bpy.ops.object.text_add(location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
text = bpy.context.object
text.data.align_x, text.data.align_y = "CENTER", "CENTER"
text.data.size = 0.6
text.data.extrude = 0.05
m = material("text", (1, 1, 1))
m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.0
text.data.materials.append(m)


def ease(t):
    return 1 - (1 - t) ** 3


def update(scene, *_):
    t = min(max((scene.frame_current - scene.frame_start) / (scene.frame_end - scene.frame_start - 12), 0), 1)
    text.data.body = f"{prefix}{start + (end - start) * ease(t):,.0f}{suffix}"


bpy.app.handlers.frame_change_pre.append(update)
camera((0, -12, 0), look_at=(0, 0, 0), lens=50)
cycles(sc, samples=8, transparent=True, exact_colors=True)
render_frames(sc, out)
```

Put the frames over an ImagineArt clip with ffmpeg (the clip must be at least as long):

```bash
ffmpeg -i clip.mp4 -framerate 24 -i out/counter/%04d.png \
  -filter_complex "[1][0]scale2ref[t][v];[v][t]overlay=0:0:shortest=1" -c:a copy final.mp4
```

For a 3D title instead of a number, set `text.data.body` once and drop the handler.

## Assets for Blender

Applies an ImagineArt texture to an object and uses an ImagineArt panorama as the world, so it lights
the scene and shows behind it. Any material can take `image=` the same way.

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *

texture, backdrop, out = ARGS[0], ARGS[1], ARGS[2]
sc = reset(seconds=1)
sky(hdri=backdrop, strength=1.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 1))
bpy.ops.object.shade_smooth()
bpy.context.object.data.materials.append(material("textured", (1, 1, 1), image=texture))
camera((0, -5, 1.5), look_at=(0, 0, 1), lens=50)
cycles(sc, samples=16)
render_still(sc, out + ".png")
```

## Check a render

Before generating, look at the first, middle and last frames of every render in one image:

```bash
n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 out.mp4)
ffmpeg -y -i out.mp4 -vf "select='eq(n\,0)+eq(n\,$((n/2)))+eq(n\,$((n-1)))',scale=480:-1,tile=3x1" -frames:v 1 sheet.png
```

Then look at `sheet.png`. Check that the subject stays in frame, the camera does not pass through a box,
and the move reads in the first second.

## Prompts for ImagineArt assets

- **Seamless texture** (`generate_image`, 1:1): "Seamless tileable texture of <material>, flat even
  lighting, top-down orthographic view, no shadows, no perspective, no objects, no text."
- **Panorama for the world** (`generate_image`, 2:1 if the model offers it, else 16:9): "360 degree
  equirectangular panorama of <place>, <time of day> light, horizon at the centre line, no people, no text."
- **Backdrop plate** (`generate_image`, the render's ratio): the scene behind the subject with the same
  camera height and lens words as the shot ("eye-level, 35mm").
