#!/usr/bin/env python3
"""The game's pictures in the form a desktop GPU reads as they are (V14).

    python3 games/racing/tools/compress.py [--force] [--only <part of a path>]

A PNG or JPEG is decoded by the page to four bytes a pixel and handed to
the GPU so, with its smaller sizes made in the page: 709 MB of the GPU
process and, while they wait, most of the program's heap. A picture in
BC7 or BC5 blocks is one byte a pixel on the GPU, is never decoded, and
comes with its smaller sizes made.

What is written, under `app/assets/bc/`, beside what it is made from
(which stays: the page uses it where the adapter has no BC):

    bc/<folder>/<name>.ktx2     for a picture <folder>/<name>.jpg or .png
    bc/<folder>/<name>.glb      for a model: the same file with each of
                                its pictures in that form inside it
    bc/list.txt                 what has a twin, a line each

Each picture is a KTX2 file of BC blocks with every smaller size,
Zstandard over it (Bevy reads that with its `ktx2` and `zstd_rust`
features, both plain Rust, so the WebAssembly build needs nothing else):

    colour (sRGB, with or without alpha)   BC7, read as sRGB
    normals (tangent space)                BC5: x and y; z is found from
                                           them where it is read
    other data                             BC7, read as it is

Why BC: it is the one family every desktop adapter has (Windows and
Linux by Direct3D 12 and Vulkan, a Mac by Metal on Apple's and Intel's
GPUs); the page asks the adapter (`texture-compression-bc`) and reads
the PNG or JPEG where it has none (a phone, a software adapter). Why
not UASTC or ETC1S, which one file could serve to any adapter: Bevy
turns those into blocks with a C++ library that is not built for
`wasm32-unknown-unknown`.

Made with KTX-Software's `ktx` (`tools/kit.sh ktx`): `ktx create
--encode uastc` then `ktx transcode --target bc7|bc5 --zstd 19`; it has
no BC7 encoder of its own, and UASTC is made to turn into BC7 block for
block.

The smaller sizes are made here, as `app/src/mips.rs` makes them in the
page (averaged as light is; a cut-out keeps as much of it solid at every
size), so a twin draws as its picture did; and a picture is written no
larger than the page keeps it (`mips.rs`'s rule: 2,048; inside a model
1,024; a livery 2,048 for the car followed and 1,024 for the others).

Needs numpy (Blender's Python has it: the script starts itself again
under that one if the system's has none) and ffmpeg (to decode).
"""
import json
import os
import struct
import subprocess
import sys
import tempfile
import zlib

try:
    import numpy as np
except ImportError:
    other = "/Applications/Blender.app/Contents/Resources/5.1/python/bin/python3.13"
    if os.path.exists(other) and sys.executable != other:
        os.execv(other, [other, "-I", os.path.abspath(__file__), *sys.argv[1:]])
    raise SystemExit("compress: needs numpy (Blender's Python has it)")

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ASSETS = os.path.join(os.path.dirname(HERE), "app", "assets")
KIT = os.path.join(TOP, "tools", "kit.sh")
# The most across each picture inside a model is ever drawn, by
# `tools/drawnsize.py --write` (V19): {model: {image index: pixels}}.
DRAWN_FILE = os.path.join(HERE, "drawn.json")
DRAWN = json.load(open(DRAWN_FILE)) if os.path.exists(DRAWN_FILE) else {}


def about(b):
    """Width, height and whether it is grey, of a PNG's or JPEG's bytes."""
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", b[16:24])
        return w, h, b[25] in (0, 4)
    i = 2
    while i < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h, b[i + 9] == 1
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return 0, 0, False


