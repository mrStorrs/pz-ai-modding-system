"""Broken-in two-cell cast-iron-and-wood discard bench with source-fitted planks."""

import math
import random
import statistics

from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_wasteland_{i}" for i in range(60, 64)}
PREFIX = "wasteland_discard_bench_"
K = 78.383666
SOURCE_U0 = -64
CAMERA = (0.519615, 0.69282, 0.5)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(_dot(n, n))
    if length < 1e-10:
        raise ValueError("degenerate bench face")
    return tuple(c / length for c in n)


def _swatch(images, key, samples, seed, contrast=1.0):
    if key in images:
        return
    if not samples:
        raise ValueError("no source samples for " + key)
    rgb = tuple(int(statistics.median(p[i] for p in samples)) for i in range(3))
    rng = random.Random(seed)
    out = Image.new("RGBA", (32, 32))
    for y in range(32):
        row = rng.randrange(-5, 6)
        for x in range(32):
            noise = row + rng.randrange(-3, 4)
            out.putpixel(
                (x, y),
                tuple(max(0, min(255, round(c * contrast + noise))) for c in rgb)
                + (255,),
            )
    images[key] = out


def _source_art(art, facing):
    names = (
        ("shisan_wasteland_60", "shisan_wasteland_61")
        if facing == "S"
        else ("shisan_wasteland_63", "shisan_wasteland_62")
    )
    field = Image.new("RGBA", (256, 320))
    samples = []
    for name in names:
        values, image = art[name]
        grid = (
            (0, 0)
            if name in ("shisan_wasteland_60", "shisan_wasteland_63")
            else ((1, 0) if facing == "S" else (0, 1))
        )
        gx, gy = grid
        x = values[4] + 64 * (gx - gy) - SOURCE_U0
        y = values[5] + 32 * (gx + gy)
        field.alpha_composite(image, (x, y))
        for rgba in image.getdata():
            r, g, b, a = rgba
            if a >= 200:
                samples.append((r, g, b))
    # Preserve the original cutout gaps so a source-projected plank cannot paint
    # opaque black across a real opening when the camera fit differs by a pixel.
    return field, samples


def _materials(images, art, facing):
    prefix = PREFIX + facing + "_"
    source_key = prefix + "source_wood"
    if source_key in images:
        return source_key
    field, samples = _source_art(art, facing)
    images[source_key] = field
    images[prefix + "source_iron"] = field.copy()
    wood = [
        p for p in samples if p[0] > 48 and p[0] > p[1] * 1.24 and p[1] > p[2] * 1.18
    ]
    iron = [p for p in samples if max(p) < 82]
    _swatch(images, prefix + "wood_edge", wood, 6180 + ord(facing), 0.88)
    _swatch(images, prefix + "iron", iron, 6190 + ord(facing), 0.95)
    _swatch(images, prefix + "screw", iron, 6200 + ord(facing), 0.75)
    return source_key


def _projected_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y) - SOURCE_U0
    v = 224 + 32 * (x + y) - K * z
    return (max(0.0, min(1.0, u / 255)), max(0.0, min(1.0, v / 319)))


def _texture_faces(mesh, images, facing):
    prefix = PREFIX + facing + "_"
    for index, (points, material, uv) in enumerate(mesh.faces):
        normal = _normal(points)
        if material == "wood_raw":
            if _dot(normal, CAMERA) > 0.06:
                mesh.faces[index] = (
                    points,
                    prefix + "source_wood",
                    [_projected_uv(p) for p in points],
                )
            else:
                mesh.faces[index] = (
                    points,
                    prefix + "wood_edge",
                    [(0.5, 0.5)] * len(points),
                )
        elif material == "iron_raw":
            if _dot(normal, CAMERA) > 0.06:
                mesh.faces[index] = (
                    points,
                    prefix + "source_iron",
                    [_projected_uv(p) for p in points],
                )
            else:
                mesh.faces[index] = (
                    points,
                    prefix + "iron",
                    [(0.5, 0.5)] * len(points),
                )
        elif material == "screw_raw":
            if _dot(normal, CAMERA) > 0.06:
                mesh.faces[index] = (
                    points,
                    prefix + "source_iron",
                    [_projected_uv(p) for p in points],
                )
            else:
                mesh.faces[index] = (
                    points,
                    prefix + "screw",
                    [(0.5, 0.5)] * len(points),
                )


def _face(mesh, points, key, uv=None):
    if len(points) < 3:
        return
    if uv is None:
        uv = [(0.5, 0.5)] * len(points)
    mesh.face(points, key, uv)


def _slat(mesh, x0, x1, y0, y1, z0, z1, wear=0.012):
    # Each weathered board is a closed, bevel-edged solid, with a fitted top print.
    c = min(wear, (x1 - x0) * 0.04, (y1 - y0) * 0.12)
    plan = [
        (x0 + c, y0),
        (x1 - c, y0),
        (x1, y0 + c),
        (x1, y1 - c),
        (x1 - c, y1),
        (x0 + c, y1),
        (x0, y1 - c),
        (x0, y0 + c),
    ]
    lower = [(x, y, z0) for x, y in plan]
    upper = [
        (x + (c * 0.35 if i in (0, 5) else -c * 0.35 if i in (1, 4) else 0), y, z1)
        for i, (x, y) in enumerate(plan)
    ]
    _face(mesh, lower[::-1], "wood_raw")
    _face(mesh, upper, "wood_raw", [_projected_uv(p) for p in upper])
    for i in range(len(plan)):
        j = (i + 1) % len(plan)
        _face(mesh, [lower[i], lower[j], upper[j], upper[i]], "wood_raw")


