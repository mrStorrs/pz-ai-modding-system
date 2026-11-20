"""Three aged human skulls in a loose floor pile, modeled as finite bone anatomy."""

import math
import random
from PIL import Image
from model_geometry import Mesh
from havenfall_storage01_furniture.paint import paint_observed_faces

OWNER = "Cathaya Valley 2.0 B42 version"
SPRITES = ("cathaya_furniture_03_4", "cathaya_furniture_03_5")
PREFIX = "cathaya_skulls1_"
EXPECTED = {
    "cathaya_furniture_03_4": {
        "CustomName": "1",
        "Facing": "S",
        "GroupName": "skulls",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "10",
    },
    "cathaya_furniture_03_5": {
        "CustomName": "1",
        "Facing": "E",
        "GroupName": "skulls",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "10",
    },
}
CAMERA_V = 78.383666


def _sampled_texture(images, source_art, label, low, high, fallback):
    key = PREFIX + label
    if key in images:
        return key
    samples = []
    if isinstance(source_art, dict):
        for item in source_art.values():
            if not (isinstance(item, tuple) and len(item) == 2):
                continue
            _, im = item
            for p in im.convert("RGBA").getdata():
                if p[3] < 128:
                    continue
                l = 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]
                if low <= l < high:
                    samples.append(p[:3])
    base = (
        tuple(sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3))
        if samples
        else fallback
    )
    rng = random.Random(f"{PREFIX}{label}{base}")
    tex = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8):
            d = rng.randrange(-2, 3)
            color = tuple(max(0, min(255, c + d)) for c in base)
            tex.putpixel((x, y), color + (255,))
    images[key] = tex
    return key


def _add(mesh, part, degrees=0, tx=0, ty=0, tz=0, sx=1, sy=1, sz=1):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    for k, (points, mat, uv) in enumerate(part.faces):
        out = []
        for x, y, z in points:
            x, y, z = x * sx, y * sy, z * sz
            out.append((x * c - y * s + tx, x * s + y * c + ty, z + tz))
        mesh.face(out, mat, uv)


def _torus_xz(mesh, cx, cy, cz, rx, rz, tube, depth, material, sides=14, steps=5):
    rows = []
    for i in range(sides):
        theta = math.tau * i / sides
        row = []
        for j in range(steps):
            phi = math.tau * j / steps
            radial = math.cos(phi)
            row.append(
                (
                    cx + (rx + tube * radial) * math.cos(theta),
                    cy + depth * math.sin(phi),
                    cz + (rz + tube * radial) * math.sin(theta),
                )
            )
        rows.append(row)
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(steps):
            nj = (j + 1) % steps
            pts = [rows[i][j], rows[i][nj], rows[ni][nj], rows[ni][j]]
            mesh.face(pts, material)


def _orbital_well(mesh, x, y, z, rx, rz, mats):
    _torus_xz(mesh, x, y, z, rx, rz, 0.010, 0.012, mats["bone_light"], 12, 4)
    # A dark recessed surface sits behind the raised orbital rim as the visible socket.
    mesh.ellipsoid(x, y - 0.020, z, rx * 0.58, 0.008, rz * 0.58, mats["deep"], 10, 5)


def _nose_well(mesh, x, y, z, mats):
    outer = [
        (-0.024, 0.032),
        (-0.030, 0.010),
        (-0.020, -0.018),
        (0, -0.039),
        (0.020, -0.018),
        (0.030, 0.010),
        (0.024, 0.032),
    ]
    # Individual closed bone segments make the irregular nasal margin.
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        a, b = outer[i], outer[j]
        mesh.segment(
            (x + a[0], y, z + a[1]),
            (x + b[0], y, z + b[1]),
            0.004,
            mats["bone_light"],
            5,
        )
    mesh.ellipsoid(x, y - 0.022, z, 0.016, 0.006, 0.022, mats["deep"], 8, 4)


def _jaw(mesh, cx, cy, mats):
    # A continuous U-shaped mandible, with both rami and the front chin.
    points = [
        (-0.105, cy - 0.018, 0.105),
        (-0.112, cy + 0.055, 0.072),
        (-0.080, cy + 0.115, 0.035),
        (-0.040, cy + 0.151, 0.018),
        (0, cy + 0.160, 0.012),
        (0.040, cy + 0.151, 0.018),
        (0.080, cy + 0.115, 0.035),
        (0.112, cy + 0.055, 0.072),
        (0.105, cy - 0.018, 0.105),
    ]
    for a, b in zip(points, points[1:]):
        mesh.segment(
            (cx + a[0], a[1], a[2]), (cx + b[0], b[1], b[2]), 0.016, mats["bone"], 8
        )
    mesh.segment(
        (cx - 0.105, cy - 0.018, 0.105),
        (cx - 0.078, cy - 0.050, 0.126),
        0.013,
        mats["bone"],
    )
    mesh.segment(
        (cx + 0.105, cy - 0.018, 0.105),
        (cx + 0.078, cy - 0.050, 0.126),
        0.013,
        mats["bone"],
    )
    # Small worn incisors retain the separated tooth row seen below the nasal bone.
    for i in range(7):
        x = cx + (i - 3) * 0.018
        mesh.frustum(x, cy + 0.145, 0.064, 0.008, 0.006, 0.026, mats["tooth"], 5)


