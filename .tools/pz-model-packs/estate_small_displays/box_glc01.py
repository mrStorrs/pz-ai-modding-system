"""Finite gift-box pile for the Estate 39 Ro-Miku GLC-01 prop."""

import math

from PIL import Image

from model_geometry import Mesh

PREFIX = "estate_box_glc01_"
NAMES = {
    "robin_furniture02_48": "E",
    "robin_furniture02_49": "S",
}

# Each package is a separate floor-supported rectangular parcel in the E basis.
GIFTS = (
    {
        "key": "main",
        "bounds": (-0.45, -0.14, -0.43, -0.12),
        "height": 0.28,
        "body": "cream",
        "ribbon": "red",
        "bow": "bow_red",
        "loop": 0.075,
        "bow_rise": 0.12,
        "ribbon_width": 0.055,
    },
    {
        "key": "blue_bow",
        "bounds": (-0.38, -0.162, -0.118, 0.19),
        "height": 0.29,
        "body": "ivory",
        "ribbon": "gold",
        "bow": "blue",
        "loop": 0.105,
        "bow_rise": 0.12,
        "ribbon_width": 0.044,
    },
    {
        "key": "pink",
        "bounds": (-0.44, -0.24, 0.192, 0.43),
        "height": 0.21,
        "body": "lavender",
        "ribbon": "purple",
        "bow": "purple",
        "loop": 0.060,
        "bow_rise": 0.07,
        "ribbon_width": 0.035,
    },
    {
        "key": "cyan",
        "bounds": (-0.16, 0.04, -0.178, 0.06),
        "height": 0.18,
        "body": "pale_blue",
        "ribbon": "rose",
        "bow": "rose",
        "loop": 0.055,
        "bow_rise": 0.06,
        "ribbon_width": 0.040,
    },
    {
        "key": "brown",
        "bounds": (-0.138, 0.12, -0.42, -0.18),
        "height": 0.18,
        "body": "brown",
        "ribbon": "light_gold",
        "bow": "light_gold",
        "loop": 0.052,
        "bow_rise": 0.06,
        "ribbon_width": 0.035,
    },
)
SAMPLES = {
    "cream": ((60, 188, 65, 201), (226, 218, 215)),
    "ivory": ((55, 188, 63, 196), (227, 222, 215)),
    "lavender": ((17, 212, 27, 222), (212, 168, 216)),
    "pale_blue": ((54, 215, 64, 225), (195, 212, 216)),
    "brown": ((83, 203, 94, 216), (145, 83, 51)),
    "red": ((67, 190, 71, 203), (174, 84, 87)),
    "gold": ((42, 205, 48, 217), (224, 188, 103)),
    "purple": ((11, 202, 24, 213), (168, 107, 186)),
    "rose": ((57, 205, 66, 215), (209, 131, 145)),
    "light_gold": ((81, 199, 91, 208), (202, 167, 112)),
    "blue": ((27, 187, 54, 199), (57, 104, 192)),
    "bow_red": ((42, 168, 52, 180), (211, 171, 171)),
}
EXPOSURE = {
    "cream": (1.06, 1.03, 1.08),
    "ivory": (1.04, 1.04, 1.02),
    "lavender": (1.07, 1.08, 1.07),
    "pale_blue": (1.11, 1.04, 1.06),
    "brown": (1.24, 1.18, 1.20),
    "red": (1.06, 1.03, 1.08),
    "gold": (1.0, 1.0, 1.0),
    "purple": (1.18, 1.18, 1.10),
    "rose": (1.10, 1.10, 1.10),
    "light_gold": (1.18, 1.13, 1.10),
    "blue": (1.15, 1.08, 1.05),
    "bow_red": (1.08, 1.10, 1.08),
}


def _source_canvas(values, crop):
    full = Image.new("RGBA", (values[6], values[7]))
    full.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return full


