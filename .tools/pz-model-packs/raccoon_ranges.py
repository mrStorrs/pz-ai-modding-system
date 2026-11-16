"""Six source-specific steel commercial ranges, including their cooking contents."""

import math
import random
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material
from mesh_clip import partition
from raccoon_bedroom import planar_uv
from raccoon_place_settings import vessel

INDICES = {
    1: (8, 16),
    2: (9, 10, 17, 18),
    3: (11, 12, 19, 20),
    4: (0, 24),
    5: (1, 2, 25, 26),
    6: (3, 4, 27, 28),
}


def palette(images, art):
    colors = {
        k: material(images, "raccoon_range_" + k, rgb)
        for k, rgb in {
            "steel": (181, 182, 171),
            "chrome": (210, 210, 192),
            "dark": (37, 37, 31),
            "burner": (15, 17, 13),
            "black": (55, 56, 47),
            "knob": (171, 172, 83),
            "knobmark": (105, 112, 49),
            "cream": (221, 216, 180),
            "white": (222, 220, 205),
            "brown": (132, 80, 29),
            "grillmark": (83, 47, 25),
            "steak": (170, 99, 39),
            "pink": (201, 131, 108),
            "round": (220, 207, 125),
            "green": (116, 158, 28),
            "lime": (161, 188, 51),
            "leaf": (58, 95, 16),
            "lemon": (218, 201, 13),
            "red": (177, 57, 24),
            "wood": (153, 101, 37),
            "oil": (127, 109, 39),
        }.items()
    }
    key = "raccoon_range_brushed_steel"
    if key not in images:
        # This unobstructed cabinet patch retains the source's mottled steel.
        images[key] = (
            ImageEnhance.Brightness(art["shisan_furnace_16"][1].crop((53, 88, 62, 113)))
            .enhance(1.18)
            .resize((24, 48), Image.Resampling.BICUBIC)
        )
    steak_key = "raccoon_range_cooked_steak"
    if steak_key not in images:
        images[steak_key] = (
            art["shisan_furnace_24"][1]
            .crop((43, 33, 49, 37))
            .resize((24, 16), Image.Resampling.BICUBIC)
        )
    colors["steak"] = steak_key
    colors["finish"] = key
    return colors


def handle(mesh, x, y, z, width, c):
    mesh.box(
        x - width / 2,
        x + width / 2,
        y - 0.002,
        y + 0.002,
        z - 0.050,
        z - 0.012,
        c["dark"],
    )
    for xx in (x - width / 2, x + width / 2):
        mesh.segment((xx, y, z), (xx, y + 0.045, z - 0.020), 0.010, c["chrome"], 6)
    for a, b in zip((-1, -0.6, 0, 0.6), (-0.6, 0, 0.6, 1)):
        mesh.segment(
            (x + a * width / 2, y + 0.045, z - 0.020 - 0.020 * (1 - a * a)),
            (x + b * width / 2, y + 0.045, z - 0.020 - 0.020 * (1 - b * b)),
            0.013,
            c["chrome"],
            8,
        )


