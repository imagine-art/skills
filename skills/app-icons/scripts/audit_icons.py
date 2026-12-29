#!/usr/bin/env python3
"""Read-only audit of an existing app icon set (iOS, Android, Google Play, web/PWA).

Checks the icon files a project points to: missing files, broken references in
Contents.json, adaptive-icon XML, web manifests, HTML <link> tags and Expo config,
mismatched dimensions, and transparency in icons that must be opaque. It never writes,
moves or generates anything.

Usage:
    python3 audit_icons.py [PROJECT_DIR] [--json]

Exit status: 0 when nothing needs attention, 1 when something does, 2 on a usage error.
Needs only Python 3.8+ and its standard library.
"""
import json
import os
import re
import struct
import sys
import zlib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "Pods", "Carthage", "DerivedData", "build",
    ".build", ".gradle", ".dart_tool", ".next", ".nuxt", ".expo", ".venv", "venv",
    "__pycache__", ".idea", ".cxx",
}
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
DENSITY = {  # folder qualifier -> (scale, legacy 48dp px, adaptive 108dp px)
    "ldpi": (0.75, 36, 81), "mdpi": (1.0, 48, 108), "hdpi": (1.5, 72, 162),
    "tvdpi": (1.33, 64, 144), "xhdpi": (2.0, 96, 216), "xxhdpi": (3.0, 144, 324),
    "xxxhdpi": (4.0, 192, 432),
}
LEGACY_NAMES = {"ic_launcher", "ic_launcher_round"}
LAYER_NAMES = {"ic_launcher_foreground", "ic_launcher_background", "ic_launcher_monochrome"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".ico", ".gif", ".webp", ".svg", ".bmp"}


class Image:
    def __init__(self, fmt, width=None, height=None, alpha=None, frames=None, note=None, size_bytes=0):
        self.fmt, self.width, self.height = fmt, width, height
        self.alpha = alpha          # True: has transparent pixels, False: opaque, None: unknown
        self.frames = frames        # ICO entries [(w, h), ...]
        self.note = note
        self.size_bytes = size_bytes

    @property
    def square(self):
        return self.width is not None and self.width == self.height

    def dims(self):
        if self.frames:
            return ", ".join(f"{w}x{h}" for w, h in self.frames)
        if self.width is None:
            return "unknown size"
        return f"{self.width}x{self.height}"