def _material(images, key, full):
    name = PREFIX + key
    if name not in images:
        bounds, fallback = SAMPLES[key]
        candidates = [
            p[:3]
            for p in full.crop(bounds).getdata()
            if p[3] >= 128 and math.dist(p[:3], fallback) <= 55
        ]
        if len(candidates) < 5:
            candidates = [fallback]
        patch = full.crop(bounds).resize((16, 16), Image.Resampling.NEAREST)
        tile = Image.new("RGBA", (16, 16))
        pixels = tile.load()
        exposure = EXPOSURE[key]
        for y in range(16):
            for x in range(16):
                sample = patch.getpixel((x, y))
                if sample[3] < 128 or math.dist(sample[:3], fallback) > 55:
                    sample = min(
                        candidates,
                        key=lambda candidate: sum(
                            (candidate[i] - fallback[i]) ** 2 for i in range(3)
                        ),
                    )
                rgb = tuple(min(255, round(sample[i] * exposure[i])) for i in range(3))
                pixels[x, y] = rgb + (255,)
        images[name] = tile
    return name


def _box(mesh, bounds, z0, z1, material):
    x0, x1, y0, y1 = bounds
    if not (x0 < x1 and y0 < y1 and z0 < z1):
        raise ValueError("Degenerate present package")
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _belt(mesh, bounds, height, material, max_width):
    x0, x1, y0, y1 = bounds
    width = min(max_width, (x1 - x0) * 0.20, (y1 - y0) * 0.20)
    gap = 0.001
    depth = 0.003
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    # Small independent fabric strips keep each exported component closed.
    _box(
        mesh,
        (x0 - gap, x1 + gap, cy - width / 2, cy + width / 2),
        height - gap,
        height + 2 * gap,
        material,
    )
    _box(
        mesh,
        (cx - width / 2, cx + width / 2, y0 - gap, y1 + gap),
        height + 1.5 * gap,
        height + 4.5 * gap,
        material,
    )
    for x in (x0 - gap - depth, x1 - gap):
        _box(
            mesh,
            (x, x + depth + 2 * gap, cy - width / 2, cy + width / 2),
            gap,
            height - 2 * gap,
            material,
        )
    for y in (y0 - gap - depth, y1 - gap):
        _box(
            mesh,
            (cx - width / 2, cx + width / 2, y, y + depth + 2 * gap),
            gap,
            height + 2 * gap,
            material,
        )


def _ellipsoid(mesh, x, y, z, rx, ry, rz, material):
    temp = Mesh()
    temp.ellipsoid(x, y, z, rx, ry, rz, material, sides=8, rings=3)
    mesh.add(temp)


def _bow_lobe(mesh, x, y, z, rx, ry, rz, angle, material):
    temp = Mesh()
    temp.ellipsoid(0, 0, 0, rx, ry, rz, material, sides=8, rings=3)
    c, s = math.cos(angle), math.sin(angle)
    for points, key, uv in temp.faces:
        mapped = [
            (x + px * c - py * s, y + px * s + py * c, z + pz) for px, py, pz in points
        ]
        mesh.face(mapped, key, uv)


def _bow(mesh, spec, material):
    x0, x1, y0, y1 = spec["bounds"]
    height = spec["height"]
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    radius = spec["loop"]
    rise = spec["bow_rise"]
    if spec["key"] == "blue_bow":
        petal = radius * 0.42
        for dx, dy, scale in (
            (0, 0, 1.0),
            (-0.62, 0, 0.88),
            (0.62, 0, 0.88),
            (0, -0.58, 0.82),
            (0, 0.58, 0.82),
            (-0.38, -0.38, 0.70),
            (0.38, 0.38, 0.70),
        ):
            _ellipsoid(
                mesh,
                cx + dx * radius,
                cy + dy * radius,
                height + 0.018,
                petal * scale,
                petal * scale * 0.82,
                min(0.034, radius * 0.31) * scale,
                material,
            )
        return
    lobe_rz = max(0.030, min(0.060, rise * 0.50))
    lobe_z = height + rise * 0.38
    lobe_rx = radius * 0.88
    lobe_ry = radius * 0.50
    _bow_lobe(
        mesh,
        cx - radius * 0.55,
        cy,
        lobe_z,
        lobe_rx,
        lobe_ry,
        lobe_rz,
        math.radians(-27),
        material,
    )
    _bow_lobe(
        mesh,
        cx + radius * 0.55,
        cy,
        lobe_z,
        lobe_rx,
        lobe_ry,
        lobe_rz,
        math.radians(27),
        material,
    )
    _ellipsoid(
        mesh,
        cx,
        cy,
        height + lobe_rz * 0.20,
        radius * 0.35,
        radius * 0.30,
        lobe_rz * 0.92,
        material,
    )
    tail = min(0.075, (x1 - x0) * 0.30)
    tail_width = max(0.012, min(0.032, radius * 0.34))
    _box(
        mesh,
        (cx - tail, cx - tail_width / 2, cy - 0.013, cy + 0.013),
        height + 0.001,
        height + 0.005,
        material,
    )
    _box(
        mesh,
        (cx + tail_width / 2, cx + tail, cy - 0.013, cy + 0.013),
        height + 0.001,
        height + 0.005,
        material,
    )