def cabinet(mesh, kind, c):
    n = 1 if kind in (1, 4) else 2
    x0, x1 = -0.43, n - 0.57
    for cell in range(n):
        for x in (cell - 0.385, cell + 0.365):
            for y in (-0.355, 0.305):
                mesh.segment((x, y, 0.025), (x, y, 0.240), 0.022, c["steel"], 8)
                mesh.segment((x, y, 0), (x, y, 0.055), 0.024, c["chrome"], 8)
    if kind == 3:
        mesh.box(0.43, x1, -0.40, 0.35, 1.045, 1.085, c["steel"])
        for a, b in ((-0.43, -0.38), (0.38, 0.43)):
            mesh.box(a, b, -0.40, 0.35, 1.045, 1.085, c["steel"])
        for a, b in ((-0.40, -0.34), (0.29, 0.35)):
            mesh.box(-0.38, 0.38, a, b, 1.045, 1.085, c["steel"])
    else:
        mesh.box(x0, x1, -0.40, 0.35, 1.045, 1.085, c["steel"])
    mesh.box(x0, x1, -0.40, -0.375, 1.085, 1.21, c["chrome"])
    # The vegetable and skewer ranges have an open lower cupboard at their left end.
    for cell in range(n):
        left, right = cell - 0.43, cell + 0.43
        open_bay = kind in (3, 6) and cell == 0
        mesh.box(
            left, right, -0.40, -0.375, 0.915 if open_bay else 0.23, 1.045, c["finish"]
        )
        if not open_bay:
            mesh.box(left, right, -0.404, -0.400, 0.840, 0.850, c["steel"])
            mesh.box(
                cell - 0.004, cell + 0.004, -0.404, -0.400, 0.23, 0.840, c["steel"]
            )
        for x in (left, right - 0.018):
            if open_bay:
                for y in (-0.375, 0.33):
                    mesh.box(x, x + 0.018, y, y + 0.020, 0.23, 0.915, c["chrome"])
            else:
                mesh.box(x, x + 0.018, -0.375, 0.35, 0.23, 1.045, c["finish"])
        if open_bay:
            for y in (-0.32, -0.12, 0.08, 0.28):
                mesh.box(
                    left + 0.025, right - 0.025, y, y + 0.018, 0.235, 0.252, c["chrome"]
                )
            pot(mesh, cell + 0.10, -0.03, 0.255, 0.16, 0.27, c, spoon=False)
            if kind == 6:
                pan = Mesh()
                pan.box(-0.13, 0.13, -0.19, 0.19, 0, 0.012, c["steel"])
                for x in (-0.13, 0.115):
                    pan.box(x, x + 0.015, -0.19, 0.19, 0.012, 0.045, c["chrome"])
                for y in (-0.19, 0.175):
                    pan.box(-0.115, 0.115, y, y + 0.015, 0.012, 0.045, c["chrome"])
                angle = math.radians(70)
                for points, color, uv in pan.faces:
                    mesh.face(
                        [
                            (
                                x - 0.20,
                                0.07 + y * math.cos(angle) - z * math.sin(angle),
                                0.435 + y * math.sin(angle) + z * math.cos(angle),
                            )
                            for x, y, z in points
                        ],
                        color,
                        uv,
                    )
        else:
            mesh.box(left + 0.018, right - 0.018, -0.375, 0.33, 0.23, 0.255, c["steel"])
            if kind == 5 and cell == 1:
                for z in (0.255, 0.590):
                    mesh.box(
                        left + 0.025,
                        right - 0.025,
                        0.33,
                        0.352,
                        z,
                        z + 0.320,
                        c["finish"],
                    )
                    handle(mesh, cell, 0.353, z + 0.27, 0.24, c)
            else:
                for i in range(2):
                    a = left + 0.025 + i * 0.405
                    b = a + 0.393
                    mesh.box(a, b, 0.33, 0.352, 0.255, 0.915, c["finish"])
                    handle(mesh, (a + b) / 2, 0.353, 0.88, 0.24, c)
        mesh.box(left, right, 0.33, 0.37, 0.915, 1.045, c["steel"])
        count = (
            4
            if kind == 1
            else (
                2
                if kind in (3, 4)
                or (kind == 5 and cell == 1)
                or (kind == 6 and cell == 0)
                else 3
            )
        )
        for x in (cell + 0.02 + i * 0.28 / (count - 1) for i in range(count)):
            mesh.segment((x, 0.371, 0.975), (x, 0.388, 0.975), 0.034, c["knob"], 12)
            mesh.box(x - 0.004, x + 0.004, 0.389, 0.391, 0.962, 0.988, c["knobmark"])
        handle(mesh, cell - 0.29, 0.372, 1.00, 0.12, c)
    planar_uv(mesh, c["finish"], 0.5)


