"""Source-matched, finite model of HavenFall's plant-filled pedestal sink."""

import math
import random

from PIL import Image

from model_geometry import Mesh


NAMES = {
    "HavenFall-bathroom-01_40",
    "HavenFall-bathroom-01_41",
    "HavenFall-bathroom-01_44",
    "HavenFall-bathroom-01_45",
}


def _source_canvas(values, crop):
    width, height = values[6:8]
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.paste(crop.convert("RGBA"), (values[4], values[5]))
    return canvas


def _opaque_source(source):
    """Keep source RGB and fill only transparent texels from nearest visible art."""
    src = source.convert("RGBA")
    rgb = src.convert("RGB")
    alpha = src.getchannel("A")
    # Transparent canvas pixels cannot occur on the modeled silhouette in the
    # source camera; opaque alpha prevents them masking solid physical parts.
    from PIL import ImageFilter

    visible = Image.new("RGB", src.size, (128, 128, 128))
    visible.paste(rgb, mask=alpha)
    # A local blur gives unseen/back-facing texels a quiet source-sampled finish.
    blurred = visible.filter(ImageFilter.GaussianBlur(10))
    for y in range(src.height):
        for x in range(src.width):
            if alpha.getpixel((x, y)) == 0:
                rgb.putpixel((x, y), blurred.getpixel((x, y)))
    out = rgb.convert("RGBA")
    out.putalpha(Image.new("L", src.size, 255))
    return out


def _sampled_material(source, kind, seed):
    import numpy as np

    src = np.asarray(source.convert("RGBA"))
    rgb = src[src[:, :, 3] > 16, :3].astype(np.int16)
    if kind == "porcelain":
        mask = (
            (rgb[:, 0] > 130)
            & (rgb[:, 1] > 140)
            & (rgb[:, 2] > 140)
            & (np.abs(rgb[:, 0] - rgb[:, 2]) < 55)
        )
    elif kind == "green":
        mask = (rgb[:, 1] > rgb[:, 0] + 4) & (rgb[:, 1] > rgb[:, 2] + 4)
    elif kind == "metal":
        mask = (
            (np.abs(rgb[:, 0] - rgb[:, 1]) < 25)
            & (np.abs(rgb[:, 1] - rgb[:, 2]) < 25)
            & (rgb.mean(axis=1) < 160)
        )
    else:
        mask = (rgb[:, 1] > rgb[:, 0] + 4) & (rgb[:, 1] > rgb[:, 2] + 4)
        rgb = rgb[mask]
        if len(rgb):
            rgb = (rgb.astype(float) * 0.56).astype(np.int16)
        mask = np.ones(len(rgb), dtype=bool)
    colors = rgb[mask]
    if not len(colors):
        colors = rgb
    median = np.median(colors, axis=0).astype(int)
    image = Image.new("RGBA", (16, 16))
    rng = random.Random(seed)
    for y in range(16):
        for x in range(16):
            if kind in ("green", "stem"):
                sampled = colors[rng.randrange(len(colors))].astype(float)
                amount = 0.75 if kind == "green" else 0.28
                color = median * (1 - amount) + sampled * amount
            else:
                color = median + rng.randrange(-4, 5)
            image.putpixel(
                (x, y), tuple(max(0, min(255, int(c))) for c in color) + (255,)
            )
    return image


def _face(mesh, pts, key, uv=None):
    mesh.face(pts, key, uv)


def _ring(cx, cy, z, rx, ry, n=20, power=1.0):
    result = []
    for i in range(n):
        t = math.tau * i / n
        c, s = math.cos(t), math.sin(t)
        if power != 1.0:
            c = math.copysign(abs(c) ** power, c)
            s = math.copysign(abs(s) ** power, s)
        result.append((cx + rx * c, cy + ry * s, z))
    return result


def _loft(mesh, rows, key, caps=True):
    n = len(rows[0])
    if any(len(row) != n for row in rows):
        raise ValueError("loft rows must share one ring resolution")
    for low, high in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            _face(mesh, [low[i], low[j], high[j], high[i]], key)
    if caps:
        _face(mesh, list(reversed(rows[0])), key)
        _face(mesh, rows[-1], key)