def _png_alpha(data, w, h, depth, ctype, interlace, trns):
    """True if any pixel is not fully opaque, False if opaque, None if it cannot be decoded."""
    if interlace:
        return None
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    bits = w * channels * depth
    stride = (bits + 7) // 8
    bpp = max(1, (channels * depth) // 8)
    try:
        raw = zlib.decompress(data)
    except zlib.error:
        return None
    if len(raw) < (stride + 1) * h:
        return None
    prev = bytearray(stride)
    transparent = False
    pos = 0
    maxval = (1 << depth) - 1
    for _ in range(h):
        f = raw[pos]
        line = bytearray(raw[pos + 1:pos + 1 + stride])
        pos += stride + 1
        if f == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        elif f != 0:
            return None
        if ctype in (4, 6):
            if depth == 8:
                step = channels
                if any(v != 255 for v in line[channels - 1::step]):
                    transparent = True
            elif depth == 16:
                step = channels * 2
                off = (channels - 1) * 2
                if any(line[i] != 255 or line[i + 1] != 255 for i in range(off, stride, step)):
                    transparent = True
        elif ctype == 3 and trns is not None:
            if depth == 8:
                idx = line
            else:
                per = 8 // depth
                mask = (1 << depth) - 1
                idx = [(line[i // per] >> (8 - depth * (i % per + 1))) & mask for i in range(w)]
            if any(i < len(trns) and trns[i] != 255 for i in idx):
                transparent = True
        elif ctype in (0, 2) and trns is not None:
            vals = []
            if depth == 16:
                vals = [struct.unpack(">H", line[i:i + 2])[0] for i in range(0, stride, 2)]
            elif depth == 8:
                vals = list(line)
            else:
                per = 8 // depth
                mask = (1 << depth) - 1
                vals = [(line[i // per] >> (8 - depth * (i % per + 1))) & mask for i in range(w * channels)]
            if ctype == 0 and len(trns) >= 2:
                key = struct.unpack(">H", trns[:2])[0]
                if depth < 8:
                    key &= maxval
                if key in vals:
                    transparent = True
            elif ctype == 2 and len(trns) >= 6:
                key = struct.unpack(">HHH", trns[:6])
                if any(tuple(vals[i:i + 3]) == key for i in range(0, len(vals), 3)):
                    transparent = True
        prev = line
        if transparent:
            return True
    return False


def read_image(path):
    """Return an Image, or None if the file cannot be read."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    n = len(data)
    if data[:8] == b"\x89PNG\r\n\x1a\n" and n >= 33:
        w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", data[16:29])
        idat, trns, pos = [], None, 8
        while pos + 8 <= n:
            ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
            body = data[pos + 8:pos + 8 + ln]
            if typ == b"IDAT":
                idat.append(body)
            elif typ == b"tRNS":
                trns = body
            elif typ == b"IEND":
                break
            pos += 12 + ln
        if ctype in (4, 6) or trns is not None:
            alpha = _png_alpha(b"".join(idat), w, h, depth, ctype, interlace, trns) if idat else None
        else:
            alpha = False
        return Image("PNG", w, h, alpha, size_bytes=n)
    if data[:6] in (b"GIF87a", b"GIF89a") and n >= 10:
        w, h = struct.unpack("<HH", data[6:10])
        return Image("GIF", w, h, None, note="GIF transparency not decoded", size_bytes=n)
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and n >= 30:
        chunk = data[12:16]
        if chunk == b"VP8X":
            w = int.from_bytes(data[24:27], "little") + 1
            h = int.from_bytes(data[27:30], "little") + 1
            return Image("WEBP", w, h, bool(data[20] & 0x10), size_bytes=n)
        if chunk == b"VP8L":
            b = data[21:25]
            bits = int.from_bytes(b, "little")
            w, h = (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            return Image("WEBP", w, h, bool(bits & (1 << 28)), size_bytes=n)
        if chunk == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return Image("WEBP", w & 0x3FFF, h & 0x3FFF, False, size_bytes=n)
    if data[:2] == b"\xff\xd8":
        pos = 2
        while pos + 9 < n:
            if data[pos] != 0xFF:
                pos += 1
                continue
            marker = data[pos + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                pos += 2
                continue
            ln = struct.unpack(">H", data[pos + 2:pos + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[pos + 5:pos + 9])
                return Image("JPEG", w, h, False, size_bytes=n)
            pos += 2 + ln
        return Image("JPEG", note="JPEG header not readable", size_bytes=n)
    if data[:4] in (b"\x00\x00\x01\x00", b"\x00\x00\x02\x00") and n >= 6:
        count = struct.unpack("<H", data[4:6])[0]
        frames = []
        for i in range(count):
            e = data[6 + 16 * i:22 + 16 * i]
            if len(e) < 16:
                break
            frames.append((e[0] or 256, e[1] or 256))
        w = max((f[0] for f in frames), default=None)
        h = max((f[1] for f in frames), default=None)
        return Image("ICO", w, h, None, frames=frames, note="ICO transparency not decoded", size_bytes=n)
    if data[:2] == b"BM" and n >= 26:
        w, h = struct.unpack("<ii", data[18:26])
        return Image("BMP", abs(w), abs(h), None, size_bytes=n)
    head = data[:2048].lstrip()
    if head.startswith(b"<svg") or (head.startswith(b"<?xml") and b"<svg" in data[:4096]):
        m = re.search(rb"<svg\b[^>]*>", data[:8192], re.S)
        tag = m.group(0) if m else b""
        def attr(name):
            a = re.search(rb"\b" + name + rb"\s*=\s*[\"']\s*([0-9.]+)(px)?\s*[\"']", tag)
            return float(a.group(1)) if a else None
        w, h = attr(b"width"), attr(b"height")
        if w is None or h is None:
            vb = re.search(rb"viewBox\s*=\s*[\"']\s*[-0-9.]+[ ,]+[-0-9.]+[ ,]+([0-9.]+)[ ,]+([0-9.]+)", tag)
            if vb:
                w, h = float(vb.group(1)), float(vb.group(2))
        return Image("SVG", w, h, None, note="vector", size_bytes=n)
    return Image("unknown", note="not a recognised image format", size_bytes=n)


class Report:
    def __init__(self, root):
        self.root = root
        self.items = []  # (status, platform, path, message)

    def rel(self, p):
        try:
            return str(Path(p).relative_to(self.root)) or "."
        except ValueError:
            return str(p)

    def add(self, status, platform, path, message):
        self.items.append((status, platform, self.rel(path) if path is not None else "-", message))

    def passed(self, platform, path, message):
        self.add("passed", platform, path, message)

    def fix(self, platform, path, message):
        self.add("attention", platform, path, message)

    def unverified(self, platform, path, message):
        self.add("unverified", platform, path, message)


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        yield Path(dirpath), dirnames, sorted(filenames)


def check_dims(rep, platform, path, img, expected, label):
    """expected: a set of acceptable (w, h) or None."""
    if img.fmt == "SVG":
        rep.unverified(platform, path, f"{label}: SVG vector, pixel size not checked")
        return
    if img.width is None:
        rep.unverified(platform, path, f"{label}: could not read the image size ({img.note or img.fmt})")
        return
    if not img.square:
        rep.fix(platform, path, f"{label}: {img.dims()} is not square")
        return
    if expected and (img.width, img.height) not in expected:
        want = " or ".join(f"{w}x{h}" for w, h in sorted(expected))
        rep.fix(platform, path, f"{label}: is {img.dims()}, expected {want}")
        return
    rep.passed(platform, path, f"{label}: {img.dims()}")


def check_opaque(rep, platform, path, img, label):
    if img.alpha is True:
        rep.fix(platform, path, f"{label}: has transparent pixels, but it must be opaque")
    elif img.alpha is False:
        rep.passed(platform, path, f"{label}: opaque")
    else:
        rep.unverified(platform, path, f"{label}: transparency could not be checked ({img.note or img.fmt})")


def load_image(rep, platform, path, label):
    img = read_image(path)
    if img is None:
        rep.unverified(platform, path, f"{label}: file could not be read")
    elif img.fmt == "unknown":
        rep.fix(platform, path, f"{label}: not a recognised image file")
    return img


# ---------------------------------------------------------------- iOS

def parse_size(text):
    m = re.match(r"\s*([0-9.]+)\s*x\s*([0-9.]+)\s*$", str(text or ""))
    return (float(m.group(1)), float(m.group(2))) if m else None


def audit_ios(rep, root, appiconsets):
    for d in appiconsets:
        plat = "iOS"
        contents = d / "Contents.json"
        pngs = sorted(p for p in d.iterdir() if p.suffix.lower() in IMAGE_EXT)
        if not contents.is_file():
            rep.fix(plat, contents, "Contents.json is missing from the app icon set")
            entries = None
        else:
            try:
                entries = json.loads(contents.read_text(encoding="utf-8")).get("images", [])
            except (ValueError, OSError, AttributeError) as e:
                rep.fix(plat, contents, f"Contents.json cannot be parsed ({e.__class__.__name__})")
                entries = None
        named = set()
        if entries is not None:
            if not entries:
                rep.fix(plat, contents, "Contents.json lists no images")
            for e in entries:
                if not isinstance(e, dict):
                    continue
                slot = " ".join(x for x in (e.get("idiom"), e.get("size"), e.get("scale")) if x)
                fn = e.get("filename")
                if not fn:
                    rep.fix(plat, contents, f"slot {slot or '?'} has no image assigned")
                    continue
                named.add(fn)
                p = d / fn
                if not p.is_file():
                    rep.fix(plat, p, f"Contents.json points to {fn} ({slot}), but the file is missing")
                    continue
                img = load_image(rep, plat, p, fn)
                if img is None or img.fmt == "unknown":
                    continue
                if img.fmt != "PNG":
                    rep.fix(plat, p, f"{fn}: is {img.fmt}, iOS app icons must be PNG")
                size, scale = parse_size(e.get("size")), e.get("scale")
                expected = None
                if size:
                    if scale:
                        try:
                            s = float(str(scale).rstrip("x"))
                            expected = {(round(size[0] * s), round(size[1] * s))}
                        except ValueError:
                            pass
                    elif size == (1024.0, 1024.0):
                        expected = {(1024, 1024)}
                check_dims(rep, plat, p, img, expected, fn)
                check_opaque(rep, plat, p, img, fn)
            for p in pngs:
                if p.name not in named:
                    rep.unverified(plat, p, "image in the app icon set that Contents.json does not reference")
        else:
            for p in pngs:
                img = load_image(rep, plat, p, p.name)
                if img and img.fmt != "unknown":
                    check_dims(rep, plat, p, img, {(1024, 1024)} if len(pngs) == 1 else None, p.name)
                    check_opaque(rep, plat, p, img, p.name)


# ---------------------------------------------------------------- Android

def density_of(folder):
    for part in folder.split("-")[1:]:
        if part in DENSITY:
            return part
    return None


def resolve_android_ref(res_dir, ref):
    """Return (kind, [paths]) for @mipmap/x, @drawable/x; kind is 'color' for colours."""
    m = re.match(r"@(?:\*?)?(?:[\w.]+:)?(mipmap|drawable|color)/([\w.]+)$", ref or "")
    if not m:
        return None, []
    kind, name = m.groups()
    if kind == "color":
        return "color", []
    found = []
    for sub in sorted(res_dir.iterdir()):
        if sub.is_dir() and sub.name.split("-")[0] == kind:
            for f in sorted(sub.iterdir()):
                stem = f.name.split(".")[0]
                if stem == name:
                    found.append(f)
    return kind, found


def audit_android(rep, res_dirs):
    plat = "Android"
    for res in res_dirs:
        subs = sorted(p for p in res.iterdir() if p.is_dir() and p.name.split("-")[0] == "mipmap")
        adaptive_xml = []
        legacy_seen = {}
        for sub in subs:
            dens = density_of(sub.name)
            for f in sorted(sub.iterdir()):
                stem = f.name.split(".")[0]
                if f.suffix.lower() == ".xml" and stem.startswith("ic_launcher"):
                    adaptive_xml.append(f)
                    continue
                if stem in LEGACY_NAMES and dens:
                    legacy_seen.setdefault(stem, set()).add(dens)
                    img = load_image(rep, plat, f, f.name)
                    if img and img.fmt != "unknown":
                        px = DENSITY[dens][1]
                        check_dims(rep, plat, f, img, {(px, px)}, f"{sub.name}/{f.name}")
                elif stem in LAYER_NAMES and dens:
                    img = load_image(rep, plat, f, f.name)
                    if img and img.fmt != "unknown":
                        px = DENSITY[dens][2]
                        check_dims(rep, plat, f, img, {(px, px)}, f"{sub.name}/{f.name} (108 dp layer)")
        for stem, seen in sorted(legacy_seen.items()):
            missing = [d for d in ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi") if d not in seen]
            if missing:
                rep.fix(plat, res, f"{stem} has no bitmap in mipmap-" + ", mipmap-".join(missing))
        if not adaptive_xml and not legacy_seen:
            rep.fix(plat, res, "no ic_launcher icon found in the mipmap folders")
        for xml in adaptive_xml:
            try:
                tree = ElementTree.parse(xml).getroot()
            except (ElementTree.ParseError, OSError):
                rep.fix(plat, xml, "adaptive icon XML cannot be parsed")
                continue
            if tree.tag != "adaptive-icon":
                rep.unverified(plat, xml, f"root element is <{tree.tag}>, not <adaptive-icon>")
                continue
            for layer in ("background", "foreground", "monochrome"):
                el = tree.find(layer)
                if el is None:
                    if layer != "monochrome":
                        rep.fix(plat, xml, f"<{layer}> layer is missing")
                    continue
                ref = el.get(ANDROID_NS + "drawable")
                if not ref:
                    rep.fix(plat, xml, f"<{layer}> has no android:drawable")
                    continue
                if ref.startswith(("@android:color", "#")) or ref.startswith("?"):
                    rep.passed(plat, xml, f"<{layer}> uses {ref}")
                    continue
                kind, files = resolve_android_ref(res, ref)
                if kind == "color":
                    rep.passed(plat, xml, f"<{layer}> uses colour {ref}")
                elif kind is None:
                    rep.unverified(plat, xml, f"<{layer}> reference {ref} could not be resolved")
                elif not files:
                    rep.fix(plat, xml, f"<{layer}> points to {ref}, but no such file exists in res/")
                else:
                    rep.passed(plat, xml, f"<{layer}> -> {ref} ({len(files)} file{'s' if len(files) != 1 else ''})")
                    if layer == "monochrome":
                        pass
        # safe zone cannot be measured from pixels alone without knowing the artwork
        if adaptive_xml:
            rep.unverified(plat, adaptive_xml[0], "adaptive foreground safe zone (inner 66 of 108 dp) not checked; look at the layer")


def audit_play(rep, files):
    for p in files:
        img = load_image(rep, "Google Play", p, p.name)
        if img is None or img.fmt == "unknown":
            continue
        if img.fmt != "PNG":
            rep.fix("Google Play", p, f"is {img.fmt}, the Play listing icon must be a 32-bit PNG")
        check_dims(rep, "Google Play", p, img, {(512, 512)}, p.name)
        check_opaque(rep, "Google Play", p, img, p.name)
        if img.size_bytes > 1024 * 1024:
            rep.fix("Google Play", p, f"is {img.size_bytes // 1024} KB, over the 1024 KB limit")


# ---------------------------------------------------------------- web

class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.manifests = []

    def handle_starttag(self, tag, attrs):
        if tag != "link":
            return
        a = {k.lower(): (v or "") for k, v in attrs}
        rel = a.get("rel", "").lower().split()
        href = a.get("href", "").strip()
        if "manifest" in rel and href:
            self.manifests.append(href)
        if any(r in ("icon", "apple-touch-icon", "apple-touch-icon-precomposed", "shortcut") for r in rel) and href:
            kind = "apple-touch-icon" if any(r.startswith("apple-touch-icon") for r in rel) else "icon"
            self.links.append((kind, href, a.get("sizes", "")))


def web_roots(root, ref_dir):
    roots = [ref_dir]
    for name in ("public", "static", "web", "www"):
        if (root / name).is_dir():
            roots.append(root / name)
    roots.append(root)
    out = []
    for r in roots:
        if r not in out:
            out.append(r)
    return out


def resolve_web(root, ref_dir, href):
    """Return (path or None, status) where status is 'ok', 'missing', 'external' or 'dynamic'."""
    h = href.strip()
    if not h:
        return None, "missing"
    if re.match(r"^(https?:)?//", h) or h.startswith("data:"):
        return None, "external"
    if any(t in h for t in ("{{", "{%")) or "<%" in h or h.startswith(("$", "@")):
        return None, "dynamic"
    path = unquote(urlsplit(h).path)
    if not path:
        return None, "missing"
    if path.startswith("/"):
        cands = [r / path.lstrip("/") for r in web_roots(root, ref_dir)]
    else:
        cands = [ref_dir / path]
    for c in cands:
        if c.is_file():
            return c, "ok"
    return cands[0], "missing"


def parse_sizes(text):
    out = set()
    for tok in (text or "").lower().split():
        m = re.match(r"(\d+)x(\d+)$", tok)
        if m:
            out.add((int(m.group(1)), int(m.group(2))))
    return out


def check_web_icon(rep, path, declared, label, opaque_required, platform="Web"):
    img = load_image(rep, platform, path, label)
    if img is None or img.fmt == "unknown":
        return
    if img.fmt == "ICO":
        if declared and not (declared & set(img.frames or [])):
            want = " or ".join(f"{w}x{h}" for w, h in sorted(declared))
            rep.fix(platform, path, f"{label}: ICO holds {img.dims()}, declared {want}")
        else:
            rep.passed(platform, path, f"{label}: ICO holds {img.dims()}")
    else:
        check_dims(rep, platform, path, img, declared or None, label)
    if opaque_required:
        check_opaque(rep, platform, path, img, label)


def audit_manifest(rep, root, mf):
    plat = "Web"
    try:
        data = json.loads(mf.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        rep.fix(plat, mf, f"manifest cannot be parsed ({e.__class__.__name__})")
        return
    icons = data.get("icons") if isinstance(data, dict) else None
    if not icons:
        rep.fix(plat, mf, "manifest has no icons")
        return
    have = set()
    for ic in icons:
        if not isinstance(ic, dict) or not ic.get("src"):
            rep.fix(plat, mf, "a manifest icon entry has no src")
            continue
        src = str(ic["src"])
        purpose = str(ic.get("purpose", "any")).lower().split()
        declared = parse_sizes(ic.get("sizes", ""))
        p, status = resolve_web(root, mf.parent, src)
        label = f"manifest icon {src}"
        if status == "external":
            rep.unverified(plat, mf, f"{label}: external URL, not checked")
            continue
        if status == "dynamic":
            rep.unverified(plat, mf, f"{label}: built at build time, not checked")
            continue
        if status == "missing":
            rep.fix(plat, p, f"{label} is listed in {rep.rel(mf)}, but the file is missing")
            continue
        check_web_icon(rep, p, declared, label, opaque_required="maskable" in purpose)
        if "maskable" in purpose:
            rep.unverified(plat, p, f"{label}: maskable safe zone (centre circle of 80%) not checked; look at it")
            if "any" in purpose:
                rep.fix(plat, mf, f"{label}: purpose is 'any maskable'; give the maskable icon its own entry")
        img = read_image(p)
        if img and img.width and "any" in purpose:
            have.add(img.width if img.square else None)
    for need in (192, 512):
        if need not in have and not any(
            isinstance(ic, dict) and (need, need) in parse_sizes(ic.get("sizes", "")) for ic in icons
        ):
            rep.unverified(plat, mf, f"no {need}x{need} 'any' icon in the manifest (recommended, not required)")


def audit_html(rep, root, html, linked_manifests):
    plat = "Web"
    parser = LinkParser()
    try:
        parser.feed(html.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        rep.unverified(plat, html, "HTML could not be parsed")
        return
    for kind, href, sizes in parser.links:
        p, status = resolve_web(root, html.parent, href)
        label = f"<{kind}> {href}"
        if status == "external":
            rep.unverified(plat, html, f"{label}: external URL, not checked")
        elif status == "dynamic":
            rep.unverified(plat, html, f"{label}: built at build time, not checked")
        elif status == "missing":
            rep.fix(plat, p, f"{label} in {rep.rel(html)} points to a missing file")
        else:
            declared = parse_sizes(sizes)
            if kind == "apple-touch-icon" and not declared:
                declared = set()  # any square size is fine; 180 recommended
            check_web_icon(rep, p, declared, label, opaque_required=(kind == "apple-touch-icon"))
    for href in parser.manifests:
        p, status = resolve_web(root, html.parent, href)
        if status == "missing":
            rep.fix(plat, p, f"<link rel=manifest> {href} in {rep.rel(html)} points to a missing file")
        elif status == "ok":
            linked_manifests.add(p.resolve())


# ---------------------------------------------------------------- Expo

def audit_expo(rep, root, cfg):
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        rep.unverified("Expo", cfg, "Expo config cannot be parsed")
        return
    expo = data.get("expo", data) if isinstance(data, dict) else {}
    if not isinstance(expo, dict):
        return
    refs = []
    if isinstance(expo.get("icon"), str):
        refs.append(("icon", expo["icon"], {(1024, 1024)}, True, "iOS"))
    ios = expo.get("ios") if isinstance(expo.get("ios"), dict) else {}
    if isinstance(ios.get("icon"), str):
        refs.append(("ios.icon", ios["icon"], {(1024, 1024)}, True, "iOS"))
    ad = expo.get("android") if isinstance(expo.get("android"), dict) else {}
    ai = ad.get("adaptiveIcon") if isinstance(ad.get("adaptiveIcon"), dict) else {}
    for k in ("foregroundImage", "backgroundImage", "monochromeImage"):
        if isinstance(ai.get(k), str):
            refs.append((f"android.adaptiveIcon.{k}", ai[k], set(), False, "Android"))
    web = expo.get("web") if isinstance(expo.get("web"), dict) else {}
    if isinstance(web.get("favicon"), str):
        refs.append(("web.favicon", web["favicon"], set(), False, "Web"))
    for key, val, expected, opaque, plat in refs:
        p = (cfg.parent / val).resolve() if not val.startswith("/") else Path(val)
        if re.match(r"^https?://", val):
            rep.unverified(plat, cfg, f"{key}: external URL, not checked")
            continue
        if not p.is_file():
            rep.fix(plat, p, f"{key} in {rep.rel(cfg)} points to {val}, but the file is missing")
            continue
        img = load_image(rep, plat, p, key)
        if img is None or img.fmt == "unknown":
            continue
        check_dims(rep, plat, p, img, expected or None, f"{key} ({p.name})")
        if opaque:
            check_opaque(rep, plat, p, img, f"{key} ({p.name})")


# ---------------------------------------------------------------- main

def audit(root):
    rep = Report(root)
    appiconsets, res_dirs, manifests, htmls, expos, plays = [], [], [], [], [], []
    android_roots = set()
    for dirpath, dirnames, filenames in walk(root):
        if dirpath.name.endswith(".appiconset") and dirpath.name.lower().startswith("appicon"):
            appiconsets.append(dirpath)
        if dirpath.name == "res" and any(d.split("-")[0] == "mipmap" for d in dirnames):
            res_dirs.append(dirpath)
        for fn in filenames:
            p = dirpath / fn
            low = fn.lower()
            if low == "manifest.json" or low.endswith(".webmanifest") or low in ("manifest.webmanifest",):
                if low == "manifest.json":
                    try:
                        j = json.loads(p.read_text(encoding="utf-8"))
                    except Exception:
                        j = None
                    if not (isinstance(j, dict) and ("icons" in j or "start_url" in j or "display" in j)):
                        continue
                manifests.append(p)
            elif low.endswith((".html", ".htm")) and "node_modules" not in p.parts:
                htmls.append(p)
            elif low in ("app.json", "app.config.json"):
                expos.append(p)
            elif low in ("play-store-icon.png", "ic_launcher-web.png", "playstore-icon.png", "play_store_512.png"):
                plays.append(p)
    linked = set()
    found = []
    if appiconsets:
        found.append("iOS")
        audit_ios(rep, root, appiconsets)
    if res_dirs:
        found.append("Android")
        audit_android(rep, res_dirs)
    if plays:
        found.append("Google Play")
        audit_play(rep, plays)
    for h in htmls:
        audit_html(rep, root, h, linked)
    if manifests or linked:
        found.append("Web")
        for mf in manifests:
            audit_manifest(rep, root, mf)
    elif htmls and any(s[1] == "Web" for s in rep.items):
        found.append("Web")
    for cfg in expos:
        found.append("Expo")
        audit_expo(rep, root, cfg)
    return rep, found


def main(argv):
    args = [a for a in argv if a != "--json"]
    as_json = "--json" in argv
    if len(args) > 1 or (args and args[0] in ("-h", "--help")):
        print(__doc__.strip())
        return 0 if args and args[0] in ("-h", "--help") else 2
    root = Path(args[0] if args else ".").resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 2
    rep, found = audit(root)
    groups = {k: [i for i in rep.items if i[0] == k] for k in ("attention", "passed", "unverified")}
    if as_json:
        print(json.dumps({
            "project": str(root), "platforms": found,
            **{k: [{"platform": p, "path": pa, "message": m} for _, p, pa, m in v] for k, v in groups.items()},
        }, indent=2))
    else:
        print(f"Icon audit of {root} (read-only: no files were changed)")
        print("Platforms found: " + (", ".join(dict.fromkeys(found)) or "none"))
        if not found:
            print("No iOS app icon set, Android mipmap folders, web manifest or Expo config found.")
        for key, title in (("attention", "Needs attention"), ("passed", "Passed"), ("unverified", "Could not be verified")):
            print(f"\n{title} ({len(groups[key])}):")
            for _, p, pa, m in groups[key]:
                print(f"  - [{p}] {pa}: {m}")
            if not groups[key]:
                print("  - none")
    return 1 if groups["attention"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
