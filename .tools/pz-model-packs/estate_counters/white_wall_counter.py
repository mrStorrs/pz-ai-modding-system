"""Source-fitted wall-mounted Ro-Miku MK-WCH counters for Estate 39."""

from collections import deque
import hashlib
import json
import math
import statistics

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_white_wall_counter_"
PAD = 2
K = 78.383666
DOOR_GAP = 0.014
FRAME_RAIL = 0.055
DOOR_FRONT_OFFSET = 0.010
PANEL_FRONT_RECESS = 0.001
SOURCE = {
    "robin_cooking01_52": {
        "values": (0, 753, 101, 100, 25, 0, 128, 256),
        "source_sha": "c596613c01a34b2ac6b2785800f3420fb883737a744d7a353c750d51e6f8f8a6",
        "props_sha": "42076c15ec085f6162123a3b5b2a719f48b14f433e640c5fd86d4b7cf5c35095",
        "facing": "S",
        "body": (-0.51, 0.51, -0.5, 0.1227, 1.8262, 2.395),
        "top": (-0.51, 0.51, -0.5, 0.1227, 2.395, 2.4562),
        "wall_back": -0.5,
        "door_range": (-0.43, 0.48),
        "door_split": -0.02,
        "door_z": (1.95, 2.36),
        "handle_centers": (-0.055, 0.055),
    },
    "robin_cooking01_53": {
        "values": (106, 687, 101, 100, 0, 0, 128, 256),
        "source_sha": "5364ca765e79bb8959077864c739cb429f948c1960bbea46aa46a10f3b63fc45",
        "props_sha": "04db233449b83434be6a046d87d49685e20592bcb8fb7e6f9b1007c4d010a864",
        "facing": "E",
        "body": (-0.4856, 0.1118, -0.4832, 0.5, 1.8334, 2.408),
        "top": (-0.5, 0.1118, -0.4832, 0.5, 2.408, 2.4691),
        "wall_back": -0.5,
        "door_range": (-0.45, 0.5),
        "door_split": 0.048,
        "door_z": (1.95, 2.36),
        "handle_centers": (-0.045, 0.045),
    },
}
EXPECTED_PROPS = {
    "robin_cooking01_52": {
        "CanBreak": "",
        "CanScrap": "",
        "ContainerPosition": "High",
        "CustomName": "Counter",
        "Facing": "S",
        "GroupName": "Ro-Miku MK-WCH",
        "IsHigh": "",
        "IsMoveAble": "",
        "ItemHeight": "80",
        "Material": "Wood",
        "Material2": "Nails",
        "MoveType": "WallObject",
        "PickUpWeight": "50",
        "ScrapSize": "Small",
        "container": "counter",
        "solidtrans": "",
    },
    "robin_cooking01_53": {
        "CanBreak": "",
        "CanScrap": "",
        "ContainerPosition": "High",
        "CustomName": "Counter",
        "Facing": "E",
        "GroupName": "Ro-Miku MK-WCH",
        "IsHigh": "",
        "IsMoveAble": "",
        "ItemHeight": "80",
        "Material": "Wood",
        "Material2": "Nails",
        "MoveType": "WallObject",
        "PickUpWeight": "50",
        "ScrapSize": "Small",
        "container": "counter",
        "solidtrans": "",
    },
}


def _project(p):
    x, y, z = p
    return (64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z)


def _source_uv(u, v, size):
    w, h = size
    u = max(0.0, min(127.0, u))
    v = max(0.0, min(255.0, v))
    return ((u + PAD - 0.5) / (w - 1), (v + PAD - 0.5) / (h - 1))