def _panel(mesh, x0, x1, z0, z1, y_bottom, y_top, thickness=0.06, chamfer=0.012):
    # Broad plank face slopes rearward with height; its back is finite and closed.
    xL, xR = x0 + chamfer, x1 - chamfer
    front = [
        (xL, y_bottom, z0),
        (xL, y_top, z1),
        (xR, y_top, z1),
        (xR, y_bottom, z0),
    ]
    rear = [(x, y - thickness, z) for x, y, z in front]
    _face(mesh, front, "wood_raw", [_projected_uv(p) for p in front])
    _face(mesh, rear[::-1], "wood_raw")
    for i in range(4):
        j = (i + 1) % 4
        _face(mesh, [front[i], rear[i], rear[j], front[j]], "wood_raw")


def _tube_path(mesh, points, radius, material="iron_raw", sides=8, closed=False):
    path = [tuple(p) for p in points]
    if len(path) < 2:
        return
    rows = []
    for i, p in enumerate(path):
        before = path[(i - 1) % len(path)] if closed else path[max(0, i - 1)]
        after = path[(i + 1) % len(path)] if closed else path[min(len(path) - 1, i + 1)]
        tangent = tuple(after[j] - before[j] for j in range(3))
        length = math.sqrt(_dot(tangent, tangent))
        tangent = tuple(v / length for v in tangent)
        ref = (1, 0, 0) if abs(tangent[0]) < 0.8 else (0, 1, 0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        ul = math.sqrt(_dot(u, u))
        u = tuple(v / ul for v in u)
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        rows.append(
            [
                tuple(
                    p[j]
                    + radius
                    * (
                        u[j] * math.cos(k * math.tau / sides)
                        + v[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    if not closed:
        _face(mesh, list(reversed(rows[0])), material)
        _face(mesh, rows[-1], material)
    pairs = zip(rows, rows[1:] + rows[:1]) if closed else zip(rows, rows[1:])
    for row0, row1 in pairs:
        for j in range(sides):
            k = (j + 1) % sides
            _face(mesh, [row0[j], row0[k], row1[k], row1[j]], material)


def _screw(mesh, a, b, radius=0.011):
    _tube_path(mesh, [a, b], radius, "screw_raw", 8)


def _rod(mesh, a, b, radius=0.026):
    _tube_path(mesh, [a, b], radius, "iron_raw", 8)


def _curve(mesh, points, radius=0.027, closed=False):
    _tube_path(mesh, points, radius, "iron_raw", 8, closed)


def _east_facing(mesh):
    # Preserve the source's world-oriented grid direction while exposing the
    # same physical front toward the east-facing source camera.
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [(y, x, z) for x, y, z in reversed(points)], material, list(reversed(uv))
        )
    return out


def _bench(images, art, facing):
    model = Mesh()
    # Three separated seat boards and two separated back boards match the worn source.
    left, right = -0.20, 1.40
    seat_z, wood_thick = 0.55, 0.065
    seat_rows = ((-0.28, -0.105), (-0.085, 0.09), (0.11, 0.285))
    for i, (y0, y1) in enumerate(seat_rows):
        trim_left = (0.012, 0.026, 0.008)[i]
        trim_right = (0.018, 0.008, 0.022)[i]
        _slat(
            model,
            left + trim_left,
            right - trim_right,
            y0,
            y1,
            seat_z - wood_thick,
            seat_z,
            wear=0.014 + i * 0.002,
        )
    back_rows = ((0.74, 0.88), (0.91, 1.07))
    for i, (z0, z1) in enumerate(back_rows):
        # A small rearward lean and uneven end wear are visible in both facing sources.
        y0 = -0.27 - 0.11 * (z0 - 0.74)
        y1 = -0.27 - 0.11 * (z1 - 0.74)
        _panel(
            model,
            left + (0.012 if i == 0 else 0.028),
            right - (0.022 if i == 0 else 0.008),
            z0,
            z1,
            y0,
            y1,
            thickness=0.065,
            chamfer=0.02,
        )
    # Cast-iron end frames support each seat end, backrest and armrest.
    frame_xs = (-0.20, 1.30)
    for x in frame_xs:
        # Front and rear legs meet flared feet and continue into the side frame.
        _curve(
            model,
            [
                (x, 0.40, 0.025),
                (x, 0.37, 0.16),
                (x, 0.32, 0.34),
                (x, 0.26, 0.49),
                (x, 0.20, 0.56),
            ],
            0.032,
        )
        _curve(
            model,
            [
                (x, -0.25, 0.025),
                (x, -0.255, 0.20),
                (x, -0.26, 0.42),
                (x, -0.275, 0.68),
                (x, -0.31, 0.97),
                (x, -0.33, 1.09),
            ],
            0.034,
        )
        # Side crossmembers bear the slats, so the seat and frame are physically joined.
        _curve(
            model,
            [(x, -0.255, 0.525), (x, -0.12, 0.555), (x, 0.04, 0.56), (x, 0.20, 0.535)],
            0.031,
        )
        # Curved arm rail and its forward drop are continuous and supported at both ends.
        _curve(
            model,
            [
                (x, -0.305, 0.78),
                (x, -0.28, 0.82),
                (x, -0.18, 0.825),
                (x, -0.02, 0.81),
                (x, 0.13, 0.785),
                (x, 0.28, 0.74),
                (x, 0.32, 0.68),
                (x, 0.24, 0.58),
            ],
            0.034,
        )
        _curve(model, [(x, -0.29, 0.78), (x, -0.30, 1.07)], 0.035)
        # Forged oval scroll beneath the arm, tied back into the seat-height rail.
        scroll = [
            (x, -0.09 + 0.09 * math.cos(t), 0.66 + 0.07 * math.sin(t))
            for t in [i * math.tau / 20 for i in range(20)]
        ]
        _curve(model, scroll, 0.022, closed=True)
        _curve(model, [(x, -0.19, 0.63), (x, -0.24, 0.59), (x, -0.25, 0.54)], 0.025)
        _curve(model, [(x, 0.20, 0.52), (x, 0.29, 0.39), (x, 0.37, 0.20)], 0.025)
        # A diagonal end-frame brace resists racking; its ends are embedded in both legs.
        _curve(
            model,
            [(x, -0.24, 0.16), (x, -0.10, 0.29), (x, 0.12, 0.44), (x, 0.28, 0.52)],
            0.022,
        )
        # Low flared cast feet contact the floor at Z=0.
        for y in (-0.25, 0.40):
            model.box(x - 0.039, x + 0.039, y - 0.030, y + 0.030, 0, 0.026, "iron_raw")
            model.ellipsoid(
                x, y, 0.032, 0.075, 0.055, 0.032, "iron_raw", sides=10, rings=4
            )
            _curve(model, [(x, y, 0.02), (x, y, 0.07)], 0.043)
    # Two long iron bearers support all three seat slats and meet both end frames.
    for y in (-0.20, 0.22):
        _curve(
            model,
            [
                (left + 0.02, y, 0.485),
                (0.10, y, 0.487),
                (0.50, y, 0.49),
                (0.90, y, 0.487),
                (right - 0.02, y, 0.485),
            ],
            0.025,
        )
    # A concealed middle upright supports the long back and central seat joints.
    _curve(
        model,
        [
            (0.50, -0.31, 0.48),
            (0.50, -0.30, 0.62),
            (0.50, -0.33, 0.83),
            (0.50, -0.36, 1.06),
        ],
        0.026,
    )
    # Original Material2 is screws: retain small, flush fasteners at observed plank ends.
    for y0, y1 in seat_rows:
        y = (y0 + y1) / 2
        for x in (-0.155, 1.345):
            _screw(model, (x, y, seat_z - 0.004), (x, y, seat_z + 0.006), 0.010)
    for z0, z1 in back_rows:
        z = (z0 + z1) / 2
        y = -0.27 - 0.11 * (z - 0.74) + 0.006
        for x in (-0.15, 1.35):
            _screw(model, (x, y - 0.02, z), (x, y + 0.013, z), 0.011)
    if facing == "E":
        model = _east_facing(model)
    model.smooth({"iron_raw", "screw_raw"})
    # Face textures are sampled from this facing's actual composite at source-pixel centers.
    _texture_faces(model, images, facing)
    return model


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original bench sections are required")
    facing = "S" if name in {"shisan_wasteland_60", "shisan_wasteland_61"} else "E"
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    expected = {
        "shisan_wasteland_60": ("S", "0,0"),
        "shisan_wasteland_61": ("S", "1,0"),
        "shisan_wasteland_62": ("E", "0,1"),
        "shisan_wasteland_63": ("E", "0,0"),
    }[name]
    if (props.get("Facing"), props.get("SpriteGridPos")) != expected:
        raise ValueError("Unexpected original bench facing or grid")
    if (
        props.get("CustomName") != "Bench"
        or props.get("BedType") != "badBed"
        or props.get("Material") != "Wood"
        or props.get("Material2") != "Screws"
    ):
        raise ValueError("Unexpected original bench type or materials")
    _materials(images, source_art, facing)
    whole = _bench(images, source_art, facing)
    local = whole.transformed(dx=-gx, dy=-gy)
    cells = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    out = partition(local, dict(props, _GridCells=cells))
    if out.triangles() > 5000:
        raise ValueError(
            f"Bench section exceeds triangle budget: {name} {out.triangles()}"
        )
    return (
        out,
        "Two-cell weathered slatted bench with three separated seat boards, paired back boards, four grounded cast-iron legs, connected scroll arms, under-seat bearers and source-observed screws",
    )