def kind_of(rel):
    """For a picture of its own: colour, normal or data; and the most
    pixels across it is kept at."""
    name = os.path.basename(rel).lower()
    if rel.startswith("ground/"):
        # The second and third photographs a ground material mixes over its
        # first (`app/src/dress.rs`, `ground_material`): patches of rough
        # grass, of coarse pebbles and of sand, seen from 3 m and more
        # beside the road, at 512 (2026-11-22: 7 MB of 1,024s fetched before
        # the title, a quarter of it so). Not `brown_mud_dry`, though a
        # patch of the grass: it is the first photograph of the worn band
        # at the first stretch's edge (`lawn`), under the grid's wheels.
        if name.startswith(("grass_ground_", "dry_river_pebbles_", "gravelly_sand_")):
            return ("normal" if "_nor_gl" in name else "colour"), 512
        if "_nor_gl" in name or "_normalgl" in name:
            return "normal", 2048
        if "_rough" in name:
            return None, 0   # fetched for the study of the road; the page never loads it
        return "colour", 2048
    if rel.startswith("gt/livery_"):
        return "colour", 2048 if "livery_red" in name else 1024
    if rel.startswith("smoke/smoke_"):
        return "colour", 2048
    # The exhaust flame's film (`app/src/flame.rs`): how hot each place of a
    # jet is, read as it is.
    if rel == "smoke/flame_jet.png":
        return "data", 2048
    # The grown trees (`app/src/trees.rs`): one leaf picture and one bark
    # for all, and the far sheet with its second picture (normal, thinness).
    if rel in ("trees/leaves.png", "trees/far.png"):
        return "colour", 1 << 20
    if rel == "trees/bark.jpg":
        return "colour", 1024
    if rel == "trees/far_n.png":
        return "data", 1 << 20
    if rel == "woods/woods.png":
        return "colour", 1 << 20
    if rel == "woods/woods_normal.png":
        return "data", 1 << 20
    return None, 0


def model(rel):
    """Whether a model's pictures are compressed, and the most across."""
    if rel.startswith(("haven/", "props/", "kit/")):
        return 1024
    if rel == "gt/gtcar.glb":
        return 2048
    return 0


def run(*args):
    done = subprocess.run(list(args), capture_output=True)
    if done.returncode != 0:
        raise SystemExit(f"compress: {' '.join(args[:6])} ...\n{done.stdout.decode()}{done.stderr.decode()}")
    return done.stdout


def decode(data, w, h):
    """A PNG's or JPEG's bytes as rows of RGBA."""
    with tempfile.NamedTemporaryFile(suffix=".img") as f:
        f.write(data)
        f.flush()
        raw = run("ffmpeg", "-hide_banner", "-loglevel", "error", "-i", f.name, "-f", "rawvideo", "-pix_fmt", "rgba", "-")
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4)


def levels_of(first, colour):
    """Every size of a picture, as `mips.rs::with_levels` makes them."""
    v = np.arange(256) / 255.0
    if colour:
        light = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
        k = np.arange(4096) / 4095.0
        back = np.where(k <= 0.0031308, k * 12.92, 1.055 * k ** (1 / 2.4) - 0.055)
    else:
        light = v
        back = np.arange(4096) / 4095.0
    to_light = np.floor(light * 65535.0 + 0.5).astype(np.uint32)
    back = np.clip(np.floor(back * 255.0 + 0.5), 0, 255).astype(np.uint8)
    alpha = first[..., 3]
    texels = alpha.size
    cut_out = int((alpha < 26).sum()) * 20 > texels and int((alpha > 229).sum()) * 20 > texels
    covered = float((alpha >= 128).sum()) / texels
    out = [first]
    now = first
    h, w = now.shape[:2]
    while w > 1 or h > 1:
        nw, nh = max(w // 2, 1), max(h // 2, 1)
        xs = [np.minimum(2 * np.arange(nw) + d, w - 1) for d in (0, 1)]
        ys = [np.minimum(2 * np.arange(nh) + d, h - 1) for d in (0, 1)]
        total = np.zeros((nh, nw, 3), np.uint32)
        weight = np.zeros((nh, nw), np.uint32)
        alphas = np.zeros((nh, nw), np.uint32)
        for y in ys:
            for x in xs:
                part = now[y][:, x]
                a = part[..., 3].astype(np.uint32)
                wgt = a + 1 if cut_out else np.ones_like(a)
                total += to_light[part[..., :3]] * wgt[..., None]
                weight += wgt
                alphas += a
        rgb = back[(total // weight[..., None]) * 4095 // 65535]
        alphas = alphas * 64 // 4
        scale = 1.0
        if cut_out:
            lo, hi = 0.25, 8.0
            for _ in range(14):
                mid = (lo * hi) ** 0.5
                if float((alphas * mid >= 128.0 * 64.0).sum()) / alphas.size < covered:
                    lo = mid
                else:
                    hi = mid
            scale = hi
        a = np.clip(np.floor(alphas * scale / 64.0 + 0.5), 0, 255).astype(np.uint8)
        now = np.dstack([rgb, a])
        out.append(now)
        w, h = nw, nh
    return out


def png(rows):
    """RGBA rows as a PNG's bytes."""
    h, w = rows.shape[:2]
    raw = np.zeros((h, w * 4 + 1), np.uint8)
    raw[:, 1:] = rows.reshape(h, w * 4)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw.tobytes(), 1)) + chunk(b"IEND", b""))