def _draped_ribbon(mesh, bounds, height, material):
    x0, x1, y0, y1 = bounds
    cx = (x0 + x1) / 2
    width = min(0.095, (x1 - x0) * 0.32)
    thickness = 0.006
    # The two broad tails wrap down the source-visible front face of the large parcel.
    for face_y, upper_y in ((y0, False), (y1, True)):
        front = face_y + (thickness if upper_y else -thickness)
        back = face_y - (thickness * 0.25 if upper_y else -thickness * 0.25)
        for shift, lean in ((-width * 0.62, -0.080), (width * 0.62, 0.080)):
            top = cx + shift
            bottom = top + lean
            left_top, right_top = top - width * 0.42, top + width * 0.42
            left_bottom, right_bottom = bottom - width * 0.42, bottom + width * 0.42
            upper = max(0.015, height - 0.006)
            lower = 0.012
            a = [
                (left_top, front, upper),
                (right_top, front, upper),
                (right_bottom, front, lower),
                (left_bottom, front, lower),
            ]
            b = [(x, back, z) for x, _, z in a]
            front_face = a if upper_y else list(reversed(a))
            back_face = list(reversed(b)) if upper_y else b
            faces = [front_face, back_face]
            for i in range(4):
                j = (i + 1) % 4
                side = [a[i], a[j], b[j], b[i]]
                faces.append(list(reversed(side)) if upper_y else side)
            for face in faces:
                mesh.face(face, material, [(0, 0), (1, 0), (1, 1), (0, 1)])


def _make(owner, facing, source_art, images):
    full = _source_canvas(*source_art["robin_furniture02_48"])
    for key in SAMPLES:
        _material(images, key, full)
    mesh = Mesh()
    for gift in GIFTS:
        x0, x1, y0, y1 = gift["bounds"]
        bounds = gift["bounds"]
        height = gift["height"]
        _box(mesh, bounds, 0, height, _material(images, gift["body"], full))
        _belt(
            mesh,
            bounds,
            height,
            _material(images, gift["ribbon"], full),
            gift["ribbon_width"],
        )
        if gift["key"] == "blue_bow":
            _draped_ribbon(
                mesh, bounds, height, _material(images, gift["ribbon"], full)
            )
        _bow(mesh, gift, _material(images, gift["bow"], full))
    return mesh


def _face_s(mesh):
    mirrored = Mesh()
    for points, material, uv in mesh.faces:
        mirrored.face(
            [(point[1], point[0], point[2]) for point in reversed(points)],
            material,
            list(reversed(uv)),
        )
    return mirrored


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = NAMES[name]
    if props.get("Facing") != facing:
        raise ValueError("Source-facing metadata changed for " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("Unexpected original canvas scale for " + name)
    if source_art is None or "robin_furniture02_48" not in source_art:
        raise ValueError("Exact E/S original source art is required")
    mesh = _make(owner, facing, source_art, images)
    if facing == "S":
        mesh = _face_s(mesh)
    return (
        mesh,
        "Five separate source-finished gift parcels with closed wrapped bodies, real intersecting ribbon bands and raised looped bows; each rests on its floor footprint",
    )