def _canvas(image, values):
    _, _, w, h, ox, oy, cw, ch = values
    if (cw, ch) != (128, 256) or image.size != (w, h):
        raise ValueError("Counter source packing changed")
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    pix = canvas.load()
    colors = {}
    queue = deque()
    for y in range(ch):
        for x in range(cw):
            p = pix[x, y]
            if p[3] >= 24:
                colors[x, y] = p[:3]
                queue.append((x, y))
    if not queue:
        raise ValueError("Counter art is empty")
    while queue:
        x, y = queue.popleft()
        rgb = colors[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < cw and 0 <= ny < ch and (nx, ny) not in colors:
                colors[nx, ny] = rgb
                queue.append((nx, ny))
    for y in range(ch):
        for x in range(cw):
            p = pix[x, y]
            pix[x, y] = (p[:3] if p[3] else colors[x, y]) + (255,)
    padded = Image.new("RGBA", (cw + 2 * PAD, ch + 2 * PAD))
    padded.paste(canvas, (PAD, PAD))
    for y in range(ch):
        padded.putpixel((0, y + PAD), canvas.getpixel((0, y)))
        padded.putpixel((cw + 2 * PAD - 1, y + PAD), canvas.getpixel((cw - 1, y)))
    for x in range(cw):
        padded.putpixel((x + PAD, 0), canvas.getpixel((x, 0)))
        padded.putpixel((x + PAD, ch + 2 * PAD - 1), canvas.getpixel((x, ch - 1)))
    for x, y, sx, sy in (
        (0, 0, 0, 0),
        (cw + 2 * PAD - 1, 0, cw - 1, 0),
        (0, ch + 2 * PAD - 1, 0, ch - 1),
        (cw + 2 * PAD - 1, ch + 2 * PAD - 1, cw - 1, ch - 1),
    ):
        padded.putpixel((x, y), canvas.getpixel((sx, sy)))
    return padded


def _patch(image, box, classify):
    x0, y0, x1, y1 = box
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] >= 128 and classify(*image.getpixel((x, y))[:3])
    ]
    if not pixels:
        raise ValueError(f"No source-owned counter finish pixels in {box}")
    rgb = tuple(int(statistics.median(p[i] for p in pixels)) for i in range(3)) + (255,)
    return Image.new("RGBA", (8, 8), rgb)


def _panel_source_bounds(row):
    lo, hi = row["door_range"]
    split = row["door_split"]
    z0, z1 = row["door_z"]
    rail = FRAME_RAIL
    intervals = ((lo, split - DOOR_GAP / 2), (split + DOOR_GAP / 2, hi))
    bounds = []
    for a, b in intervals:
        if row["facing"] == "S":
            x0, x1 = a + rail, b - rail
            y = row["body"][3] + DOOR_FRONT_OFFSET - PANEL_FRONT_RECESS
            points = (
                _project((x0, y, z0 + rail)),
                _project((x0, y, z1 - rail)),
                _project((x1, y, z0 + rail)),
                _project((x1, y, z1 - rail)),
            )
        else:
            y0, y1 = a + rail, b - rail
            x = row["body"][1] + DOOR_FRONT_OFFSET - PANEL_FRONT_RECESS
            points = (
                _project((x, y0, z0 + rail)),
                _project((x, y0, z1 - rail)),
                _project((x, y1, z0 + rail)),
                _project((x, y1, z1 - rail)),
            )
        us = [p[0] for p in points]
        vs = [p[1] for p in points]
        bounds.append(
            (
                max(0, int(min(us))),
                max(0, int(min(vs))),
                min(127, int(max(us) + 1)),
                min(255, int(max(vs) + 1)),
            )
        )
    return bounds


def _face(mesh, points, material, size, source=False, reverse=False):
    points = list(points)
    if reverse:
        points.reverse()
    uv = [_source_uv(*_project(p), size) for p in points] if source else None
    mesh.face(points, material, uv)


def _box(mesh, bounds, material, source_key, size, source_faces=()):
    start = len(mesh.faces)
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    for i, points in enumerate(faces):
        _face(
            mesh,
            points,
            source_key if i in source_faces else material,
            size,
            i in source_faces,
        )
    mesh._shells = getattr(mesh, "_shells", []) + [
        (start, len(mesh.faces), "counter-box")
    ]