def compressed(data, kind, most):
    """A picture's bytes as a KTX2 file's, or nothing if it is left as it is."""
    w, h, grey = about(data)
    if not w or grey:
        return None          # Bevy reads a grey picture as one channel: left alone
    sizes = levels_of(decode(data, w, h), kind == "colour")
    while max(sizes[0].shape[:2]) > most and len(sizes) > 1:
        sizes.pop(0)
    h, w = sizes[0].shape[:2]
    if w % 4 or h % 4:
        return None          # BC blocks are four by four
    form, target = {
        "colour": (["--format", "R8G8B8A8_SRGB", "--assign-tf", "srgb", "--assign-primaries", "bt709"], "bc7"),
        # x in red and y in alpha: where `ktx transcode --target bc5` takes its
        # two channels from (given two channels alone it took red and a
        # constant alpha: every normal leaned fully one way).
        "normal": (["--format", "R8G8B8A8_UNORM", "--assign-tf", "linear", "--assign-primaries", "none", "--input-swizzle", "rrrg"], "bc5"),
        "data": (["--format", "R8G8B8A8_UNORM", "--assign-tf", "linear", "--assign-primaries", "none"], "bc7"),
    }[kind]
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for i, rows in enumerate(sizes):
            files.append(os.path.join(tmp, f"{i}.png"))
            open(files[-1], "wb").write(png(rows))
        run(KIT, "ktx", "create", *form, "--encode", "uastc", "--uastc-quality", "3", "--levels", str(len(files)), *files, os.path.join(tmp, "u.ktx2"))
        run(KIT, "ktx", "transcode", "--target", target, "--zstd", "19", os.path.join(tmp, "u.ktx2"), os.path.join(tmp, "b.ktx2"))
        return open(os.path.join(tmp, "b.ktx2"), "rb").read()


def roles(doc):
    """What each picture of a model is read as, by the materials that use it."""
    said = {}

    def use(texture, kind):
        if texture is None or "index" not in texture:
            return
        image = doc["textures"][texture["index"]].get("source")
        if image is not None:
            said.setdefault(image, set()).add(kind)

    colour_in_extensions = ("specularColorTexture", "sheenColorTexture", "diffuseTransmissionColorTexture")
    for m in doc.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        use(pbr.get("baseColorTexture"), "colour")
        use(pbr.get("metallicRoughnessTexture"), "data")
        use(m.get("normalTexture"), "normal")
        use(m.get("occlusionTexture"), "data")
        use(m.get("emissiveTexture"), "colour")
        for ext in m.get("extensions", {}).values():
            if isinstance(ext, dict):
                for key, value in ext.items():
                    if isinstance(value, dict) and "index" in value:
                        use(value, "colour" if key in colour_in_extensions else "data")
    return said