def _skull(mesh, mats, cx, cy, yaw):
    m = Mesh()
    # Rounded neurocranium; separate facial bones leave the orbital and nasal recesses open.
    m.ellipsoid(0, cy - 0.016, 0.142, 0.119, 0.101, 0.128, mats["bone"], 12, 6)
    # Forehead and brow bridge sit above the hollow orbits.
    m.ellipsoid(0, cy + 0.070, 0.213, 0.103, 0.036, 0.047, mats["bone_light"], 10, 5)
    m.segment(
        (-0.100, cy + 0.088, 0.205), (0.100, cy + 0.088, 0.205), 0.012, mats["bone"]
    )
    for eye_x in (-0.050, 0.050):
        _orbital_well(m, eye_x, cy + 0.105, 0.166, 0.045, 0.052, mats)
    # Nasal bridge and flared cheek bones frame the central aperture.
    m.segment((0, cy + 0.090, 0.205), (0, cy + 0.128, 0.132), 0.016, mats["bone_light"])
    m.ellipsoid(
        -0.084, cy + 0.071, 0.114, 0.047, 0.046, 0.050, mats["bone_shadow"], 8, 5
    )
    m.ellipsoid(
        0.084, cy + 0.071, 0.114, 0.047, 0.046, 0.050, mats["bone_shadow"], 8, 5
    )
    _nose_well(m, 0, cy + 0.136, 0.120, mats)
    # Upper jaw and tooth bed join the cheek bones; a small mouth gap remains above the mandible.
    m.ellipsoid(0, cy + 0.075, 0.080, 0.069, 0.046, 0.047, mats["bone"], 10, 5)
    for i in range(7):
        x = (i - 3) * 0.017
        m.frustum(x, cy + 0.119, 0.093, 0.007, 0.005, 0.023, mats["tooth"], 5)
    _jaw(m, 0, cy, mats)
    m.box(-0.061, 0.061, cy + 0.095, cy + 0.152, 0.011, 0.071, mats["bone"])
    m.box(-0.060, 0.061, cy + 0.098, cy + 0.121, 0.080, 0.105, mats["bone_shadow"])
    m.box(-0.047, 0.047, cy + 0.092, cy + 0.154, 0, 0.039, mats["bone"])
    # Brown temporal staining is material on bone surfaces, not a painted silhouette plane.
    m.ellipsoid(-0.112, cy + 0.040, 0.163, 0.014, 0.018, 0.040, mats["stain"], 6, 4)
    m.ellipsoid(0.112, cy + 0.040, 0.163, 0.014, 0.018, 0.040, mats["stain"], 6, 4)
    _add(mesh, m, yaw, cx, 0, 0, sx=1.0, sy=1.0, sz=1.0)


def _cluster(props, mats):
    base = Mesh()
    # One forward skull and two slightly splayed skulls behind it, each grounded at its jaw.
    _skull(base, mats, 0, 0.160, 0)
    _skull(base, mats, -0.180, -0.070, 0)
    _skull(base, mats, 0.180, -0.070, 0)
    # Refine the cluster footprint from the source pixel centers while keeping its floor contacts.
    if props["Facing"] == "S":
        fitted = Mesh()
        sx, sy, sz = 1.28, 1.28, 1.20
        tx, ty = 0.120, 0.196
        rot = 0
    else:
        fitted = Mesh()
        sx, sy, sz = 1.28, 1.28, 1.20
        tx, ty = 0.187, 0.149
        rot = 270
    _add(fitted, base, rot, tx, ty, 0, sx=sx, sy=sy, sz=sz)
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    if props != EXPECTED[name]:
        raise ValueError(f"Audited skull metadata changed for {name}: {props}")
    mats = {
        "bone": _sampled_texture(images, source_art, "bone", 170, 220, (215, 209, 194)),
        "bone_light": _sampled_texture(
            images, source_art, "bone_light", 220, 256, (236, 231, 220)
        ),
        "bone_shadow": _sampled_texture(
            images, source_art, "bone_shadow", 110, 170, (160, 148, 128)
        ),
        "stain": _sampled_texture(images, source_art, "stain", 55, 110, (102, 82, 60)),
        "cavity": _sampled_texture(images, source_art, "cavity", 25, 60, (55, 34, 19)),
        "deep": _sampled_texture(images, source_art, "deep", 0, 30, (24, 9, 2)),
        "tooth": _sampled_texture(
            images, source_art, "tooth", 200, 235, (224, 218, 204)
        ),
    }
    mesh = _cluster(props, mats)
    if props["Facing"] == "S":
        sx, sy, sz, dx, dy = 0.738, 1.115, 1.164, 0, -0.114
    else:
        sx, sy, sz, dx, dy = 1.024, 0.802, 1.279, -0.081, 0
    mesh.faces = [
        ([(x * sx + dx, y * sy + dy, z * sz) for x, y, z in ps], key, uv)
        for ps, key, uv in mesh.faces
    ]
    paint_observed_faces(mesh, name, values, image, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return (
        mesh,
        f"three anatomically segmented skulls; recessed orbit/nasal cavities and connected jaws; {mesh.triangles()} triangles",
    )