def pot(mesh, x, y, z, r, h, c, spoon=True):
    vessel(
        mesh,
        x,
        y,
        (
            (r * 0.84, z),
            (r, z + 0.015),
            (r, z + h),
            (r - 0.012, z + h),
            (r - 0.012, z + 0.025),
            (0, z + 0.025),
        ),
        c["steel"],
        12,
    )
    for sign in (-1, 1):
        xx = x + sign * (r + 0.04)
        mesh.segment(
            (x + sign * r, y - 0.045, z + h * 0.65),
            (xx, y - 0.045, z + h * 0.65),
            0.010,
            c["chrome"],
            6,
        )
        mesh.segment(
            (xx, y - 0.045, z + h * 0.65),
            (xx, y + 0.045, z + h * 0.65),
            0.010,
            c["chrome"],
            6,
        )
        mesh.segment(
            (xx, y + 0.045, z + h * 0.65),
            (x + sign * r, y + 0.045, z + h * 0.65),
            0.010,
            c["chrome"],
            6,
        )
    if spoon:
        mesh.segment(
            (x + 0.02, y, z + 0.06),
            (x + 0.16, y + 0.09, z + h + 0.18),
            0.015,
            c["wood"],
            8,
        )


def burners(mesh, x, c):
    mesh.box(x - 0.385, x + 0.385, -0.34, 0.30, 1.085, 1.092, c["black"])
    for xx in (x - 0.21, x + 0.21):
        for yy in (-0.20, 0.17):
            mesh.frustum(xx, yy, 1.086, 0.075, 0.075, 0.025, c["burner"], 12)
            for dx, dy in ((1, 0), (0, 1)):
                mesh.box(
                    xx - 0.16 if dx else xx - 0.012,
                    xx + 0.16 if dx else xx + 0.012,
                    yy - 0.16 if dy else yy - 0.012,
                    yy + 0.16 if dy else yy + 0.012,
                    1.113,
                    1.135,
                    c["black"],
                )


def disc(mesh, x, y, z, r, color, c, marks=False):
    mesh.frustum(x, y, z, r, r * 0.94, 0.022, color, 12)
    if marks:
        for off in (-0.040, 0, 0.040):
            length = math.sqrt(max(0, (r * 0.78) ** 2 - off**2))
            mesh.box(
                x - length,
                x + length,
                y + off - 0.005,
                y + off + 0.005,
                z + 0.022,
                z + 0.024,
                c["grillmark"],
            )


def griddle(mesh, x0, x1, c):
    mesh.box(x0, x1, -0.36, 0.31, 1.086, 1.10, c["dark"])
    for x in (x0, x1 - 0.013):
        mesh.box(x, x + 0.013, -0.36, 0.31, 1.10, 1.19, c["black"])


def vegetables(mesh, c):
    mesh.box(-0.38, 0.38, -0.34, 0.29, 1.065, 1.080, c["dark"])
    rng = random.Random(389)
    for i in range(120):
        x, y = rng.uniform(-0.33, 0.33), rng.uniform(-0.29, 0.24)
        a = rng.uniform(0, 180)
        part = Mesh()
        part.box(
            -0.035, 0.035, -0.023, 0.023, 0, 0.027, c[("green", "lime", "leaf")[i % 3]]
        )
        mesh.add(part.transformed(a, dx=x, dy=y, dz=1.083 + rng.uniform(0, 0.018)))