def model_twin(source, out, most, rel):
    """A model with each picture inside it compressed. How many were."""
    data = open(source, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    blob = data[20 + n + 8:]
    used = roles(doc)
    new = {}
    for i, image in enumerate(doc.get("images", [])):
        kinds = used.get(i, set())
        if "bufferView" not in image or len(kinds) != 1:
            continue
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        # The livery inside the car's file is never drawn (each car's own
        # replaces it): kept small.
        cap = 64 if rel == "gt/gtcar.glb" and image.get("name", "").startswith("livery") else most
        # No larger than it is ever drawn (`drawnsize.py`, V19).
        cap = min(cap, DRAWN.get(rel, {}).get(str(i), cap))
        made = compressed(blob[start:start + view["byteLength"]], next(iter(kinds)), cap)
        if made:
            new[image["bufferView"]] = made
            image["mimeType"] = "image/ktx2"
    if not new:
        return 0
    parts, at = [], 0
    for i, view in enumerate(doc["bufferViews"]):
        start = view.get("byteOffset", 0)
        piece = new.get(i, blob[start:start + view["byteLength"]])
        view["byteOffset"], view["byteLength"] = at, len(piece)
        piece += b"\0" * (-len(piece) % 4)
        parts.append(piece)
        at += len(piece)
    doc["buffers"][0]["byteLength"] = at
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    body = b"".join(parts)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out + ".part", "wb") as f:
        f.write(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(text) + 8 + len(body)))
        f.write(struct.pack("<I", len(text)) + b"JSON" + text)
        f.write(struct.pack("<I", len(body)) + b"BIN\0" + body)
    os.replace(out + ".part", out)
    return len(new)


def main():
    force = "--force" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    listed = []
    before = after = 0
    for folder, _, files in sorted(os.walk(ASSETS)):
        if os.path.relpath(folder, ASSETS).split(os.sep)[0] == "bc":
            continue
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(folder, f), ASSETS)
            source = os.path.join(ASSETS, rel)
            if f.endswith(".glb") and model(rel):
                out = os.path.join(ASSETS, "bc", rel)
            elif f.endswith((".jpg", ".png")) and kind_of(rel)[0]:
                out = os.path.join(ASSETS, "bc", os.path.splitext(rel)[0] + ".ktx2")
            else:
                continue
            fresh = os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(source)
            if rel in DRAWN and fresh:
                fresh = os.path.getmtime(out) >= os.path.getmtime(DRAWN_FILE)
            if only in rel and (force or not fresh):
                if f.endswith(".glb"):
                    count = model_twin(source, out, model(rel), rel)
                    said = f"{count} pictures inside"
                    if not count and os.path.exists(out):
                        os.remove(out)
                else:
                    kind, most = kind_of(rel)
                    made = compressed(open(source, "rb").read(), kind, most)
                    said = kind
                    if made:
                        os.makedirs(os.path.dirname(out), exist_ok=True)
                        open(out + ".part", "wb").write(made)
                        os.replace(out + ".part", out)
                if os.path.exists(out):
                    print(f"compress: {rel} ({said}) {os.path.getsize(source) // 1024} KB -> {os.path.getsize(out) // 1024} KB", flush=True)
                else:
                    print(f"compress: {rel} left as it is", flush=True)
            if os.path.exists(out):
                listed.append(rel)
                before += os.path.getsize(source)
                after += os.path.getsize(out)
    os.makedirs(os.path.join(ASSETS, "bc"), exist_ok=True)
    with open(os.path.join(ASSETS, "bc", "list.txt"), "w") as f:
        f.write("".join(line + "\n" for line in sorted(listed)))
    print(f"compress: {len(listed)} listed in bc/list.txt; to fetch {before / 1e6:.1f} MB as they were, {after / 1e6:.1f} MB compressed")


main()
