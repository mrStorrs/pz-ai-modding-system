"""Finite E-facing Ro-Miku wall lantern with its attached printed shop sign."""

import math
import random

import numpy as np
from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAME = "robin_light_44"
PREFIX = "estate_robin_light44_"
K = 78.383666
WALL_X = -0.5


def _source_canvas(source_art):
    values, image = source_art[NAME]
    canvas = Image.new("RGBA", (int(values[6]), int(values[7])), (30, 34, 38, 0))
    canvas.alpha_composite(image, (int(values[4]), int(values[5])))
    return canvas


def _sample_material(
    images, key, source, region, predicate, fallback, gain=1.0, size=24
):
    material = PREFIX + key
    if material in images:
        return material
    pixels = np.asarray(source.crop(region).convert("RGBA"), dtype=np.uint8)
    rgb, alpha = pixels[:, :, :3].astype(np.int16), pixels[:, :, 3]
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    mask = (alpha >= 128) & predicate(r, g, b)
    base = (
        np.median(rgb[mask], axis=0).astype(float)
        if np.any(mask)
        else np.asarray(fallback, dtype=float)
    )
    base = np.clip(base * gain, 0, 255)
    result = Image.new("RGBA", (size, size))
    rng = random.Random(PREFIX + key)
    for y in range(size):
        for x in range(size):
            grain = rng.randrange(-3, 4)
            result.putpixel(
                (x, y),
                tuple(int(np.clip(channel + grain, 0, 255)) for channel in base)
                + (255,),
            )
    images[material] = result
    return material


def _palette(images, source):
    return {
        "wood": _sample_material(
            images,
            "wood",
            source,
            (22, 48, 52, 103),
            lambda r, g, b: (r > 35) & (r < 180) & (r > g * 1.12) & (g > b * 1.10),
            (95, 61, 38),
            1.32,
        ),
        "darkwood": _sample_material(
            images,
            "darkwood",
            source,
            (25, 60, 29, 102),
            lambda r, g, b: (r < 105) & (g < 82) & (b < 65),
            (62, 43, 31),
            1.30,
        ),
        "glass": _sample_material(
            images,
            "glass",
            source,
            (29, 64, 49, 97),
            lambda r, g, b: (r > 135) & (g > 135) & (b > 135),
            (191, 193, 190),
            1.10,
        ),
        "sign": PREFIX + "sign_art",
        "metal": _sample_material(
            images,
            "metal",
            source,
            (12, 99, 56, 143),
            lambda r, g, b: (r < 90) & (g < 105) & (b < 115),
            (41, 45, 44),
            1.15,
        ),
        "cyan": _sample_material(
            images,
            "cyan",
            source,
            (12, 99, 56, 143),
            lambda r, g, b: (g > r * 1.25) & (b > r * 1.20) & (g > 90),
            (93, 160, 154),
            1.15,
        ),
    }


def _face(mesh, points, material, expected, uv=None):
    points = [tuple(p) for p in points]
    a, b, c = (np.asarray(p, dtype=float) for p in points[:3])
    normal = np.cross(b - a, c - a)
    if np.dot(normal, np.asarray(expected, dtype=float)) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    if uv is None:
        normal = np.asarray(expected, dtype=float)
        axes = [i for i in range(3) if i != int(np.argmax(np.abs(normal)))]
        lo = [min(p[i] for p in points) for i in axes]
        hi = [max(p[i] for p in points) for i in axes]
        uv = [
            tuple(
                0.5 if hi[j] - lo[j] < 1e-9 else (p[axes[j]] - lo[j]) / (hi[j] - lo[j])
                for j in range(2)
            )
            for p in points
        ]
    mesh.face(points, material, uv)


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    _face(mesh, [a, d, c, b], material, (0, 0, -1))
    _face(mesh, [e, f, g, h], material, (0, 0, 1))
    _face(mesh, [a, b, f, e], material, (0, -1, 0))
    _face(mesh, [d, h, g, c], material, (0, 1, 0))
    _face(mesh, [a, e, h, d], material, (-1, 0, 0))
    _face(mesh, [b, c, g, f], material, (1, 0, 0))


def _wallplate(mesh, bounds, finish, print_uv):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    _face(mesh, [a, d, c, b], finish, (0, 0, -1))
    _face(mesh, [e, f, g, h], finish, (0, 0, 1))
    _face(mesh, [a, b, f, e], finish, (0, -1, 0))
    _face(mesh, [d, h, g, c], finish, (0, 1, 0))
    _face(mesh, [a, e, h, d], finish, (-1, 0, 0))
    front = [b, c, g, f]
    uv = []
    for x, y, z in front:
        u = 64.0 + 64.0 * (x - y)
        v = 224.0 + 32.0 * (x + y) - K * z
        uv.append((u / 128.0, v / 256.0))
    _face(mesh, front, print_uv, (1, 0, 0), uv)


def _loft_box(mesh, lower, upper, material):
    x0, x1, y0, y1, z0 = lower
    a0, a1, b0, b1, z1 = upper
    bottom = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    top = [(a0, b0, z1), (a1, b0, z1), (a1, b1, z1), (a0, b1, z1)]
    _face(mesh, bottom[::-1], material, (0, 0, -1))
    _face(mesh, top, material, (0, 0, 1))
    for i in range(4):
        j = (i + 1) % 4
        p, q, r, s = bottom[i], bottom[j], top[j], top[i]
        mesh.face([p, q, r, s], material)