def _validate_shells(mesh):
    for start, stop, label in mesh._shells:
        edges = {}
        volume = 0.0
        for points, _, _ in mesh.faces[start:stop]:
            if any(not math.isfinite(v) for point in points for v in point):
                raise ValueError(f"{label} contains non-finite coordinates")
            for a, b in zip(points, points[1:] + points[:1]):
                qa, qb = tuple(round(v, 7) for v in a), tuple(round(v, 7) for v in b)
                edges.setdefault(tuple(sorted((qa, qb))), []).append((qa, qb))
            for i in range(1, len(points) - 1):
                a, b, c = points[0], points[i], points[i + 1]
                cr = (
                    b[1] * c[2] - b[2] * c[1],
                    b[2] * c[0] - b[0] * c[2],
                    b[0] * c[1] - b[1] * c[0],
                )
                volume += sum(a[k] * cr[k] for k in range(3)) / 6.0
        if any(len(pair) != 2 or pair[0] != pair[1][::-1] for pair in edges.values()):
            raise ValueError(f"{label} has open or inconsistently directed edges")
        if not math.isfinite(volume) or volume <= 0:
            raise ValueError(f"{label} has non-positive signed volume {volume}")
        if (
            min(point[2] for face, _, _ in mesh.faces[start:stop] for point in face)
            < -1e-7
        ):
            raise ValueError(f"{label} falls below the floor")


def _material_images(name, art, values, images):
    source_key = PREFIX + name + "_source"
    if source_key in images:
        return source_key, images[source_key].size
    canvas = _canvas(art, values)
    images[source_key] = canvas
    row = SOURCE[name]
    if row["facing"] == "S":
        gray_box, pale_box = (102, 56, 122, 77), (36, 39, 51, 56)
    else:
        gray_box, pale_box = (4, 45, 25, 68), (47, 41, 64, 60)
    images[PREFIX + name + "_charcoal"] = _patch(
        canvas,
        gray_box,
        lambda r, g, b: abs(r - g) < 5 and abs(g - b) < 5 and 20 <= r <= 80,
    )
    images[PREFIX + name + "_pale"] = _patch(
        canvas,
        pale_box,
        lambda r, g, b: r >= 165 and g >= 155 and b >= 145 and r - g < 25,
    )
    images[PREFIX + name + "_teal"] = _patch(
        canvas,
        (0, 0, canvas.width, canvas.height),
        lambda r, g, b: g - r > 60 and b - r > 45 and g > 100,
    )
    images[PREFIX + name + "_handle"] = images[PREFIX + name + "_teal"].copy()
    door_surface = canvas.copy()
    for x0, y0, x1, y1 in _panel_source_bounds(row):
        samples = []
        for y in range(max(0, y0 - 4), min(256, y1 + 4)):
            for x in range(max(0, x0 - 4), min(128, x1 + 4)):
                if x0 <= x < x1 and y0 <= y < y1:
                    continue
                r, g, b, a = canvas.getpixel((x + PAD, y + PAD))
                if a >= 128 and r >= 160 and g >= 150 and b >= 140:
                    samples.append((r, g, b))
        if not samples:
            raise ValueError(f"Could not inpaint source pull for {name}")
        fill = tuple(
            int(statistics.median(p[i] for p in samples)) for i in range(3)
        ) + (255,)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                r, g, b, a = door_surface.getpixel((x + PAD, y + PAD))
                if g - r > 25 and b - r > 20 and g > 70:
                    door_surface.putpixel((x + PAD, y + PAD), fill)
    images[PREFIX + name + "_door_surface"] = door_surface
    return source_key, canvas.size


def _front_door(mesh, row, source_key, door_key, pale_key, teal_key, size, left, right):
    facing = row["facing"]
    z0, z1 = row["door_z"]
    rail = FRAME_RAIL
    if facing == "S":
        front = row["body"][3] + DOOR_FRONT_OFFSET
        src_face = 3
        frame_bounds = (
            (left, left + rail, front - 0.017, front, z0, z1),
            (right - rail, right, front - 0.017, front, z0, z1),
            (
                left + rail - 0.002,
                right - rail + 0.002,
                front - 0.016,
                front - 0.0004,
                z0,
                z0 + rail,
            ),
            (
                left + rail - 0.002,
                right - rail + 0.002,
                front - 0.016,
                front - 0.0004,
                z1 - rail,
                z1,
            ),
        )
        panel = (
            left + rail,
            right - rail,
            front - 0.013,
            front - PANEL_FRONT_RECESS,
            z0 + rail,
            z1 - rail,
        )
    else:
        front = row["body"][1] + DOOR_FRONT_OFFSET
        src_face = 5
        frame_bounds = (
            (front - 0.017, front, left, left + rail, z0, z1),
            (front - 0.017, front, right - rail, right, z0, z1),
            (
                front - 0.016,
                front - 0.0004,
                left + rail - 0.002,
                right - rail + 0.002,
                z0,
                z0 + rail,
            ),
            (
                front - 0.016,
                front - 0.0004,
                left + rail - 0.002,
                right - rail + 0.002,
                z1 - rail,
                z1,
            ),
        )
        panel = (
            front - 0.013,
            front - PANEL_FRONT_RECESS,
            left + rail,
            right - rail,
            z0 + rail,
            z1 - rail,
        )
    for bounds in frame_bounds:
        _box(mesh, bounds, teal_key, source_key, size, (src_face,))
    _box(mesh, panel, pale_key, door_key, size, (src_face,))


