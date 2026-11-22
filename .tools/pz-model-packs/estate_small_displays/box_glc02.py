"""Finite GLC-02 decorated rolling case and floor-standing gift bouquet."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture02_50", "robin_furniture02_51"}
CANONICAL = "robin_furniture02_51"
PREFIX = "estate_glc02_box_"
K = 78.383666


def _canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _field(canvas, fallback):
    result = Image.new("RGBA", canvas.size, (*fallback, 255))
    src, dst = canvas.load(), result.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = src[x, y]
            if a:
                inverse = 255 - a
                dst[x, y] = (
                    (r * a + fallback[0] * inverse + 127) // 255,
                    (g * a + fallback[1] * inverse + 127) // 255,
                    (b * a + fallback[2] * inverse + 127) // 255,
                    255,
                )
    return result


def _uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _projected(mesh, material):
    output = []
    for points, key, uv in mesh.faces:
        if key == material:
            uv = [_uv(point) for point in points]
        output.append((points, key, uv))
    mesh.faces = output


def _box(mesh, bounds, materials):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for side, points in (
        ("-z", (a, d, c, b)),
        ("+z", (e, f, g, h)),
        ("-y", (a, b, f, e)),
        ("+y", (d, h, g, c)),
        ("-x", (a, e, h, d)),
        ("+x", (b, c, g, f)),
    ):
        mesh.face(points, materials.get(side, materials.get("all")))


def _round_outline(cx, cy, width, depth, corner):
    x0, x1 = cx - width / 2, cx + width / 2
    y0, y1 = cy - depth / 2, cy + depth / 2
    c = min(corner, width * 0.24, depth * 0.24)
    return [
        (x0 + c, y0),
        (x1 - c, y0),
        (x1, y0 + c),
        (x1, y1 - c),
        (x1 - c, y1),
        (x0 + c, y1),
        (x0, y1 - c),
        (x0, y0 + c),
    ]


def _rounded_case(mesh, center, size, levels, materials, corner):
    cx, cy = center
    width, depth = size
    rows = [
        _round_outline(
            cx + (level[4] if len(level) > 4 else 0),
            cy,
            level[1],
            level[2],
            corner * level[3],
        )
        for level in levels
    ]
    bottom = [(x, y, levels[0][0]) for x, y in rows[0]]
    top = [(x, y, levels[-1][0]) for x, y in rows[-1]]
    mesh.face(list(reversed(bottom)), materials["bottom"])
    mesh.face(top, materials["top"])
    for row in range(len(levels) - 1):
        z0, z1 = levels[row][0], levels[row + 1][0]
        low = [(x, y, z0) for x, y in rows[row]]
        high = [(x, y, z1) for x, y in rows[row + 1]]
        for i in range(8):
            j = (i + 1) % 8
            mx = (
                rows[row][i][0] + rows[row][i][1] + rows[row][j][0] + rows[row][j][1]
            ) / 4
            material = materials["front"] if mx > cy else materials["side"]
            if i == 0:
                material = materials["back"]
            elif i in (2, 3):
                material = materials["side"]
            elif i in (4, 5):
                material = materials["front"]
            else:
                material = materials["back"]
            mesh.face([low[i], low[j], high[j], high[i]], material)


def _open_wrap(
    mesh, cx, cy, bottom_size, top_size, z0, z1, floor_z, material, printed_rear, inner
):
    bx, by = bottom_size[0] / 2, bottom_size[1] / 2
    tx, ty = top_size[0] / 2, top_size[1] / 2
    outer0 = [
        (cx - bx, cy - by, z0),
        (cx + bx, cy - by, z0),
        (cx + bx, cy + by, z0),
        (cx - bx, cy + by, z0),
    ]
    outer1 = [
        (cx - tx, cy - ty, z1),
        (cx + tx, cy - ty, z1),
        (cx + tx, cy + ty, z1),
        (cx - tx, cy + ty, z1),
    ]
    inner1 = [
        (cx - tx + 0.025, cy - ty + 0.025, z1),
        (cx + tx - 0.025, cy - ty + 0.025, z1),
        (cx + tx - 0.025, cy + ty - 0.025, z1),
        (cx - tx + 0.025, cy + ty - 0.025, z1),
    ]
    inner0 = [
        (cx - bx + 0.025, cy - by + 0.025, floor_z),
        (cx + bx - 0.025, cy - by + 0.025, floor_z),
        (cx + bx - 0.025, cy + by - 0.025, floor_z),
        (cx - bx + 0.025, cy + by - 0.025, floor_z),
    ]
    inside_bottom = inner0
    mesh.face(inside_bottom, inner)
    mesh.face(list(reversed(outer0)), inner)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [outer0[i], outer0[j], outer1[j], outer1[i]],
            material if i in (1, 2) else printed_rear,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        mesh.face([inner1[i], inner1[j], inner0[j], inner0[i]], inner)
        mesh.face([outer1[i], outer1[j], inner1[j], inner1[i]], inner)


def _cylinder_x(mesh, x0, x1, y, z, radius, material, sides=10):
    first = [
        (
            x0,
            y + radius * math.cos(i * math.tau / sides),
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    second = [(x1, py, pz) for _, py, pz in first]
    mesh.face(list(reversed(first)), material)
    mesh.face(second, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([first[i], first[j], second[j], second[i]], material)


def _reflect_diagonal(mesh, dx, dy):
    result = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        points, uv = list(reversed(points)), list(reversed(uv))
        result.face(
            [(y + dx, x + dy, z) for x, y, z in points],
            material,
            uv,
            [(ny, nx, nz) for nx, ny, nz in reversed(normals)] if normals else None,
        )
    return result


def _build(name, canvas, images):
    k = lambda part: f"{PREFIX}{name}_{part}"
    mat = {
        part: k(part)
        for part in (
            "source",
            "case_back",
            "teal",
            "metal",
            "dark",
            "pink",
            "lavender",
            "paper",
            "leaf",
            "flower_orange",
            "flower_pink",
            "gold",
            "white",
            "paper_stripe",
            "case_rib",
        )
    }
    images[mat["source"]] = _field(canvas, (15, 126, 115))
    images[mat["case_back"]] = Image.new("RGBA", (8, 8), (11, 91, 86, 255))
    images[mat["teal"]] = Image.new("RGBA", (8, 8), (21, 132, 122, 255))
    images[mat["metal"]] = Image.new("RGBA", (8, 8), (199, 202, 197, 255))
    images[mat["dark"]] = Image.new("RGBA", (8, 8), (25, 37, 37, 255))
    images[mat["pink"]] = Image.new("RGBA", (8, 8), (189, 39, 134, 255))
    images[mat["lavender"]] = Image.new("RGBA", (8, 8), (151, 118, 215, 255))
    images[mat["paper"]] = Image.new("RGBA", (8, 8), (231, 209, 201, 255))
    images[mat["leaf"]] = Image.new("RGBA", (8, 8), (45, 119, 72, 255))
    images[mat["flower_orange"]] = Image.new("RGBA", (8, 8), (229, 141, 68, 255))
    images[mat["flower_pink"]] = Image.new("RGBA", (8, 8), (218, 108, 165, 255))
    images[mat["gold"]] = Image.new("RGBA", (8, 8), (219, 163, 61, 255))
    images[mat["white"]] = Image.new("RGBA", (8, 8), (229, 226, 220, 255))

    images[mat["case_rib"]] = Image.new("RGBA", (6, 6), (30, 119, 110, 255))
    paper_back = Image.new("RGBA", (32, 40))
    for y in range(40):
        for x in range(32):
            phase = (x + y // 7) % 12
            color = (
                (179, 91, 100)
                if phase < 3
                else (224, 174, 151)
                if phase < 5
                else (242, 218, 195)
            )
            paper_back.putpixel((x, y), (*color, 255))
    images[mat["paper_stripe"]] = paper_back

    mesh = Mesh()
    cx, cy = -0.166, -0.106
    x0, x1 = cx - 0.35, cx + 0.35
    y0, y1 = cy - 0.15, cy + 0.15
    _rounded_case(
        mesh,
        (cx, cy),
        (0.70, 0.30),
        (
            (0.06, 0.64, 0.24, 0.82),
            (0.10, 0.70, 0.30, 1),
            (0.74, 0.70, 0.30, 1, 0),
            (0.88, 0.69, 0.29, 1, 0.012),
            (0.97, 0.60, 0.22, 1, 0.060),
        ),
        {
            "bottom": mat["case_back"],
            "top": mat["source"],
            "front": mat["source"],
            "side": mat["teal"],
            "back": mat["case_back"],
        },
        0.055,
    )

    # The rear half has molded ribs and the belt wraps the rounded corners.
    for x in (cx - 0.23, cx - 0.14, cx + 0.14, cx + 0.23):
        for low, high in ((0.16, 0.548), (0.611, 0.862)):
            _box(
                mesh,
                (x - 0.014, x + 0.014, y0 - 0.012, y0 + 0.004, low, high),
                {"all": mat["case_rib"]},
            )
    for x in (x0 + 0.035, x1 - 0.062):
        for y in (y0 + 0.013, y1 - 0.027):
            _box(
                mesh, (x, x + 0.032, y, y + 0.014, 0.828, 0.912), {"all": mat["metal"]}
            )
            _box(mesh, (x, x + 0.028, y, y + 0.014, 0.14, 0.211), {"all": mat["metal"]})
    belt = {key: mat["pink"] for key in ("top", "bottom", "side", "front", "back")}
    _rounded_case(
        mesh,
        (cx, cy),
        (0.718, 0.317),
        ((0.563, 0.718, 0.317, 1), (0.592, 0.718, 0.317, 1)),
        belt,
        0.057,
    )
    _box(
        mesh,
        (cx - 0.051, cx + 0.051, y0 - 0.022, y0 - 0.007, 0.549, 0.608),
        {"all": mat["metal"]},
    )
    _box(
        mesh,
        (cx - 0.031, cx + 0.031, y0 - 0.028, y0 - 0.018, 0.559, 0.599),
        {"all": mat["dark"]},
    )

    # Top carry grip is recessed in a metal-trimmed well; no extended pull rod
    # is visible in either original facing.
    hx = cx + 0.063
    _box(
        mesh,
        (hx - 0.115, hx + 0.115, cy - 0.035, cy + 0.035, 0.969, 0.977),
        {"all": mat["metal"]},
    )
    _box(
        mesh,
        (hx - 0.085, hx + 0.085, cy - 0.020, cy + 0.020, 0.977, 0.984),
        {"all": mat["dark"]},
    )
    _box(
        mesh,
        (hx - 0.064, hx + 0.064, cy - 0.012, cy + 0.012, 0.984, 1.005),
        {"all": mat["dark"]},
    )
    for x in (hx - 0.07, hx + 0.055):
        _box(
            mesh,
            (x, x + 0.015, cy - 0.025, cy + 0.025, 0.968, 0.99),
            {"all": mat["metal"]},
        )

    # Side locks and short reinforced straps join the shell, not floating decals.
    for y in (cy - 0.09, cy + 0.09):
        _box(
            mesh,
            (x1, x1 + 0.012, y - 0.025, y + 0.025, 0.47, 0.67),
            {"all": mat["dark"]},
        )
        _box(
            mesh,
            (x1 + 0.012, x1 + 0.020, y - 0.024, y + 0.024, 0.55, 0.61),
            {"all": mat["source"]},
        )

    # Two small suitcase wheels and their forward-angled mounting arms.
    for x, y in ((-0.276, 0.192), (-0.175, 0.090)):
        mesh.segment((x, 0.035, 0.12), (x, y - 0.015, 0.10), 0.014, mat["metal"], 8)
        _cylinder_x(mesh, x - 0.025, x + 0.025, y, 0.045, 0.045, mat["dark"], 10)
        _box(
            mesh,
            (x - 0.031, x + 0.031, y - 0.024, y + 0.024, 0.085, 0.105),
            {"all": mat["metal"]},
        )

    # A small lilac present and the taller striped flower wrap sit together
    # beside the case, each with a finite base at Z=0.
    gx, gy = 0.14, -0.05
    _box(
        mesh,
        (gx - 0.125, gx + 0.125, gy - 0.10, gy + 0.10, 0, 0.30),
        {
            "-x": mat["lavender"],
            "+x": mat["source"],
            "-y": mat["lavender"],
            "+y": mat["source"],
            "+z": mat["source"],
            "-z": mat["lavender"],
        },
    )
    _box(
        mesh,
        (gx - 0.125, gx + 0.125, gy - 0.10, gy + 0.10, 0.28, 0.305),
        {"all": mat["source"]},
    )
    _box(
        mesh,
        (gx - 0.016, gx + 0.016, gy - 0.10, gy + 0.10, 0.30, 0.318),
        {"all": mat["source"]},
    )
    _box(
        mesh,
        (gx - 0.125, gx + 0.125, gy - 0.014, gy + 0.014, 0.30, 0.318),
        {"all": mat["source"]},
    )
    _box(
        mesh,
        (gx - 0.05, gx + 0.05, gy - 0.04, gy + 0.04, 0.305, 0.325),
        {"all": mat["source"]},
    )

    fx, fy = 0.30, 0.01
    _open_wrap(
        mesh,
        fx,
        fy,
        (0.23, 0.15),
        (0.36, 0.22),
        0,
        0.47,
        0.055,
        mat["source"],
        mat["paper_stripe"],
        mat["paper"],
    )
    # A second small printed parcel is tucked behind the wrapper.
    px, py = 0.445, -0.185
    _box(
        mesh,
        (px - 0.09, px + 0.09, py - 0.07, py + 0.07, 0, 0.36),
        {
            "-x": mat["paper"],
            "+x": mat["source"],
            "-y": mat["paper"],
            "+y": mat["source"],
            "+z": mat["source"],
            "-z": mat["paper"],
        },
    )
    _box(
        mesh,
        (px - 0.09, px + 0.09, py - 0.07, py + 0.07, 0.34, 0.365),
        {"all": mat["source"]},
    )
    _box(
        mesh,
        (px - 0.012, px + 0.012, py - 0.07, py + 0.07, 0.34, 0.373),
        {"all": mat["source"]},
    )
    _box(
        mesh,
        (px - 0.09, px + 0.09, py - 0.012, py + 0.012, 0.34, 0.373),
        {"all": mat["source"]},
    )

    # Stems enter the wrap and support a compact cluster of distinct rounded
    # orange, cream and pink flower heads with leaves between them.
    flower_specs = [
        (-0.105, -0.045, 0.57, 0.052, mat["flower_orange"]),
        (-0.035, -0.075, 0.62, 0.050, mat["gold"]),
        (0.035, -0.055, 0.58, 0.054, mat["flower_pink"]),
        (0.105, -0.035, 0.63, 0.050, mat["flower_orange"]),
        (-0.075, 0.035, 0.65, 0.055, mat["gold"]),
        (0.000, 0.035, 0.67, 0.053, mat["flower_orange"]),
        (0.075, 0.040, 0.61, 0.053, mat["flower_pink"]),
        (-0.035, 0.100, 0.59, 0.048, mat["flower_orange"]),
        (0.040, 0.105, 0.63, 0.050, mat["gold"]),
    ]
    for dx, dy, z, radius, material in flower_specs:
        x, y = fx + dx, fy + dy
        mesh.segment((x, y, 0.055), (x, y, z - radius * 0.65), 0.006, mat["leaf"], 6)
        mesh.ellipsoid(
            x, y, z, radius, radius * 0.86, radius * 0.72, material, sides=6, rings=2
        )
        for angle in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            lx = x + math.cos(angle) * radius * 0.75
            ly = y + math.sin(angle) * radius * 0.75
            mesh.ellipsoid(
                lx,
                ly,
                z,
                radius * 0.38,
                radius * 0.25,
                radius * 0.16,
                mat["leaf"],
                sides=5,
                rings=2,
            )

    _projected(mesh, mat["source"])
    return mesh, mat


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (props.get("GroupName"), props.get("CustomName")) != ("Ro-Miku GLC-02", "Box"):
        raise ValueError(f"Unexpected GLC-02 metadata: {props}")
    if props.get("Facing") not in ("S", "E"):
        raise ValueError(f"Unexpected GLC-02 facing: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing: {values}/{image.size}")
    if source_art is None or CANONICAL not in source_art:
        raise ValueError("Canonical S-facing source required")
    canvas = _canvas(values, image)
    mesh, mat = _build(name, canvas, images)
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh, -0.015625, 0.015625)
    _projected(mesh, mat["source"])
    return (
        mesh,
        "Decorated hard-shell rolling suitcase with source-faithful gift boxes and supported wrapped bouquet",
    )
