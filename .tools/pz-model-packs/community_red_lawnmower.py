"""Source-finished red rotary mowers with rigid facings and supported running gear."""

import math
import hashlib
import numpy as np
from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
K = 78.383666
PREFIX = "community_red_lawnmower_"
SOURCE = {
    "DylansGardenStuff01_32": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Lawnmower",
            "Facing": "E",
            "GroupName": "Red",
            "IsMoveAble": "",
            "Material": "Screws",
            "Material2": "Screws",
            "Material3": "Electric",
            "PickUpWeight": "50",
        },
        "sha256": "ab8a7f26d9c35b59c7deb503fe08e1993c9cc450859fff606aaf8d8228a66296",
        "values": (450, 498, 102, 126, 4, 115, 128, 256),
    },
    "DylansGardenStuff01_33": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Lawnmower",
            "Facing": "S",
            "GroupName": "Red",
            "IsMoveAble": "",
            "Material": "Screws",
            "Material2": "Screws",
            "Material3": "Electric",
            "PickUpWeight": "50",
        },
        "sha256": "4be88bd7d01f9dd2333e0b066ae0c1ce322dea89836af84ef8f7402018b2b381",
        "values": (333, 612, 102, 126, 15, 115, 128, 256),
    },
}

RADIUS = 0.092
DX, DY = 0.11068, -0.02832


def _face(mesh, points, material, expected):
    p = np.array(points)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    if float(n @ expected) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _shell(mesh, rings, material, axis):
    start = len(mesh.faces)
    axis = np.array(axis, dtype=float)
    _face(mesh, rings[0], material, -axis)
    _face(mesh, rings[-1], material, axis)
    for lo, hi in zip(rings, rings[1:]):
        center = (np.array(lo).mean(0) + np.array(hi).mean(0)) / 2
        for i in range(len(lo)):
            j = (i + 1) % len(lo)
            face = [lo[i], lo[j], hi[j], hi[i]]
            radial = np.array(face).mean(0) - center
            radial -= axis * (radial @ axis)
            _face(mesh, face, material, radial)
    smooth = Mesh()
    smooth.faces = [
        (p, "cap" if i < 2 else "side", uv)
        for i, (p, k, uv) in enumerate(mesh.faces[start:])
    ]
    smooth.smooth({"side"})
    mesh.face_normals.update({start + i: n for i, n in smooth.face_normals.items()})


def _rod(mesh, a, b, r, material, sides=8):
    piece = Mesh()
    piece.segment(a, b, r, material, sides=sides)
    temporary = Mesh()
    temporary.faces = [
        (p, "cap" if i < 2 else "side", uv) for i, (p, k, uv) in enumerate(piece.faces)
    ]
    temporary.smooth({"side"})
    piece.face_normals = temporary.face_normals
    mesh.add(piece)


def _rect(x0, x1, hy, r):
    result = []
    for cx, cy, start in (
        (x1 - r, hy - r, 0),
        (x0 + r, hy - r, 90),
        (x0 + r, -hy + r, 180),
        (x1 - r, -hy + r, 270),
    ):
        for j in range(4):
            a = math.radians(start + 30 * j)
            result.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return result


def _deck(mesh, material):
    rings = []
    for z, x0, x1, hy, r in (
        (0.065, -0.19, 0.31, 0.165, 0.12),
        (0.105, -0.19, 0.33, 0.18, 0.15),
        (0.165, -0.17, 0.29, 0.155, 0.12),
    ):
        rings.append([(x, y, z) for x, y in _rect(x0, x1, hy, r)])
    _shell(mesh, rings, material, (0, 0, 1))
    mesh.box(-0.31, -0.15, -0.13, 0.13, 0.070, 0.17, material)


def _hood(mesh, material):
    bottom = [
        (-0.31, -0.125, 0.105),
        (-0.015, -0.125, 0.105),
        (-0.015, 0.125, 0.105),
        (-0.31, 0.125, 0.105),
    ]
    top = [
        (-0.31, -0.125, 0.255),
        (-0.015, -0.125, 0.175),
        (-0.015, 0.125, 0.175),
        (-0.31, 0.125, 0.255),
    ]
    center = np.array(bottom + top).mean(0)
    for p in (list(reversed(bottom)), top):
        _face(mesh, p, material, np.array(p).mean(0) - center)
    for i in range(4):
        j = (i + 1) % 4
        p = [bottom[i], bottom[j], top[j], top[i]]
        _face(mesh, p, material, np.array(p).mean(0) - center)


def _cylinder_y(mesh, x, lo, hi, z, r, material, sides=16):
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y,
                z + r * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ]
        for y in (lo, hi)
    ]
    _shell(mesh, rings, material, (0, 1, 0))