def board(mesh, x, c, lemon=False):
    mesh.box(x - 0.31, x + 0.31, -0.25, 0.15, 1.088, 1.105, c["white"])
    for i in range(3):
        disc(mesh, x - 0.18 + i * 0.12, -0.12, 1.106, 0.047, c["red"], c)
        disc(mesh, x - 0.18 + i * 0.12, -0.12, 1.128, 0.031, c["round"], c)
    for i in range(5):
        mesh.segment(
            (x - 0.25 + i * 0.018, 0.18, 1.103),
            (x + 0.17 + i * 0.018, 0.18, 1.11),
            0.006,
            c["green"],
            6,
        )
    if lemon:
        for xx, yy in ((x - 0.13, -0.04), (x + 0.05, 0.01), (x + 0.20, -0.10)):
            mesh.ellipsoid(xx, yy, 1.15, 0.037, 0.042, 0.045, c["lemon"], 8, 4)
    else:
        mesh.segment(
            (x - 0.15, -0.15, 1.19), (x - 0.15, -0.35, 1.19), 0.075, c["lime"], 12
        )
        mesh.segment(
            (x - 0.15, -0.351, 1.19), (x - 0.15, -0.355, 1.19), 0.063, c["cream"], 12
        )
        for yy in (-0.12, 0.015, 0.15):
            disc(mesh, x + 0.10, yy, 1.106, 0.047, c["cream"], c)
        mesh.box(x + 0.12, x + 0.23, 0.05, 0.14, 1.106, 1.112, c["chrome"])
        mesh.box(x + 0.23, x + 0.34, 0.075, 0.115, 1.107, 1.120, c["cream"])


def bowl(mesh, x, y, c, soup=False):
    vessel(
        mesh,
        x,
        y,
        (
            (0.09, 1.09),
            (0.17, 1.18),
            (0.17, 1.22),
            (0.155, 1.22),
            (0.145, 1.18),
            (0.07, 1.115),
            (0, 1.115),
        ),
        c["white"],
        12,
    )
    mesh.frustum(x, y, 1.168, 0.14, 0.14, 0.004, c["cream"], 12)
    rng = random.Random(56)
    for i in range(12):
        a = i * math.tau / 12
        r = rng.uniform(0.02, 0.12)
        mesh.ellipsoid(
            x + r * math.cos(a),
            y + r * math.sin(a),
            1.18,
            0.026,
            0.022,
            0.012,
            c["green" if soup else "red"] if i % 3 == 0 else c["round"],
            6,
            2,
        )
    mesh.segment(
        (x + 0.05, y + 0.02, 1.175), (x + 0.18, y + 0.10, 1.32), 0.009, c["wood"], 6
    )


def basket(mesh, x, y, c, loaded):
    x0, x1, y0, y1 = x - 0.18, x + 0.18, y - 0.14, y + 0.14
    for j in range(7):
        xx = x0 + j * (x1 - x0) / 6
        mesh.segment((xx, y0, 1.105), (xx, y1, 1.105), 0.004, c["black"], 4)
        for yy in (y0, y1):
            mesh.segment((xx, yy, 1.105), (xx, yy, 1.205), 0.004, c["chrome"], 4)
    for j in range(6):
        yy = y0 + j * (y1 - y0) / 5
        mesh.segment((x0, yy, 1.105), (x1, yy, 1.105), 0.004, c["black"], 4)
        for xx in (x0, x1):
            mesh.segment((xx, yy, 1.105), (xx, yy, 1.205), 0.004, c["chrome"], 4)
    for xx in (x0, x1):
        mesh.segment((xx, y0, 1.205), (xx, y1, 1.205), 0.006, c["chrome"], 6)
    for yy in (y0, y1):
        mesh.segment((x0, yy, 1.205), (x1, yy, 1.205), 0.006, c["chrome"], 6)
    mesh.segment((x, y0, 1.19), (x, y0 - 0.20, 1.29), 0.008, c["chrome"], 6)
    mesh.segment((x, y0 - 0.20, 1.29), (x, y0 - 0.30, 1.34), 0.013, c["cream"], 8)
    if loaded:
        rng = random.Random(int((x + 1) * 100 + (y + 1) * 200))
        for i in range(22):
            mesh.ellipsoid(
                x + rng.uniform(-0.13, 0.13),
                y + rng.uniform(-0.10, 0.10),
                1.18 + rng.uniform(0, 0.045),
                0.029,
                0.027,
                0.029,
                c["round"],
                6,
                3,
            )


