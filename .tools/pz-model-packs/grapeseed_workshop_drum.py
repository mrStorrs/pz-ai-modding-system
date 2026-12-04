"""Rolled drum with source-worn enamel and a recessed filler fitting."""

import math

from PIL import Image
from grapeseed_worn_finishes import patch
from model_geometry import Mesh
from source_fit import K, project


def make(name, values, image, images):
    clean = name.endswith("_11")
    ox, oy = values[4:6]
    radius = 0.352
    height = 0.878
    cx, cy = -0.016, 0.033
    mat = "drum_enamel_" + name
    tex = Image.new("RGBA", (112, 80))
    for j in range(tex.height):
        z = height * (1 - (j + 0.5) / tex.height)
        for i in range(tex.width):
            angle = (i + 0.5) * math.tau / tex.width
            # Recover the unseen enamel from the same uninterrupted barrel course.
            angle = math.pi / 4 + math.asin(0.975 * math.sin(angle - math.pi / 4))
            u, v = project(
                (cx + radius * math.cos(angle), cy + radius * math.sin(angle), z)
            )
            x = max(0, min(image.width - 1, int(u) - ox))
            y = max(0, min(image.height - 1, int(v) - oy))
            r, g, b, alpha = image.getpixel((x, y))
            if alpha < 200:
                r, g, b = (75, 92, 94)
            tex.putpixel(
                (i, j),
                (
                    min(255, round(r * 1.03)),
                    min(255, round(g * 1.03)),
                    min(255, round(b * 1.03)),
                    255,
                ),
            )
    images[mat] = tex
    rim = "drum rolled iron " + name
    images[rim] = patch(image, ((25, 33), (37, 33), (25, 34)), (16, 3))
    foot = "drum foot " + name
    images[foot] = tex.crop((0, 74, tex.width, 77))
    lid = "drum lid " + name
    images[lid] = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            a = (x + 0.5) / 32 * 2 - 1
            b = (y + 0.5) / 32 * 2 - 1
            u, v = project((cx + a * radius, cy + b * radius, height - 0.025))
            ix = max(0, min(image.width - 1, int(u) - ox))
            iy = max(0, min(image.height - 1, int(v) - oy))
            c = image.getpixel((ix, iy))
            if math.hypot(a, b) > 0.94 or max(c[:3]) < 57:
                c = (81, 80, 78, 255)
            images[lid].putpixel((x, y), c[:3] + (255,))
    profile = [
        (0, 0.97, foot),
        (0.018, 1.01, foot),
        (0.04, 0.98, foot),
        (0.285, 0.98, mat),
        (0.299, 1.026, mat),
        (0.319, 0.98, mat),
        (0.685, 0.98, mat),
        (0.700, 1.026, mat),
        (0.718, 0.98, mat),
        (0.954, 0.98, mat),
        (0.970, 1.007, rim),
        (1, 1.007, rim),
        (1, 0.943, rim),
        (0.973, 0.935, rim),
    ]
    m = Mesh()
    count = 22
    rings = [
        [
            (
                cx + radius * r * math.cos(k * math.tau / count),
                cy + radius * r * math.sin(k * math.tau / count),
                height * z,
            )
            for k in range(count)
        ]
        for z, r, _ in profile
    ]
    m.face(rings[0][::-1], foot)
    for j, (low, high) in enumerate(zip(rings, rings[1:])):
        for k in range(count):
            l = (k + 1) % count
            uv = [
                (k / count, 1 - profile[j][0]),
                ((k + 1) / count, 1 - profile[j][0]),
                ((k + 1) / count, 1 - profile[j + 1][0]),
                (k / count, 1 - profile[j + 1][0]),
            ]
            m.face([low[k], low[l], high[l], high[k]], profile[j + 1][2], uv)
    m.face(
        rings[-1],
        lid,
        [
            ((x - cx) / (2 * radius) + 0.5, (y - cy) / (2 * radius) + 0.5)
            for x, y, _ in rings[-1]
        ],
    )
    # Filler centres are on opposite quadrants in the two tiles.
    u, v = (42, 163) if clean else (51, 149)
    z = height * 0.973
    diff = (u - 64) / 64
    total = (v - 224 + K * z) / 32
    x, y = (total + diff) / 2, (total - diff) / 2
    m.frustum(x, y, z, 0.033, 0.032, 0.012, rim, 10)
    m.frustum(x, y, z + 0.011, 0.022, 0.020, 0.004, "darkmetal", 6)
    return (
        m,
        "Rolled steel drum with two swaged hoops, inset lid, filler flange and circumferential source wear",
    )