def _palette(image, mirror):
    red = []
    metal = []
    rubber = []
    hub = []
    engine = []
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            sx = 101 - x if mirror else x
            if a < 128:
                continue
            if r > 1.4 * g and r > 1.4 * b:
                red.append((r, g, b))
            if max(r, g, b) - min(r, g, b) < 18:
                if y < 85 and min(r, g, b) > 55:
                    metal.append((r, g, b))
                if y > 90 and max(r, g, b) < 80:
                    rubber.append((r, g, b))
                if y > 93 and min(r, g, b) > 105 and (sx < 53 or sx < 85 and y > 110):
                    hub.append((r, g, b))
                if 52 < sx < 86 and 85 < y < 110 and min(r, g, b) > 45:
                    engine.append((r, g, b))

    def median(pixels):
        if not pixels:
            raise ValueError("Original mower finish samples missing")
        return tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))

    return dict(
        red=median(red),
        metal=median(metal),
        rubber=median(rubber),
        hub=median(hub),
        engine=median(engine),
    )


def _build(images, keys):
    m = Mesh()
    _deck(m, keys["red"])
    _hood(m, keys["red"])
    rings = [
        [
            (
                -0.0226 + r * math.cos(i * math.tau / 16),
                0.0226 + r * math.sin(i * math.tau / 16),
                z,
            )
            for i in range(16)
        ]
        for z, r in ((0.158, 0.132), (0.178, 0.132), (0.225, 0.112), (0.238, 0.090))
    ]
    _shell(m, rings, keys["engine"], (0, 0, 1))
    for x, track in ((-0.255595, 0.110825), (0.255595, 0.149)):
        _rod(
            m,
            (x, -track - 0.025, RADIUS),
            (x, track + 0.025, RADIUS),
            0.017,
            keys["metal"],
        )
        for side in (-1, 1):
            yc = side * track
            rings = [
                [
                    (
                        x + r * math.cos(i * math.tau / 16),
                        yc + y,
                        RADIUS + r * math.sin(i * math.tau / 16),
                    )
                    for i in range(16)
                ]
                for y, r in (
                    (-0.024, 0.080),
                    (-0.014, RADIUS),
                    (0.014, RADIUS),
                    (0.024, 0.080),
                )
            ]
            _shell(m, rings, keys["rubber"], (0, 1, 0))
            if side > 0:
                _cylinder_y(m, x, yc + 0.018, yc + 0.031, RADIUS, 0.060, keys["hub"])
                _cylinder_y(
                    m, x, yc + 0.029, yc + 0.036, RADIUS, 0.015, keys["rubber"], 8
                )
            else:
                _cylinder_y(m, x, yc - 0.031, yc - 0.018, RADIUS, 0.060, keys["hub"])
                _cylinder_y(
                    m, x, yc - 0.036, yc - 0.029, RADIUS, 0.015, keys["rubber"], 8
                )
    m = m.transformed(dx=DX, dy=DY)
    bases = []
    tops = []
    for side in (-1, 1):
        y = side * 0.13 + DY
        base = (-0.285 + DX, y, 0.29)
        top = (-0.80, -0.02 + side * 0.15, 1.005)
        m.box(-0.31 + DX, -0.26 + DX, y - 0.022, y + 0.022, 0.22, 0.305, keys["red"])
        # Source rail centers determine the handle frame without shearing circular sections.
        vbase = 224 + 32 * (base[0] + base[1]) - K * base[2]
        slope, intercept = (
            (0.5772456055474923, -4.614578293823569)
            if side > 0
            else (0.5791404612159328, 17.57756813417191)
        )
        target_u = 4 + intercept + slope * (vbase - 115)
        shift = (target_u - (64 + 64 * (base[0] - base[1]))) / 128
        base = (base[0] + shift, base[1] - shift, base[2])
        if side < 0:
            u = 4 + intercept + slope * 0.5
            v = 115.5
            d = (u - 64) / 64
            ss = (v - 224 + K * top[2]) / 32
            top = ((ss + d) / 2, (ss - d) / 2, top[2])
        _rod(m, base, top, 0.0155, keys["metal"])
        bases.append(base)
        tops.append(top)
    _rod(m, tops[0], tops[1], 0.018, keys["metal"])
    t = (0.33 - 0.29) / (1.005 - 0.29)
    onrails = [
        tuple(a * (1 - t) + b * t for a, b in zip(lo, hi))
        for lo, hi in zip(bases, tops)
    ]
    back = [(-0.395, p[1], 0.322) for p in onrails]
    _rod(m, onrails[0], back[0], 0.014, keys["metal"])
    _rod(m, back[0], back[1], 0.014, keys["metal"])
    _rod(m, back[1], onrails[1], 0.014, keys["metal"])
    return m


