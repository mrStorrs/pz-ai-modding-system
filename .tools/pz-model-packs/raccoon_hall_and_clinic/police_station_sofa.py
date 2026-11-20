"""Source-matched tufted two-seat police-station sofa."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "police_station_sofa_"
NAMES = {f"shisan_rpd6_{i}" for i in range(92, 96)}
CELLS = [(0, 0), (0, 1)]


def source_canvas(source_art, name):
    values, art = source_art[name]
    _, _, _, _, ox, oy, ow, oh = values
    canvas = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (ox, oy))
    return canvas


def sampled(images, key, image, crop, fallback, brighten=1.0):
    if key not in images:
        patch = image.crop(crop).convert("RGBA")
        opaque = Image.new("RGBA", patch.size, fallback + (255,))
        opaque.alpha_composite(patch)
        opaque = opaque.resize((64, 64), Image.Resampling.BICUBIC)
        if brighten != 1:
            opaque.putdata(
                [
                    tuple(min(255, round(v * brighten)) for v in p[:3]) + (p[3],)
                    for p in opaque.getdata()
                ]
            )
        images[key] = opaque
    return key


def solid(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (64, 64), color + (255,))
    return key


def box(mesh, bounds, material):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for i in range(start, len(mesh.faces)):
        ps, key, _ = mesh.faces[i]
        mesh.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def rounded_rect(x0, x1, y0, y1, r, z, inset=0):
    x0 += inset
    x1 -= inset
    y0 += inset
    y1 -= inset
    r = max(0.001, r - inset * 0.5)
    pts = []
    for cx, cy, start in (
        (x1 - r, y0 + r, -90),
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, 90),
        (x0 + r, y0 + r, 180),
    ):
        for step in range(4):
            a = math.radians(start + step * 30)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return pts


def padded_seat(mesh, bounds, z0, height, material, uvmaterial=None):
    start = len(mesh.faces)
    x0, x1, y0, y1 = bounds
    specs = ((0, 0.0), (0.02, 0.01), (0.035, 0.035), (height - 0.02, 0.065))
    rings = [rounded_rect(x0, x1, y0, y1, 0.11, z0 + z, inset) for z, inset in specs]
    mesh.face(rings[0][::-1], material)
    for low, high in zip(rings, rings[1:]):
        for i in range(len(low)):
            j = (i + 1) % len(low)
            mesh.face([low[i], low[j], high[j], high[i]], material)
    center = ((x0 + x1) / 2, (y0 + y1) / 2, z0 + height)
    for i in range(len(rings[-1])):
        j = (i + 1) % len(rings[-1])
        mesh.face([center, rings[-1][i], rings[-1][j]], material)
    for i, (points, key, uv) in enumerate(mesh.faces[start:], start):
        mesh.faces[i] = (
            points,
            key,
            [((p[1] + 0.2) / 2.4, (p[0] + 0.6) / 1.2) for p in points],
        )


def rounded_cushion_side(
    mesh, cx, cy, cz, rx, ry, rz, material, sides=16, rings=8, back_material=None
):
    start = len(mesh.faces)
    mesh.ellipsoid(cx, cy, cz, rx, ry, rz, material, sides, rings)
    for i, (points, key, uv) in enumerate(mesh.faces[start:], start):
        if back_material is not None and sum(p[0] for p in points) / len(points) < cx:
            key = back_material
        mesh.faces[i] = (
            points,
            key,
            [((p[1] + 0.2) / 2.4, (p[2] + 0.1) / 1.5) for p in points],
        )


def tufted_back(mesh, colors):
    y_steps, z_steps = 28, 12
    nodes = [
        (j / 7 + (i % 2) / 14, z)
        for i, z in enumerate((0.36, 0.64, 0.87))
        for j in range(1, 7)
    ]
    rows = []
    for j in range(z_steps + 1):
        v = j / z_steps
        front, back = [], []
        for i in range(y_steps + 1):
            u = i / y_steps
            y = 0.07 + 1.86 * u
            upper = 1.21 + 0.12 * math.sin(math.pi * u) ** 0.60
            z = 0.41 + (upper - 0.41) * v
            smooth_edge = math.sin(math.pi * u) * math.sin(math.pi * v)
            inward = max(
                (
                    0.025 * math.exp(-((u - a) ** 2 / 0.0016 + (v - b) ** 2 / 0.013))
                    for a, b in nodes
                ),
                default=0,
            )
            x = -0.155 - v * 0.079 + 0.061 * smooth_edge - inward
            front.append((x, y, z))
            back.append((-0.409 - v * 0.037 - 0.014 * smooth_edge, y, z))
        rows.append((front, back))
    for j, ((front0, back0), (front1, back1)) in enumerate(zip(rows, rows[1:])):
        v0, v1 = j / z_steps, (j + 1) / z_steps
        for i in range(y_steps):
            right = i + 1
            u0, u1 = i / y_steps, right / y_steps
            uv = ((u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1))
            mesh.face(
                [front0[i], front0[right], front1[right], front1[i]],
                colors["leather"],
                uv,
            )
            mesh.face(
                [back1[i], back1[right], back0[right], back0[i]],
                colors["leather_back"],
                uv[::-1],
            )
        mesh.face([front0[0], front1[0], back1[0], back0[0]], colors["leather"])
        mesh.face([back0[-1], back1[-1], front1[-1], front0[-1]], colors["leather"])
    for row, top in ((rows[0], False), (rows[-1], True)):
        front, back = row
        for i in range(y_steps):
            corners = [front[i], front[i + 1], back[i + 1], back[i]]
            mesh.face(corners if top else corners[::-1], colors["piping"])
    for u, v in nodes:
        upper = 1.21 + 0.12 * math.sin(math.pi * u) ** 0.60
        z = 0.41 + (upper - 0.41) * v
        x = (
            -0.155
            - v * 0.079
            + 0.061 * math.sin(math.pi * u) * math.sin(math.pi * v)
            - 0.024
        )
        mesh.ellipsoid(
            x, 0.07 + 1.86 * u, z, 0.016, 0.013, 0.012, colors["button"], 8, 4
        )


def upholstery(images, source_art):
    e94 = source_canvas(source_art, "shisan_rpd6_94")
    e95 = source_canvas(source_art, "shisan_rpd6_95")
    w92 = source_canvas(source_art, "shisan_rpd6_92")
    return {
        "leather": sampled(
            images,
            PREFIX + "source_tufted_leather",
            e94,
            (47, 162, 61, 176),
            (48, 56, 60),
            1.13,
        ),
        "leather_high": sampled(
            images,
            PREFIX + "source_worn_highlights",
            e94,
            (54, 165, 67, 179),
            (92, 95, 96),
            1.45,
        ),
        "leather_back": sampled(
            images,
            PREFIX + "source_sofa_back",
            w92,
            (60, 201, 79, 219),
            (39, 44, 47),
            1.25,
        ),
        "leather_dark": sampled(
            images,
            PREFIX + "source_shadowed_seams",
            e95,
            (67, 204, 78, 215),
            (34, 37, 38),
            0.95,
        ),
        "wood": sampled(
            images, PREFIX + "source_sofa_legs", e95, (78, 231, 88, 242), (41, 34, 22)
        ),
        "brass": sampled(
            images,
            PREFIX + "source_brass_feet",
            e94,
            (77, 226, 87, 238),
            (127, 103, 54),
            1.1,
        ),
        "button": solid(images, PREFIX + "tuft_button", (36, 39, 40)),
        "piping": solid(images, PREFIX + "welting", (74, 77, 78)),
    }


def sofa(images, source_art):
    c = upholstery(images, source_art)
    m = Mesh()
    # Upholstered base carries the cushions while leaving the space between feet open.
    box(m, (-0.37, 0.39, 0.04, 1.96, 0.28, 0.51), c["leather_back"])
    for y in (0.10, 1.90):
        box(m, (-0.40, 0.39, y - 0.085, y + 0.085, 0.42, 0.72), c["leather"])
    # Two individually padded seat cushions with rounded corners and lifted crowns.
    padded_seat(m, (-0.29, 0.32, 0.10, 0.98), 0.49, 0.16, c["leather"])
    padded_seat(m, (-0.29, 0.32, 1.02, 1.90), 0.49, 0.16, c["leather"])
    tufted_back(m, c)
    # Rolled padded arms wrap the seat ends and tie into both the back and front apron.
    for end_y in (-0.04, 2.04):
        arm_bounds = (-0.32, 0.34, end_y - 0.10, end_y + 0.10, 0.31, 0.77)
        box(m, arm_bounds, c["leather_back"])
        rounded_cushion_side(
            m, 0.02, end_y, 0.77, 0.42, 0.15, 0.16, c["leather"], 16, 8
        )
        # Broad leather arm faces are formed by the roll, with subtle outer welt seams.
        m.segment((-0.33, end_y, 0.75), (0.34, end_y, 0.75), 0.009, c["piping"], 10)
    # Front upholstery apron with two low horizontal seams under the cushion edge.
    box(m, (0.37, 0.45, 0, 2, 0.29, 0.54), c["leather"])
    for z in (0.405, 0.445):
        m.segment((0.449, 0.08, z), (0.449, 1.92, z), 0.008, c["leather_dark"], 8)
    # Six short splayed wooden feet with small brass ferrules reach the floor.
    for x in (-0.27, 0.28):
        for y in (0.13, 1.0, 1.87):
            top = (x, y, 0.41)
            bottom = (
                x + (0.022 if x > 0 else -0.022),
                y + (0.02 if y > 1 else -0.02),
                0.018,
            )
            m.segment(bottom, top, 0.027, c["wood"], 8)
            m.frustum(bottom[0], bottom[1], 0, 0.030, 0.027, 0.045, c["brass"], 10)
    m.smooth([c["leather"], c["leather_back"]])
    # Keep the two source cells centered on their shared y=1 boundary.
    fitted = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        mapped = [(0.74 * x, 0.69 * (y - 1) + 1, 0.84 * z) for x, y, z in ps]
        normals = m.face_normals.get(i)
        if normals:
            converted = [(nx / 0.74, ny / 0.69, nz / 0.84) for nx, ny, nz in normals]
            normals = [
                tuple(v / math.sqrt(sum(q * q for q in n)) for v in n)
                for n in converted
            ]
        fitted.face(mapped, key, uv, normals)
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "Police Station Sofa requires all four verified source sprites"
        )
    whole_e = sofa(images, source_art)
    facing = props.get("Facing")
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if facing == "E":
        whole = whole_e
    elif facing == "W":
        whole = whole_e.transformed(180, dx=0, dy=2)
    else:
        raise ValueError(f"Unexpected Police station sofa facing {facing!r}")
    cells = CELLS
    local = whole.transformed(dx=-gx, dy=-gy)
    relative = [(x - gx, y - gy) for x, y in cells]
    section = partition(local, {"SpriteGridPos": "0,0", "_GridCells": relative})
    return (
        section,
        "exclusive source-grid section of the two-seat tufted sofa, its legs, and upholstered arms",
    )