def contents(mesh, kind, c):
    if kind == 1:
        burners(mesh, 0, c)
        pot(mesh, -0.05, -0.015, 1.135, 0.18, 0.26, c)
    elif kind == 2:
        for x in (0, 1):
            mesh.box(x - 0.39, x + 0.39, -0.35, 0.31, 1.08, 1.092, c["oil"])
            for y in (-0.17, 0.16):
                basket(mesh, x, y, c, loaded=x == 1)
        board(mesh, 0.47, c, lemon=True)
        vessel(
            mesh,
            0.48,
            -0.10,
            ((0.05, 1.09), (0.09, 1.15), (0.085, 1.16), (0.04, 1.105), (0, 1.105)),
            c["white"],
            10,
        )
    elif kind == 3:
        vegetables(mesh, c)
        griddle(mesh, 0.60, 1.40, c)
        for x in (0.74, 0.98, 1.22):
            for y in (-0.23, -0.07):
                disc(mesh, x, y, 1.10, 0.077, c["pink"], c)
        for x in (0.70, 0.90, 1.10, 1.30):
            for y in (0.04, 0.145, 0.25):
                disc(mesh, x, y, 1.10, 0.051, c["round"], c)
    elif kind == 4:
        griddle(mesh, -0.40, 0.40, c)
        for x, y in (
            (-0.29, -0.25),
            (-0.10, -0.25),
            (-0.29, -0.06),
            (-0.10, -0.06),
            (-0.20, 0.13),
        ):
            disc(mesh, x, y, 1.10, 0.080, c["steak"], c, True)
        for x in (0.08, 0.25):
            for y in (-0.12, 0.035, 0.20):
                disc(mesh, x, y, 1.10, 0.055, c["round"], c)
    elif kind == 5:
        burners(mesh, 0, c)
        burners(mesh, 1, c)
        bowl(mesh, 1.02, 0.02, c)
        board(mesh, 0, c)
    else:
        griddle(mesh, -0.40, 1.40, c)
        for i in range(24):
            x = -0.38 + i * 0.075
            mesh.segment((x, -0.34, 1.11), (x, 0.29, 1.11), 0.008, c["chrome"], 4)
        pot(mesh, 1.21, 0.12, 1.12, 0.12, 0.24, c)
        mesh.box(-0.38, 0.38, -0.35, -0.11, 1.12, 1.14, c["steel"])
        bowl(mesh, -0.17, -0.20, c, True)
        for i in range(4):
            x = -0.25 + i * 0.18
            mesh.segment((x, -0.38, 1.14), (x, 0.32, 1.14), 0.006, c["chrome"], 6)
            mesh.segment((x, 0.32, 1.14), (x, 0.47, 1.15), 0.013, c["wood"], 6)
            for y in (-0.015, 0.10, 0.21):
                mesh.ellipsoid(x, y, 1.17, 0.045, 0.052, 0.032, c["steak"], 8, 3)
        for x in (0.72, 0.97):
            disc(mesh, x, -0.10, 1.15, 0.065, c["steak"], c, True)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_furnace_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    kind = next((k for k, ids in INDICES.items() if index in ids), None)
    if kind is None:
        return None
    if source_art is None:
        raise ValueError("Ranges require verified source finishes")
    c = palette(images, source_art)
    mesh = Mesh()
    cabinet(mesh, kind, c)
    contents(mesh, kind, c)
    if kind <= 3:
        reflected = Mesh()
        for points, color, uv in mesh.faces:
            reflected.face(
                [(x, -y, z) for x, y, z in reversed(points)], color, list(reversed(uv))
            )
        mesh = reflected
    if props.get("Facing") == "E":
        mesh = mesh.transformed(90)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    mesh = partition(mesh.transformed(dx=-gx, dy=-gy), props)
    return (
        mesh,
        "Raccoon reference commercial range "
        + str(kind)
        + " with source-specific cooking contents",
    )
