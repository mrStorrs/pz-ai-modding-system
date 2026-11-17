"""Upright black floor tom with tension fittings and splayed tripod supports."""

import math
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bar_stool import metal_finish

NAMES = {"shisan_furniture_5_67", "shisan_furniture_5_75"}
PREFIX = "black_floor_tom_"


def annulus(m, r0, r1, z0, z1, key, sides=32):
    profile = ((r0, z0), (r1, z0), (r1, z1), (r0, z1))
    for j, (r, z) in enumerate(profile):
        rr, zz = profile[(j + 1) % 4]
        for i in range(sides):
            a = i * math.tau / sides
            b = (i + 1) * math.tau / sides
            m.face(
                [
                    (r * math.cos(a), r * math.sin(a), z),
                    (r * math.cos(b), r * math.sin(b), z),
                    (rr * math.cos(b), rr * math.sin(b), zz),
                    (rr * math.cos(a), rr * math.sin(a), zz),
                ],
                key,
                [(0.5, 0.5)] * 4,
            )


def drum_body(m, shell, head, black, sides=32):
    rows = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in ((0.230, 0.225), (0.230, 0.758), (0.229, 0.763))
    ]
    m.face(rows[0][::-1], black, [(0.5, 0.5)] * sides)
    for level, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            m.face(
                [a[i], a[j], b[j], b[i]],
                shell,
                [
                    (i / sides, 1 - level * 0.95),
                    ((i + 1) / sides, 1 - level * 0.95),
                    ((i + 1) / sides, 0),
                    (i / sides, 0),
                ],
            )
    m.face(
        rows[-1],
        head,
        [
            (
                0.5 + 0.48 * math.cos(i * math.tau / sides),
                0.5 + 0.48 * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ],
    )


def head_anchor(values, image):
    pixels = []
    for y in range(min(25, image.height // 3)):
        for x in range(image.width):
            color = image.getpixel((x, y))
            if color[3] >= 240 and sum(color[:3]) > 480 and min(color[:3]) > 145:
                pixels.append((x + values[4], y + values[5]))
    if not pixels:
        raise ValueError("Missing original pale drumhead")
    cx = (min(x for x, y in pixels) + max(x for x, y in pixels)) / 2
    cy = (min(y for x, y in pixels) + max(y for x, y in pixels)) / 2
    sx = (cx - 64) / 64
    sy = (cy - (224 - 0.763 * 78.383666)) / 32
    return (sx + sy) / 2, (sy - sx) / 2


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Floor tom requires original source finishes")
    shell = PREFIX + "source_black_shell"
    head = PREFIX + "source_head"
    if shell not in images:
        art = source_art.get("shisan_furniture_5_67") if source_art else None
        source = art[1] if art else image
        for key, bounds in ((shell, (25, 22, 39, 48)), (head, (22, 8, 36, 15))):
            patch = source.crop(bounds).convert("RGBA")
            if min(patch.getchannel("A").getdata()) < 240:
                raise ValueError("Drum finish crop crosses transparent source margin")
            patch.putalpha(255)
            images[key] = patch
    chrome = material(images, PREFIX + "chrome", (161, 169, 164))
    steel = material(images, PREFIX + "support_metal", (99, 109, 101))
    rubber = material(images, PREFIX + "rubber_feet", (64, 69, 61))
    black = material(images, PREFIX + "bottom_head", (24, 27, 24))
    m = Mesh()
    sides = 32
    drum_body(m, shell, head, black, sides)
    annulus(m, 0.225, 0.244, 0.753, 0.779, chrome)
    annulus(m, 0.224, 0.241, 0.215, 0.239, steel)
    # Upper and lower tension fittings are independent closed metal components.
    phase = 0 if props["Facing"] == "S" else math.pi / 2
    for i in range(8):
        theta = phase + i * math.tau / 8
        for z in (0.275, 0.665):
            part = Mesh()
            part.box(-0.012, 0.012, 0.229, 0.247, z - 0.025, z + 0.025, steel)
            m.add(part.transformed(math.degrees(theta)))
        x, y = -0.245 * math.sin(theta), 0.245 * math.cos(theta)
        m.segment((x, y, 0.690), (x, y, 0.753), 0.0035, chrome, 6)
        m.segment((x, y, 0.238), (x, y, 0.250), 0.0035, chrome, 6)
    # Source leg poses differ in the two render-facing sprites.
    legs = (
        ((-30, 0.44), (110, 0.43), (230, 0.32))
        if props["Facing"] == "S"
        else ((5, 0.44), (125, 0.34), (245, 0.32))
    )
    for angle, rfoot in legs:
        a = math.radians(angle)
        c, s = math.cos(a), math.sin(a)
        part = Mesh()
        part.box(-0.018, 0.018, 0.225, 0.260, 0.350, 0.405, steel)
        m.add(part.transformed(angle - 90))
        m.segment(
            (0.247 * c, 0.247 * s, 0.405),
            (0.251 * c, 0.251 * s, 0.248),
            0.007,
            steel,
            8,
        )
        m.segment(
            (0.251 * c, 0.251 * s, 0.248),
            (rfoot * c, rfoot * s, 0.036),
            0.007,
            steel,
            8,
        )
        m.frustum(rfoot * c, rfoot * s, 0, 0.013, 0.011, 0.042, rubber, 8)
    for i, (ps, key, uv) in enumerate(m.faces):
        if key not in (shell, head):
            m.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    metal_finish(m, images, chrome)
    metal_finish(m, images, steel)
    dx, dy = head_anchor(values, image)
    return (
        m.transformed(dx=dx, dy=dy),
        "Black floor tom with joined closed head/shell, bright hoops, tension fittings and three splayed support legs",
    )