def _cylinder(mesh, start, end, radius, material, sides=8):
    a, b = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    axis = b - a
    length = np.linalg.norm(axis)
    if length < 1e-8:
        return
    axis /= length
    ref = (
        np.asarray((0.0, 1.0, 0.0))
        if abs(axis[1]) < 0.85
        else np.asarray((1.0, 0.0, 0.0))
    )
    u = np.cross(axis, ref)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    ring_a = [
        tuple(
            a
            + radius
            * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        )
        for i in range(sides)
    ]
    ring_b = [
        tuple(
            b
            + radius
            * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        )
        for i in range(sides)
    ]
    _face(mesh, ring_a[::-1], material, -axis)
    _face(mesh, ring_b, material, axis)
    for i in range(sides):
        j = (i + 1) % sides
        n = u * math.cos((i + 0.5) * math.tau / sides) + v * math.sin(
            (i + 0.5) * math.tau / sides
        )
        _face(mesh, [ring_a[i], ring_a[j], ring_b[j], ring_b[i]], material, n)


def _wall_point(u, v, x):
    y = x - (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return (x, y, z)


def _surface_uv(u, v):
    return (u / 128.0, v / 256.0)


def _sign(mesh, source, material, backing):
    x_front = -0.48
    x_back = WALL_X
    front_uv = [(14, 121), (54, 101), (54, 122), (14, 141)]
    front = [_wall_point(u, v, x_front) for u, v in front_uv]
    back = [(x_back, p[1], p[2]) for p in front]
    _face(mesh, front, material, (1, 0, 0), [_surface_uv(u, v) for u, v in front_uv])
    _face(mesh, back[::-1], backing, (-1, 0, 0))
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([front[j], front[i], back[i], back[j]], backing)


def _lantern(mesh, mats, source):
    x0, x1, y0, y1 = -0.43, -0.32, -0.06, 0.10
    # The wood backplate and short arm share the wall contact at x=-0.5.
    _wallplate(
        mesh, (WALL_X, -0.48, 0.06, 0.13, 1.42, 1.98), mats["wood"], mats["sign"]
    )
    _box(mesh, (-0.483, -0.40, 0.065, 0.105, 1.85, 1.93), mats["darkwood"])
    # Layered square base, four real corner posts and the mid-rail that splits the two panes.
    _box(mesh, (-0.45, -0.30, -0.08, 0.12, 1.49, 1.55), mats["darkwood"])
    _box(mesh, (-0.44, -0.31, -0.07, 0.11, 1.55, 1.59), mats["wood"])
    post = 0.018
    for x in (x0, x1):
        for y in (y0, y1):
            _box(
                mesh,
                (x - post / 2, x + post / 2, y - post / 2, y + post / 2, 1.58, 1.96),
                mats["darkwood"],
            )
    _box(mesh, (x0, x1, y0, y1, 1.70, 1.755), mats["darkwood"])
    _box(mesh, (x0, x1, y0, y1, 1.92, 1.96), mats["darkwood"])
    # Opaque pale glass panels follow the source's two visible faces and two-light division.
    pane_mat = mats["glass"]
    for z0, z1 in ((1.586, 1.703), (1.751, 1.925)):
        _box(mesh, (x1 - 0.010, x1, y0 + post, y1 - post, z0, z1), pane_mat)
        _box(mesh, (x0 + post, x1 - post, y1 - 0.010, y1, z0, z1), pane_mat)
    # Hipped wooden cap and a small top finial.
    _loft_box(
        mesh,
        (-0.47, -0.33, -0.09, 0.13, 1.96),
        (-0.40, -0.34, -0.02, 0.06, 2.075),
        mats["wood"],
    )
    _box(mesh, (-0.39, -0.35, -0.015, 0.055, 2.055, 2.075), mats["darkwood"])
    # Paired hanging straps join the lamp base and the sign's top edge.
    for x, y in ((-0.46, 0.035), (-0.46, -0.005)):
        _cylinder(mesh, (x, y, 1.50), (x, y, 1.26), 0.012, mats["metal"], sides=6)
    # The finite plaque back contacts the wall; its front print is the source's exact sign region.
    _sign(mesh, source, mats["sign"], mats["darkwood"])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    expected = {
        "CustomName": "Wall Lamp",
        "Facing": "E",
        "GroupName": "Ro-Miku Main-L",
        "IsHigh": "",
        "IsMoveAble": "",
        "LightRadius": "7",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "attachedW": "",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "lightswitch": "",
    }
    if dict(props) != expected:
        raise ValueError(f"Unexpected {NAME} metadata: {props}")
    if tuple(values[-2:]) != (128, 256) or tuple(values[2:4]) != (43, 93):
        raise ValueError(f"Unexpected {NAME} canvas or packed crop: {values}")
    if image.size != (43, 93):
        raise ValueError(f"Unexpected packed image size: {image.size}")
    if not source_art or NAME not in source_art:
        raise ValueError(
            "Original source art is required for the printed sign and finishes"
        )
    source = _source_canvas(source_art)
    mats = _palette(images, source)
    sign_texture = mats["sign"]
    if sign_texture not in images:
        printed = source.copy()
        pixels = np.asarray(printed, dtype=np.uint8).copy()
        rgb = pixels[:, :, :3].astype(float)
        pixels[:, :, :3] = np.clip(np.rint(rgb * 1.26), 0, 255).astype(np.uint8)
        images[sign_texture] = Image.fromarray(pixels, "RGBA")
    mesh = Mesh()
    _lantern(mesh, mats, source)
    return (
        mesh,
        "E-facing lantern and printed hanging shop plaque, closed finite shell, wall-back contact at X=-0.5",
    )
