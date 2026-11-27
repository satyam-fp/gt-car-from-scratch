# Turns a photographed sky (an equirectangular .hdr from Poly Haven) into
# the six faces of a cube the game draws as its sky and lights the scene
# from (V1), and says where the sun is in it.
#
#   Blender --background --python games/racing/tools/sky.py -- <in.hdr> <out.png> <size> <turn degrees>
#
# The faces are stacked top to bottom in Bevy's order (+x, -x, +y, -y, +z,
# -z), each <size> pixels square, as an 8-bit picture: the sky's light
# scaled so that the brightest cloud is near white, the sun clipped (the
# game has a sun of its own, placed where this says the photograph's is).
# <turn> turns the sky about the vertical so that its sun stands where the
# circuit wants it. It prints the scale and the sun's direction as JSON on
# a line beginning "sky ".

import json
import math
import sys

import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
source, out, size, turn = args[0], args[1], int(args[2]), math.radians(float(args[3]))

image = bpy.data.images.load(source)
w, h = image.size
pixels = np.empty(w * h * 4, dtype=np.float32)
image.pixels.foreach_get(pixels)
# Blender's rows run bottom to top.
sky = pixels.reshape(h, w, 4)[::-1, :, :3].copy()

# A direction (Bevy: y up, -z ahead) from a place in the photograph, and
# back. u runs round from behind, v from the top down.
def to_photo(d):
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    # Turned about the vertical by `turn`.
    c, s = math.cos(turn), math.sin(turn)
    x, z = c * x + s * z, -s * x + c * z
    u = 0.5 + np.arctan2(x, -z) / (2 * math.pi)
    v = 0.5 - np.arcsin(np.clip(y, -1, 1)) / math.pi
    return u, v


def sample(u, v):
    # Bilinear, wrapping round in u.
    fx = (u % 1.0) * w - 0.5
    fy = np.clip(v * h - 0.5, 0, h - 1)
    x0 = np.floor(fx).astype(int)
    y0 = np.floor(fy).astype(int)
    tx, ty = (fx - x0)[..., None], (fy - y0)[..., None]
    x0 %= w
    x1 = (x0 + 1) % w
    y1 = np.minimum(y0 + 1, h - 1)
    return ((sky[y0, x0] * (1 - tx) + sky[y0, x1] * tx) * (1 - ty)
            + (sky[y1, x0] * (1 - tx) + sky[y1, x1] * tx) * ty)


# The sun: the middle of the brightest pixels.
lum = sky @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
peak = lum.max()
ys, xs = np.nonzero(lum > peak * 0.5)
weights = lum[ys, xs]
su = (xs + 0.5) @ weights / weights.sum() / w
sv = (ys + 0.5) @ weights / weights.sum() / h
elevation = (0.5 - sv) * math.pi
azimuth = (su - 0.5) * 2 * math.pi
# Back to a direction in the game's frame (undo the turn).
x, z = math.sin(azimuth), -math.cos(azimuth)
c, s = math.cos(-turn), math.sin(-turn)
x, z = c * x + s * z, -s * x + c * z
sun = [x * math.cos(elevation), math.sin(elevation), z * math.cos(elevation)]
sun_colour = sky[ys, xs].mean(axis=0)

# The scale: the brightest of the sky away from the sun near 0.95.
upper = lum[: h // 2]
near_sun = np.zeros_like(upper, dtype=bool)
gy, gx = np.mgrid[0: h // 2, 0:w]
du = np.minimum(abs(gx / w - su), 1 - abs(gx / w - su))
near_sun = (du ** 2 + (gy / h - sv) ** 2) < 0.06 ** 2
bright = np.percentile(upper[~near_sun], 99.7)
scale = 0.95 / bright

# The haze below the horizon: the horizon's colour all round, a little dark.
haze = sky[h // 2 - 2].mean(axis=0) * scale * 0.8

faces = []
a = (np.arange(size) + 0.5) / size * 2 - 1
sc, tc = np.meshgrid(a, a)
one = np.ones_like(sc)
# Standard cube faces: (direction for face u, v), v down the picture.
for face in range(6):
    if face == 0:
        d = np.stack([one, -tc, -sc], -1)
    elif face == 1:
        d = np.stack([-one, -tc, sc], -1)
    elif face == 2:
        d = np.stack([sc, one, tc], -1)
    elif face == 3:
        d = np.stack([sc, -one, -tc], -1)
    elif face == 4:
        d = np.stack([sc, -tc, one], -1)
    else:
        d = np.stack([-sc, -tc, -one], -1)
    d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    u, v = to_photo(d)
    colour = sample(u, v) * scale
    # Below the horizon the photograph has nothing: a haze the colour of
    # the horizon, which the land hides anyway.
    below = (d[..., 1] < 0)[..., None]
    colour = np.where(below, haze, colour)
    faces.append(colour)

strip = np.clip(np.concatenate(faces, 0), 0, 1)
srgb = np.where(strip <= 0.0031308, strip * 12.92, 1.055 * strip ** (1 / 2.4) - 0.055)
rgba = np.concatenate([srgb, np.ones(srgb.shape[:2] + (1,))], -1)
picture = bpy.data.images.new("sky", size, size * 6, alpha=False, float_buffer=False)
picture.pixels.foreach_set(rgba[::-1].astype(np.float32).ravel())
picture.filepath_raw = out
picture.file_format = "PNG"
picture.save()
print("sky " + json.dumps({
    "scale": float(scale),
    "sun": [round(v, 4) for v in sun],
    "elevation_degrees": round(math.degrees(elevation), 2),
    "sun_colour": [round(float(v), 4) for v in sun_colour / max(sun_colour)],
    "peak": float(peak),
}))