def _reflect(mesh):
    out = Mesh()
    for i, (points, key, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(i)
        out.face(
            [(y - 0.0546875, x + 0.0546875, z) for x, y, z in reversed(points)],
            key,
            list(reversed(uv)),
            [(ny, nx, nz) for nx, ny, nz in reversed(normals)] if normals else None,
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    e = SOURCE[name]
    if (
        tuple(values) != e["values"]
        or hashlib.sha256(image.tobytes()).hexdigest() != e["sha256"]
    ):
        raise ValueError("Audited red-mower packing or pixels changed")
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != e["properties"]:
        raise ValueError("Audited red-mower properties changed")
    if source_art is None or any(n not in source_art for n in SOURCE):
        raise ValueError("Both original mower facings required")
    prefix = PREFIX + name + "_"
    colors = _palette(image, name.endswith("_33"))
    keys = {k: prefix + k for k in colors}
    for k, key in keys.items():
        images[key] = Image.new("RGBA", (1, 1), colors[k] + (255,))
    m = _build(images, keys)
    if name.endswith("_33"):
        m = _reflect(m)
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    _finish(m, canvas, images, set(keys.values()), prefix + "finish_")
    return (
        m,
        "Red rotary mower: pressed deck and raised rear hood, low capped motor, four solid profiled tires/hubs/axles and physically connected folding handle; rigid reflected original facings and floor-tangent circular running gear",
    )


def _own_finish(key, pixel):
    r, g, b, a = pixel
    role = key.rsplit("_", 1)[-1]
    red = r > 1.2 * max(g, b) and r - max(g, b) > 15
    neutral = max(r, g, b) - min(r, g, b) < 28
    if role == "red":
        return red
    if role == "rubber":
        return neutral and max(r, g, b) < 110
    if role == "hub":
        return neutral
    if role == "metal":
        return neutral and max(r, g, b) > 35
    return not red


def _finish(mesh, canvas, images, temporary_keys, prefix):
    import numpy as np
    from community_large_plastic_bins import _pixels
    from nearest_pixels import nearest_pixels
    from cathaya_radioactive_barrel import padded, field_uv

    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    light = np.array((0.3, 0.4, 0.8660254))
    depth = {}
    owner = {}
    colors = {}
    target = {}
    projected = []
    for fi, (points, material, uv) in enumerate(mesh.faces):
        ps = np.array(points)
        n = np.cross(ps[1] - ps[0], ps[2] - ps[0])
        n /= np.linalg.norm(n)
        visible = n @ camera > 0
        key = prefix + ("observed_" if visible else "inferred_") + material
        if not visible:
            field = images[material]
            out = Image.new("RGBA", field.size)
            out.putdata(
                [
                    tuple(min(255, round(c / 0.8)) for c in pixel[:3]) + (255,)
                    for pixel in field.getdata()
                ]
            )
            images[key] = out
            projected.append((points, key, uv))
            continue
        screen = np.array(
            [(64 + 64 * (x - y), 224 + 32 * (x + y) - K * z) for x, y, z in ps]
        )
        normals = np.array(mesh.face_normals.get(fi, [n] * len(ps)))
        lighting = 0.65 + 0.35 * np.maximum(0, normals @ light)
        zz = ps @ camera
        projected.append((points, key, screen))
        target.setdefault(key, {})
        for j in range(1, len(ps) - 1):
            ids = [0, j, j + 1]
            for x, y, w in _pixels(screen[ids], 128, 256):
                shade = float(w @ lighting[ids])
                d = float(w @ zz[ids])
                old = target[key].get((x, y))
                if old is None or d > old[0]:
                    target[key][x, y] = (d, shade)
                if d > depth.get((x, y), -float("inf")):
                    depth[x, y] = d
                    owner[x, y] = key
    for xy, key in owner.items():
        pixel = canvas.getpixel(xy)
        if pixel[3] >= 128 and _own_finish(key, pixel):
            colors.setdefault(key, {})[xy] = pixel[:3]
    rects = {}
    for key, pixels in target.items():
        points = [q for ps, k, uv in projected if k == key for q in uv]
        left = int(math.floor(min(p[0] for p in points)))
        top = int(math.floor(min(p[1] for p in points)))
        right = int(math.ceil(max(p[0] for p in points)))
        bottom = int(math.ceil(max(p[1] for p in points)))
        w, h = right - left, bottom - top
        rects[key] = (left, top, w, h)
        seeds = colors.get(key, {})
        original = key.split("observed_", 1)[1]
        fallback = tuple(
            min(255, round(c / 0.8)) for c in images[original].getpixel((0, 0))[:3]
        )
        field = Image.new("RGBA", (w, h), fallback + (255,))
        if seeds:
            near = nearest_pixels([(x - left, y - top) for x, y in seeds], w, h)
            for fy in range(h):
                for fx in range(w):
                    x, y = fx + left, fy + top
                    sx, sy = near[fy * w + fx]
                    rgb = seeds[sx + left, sy + top]
                    shade = pixels.get(
                        (x, y), pixels.get((sx + left, sy + top), (0, 0.8))
                    )[1]
                    field.putpixel(
                        (fx, fy),
                        tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
                    )
        images[key] = padded(field)
    faces = []
    for ps, key, coords in projected:
        if key in rects:
            left, top, w, h = rects[key]
            uv = [field_uv((u - left) / w, (v - top) / h, w, h) for u, v in coords]
        else:
            uv = coords
        faces.append((ps, key, uv))
    mesh.faces = faces
    for key in temporary_keys:
        images.pop(key, None)