def _basin(mesh, cx, cy, key):
    n = 32
    profile = [
        (0.43, 0.11, 0.085),
        (0.46, 0.17, 0.125),
        (0.55, 0.27, 0.22),
        (0.845, 0.36, 0.322),
        (0.872, 0.374, 0.332),
        (0.885, 0.35, 0.308),
        (0.87, 0.312, 0.272),
        (0.825, 0.24, 0.198),
        (0.70, 0.24, 0.198),
        (0.64, 0.075, 0.052),
    ]
    rows = [_ring(cx, cy, z, rx, ry, n, 0.58) for z, rx, ry in profile]
    _loft(mesh, rows, key, caps=False)
    # Close the underside and the shallow, genuinely open bowl's inner floor.
    underside = (cx, cy, 0.43)
    floor = (cx, cy, 0.64)
    for i in range(n):
        j = (i + 1) % n
        _face(mesh, [underside, rows[0][j], rows[0][i]], key)
        _face(mesh, [floor, rows[-1][i], rows[-1][j]], key)


def _tube(mesh, points, radius, key, sides=8):
    rings = []
    for i, p in enumerate(points):
        before = points[max(0, i - 1)]
        after = points[min(len(points) - 1, i + 1)]
        d = tuple(after[j] - before[j] for j in range(3))
        length = math.sqrt(sum(v * v for v in d))
        axis = tuple(v / length for v in d)
        ref = (0, 0, 1) if abs(axis[2]) < 0.88 else (1, 0, 0)
        u = (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
        ul = math.sqrt(sum(v * v for v in u))
        u = tuple(v / ul for v in u)
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        rings.append(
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
    _face(mesh, list(reversed(rings[0])), key)
    _face(mesh, rings[-1], key)
    for low, high in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [low[i], low[j], high[j], high[i]], key)


def _leaf(mesh, base, tip, width, key):
    """Closed tetrahedral leaf with a small triangular base around its stem."""
    dx, dy, dz = (tip[i] - base[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    axis = (dx / length, dy / length, dz / length)
    ref = (0.0, 0.0, 1.0) if abs(axis[2]) < 0.9 else (0.0, 1.0, 0.0)
    side = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    sl = math.sqrt(sum(q * q for q in side))
    side = tuple(q / sl * width for q in side)
    rise = (
        axis[1] * side[2] - axis[2] * side[1],
        axis[2] * side[0] - axis[0] * side[2],
        axis[0] * side[1] - axis[1] * side[0],
    )
    rise = tuple(v * 0.32 for v in rise)
    a = tuple(base[i] - side[i] for i in range(3))
    b = tuple(base[i] + side[i] for i in range(3))
    c = tuple(base[i] + rise[i] for i in range(3))
    faces = [[a, b, c], [a, tip, b], [b, tip, c], [c, tip, a]]
    volume = sum(
        p[0] * (q[1] * r[2] - q[2] * r[1])
        + p[1] * (q[2] * r[0] - q[0] * r[2])
        + p[2] * (q[0] * r[1] - q[1] * r[0])
        for face in faces
        for p, q, r in [face]
    )
    if volume < 0:
        faces = [list(reversed(face)) for face in faces]
    for face in faces:
        _face(mesh, face, key)


def _materials_uv(mesh, source_key):
    updated = []
    camera = (0.6123724357, 0.6123724357, 0.5)
    for points, role, _uv in mesh.faces:
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        length = math.sqrt(sum(v * v for v in normal))
        toward_source = sum(normal[i] * camera[i] for i in range(3)) / length > 0.60
        material = source_key if toward_source else role
        uv = []
        if toward_source:
            for x, y, z in points:
                u = (64 + 64 * (x - y) - 0.5) / 127
                v = (224 + 32 * (x + y) - 78.383666 * z - 0.5) / 255
                uv.append((min(1.0, max(0.0, u)), min(1.0, max(0.0, v))))
        else:
            uv = [(0.5, 0.5)] * len(points)
        updated.append((points, material, uv))
    mesh.faces = updated


def _source_pose(mesh, facing):
    """Preserve floor contact while matching each authored facing's pixel anchor."""
    z_delta = {"S": 0.063, "E": -0.109, "N": -0.14, "W": -0.115}[facing]
    base_depth = {"S": -0.141, "E": -0.0625, "N": 0.0625, "W": 0.0}[facing]
    tangent = {
        "S": (0.03125, 0.0),
        "E": (0.0, 0.125),
        "N": (0.03125, 0.0),
        "W": (0.0, -0.0625),
    }[facing]
    posed = Mesh()
    for i, (points, material, uv) in enumerate(mesh.faces):
        moved = []
        for x, y, z in points:
            t = min(1.0, max(0.0, (z - 0.20) / 0.36))
            smooth = t * t * (3 - 2 * t)
            foot = (
                max(0.0, 1 - z / 0.56) ** 2
                if material.startswith("havenfall_sink_pedestal_")
                else 0.0
            )
            moved.append(
                (
                    x + tangent[0] + base_depth * foot,
                    y + tangent[1] + base_depth * foot,
                    z + z_delta * smooth,
                )
            )
        posed.face(moved, material, uv, mesh.face_normals.get(i))
    return posed


def _make_sink(source, facing):
    key = "havenfall_sink_source_" + facing
    porcelain = "havenfall_sink_porcelain_" + facing
    pedestal = "havenfall_sink_pedestal_" + facing
    faucet = "havenfall_sink_metal_" + facing
    stem = "havenfall_sink_plant_stem_" + facing
    leaf = "havenfall_sink_plant_leaf_" + facing
    mesh = Mesh()
    cx, cy = 0.05, -0.168

    # One continuous porcelain pedestal body, flared at the foot and bowl joint.
    pedestal_rows = [
        _ring(0.12, -0.13, 0.0, 0.17, 0.145, 16, 0.72),
        _ring(0.12, -0.13, 0.055, 0.19, 0.155, 16, 0.72),
        _ring(0.085, -0.165, 0.16, 0.125, 0.105, 16, 0.82),
        _ring(0.055, -0.185, 0.34, 0.085, 0.08, 16, 0.94),
        _ring(0.05, -0.168, 0.38, 0.15, 0.125, 16, 0.9),
        _ring(cx, cy, 0.435, 0.16, 0.135, 16, 0.88),
    ]
    _loft(mesh, pedestal_rows, pedestal)

    # The ceramic shell returns over the rim and down to the recessed inner floor.
    _basin(mesh, cx, cy, porcelain)

    # Rear rim-mounted chrome mixer, arched spout and two short controls.
    _tube(mesh, [(cx, -0.5, 0.70), (cx, -0.416, 0.70)], 0.018, faucet, 10)
    for x in (-0.085, 0.085):
        fx = cx + 0.19 + x
        fy = cy - 0.232
        foot = _ring(fx, fy, 0.85, 0.026, 0.024, 12)
        neck = _ring(fx, fy, 0.895, 0.019, 0.018, 12)
        _loft(mesh, [foot, neck], faucet)
        _tube(mesh, [(fx, fy, 0.89), (fx, fy, 0.935)], 0.012, faucet, 8)
        _tube(mesh, [(fx, fy, 0.925), (fx, fy - 0.012, 0.938)], 0.015, faucet, 8)
    fx, fy = cx + 0.19, cy - 0.245
    _tube(
        mesh,
        [
            (fx, fy, 0.87),
            (fx, fy, 0.99),
            (fx, fy + 0.02, 1.055),
            (fx, fy + 0.10, 1.07),
            (fx, fy + 0.17, 1.035),
            (fx, fy + 0.20, 0.99),
        ],
        0.014,
        faucet,
        10,
    )
    _tube(mesh, [(fx, fy + 0.19, 1.0), (fx, fy + 0.205, 0.965)], 0.011, faucet, 8)

    # Rooted plant: several joined stems and individually closed leaves.
    roots = (cx - 0.12, cx - 0.045, cx + 0.045, cx + 0.12)
    for si, x0 in enumerate(roots):
        y0 = cy + (0.01 if si % 2 else -0.035)
        lean = (si - 1.5) * 0.025
        top = 0.98 - abs(si - 1.5) * 0.025
        path = [
            (x0, y0, 0.61),
            (x0 + lean * 0.4, y0 + 0.015, 0.82),
            (x0 + lean, y0 + 0.025, top),
        ]
        _tube(mesh, path, 0.008, stem, 6)
        for level, t in enumerate((0.37, 0.66, 0.91)):
            root = tuple(path[0][i] * (1 - t) + path[-1][i] * t for i in range(3))
            for side in (-1, 1):
                tip = (
                    root[0] + side * (0.15 + 0.012 * (level % 2)),
                    root[1] + (0.04 if side < 0 else -0.035),
                    root[2] + (0.045 if level == 2 else 0.008),
                )
                attach = (root[0] + side * 0.003, root[1], root[2])
                _leaf(mesh, attach, tip, 0.05, leaf)

    # Two real trailing vines drape down the source-visible front of the pedestal.
    for vi, xshift in enumerate((-0.035, 0.065)):
        start = (cx + xshift, cy + 0.19, 0.815)
        end = (cx + xshift + (0.035 if vi else -0.025), cy + 0.245, 0.18 + vi * 0.045)
        mid = ((start[0] + end[0]) * 0.5, (start[1] + end[1]) * 0.5 + 0.015, 0.50)
        _tube(mesh, [start, mid, end], 0.011, stem, 6)
        for j, t in enumerate((0.22, 0.42, 0.64, 0.83)):
            if t < 0.5:
                p = tuple(start[i] * (1 - 2 * t) + mid[i] * (2 * t) for i in range(3))
            else:
                p = tuple(mid[i] * (2 - 2 * t) + end[i] * (2 * t - 1) for i in range(3))
            for side in (-1, 1) if j in (1, 2) else (1,):
                attach = (p[0], p[1] + 0.003, p[2])
                tip = (
                    p[0] + side * 0.105,
                    p[1] + 0.035,
                    p[2] + (0.03 if j % 2 else -0.005),
                )
                _leaf(mesh, attach, tip, 0.036, leaf)

    # Keep smooth rounded plumbing and leaf volumes while retaining hard ceramic lips.
    mesh.smooth({faucet, stem})
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}[facing]
    mesh = mesh.transformed(rotation)
    mesh = _source_pose(mesh, facing)
    mesh.smooth({faucet, stem})
    _materials_uv(mesh, key)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    facing = props.get("Facing", "")
    if facing not in {"S", "E", "N", "W"}:
        raise ValueError(f"Unexpected sink facing for {name}: {facing}")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four verified sink source facings are required")
    variants = {}
    for n in sorted(NAMES):
        vals, crop = source_art[n]
        if tuple(vals[6:8]) != (128, 256):
            raise ValueError(f"Unexpected source canvas size for {n}: {vals[6:8]}")
        variants[n] = (vals, _opaque_source(_source_canvas(vals, crop)))
    vals, source = variants[name]
    if tuple(values) != tuple(vals):
        raise ValueError(f"Source values changed for {name}")
    material_key = "havenfall_sink_source_" + facing
    images[material_key] = source
    source_name = f"HavenFall-bathroom-01_{name.rsplit('_', 1)[1]}"
    raw_source = _source_canvas(*source_art[source_name])
    images["havenfall_sink_porcelain_" + facing] = _sampled_material(
        raw_source, "porcelain", source_name + "_porcelain"
    )
    images["havenfall_sink_pedestal_" + facing] = images[
        "havenfall_sink_porcelain_" + facing
    ]
    images["havenfall_sink_metal_" + facing] = _sampled_material(
        raw_source, "metal", source_name + "_metal"
    )
    images["havenfall_sink_plant_leaf_" + facing] = _sampled_material(
        raw_source, "green", source_name + "_leaf"
    )
    images["havenfall_sink_plant_stem_" + facing] = _sampled_material(
        raw_source, "stem", source_name + "_stem"
    )
    mesh = _make_sink(source, facing)
    return (
        mesh,
        "Finite pedestal sink with an open ceramic basin, rear mixer, rooted plant and supported trailing vines",
    )
