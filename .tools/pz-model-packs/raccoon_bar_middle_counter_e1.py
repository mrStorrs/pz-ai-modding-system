"""Continuous two-cell beer-engine counter, built whole before source-grid partitioning."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

P = "bar_middle_counter_e1_"
NAMES = {"shisan_bar_" + str(i) for i in range(32, 36)}
PARTS = {
    "shisan_bar_32": ("S", 0, 0),
    "shisan_bar_33": ("S", 1, 0),
    "shisan_bar_34": ("E", 0, 1),
    "shisan_bar_35": ("E", 0, 0),
}
TOP = 87 / 78.383666
UNDER = 81 / 78.383666
SHOULDER = 60 / 78.383666
FRONT_TOP = -0.04
FRONT_BASE = -0.41
BACK = -0.484375


def project(p, facing="S"):
    x, y, z = p
    if facing == "E":
        x, y = y, 1 - x
    return (128 + 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def source_canvas(art, facing):
    out = Image.new("RGBA", (512, 384))
    for name, (side, gx, gy) in PARTS.items():
        if side != facing:
            continue
        values, image = art[name]
        out.alpha_composite(
            image, (128 + 64 * (gx - gy) + values[4], 32 * (gx + gy) + values[5])
        )
    return out


def face_quad(mesh, ps, key, uv=None):
    mesh.face(ps, P + key, uv or [(0, 1), (1, 1), (1, 0), (0, 0)])


def box(mesh, x0, x1, y0, y1, z0, z1, key):
    part = Mesh()
    part.box(x0, x1, y0, y1, z0, z1, P + key)
    for ps, mat, uv in part.faces:
        mesh.face(ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def slab(mesh):
    # The three metal pans occupy real shallow recesses in one closed wood slab.
    xs = [-0.494]
    for x in (0.04, 0.4775, 0.915):
        xs.extend([x - 0.18, x + 0.18])
    xs.append(1.494)
    ys = [-0.33775, -0.26, 0.06, 0.119]
    bottom = UNDER - 0.001
    heights = {}
    for i in range(len(xs) - 1):
        for j in range(3):
            height = TOP - 0.027 if i in (1, 3, 5) and j == 1 else TOP
            heights[i, j] = height
            x0, x1 = xs[i : i + 2]
            y0, y1 = ys[j : j + 2]
            ps = [
                (x0, y0, height),
                (x1, y0, height),
                (x1, y1, height),
                (x0, y1, height),
            ]
            face_quad(
                mesh,
                ps,
                "wood",
                [((x + 0.5) / 2, (y + 0.34375) / 0.46875) for x, y, z in ps],
            )
            face_quad(
                mesh,
                [
                    (x0, y1, bottom),
                    (x1, y1, bottom),
                    (x1, y0, bottom),
                    (x0, y0, bottom),
                ],
                "rim",
            )
    for i in range(len(xs) - 1):
        for j in range(3):
            x0, x1 = xs[i : i + 2]
            y0, y1 = ys[j : j + 2]
            height = heights[i, j]
            for neighbour, edge in [
                ((i, j - 1), [(x0, y0), (x1, y0)]),
                ((i + 1, j), [(x1, y0), (x1, y1)]),
                ((i, j + 1), [(x1, y1), (x0, y1)]),
                ((i - 1, j), [(x0, y1), (x0, y0)]),
            ]:
                low = heights.get(neighbour, bottom)
                if height > low:
                    a, b = edge
                    face_quad(
                        mesh,
                        [
                            (a[0], a[1], low),
                            (b[0], b[1], low),
                            (b[0], b[1], height),
                            (a[0], a[1], height),
                        ],
                        "rim",
                    )
    outer = [(-0.5, -0.34375), (1.5, -0.34375), (1.5, 0.125), (-0.5, 0.125)]
    inner = [(-0.492, -0.33575), (1.492, -0.33575), (1.492, 0.117), (-0.492, 0.117)]
    for i in range(4):
        j = (i + 1) % 4
        lo = UNDER - 0.003
        hi = TOP - 0.003
        face_quad(
            mesh,
            [
                (outer[i][0], outer[i][1], hi),
                (outer[j][0], outer[j][1], hi),
                (inner[j][0], inner[j][1], hi),
                (inner[i][0], inner[i][1], hi),
            ],
            "rim",
        )
        face_quad(
            mesh,
            [
                (inner[i][0], inner[i][1], lo),
                (inner[j][0], inner[j][1], lo),
                (outer[j][0], outer[j][1], lo),
                (outer[i][0], outer[i][1], lo),
            ],
            "rim",
        )
        face_quad(
            mesh,
            [
                (outer[i][0], outer[i][1], lo),
                (outer[j][0], outer[j][1], lo),
                (outer[j][0], outer[j][1], hi),
                (outer[i][0], outer[i][1], hi),
            ],
            "rim",
        )
        face_quad(
            mesh,
            [
                (inner[j][0], inner[j][1], lo),
                (inner[i][0], inner[i][1], lo),
                (inner[i][0], inner[i][1], hi),
                (inner[j][0], inner[j][1], hi),
            ],
            "rim",
        )


def body(mesh, facing):
    profile = [
        (FRONT_BASE, 0),
        (FRONT_TOP, UNDER),
        (-0.34375, UNDER),
        (BACK, SHOULDER),
        (BACK, 0),
    ]
    a = [(-0.5, y, z) for y, z in profile]
    b = [(1.5, y, z) for y, z in profile]
    face_quad(mesh, a[::-1], "purple", [(0, 0)] * 5)
    face_quad(mesh, b, "purple", [(0, 0)] * 5)
    for i in range(5):
        j = (i + 1) % 5
        ps = [a[i], a[j], b[j], b[i]]
        if i == 0:
            uv = [((x + 0.5) / 2, 1 - z / UNDER) for x, y, z in ps]
            face_quad(mesh, ps, "front_" + facing, uv)
        else:
            face_quad(mesh, ps, "purple" if i != 4 else "base")


def footstep(mesh):
    z = 20.5 / 78.383666
    box(mesh, -0.5, 1.5, -0.28125, -0.140625, z - 0.024, z, "metal")
    for i in range(43):
        x = -0.486 + i * 1.972 / 42
        box(mesh, x - 0.004, x + 0.004, -0.273, -0.146, z - 0.001, z + 0.006, "silver")
    for x in (-0.5, 1.5):
        box(
            mesh,
            x - 0.005,
            x + 0.005,
            -0.28125,
            -0.140625,
            z - 0.028,
            z - 0.008,
            "base",
        )
    for x in (-0.44, 0.5, 1.44):
        box(mesh, x - 0.018, x + 0.018, -0.365, -0.18, z - 0.036, z - 0.012, "base")


def finishes(images, art):
    if P + "wood" in images:
        return
    s = source_canvas(art, "S")
    e = source_canvas(art, "E")
    # The small wood seed sits on the exposed physical front margin, clear of mats and pumps.
    patch = s.crop((158, 126, 161, 128))
    patch.putalpha(255)
    images[P + "wood"] = patch.resize((12, 8))
    for key, rgb in [
        ("rim", (143, 142, 133)),
        ("purple", (48, 18, 68)),
        ("base", (48, 35, 30)),
        ("mat", (35, 38, 42)),
        ("metal", (111, 121, 129)),
        ("silver", (184, 194, 207)),
        ("white", (213, 218, 228)),
        ("darkmetal", (68, 78, 85)),
        ("bronze", (110, 96, 73)),
        ("lever", (29, 31, 29)),
        ("collar", (222, 217, 191)),
        ("green", (10, 40, 8)),
        ("bottlelabel", (63, 114, 34)),
        ("necklabel", (167, 158, 71)),
    ]:
        images[P + key] = Image.new("RGBA", (8, 8), rgb + (255,))
    for i in range(3):
        for key in (
            "metal",
            "silver",
            "white",
            "darkmetal",
            "bronze",
            "lever",
            "collar",
        ):
            images[P + "engine" + str(i) + "_" + key] = images[P + key]
    images[P + "glass"] = Image.new("RGBA", (8, 8), (154, 166, 177, 220))
    # Only visible pixels on the actual customer plane may seed its printed finish.
    for facing, source in [("S", s), ("E", e)]:
        hidden = Image.new("L", source.size)
        draw = ImageDraw.Draw(hidden)
        occluders = Mesh()
        slab(occluders)
        footstep(occluders)
        for ps, key, uv in occluders.faces:
            draw.polygon([project(p, facing) for p in ps], fill=255)
        skin = Image.new("RGBA", (256, 128), (37, 20, 43, 255))
        for v in range(128):
            z = UNDER * (1 - (v + 0.5) / 128)
            y = FRONT_BASE + (FRONT_TOP - FRONT_BASE) * z / UNDER
            for u in range(256):
                x = -0.5 + 2 * (u + 0.5) / 256
                px, py = map(round, project((x, y, z), facing))
                if 0.045 < z < UNDER and not hidden.getpixel((px, py)):
                    r, g, b, a = source.getpixel((px, py))
                    if a > 128:
                        skin.putpixel((u, v), (r, g, b, 255))
        images[P + "front_" + facing] = skin


def lathe(mesh, profile, key, sides=12):
    rows = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for j, a in enumerate(rows):
        k = (j + 1) % len(rows)
        b = rows[k]
        if profile[j][0] == profile[k][0] == 0:
            continue
        for i in range(sides):
            n = (i + 1) % sides
            if profile[j][0] == 0:
                face_quad(mesh, [a[i], b[n], b[i]], key, [(0.5, 0), (1, 1), (0, 1)])
            elif profile[k][0] == 0:
                face_quad(mesh, [a[i], a[n], b[i]], key, [(0, 1), (1, 1), (0.5, 0)])
            else:
                face_quad(
                    mesh,
                    [a[i], a[n], b[n], b[i]],
                    key,
                    [
                        (i / sides, j / len(rows)),
                        ((i + 1) / sides, j / len(rows)),
                        ((i + 1) / sides, (j + 1) / len(rows)),
                        (i / sides, (j + 1) / len(rows)),
                    ],
                )


def tray(mesh, x):
    y = -0.10
    w = 0.356
    d = 0.316
    box(
        mesh,
        x - w / 2 - 0.001,
        x + w / 2 + 0.001,
        y - d / 2 - 0.001,
        y + d / 2 + 0.001,
        TOP - 0.028,
        TOP - 0.008,
        "metal",
    )
    for a, b in [(x - w / 2, x - w / 2 + 0.009), (x + w / 2 - 0.009, x + w / 2)]:
        box(mesh, a, b, y - d / 2, y + d / 2, TOP - 0.010, TOP + 0.002, "darkmetal")
    for a, b in [(y - d / 2, y - d / 2 + 0.009), (y + d / 2 - 0.009, y + d / 2)]:
        box(
            mesh,
            x - w / 2 + 0.010,
            x + w / 2 - 0.010,
            a,
            b,
            TOP - 0.010,
            TOP + 0.002,
            "silver",
        )


def pump(mesh, x):
    offset = x - 0.04
    bx, by = 0.0625 + offset, -0.046875
    part = Mesh()
    lathe(
        part,
        [(0, -0.012), (0.05, -0.012), (0.05, -0.006), (0.031, 0.006), (0, 0.006)],
        "silver",
        16,
    )
    mesh.add(part.transformed(dx=bx, dy=by, dz=TOP))
    mesh.frustum(bx, by, TOP + 0.002, 0.014, 0.014, 0.26, P + "bronze", 10)
    part = Mesh()
    lathe(
        part,
        [(0, 0.238), (0.024, 0.238), (0.033, 0.263), (0.032, 0.337), (0, 0.337)],
        "collar",
        12,
    )
    mesh.add(part.transformed(dx=bx, dy=by, dz=TOP))
    head = Mesh()
    rows = []
    for z, inset in [(0.29, 0.008), (0.342, 0), (0.35, 0.006)]:
        x0, x1 = 0.002 + inset + offset, 0.142 - inset + offset
        y0, y1 = -0.303 + inset, -0.053 - inset
        c = 0.008
        rows.append(
            [
                (x0 + c, y0, TOP + z),
                (x1 - c, y0, TOP + z),
                (x1, y0 + c, TOP + z),
                (x1, y1 - c, TOP + z),
                (x1 - c, y1, TOP + z),
                (x0 + c, y1, TOP + z),
                (x0, y1 - c, TOP + z),
                (x0, y0 + c, TOP + z),
            ]
        )
    head.face(rows[0][::-1], P + "silver", [(0, 0)] * 8)
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            head.face([a[i], a[j], b[j], b[i]], P + "silver")
    head.face(rows[-1], P + "metal", [(0, 0)] * 8)
    head.frustum(
        0.072 + offset, -0.178, TOP + 0.349, 0.020, 0.018, 0.012, P + "darkmetal", 12
    )
    head.segment(
        (0.072 + offset, -0.178, TOP + 0.355),
        (0.046875 + offset, -0.265625, TOP + 0.51),
        0.008,
        P + "lever",
        8,
    )
    head.ellipsoid(
        0.046875 + offset, -0.265625, TOP + 0.51, 0.010, 0.010, 0.015, P + "lever", 8, 4
    )
    mesh.add(head.transformed(dx=-0.04, dy=0.04, dz=0.033))
    mesh.segment(
        (bx, by, TOP + 0.25),
        (0.105 + offset, 0.005, TOP + 0.225),
        0.011,
        P + "white",
        8,
    )
    mesh.segment(
        (0.105 + offset, 0.005, TOP + 0.225),
        (0.105 + offset, 0.005, TOP + 0.20),
        0.011,
        P + "white",
        8,
    )


def mug(mesh, x, y, h, z):
    part = Mesh()
    r = 0.027
    lathe(
        part,
        [
            (0, 0),
            (r, 0),
            (r + 0.002, 0.009),
            (r + 0.003, h),
            (r - 0.004, h),
            (r - 0.006, 0.009),
            (0, 0.009),
        ],
        "glass",
        12,
    )
    part.torus(0, 0, h, r - 0.0005, 0.0023, P + "white", 12, 4)
    handle = Mesh()
    handle.torus(0, 0, 0, 0.024, 0.005, P + "silver", 10, 4)
    for ps, key, uv in handle.faces:
        part.face([(xx + r + 0.016, -zz, yy + h * 0.52) for xx, yy, zz in ps], key, uv)
    mesh.add(part.transformed(dx=x, dy=y, dz=z))


def bottle(mesh):
    part = Mesh()
    lathe(
        part,
        [
            (0, 0),
            (0.031, 0),
            (0.033, 0.015),
            (0.033, 0.17),
            (0.025, 0.205),
            (0.014, 0.23),
            (0.014, 0.275),
            (0.017, 0.28),
            (0, 0.28),
        ],
        "green",
        12,
    )
    lathe(
        part,
        [(0.0331, 0.07), (0.0331, 0.15), (0.0327, 0.15), (0.0327, 0.07)],
        "bottlelabel",
        12,
    )
    lathe(
        part,
        [(0.0141, 0.218), (0.0141, 0.235), (0.0138, 0.235), (0.0138, 0.218)],
        "necklabel",
        12,
    )
    mesh.add(part.transformed(dx=1.33, dy=-0.25, dz=TOP + 0.007))


def triangulate(mesh):
    out = Mesh()
    for ps, key, uv in mesh.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    return out


def whole(facing, images):
    mesh = Mesh()
    slab(mesh)
    body(mesh, facing)
    footstep(mesh)
    for x in (-0.30, 1.31):
        box(mesh, x - 0.15, x + 0.15, -0.26, 0.06, TOP - 0.001, TOP + 0.007, "mat")
    for i, x in enumerate((0.04, 0.4775, 0.915)):
        part = Mesh()
        tray(part, x)
        pump(part, x)
        for ps, key, uv in part.faces:
            mesh.face(ps, P + "engine" + str(i) + "_" + key[len(P) :], uv)
    for x, y, h, z in [
        (-0.37, -0.04, 0.12, TOP + 0.006),
        (-0.39, -0.20, 0.12, TOP + 0.006),
        (-0.27, -0.17, 0.12, TOP + 0.006),
        (0.10, -0.16, 0.17, TOP - 0.009),
        (0.19, -0.09, 0.15, TOP - 0.009),
        (1.28, -0.13, 0.12, TOP + 0.006),
    ]:
        mug(mesh, x, y, h, z)
    bottle(mesh)
    mesh = triangulate(mesh)
    mesh.smooth(
        {
            key
            for key in images
            if any(
                key.endswith("_" + suffix)
                for suffix in (
                    "bronze",
                    "collar",
                    "lever",
                    "glass",
                    "green",
                    "bottlelabel",
                    "necklabel",
                    "white",
                )
            )
        }
    )
    if facing == "E":
        mesh = mesh.transformed(270, dy=1)
    return mesh


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def clipped(mesh, gx, gy, cells, facing):
    result = Mesh()
    for index, (ps, key, uv) in enumerate(mesh.faces):
        vertices = list(zip(ps, uv))
        engine = next(
            (i for i in range(3) if key.startswith(P + "engine" + str(i) + "_")), None
        )
        if engine is not None:
            owner = (0, 0) if engine < 2 else (1, 0)
            if facing == "E":
                owner = (0, 1) if engine == 0 else (0, 0)
            if (gx, gy) != owner:
                continue
        for x, y in () if engine is not None else cells:
            dx, dy = x - gx, y - gy
            if dx or dy:
                limit = (dx * dx + dy * dy) / 2
                if (x, y) < (gx, gy) and all(
                    abs(dx * p[0] + dy * p[1] - limit) < 1e-10 for p, u in vertices
                ):
                    vertices = []
                    break
                vertices = clip_polygon(vertices, dx, dy, limit)
        vertices = clean_polygon(vertices)
        if len(vertices) < 3:
            continue
        v0 = [ps[1][q] - ps[0][q] for q in range(3)]
        v1 = [ps[2][q] - ps[0][q] for q in range(3)]
        cross = (
            v0[1] * v1[2] - v0[2] * v1[1],
            v0[2] * v1[0] - v0[0] * v1[2],
            v0[0] * v1[1] - v0[1] * v1[0],
        )
        length = math.sqrt(dot(cross, cross))
        flat = tuple(a / length for a in cross)
        original = mesh.face_normals.get(index, [flat] * 3)
        normals = []
        d00, d01, d11 = dot(v0, v0), dot(v0, v1), dot(v1, v1)
        den = d00 * d11 - d01 * d01
        for p, coords in vertices:
            v2 = [p[q] - ps[0][q] for q in range(3)]
            a = (d11 * dot(v2, v0) - d01 * dot(v2, v1)) / den
            b = (d00 * dot(v2, v1) - d01 * dot(v2, v0)) / den
            n = tuple(
                original[0][q] * (1 - a - b) + original[1][q] * a + original[2][q] * b
                for q in range(3)
            )
            length = math.sqrt(dot(n, n))
            normals.append(tuple(v / length for v in n))
        result.face([p for p, u in vertices], key, [u for p, u in vertices], normals)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Middle Counter E1 requires all four original section sprites")
    finishes(images, source_art)
    facing, gx, gy = PARTS[name]
    mesh = whole(facing, images).transformed(dx=-gx, dy=-gy)
    cells = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    return (
        clipped(mesh, gx, gy, cells, facing),
        "Whole-built two-cell purple beer counter partition: original printed façade, beveled wood slab, supported ribbed footstep, three chrome beer engines with black levers, trays, six hollow mugs and green bottle",
    )