def _make_one(name, props, values, image, images, source_art):
    row = SOURCE[name]
    if tuple(values) != row["values"] or props != EXPECTED_PROPS[name]:
        raise ValueError(f"Audited metadata changed for {name}")
    if (
        source_art is None
        or name not in source_art
        or tuple(source_art[name][0]) != row["values"]
    ):
        raise ValueError("Original Estate 39 counter artwork is required")
    original = source_art[name][1]
    if hashlib.sha256(original.tobytes()).hexdigest() != row["source_sha"]:
        raise ValueError(f"Source pixel hash changed for {name}")
    props_hash = hashlib.sha256(
        json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if props_hash != row["props_sha"]:
        raise ValueError(f"Source property hash changed for {name}")
    source_key, size = _material_images(name, original, values, images)
    charcoal_key = PREFIX + name + "_charcoal"
    pale_key = PREFIX + name + "_pale"
    teal_key = PREFIX + name + "_teal"
    handle_key = PREFIX + name + "_handle"
    door_key = PREFIX + name + "_door_surface"
    mesh = Mesh()
    x0, x1, y0, y1, z0, body_top = row["body"]
    _box(
        mesh,
        (x0, x1, y0, y1, z0, body_top),
        charcoal_key,
        source_key,
        size,
        (1, 3, 5) if row["facing"] == "S" else (1, 3, 5),
    )
    top = list(row["top"])
    top[4] -= 0.008
    _box(mesh, top, charcoal_key, source_key, size, (1, 3, 5))
    door_lo, door_hi = row["door_range"]
    center_gap = DOOR_GAP
    mid = row["door_split"]
    _front_door(
        mesh,
        row,
        source_key,
        door_key,
        pale_key,
        teal_key,
        size,
        door_lo,
        mid - center_gap / 2,
    )
    _front_door(
        mesh,
        row,
        source_key,
        door_key,
        pale_key,
        teal_key,
        size,
        mid + center_gap / 2,
        door_hi,
    )
    if row["facing"] == "E":
        _box(
            mesh,
            (
                row["wall_back"],
                x0 + 0.006,
                y0 + 0.003,
                y1 - 0.003,
                z0 + 0.004,
                body_top - 0.004,
            ),
            charcoal_key,
            source_key,
            size,
        )
    handle_data = (
        ((-0.062, 2.074), (0.078, 2.080))
        if row["facing"] == "S"
        else ((-0.026, 2.084), (0.114, 2.090))
    )
    for center, handle_z in handle_data:
        start = len(mesh.faces)
        if row["facing"] == "S":
            plane = row["body"][3] + 0.015
            mesh.ellipsoid(
                center, plane, handle_z, 0.016, 0.011, 0.040, handle_key, 8, 4
            )
        else:
            plane = row["body"][1] + 0.015
            mesh.ellipsoid(
                plane, center, handle_z, 0.011, 0.016, 0.040, handle_key, 8, 4
            )
        mesh._shells = getattr(mesh, "_shells", []) + [
            (start, len(mesh.faces), "counter-pull")
        ]
    mesh.smooth({handle_key})
    _validate_shells(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds triangle budget: {mesh.triangles()}")
    return mesh, (
        f"Closed charcoal wall cabinet with a source-mapped white counter slab, two teal-framed pale inset doors, "
        f"paired supported teal pulls, and a rear wall-contact panel; {mesh.triangles()} triangles."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    return _make_one(name, props, values, image, images, source_art)
