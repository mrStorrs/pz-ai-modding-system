"""Source-fitted floor-standing recording equipment cabinets."""

import math
from PIL import Image
import numpy as np
from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from projected_surface_finishes import finish_projected_surfaces as _finish_surfaces

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"DylansRandomFurniture02_32", "DylansRandomFurniture02_33"}
K = 78.383666
PREFIX = "community_recording_towers_"


def washer_y(mesh, x, y, z, outer, inner, depth, color, sides=16):
    """Closed annular reel rim with real inner/outer cylindrical walls."""
    front, back = y + depth / 2, y - depth / 2
    out_f = [
        (
            x + outer * math.cos(i * math.tau / sides),
            front,
            z + outer * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    in_f = [
        (
            x + inner * math.cos(i * math.tau / sides),
            front,
            z + inner * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    out_b = [(px, back, pz) for px, _, pz in out_f]
    in_b = [(px, back, pz) for px, _, pz in in_f]
    for i in range(sides):
        j = (i + 1) % sides
        # Front ring surface faces +Y; rear surface faces -Y.
        mesh.face([out_f[i], in_f[i], in_f[j], out_f[j]], color)
        mesh.face([out_b[i], out_b[j], in_b[j], in_b[i]], color)
        mesh.face([out_f[i], out_f[j], out_b[j], out_b[i]], color)
        mesh.face([in_f[i], in_b[i], in_b[j], in_f[j]], color)


def disk_y(mesh, x, y, z, radius, depth, color, sides=16):
    a = y - depth / 2
    b = y + depth / 2
    ring_a = [
        (
            x + radius * math.cos(i * math.tau / sides),
            a,
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    ring_b = [(px, b, pz) for px, _, pz in ring_a]
    mesh.face(ring_a, color)
    mesh.face(list(reversed(ring_b)), color)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([ring_a[i], ring_b[i], ring_b[j], ring_a[j]], color)


def _canvas(values, image):
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _palette(canvas, facing):
    pixels = []
    for z in np.linspace(0.2, 1.7, 25):
        for t in np.linspace(-0.28, 0.28, 12):
            x, y = (0.325, t) if facing == "S" else (t, 0.325)
            u = round(64 + 64 * (x - y) - 0.5)
            v = round(224 + 32 * (x + y) - K * z - 0.5)
            p = canvas.getpixel((u, v))
            if p[3] >= 128 and min(p[:3]) >= 65 and max(p[:3]) - min(p[:3]) < 25:
                pixels.append(p[:3])
    if not pixels:
        raise ValueError("Recording tower side finish missing")
    case = tuple(round(float(np.median([p[c] for p in pixels]))) for c in range(3))
    return {
        "case": case,
        "crown": (43, 44, 46),
        "frame": (150, 148, 138),
        "dark": (38, 39, 40),
        "red": (82, 33, 30),
        "brass": (95, 84, 58),
        "alloy": (170, 168, 155),
    }


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props["Facing"]
    assert facing == ("E" if name.endswith("_32") else "S")
    canvas = _canvas(values, image)
    prefix = PREFIX + name + "_"
    colors = _palette(canvas, facing)
    mats = {part: prefix + part for part in colors}
    for part, color in colors.items():
        images.setdefault(mats[part], Image.new("RGBA", (1, 1), color + (255,)))
    m = Mesh()
    m.box(-0.325, 0.325, -0.325, 0.325, 0.04, 1.875, mats["case"])
    m.box(-0.329, 0.329, -0.329, 0.329, 1.875, 1.89, mats["crown"])
    m.box(-0.307, 0.307, -0.307, 0.307, 0, 0.04, mats["dark"])
    for x0, x1 in [(-0.305, -0.293), (0.293, 0.305)]:
        m.box(x0, x1, 0.320, 0.348, 0.105, 1.89, mats["frame"])
    for height in [0.105, 0.405, 0.675, 1.215, 1.50, 1.79, 1.89]:
        z0, z1 = (
            (height, height + 0.012)
            if height == 0.105
            else (
                (height - 0.012, height)
                if height == 1.89
                else (height - 0.006, height + 0.006)
            )
        )
        m.box(-0.2954, 0.2954, 0.320, 0.348, z0, z1, mats["frame"])
    for z0, z1, part in [
        (1.79, 1.89, "red"),
        (1.50, 1.79, "dark"),
        (0.95, 1.215, "dark"),
        (0.675, 0.911, "red"),
        (0.405, 0.675, "dark"),
        (0.105, 0.405, "dark"),
    ]:
        m.box(-0.293, 0.293, 0.321, 0.341, z0 + 0.012, z1 - 0.012, mats[part])
    m.box(-0.297, 0.297, 0.320, 0.337, 1.215, 1.50, mats["dark"])
    m.box(-0.303, 0.303, 0.320, 0.351, 0.911, 0.945, mats["frame"])
    centers = (
        [-0.24, -0.08, 0.08, 0.24] if facing == "S" else [-0.25, -0.085, 0.08, 0.24]
    )
    heights = [1.285] * 4 if facing == "S" else [1.302, 1.296, 1.290, 1.284]
    scale = 0.9642857142857143
    du = -2 if facing == "E" else -1
    dx, dy = du / 128, -du / 128
    m.faces = [
        ([(x * scale, y * scale, z) for x, y, z in ps], key, uv)
        for ps, key, uv in m.faces
    ]
    rotation = 270 if facing == "E" else 0
    m = m.transformed(degrees=rotation, dx=dx, dy=dy)
    fixtures = Mesh()
    cap = 0.346 * scale
    for t, z0 in zip(centers, heights):
        if facing == "S":
            target_u = 64 + 64 * (t - 0.33)
            target_v = 224 + 32 * (t + 0.33) - K * z0
            yy = cap + dy
            xx = yy + (target_u - 64) / 64
            x = xx - dx
        else:
            target_u = 64 + 64 * (0.33 + t)
            target_v = 224 + 32 * (0.33 - t) - K * z0
            xx = cap + dx
            yy = xx - (target_u - 64) / 64
            x = -(yy - dy)
        z = (224 + 32 * (xx + yy) - target_v) / K
        disk_y(fixtures, x, 0.332 * scale, z, 0.0645, 0.014 * scale, mats["dark"], 12)
        washer_y(
            fixtures,
            x,
            0.338 * scale,
            z,
            0.064,
            0.038,
            0.016 * scale,
            mats["alloy"],
            12,
        )
    m.add(fixtures.transformed(degrees=rotation, dx=dx, dy=dy))
    logical = list(values)
    logical[2] += 16
    logical[3] += 16
    logical[4] -= 8
    logical[5] -= 8
    source = canvas.crop(
        (logical[4], logical[5], logical[4] + logical[2], logical[5] + logical[3])
    )
    pixels = [
        (x, y)
        for y in range(source.height)
        for x in range(source.width)
        if source.getpixel((x, y))[3] >= 128
    ]
    near = nearest_pixels(pixels, source.width, source.height)
    field = source.copy()
    for y in range(source.height):
        for x in range(source.width):
            field.putpixel(
                (x, y), source.getpixel(near[y * source.width + x])[:3] + (255,)
            )
    art = prefix + "original"
    images[art] = field
    _finish_surfaces(
        m,
        art,
        set(mats.values()),
        logical,
        images,
        texture_prefix=prefix + "finish_",
        group_by_material=True,
    )
    return (
        m,
        "Grounded recording equipment cabinet with separate framed panels, four finite annular fixtures, recessed centers and source control markings.",
    )
