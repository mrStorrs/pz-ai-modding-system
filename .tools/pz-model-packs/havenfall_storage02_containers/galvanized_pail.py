"""Source-fitted finite model for HavenFall-Storage-02_26."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


NAME = "HavenFall-Storage-02_26"
K = 78.383666
CX = CY = 0.0
HEIGHT = 0.54
RADIAL_FIT = 0.885
HEIGHT_FIT = HEIGHT / 0.56
OUTER = [
    (0.188, 0.010),
    (0.190, 0.035),
    (0.195, 0.130),
    (0.204, 0.235),
    (0.210, 0.285),
    (0.224, 0.302),
    (0.225, 0.315),
    (0.216, 0.327),
    (0.224, 0.397),
    (0.238, 0.415),
    (0.239, 0.427),
    (0.232, 0.438),
    (0.244, 0.505),
    (0.253, 0.526),
    (0.260, 0.540),
    (0.258, 0.553),
    (0.229, 0.553),
]
INNER = [
    (0.214, 0.553),
    (0.213, 0.535),
    (0.207, 0.485),
    (0.197, 0.390),
    (0.184, 0.275),
    (0.169, 0.150),
    (0.161, 0.060),
]
OUTER = [(r * RADIAL_FIT, z * HEIGHT_FIT) for r, z in OUTER]
INNER = [(r * RADIAL_FIT, z * HEIGHT_FIT) for r, z in INNER]
OUTER = [
    (0.200, 0.0),
    (0.203, OUTER[1][1]),
    (0.210, OUTER[2][1]),
    (0.215, OUTER[3][1]),
    (0.215, OUTER[4][1]),
    (0.226, OUTER[5][1]),
    (0.226, OUTER[6][1]),
    (0.216, OUTER[7][1]),
    (0.226, OUTER[8][1]),
    (0.238, OUTER[9][1]),
    (0.239, OUTER[10][1]),
    (0.232, OUTER[11][1]),
    (0.244, OUTER[12][1]),
    (0.253, OUTER[13][1]),
    (0.260, OUTER[14][1]),
    (0.258, OUTER[15][1]),
    (0.229, OUTER[16][1]),
]
INNER[0] = (0.205, INNER[0][1])


def _sample_source(values, image):
    ox, oy = values[4:6]
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    return np.asarray(canvas).copy()


def _radius_at(z, profile):
    for (ra, za), (rb, zb) in zip(profile, profile[1:]):
        if za <= z <= zb:
            t = (z - za) / max(zb - za, 1e-9)
            return ra * (1 - t) + rb * t
    return profile[0][0] if z < profile[0][1] else profile[-1][0]


def _nearest_source(source, x, y, valid, average):
    ix, iy = int(round(x)), int(round(y))
    h, w = valid.shape
    if 0 <= ix < w and 0 <= iy < h and valid[iy, ix]:
        return source[iy, ix, :3].astype(np.float32)
    if 0 <= iy < h:
        row = np.flatnonzero(valid[iy])
        if len(row):
            return source[iy, row[np.argmin(np.abs(row - ix))], :3].astype(np.float32)
    return average


def _body_texture(source, material_key, width=128, height=96):
    src = source["pixels"]
    valid = src[:, :, 3] >= 96
    ys, xs = np.where(src[:, :, 3] >= 128)
    if not len(xs):
        raise ValueError("Assigned source crop has no visible pixels")
    # Keep only the pail; the exact crop contains no coherent external hardware.
    core = (xs >= 39) & (xs <= 87) & (ys >= 170) & (ys <= 234)
    ys, xs = ys[core], xs[core]
    mask = np.zeros(valid.shape, dtype=bool)
    mask[ys, xs] = True
    valid &= mask
    valid[191:210, 39:46] = False
    colors = src[valid, :3].astype(np.float32)
    average = np.mean(colors, axis=0)
    texture = Image.new("RGBA", (width, height), (90, 90, 90, 255))
    pixels = texture.load()
    light = np.array((0.3, 0.4, 0.8660254), dtype=float)
    for py in range(height):
        z = HEIGHT * (1 - py / (height - 1))
        radius = _radius_at(z, OUTER)
        for px in range(width):
            theta = math.tau * px / width
            x = CX + radius * math.cos(theta)
            y = CY + radius * math.sin(theta)
            sx = 64 + 64 * (x - y)
            u, v = x - CX, y - CY
            # Continue the oxidized finish around the circumference without
            # sampling unrelated contents and shadows as the side rotates.
            depth = abs(u + v) + CX + CY
            sy = 224 + 32 * depth - K * z
            color = _nearest_source(src, sx, sy, valid, average)
            normal = np.array((math.cos(theta), math.sin(theta), 0.0))
            shade = 0.65 + 0.35 * max(0.0, float(normal @ light))
            albedo = np.clip(np.rint(color / shade), 0, 255).astype(np.uint8)
            pixels[px, py] = tuple(albedo) + (255,)
    return texture


def _interior_texture(source, width=64, height=64):
    src = source["pixels"]
    region = src[173:193, 45:84]
    valid = region[:, :, 3] >= 128
    sample = region[valid, :3].astype(np.float32)
    mean = np.median(sample, axis=0)
    source_valid = np.zeros((src.shape[0], src.shape[1]), dtype=bool)
    source_valid[173:193, 45:84] = valid
    inner_profile = list(reversed(INNER))
    light = np.array((0.3, 0.4, 0.8660254), dtype=float)
    image = Image.new("RGBA", (width, height))
    p = image.load()
    for y in range(height):
        z = HEIGHT * (1 - y / (height - 1))
        radius = _radius_at(z, inner_profile)
        for x in range(width):
            theta = math.tau * x / width
            sx = 64 + 64 * (
                CX + radius * math.cos(theta) - CY - radius * math.sin(theta)
            )
            sy = (
                224
                + 32 * (CX + CY + radius * (math.cos(theta) + math.sin(theta)))
                - K * z
            )
            ex, ey = (sx - 64) / 19.0, (sy - 181.5) / 9.5
            if ex * ex + ey * ey <= 1.0:
                color = _nearest_source(src, sx, sy, source_valid, mean)
            else:
                color = mean
            normal = np.array((-math.cos(theta), -math.sin(theta), 0.0))
            shade = 0.65 + 0.35 * max(0.0, float(normal @ light))
            albedo = np.clip(np.rint(color / shade), 0, 255).astype(np.uint8)
            p[x, y] = tuple(albedo) + (255,)
    return image


def _tab_texture(source, width=16, height=32):
    src = source["pixels"]
    crop = src[192:209, 41:44].copy()
    if crop.size == 0 or not np.any(crop[:, :, 3] >= 128):
        raise ValueError("Side fitting source patch is empty")
    base = np.median(crop[crop[:, :, 3] >= 128, :3], axis=0).astype(np.float32)
    alpha = crop[:, :, 3:4].astype(np.float32) / 255
    opaque = np.concatenate(
        (crop[:, :, :3] * alpha + base * (1 - alpha), np.full_like(alpha, 255)), axis=2
    )
    return Image.fromarray(np.clip(opaque, 0, 255).astype(np.uint8)).resize(
        (width, height), Image.Resampling.NEAREST
    )


def _rim_texture(source, width=64, height=16):
    src = source["pixels"]
    band = src[171:197, 41:87]
    valid = band[:, :, 3] >= 128
    colors = band[valid, :3].astype(np.float32)
    if len(colors) == 0:
        raise ValueError("Visible rim colors were not found")
    mean = np.median(colors, axis=0)
    image = Image.new("RGBA", (width, height))
    p = image.load()
    for y in range(height):
        for x in range(width):
            grain = 5 * math.sin(x * 0.77) + 2 * math.sin(y * 1.1 + x * 0.11)
            rgb = tuple(int(max(0, min(255, c + grain))) for c in mean)
            p[x, y] = rgb + (255,)
    return image


def _face(mesh, points, material, uv):
    mesh.face(points, material, uv)


def _annulus(mesh, cx, cy, z, outer_r, inner_r, material, sides=32):
    for i in range(sides):
        a, b = math.tau * i / sides, math.tau * (i + 1) / sides
        pa = (cx + outer_r * math.cos(a), cy + outer_r * math.sin(a), z)
        pb = (cx + outer_r * math.cos(b), cy + outer_r * math.sin(b), z)
        qa = (cx + inner_r * math.cos(a), cy + inner_r * math.sin(a), z)
        qb = (cx + inner_r * math.cos(b), cy + inner_r * math.sin(b), z)
        _face(
            mesh,
            [pa, pb, qb, qa],
            material,
            [
                (i / sides, 0),
                ((i + 1) / sides, 0),
                ((i + 1) / sides, 1),
                (i / sides, 1),
            ],
        )


def _revolve_outer(mesh, material="pail_body", sides=32):
    for (ra, za), (rb, zb) in zip(OUTER, OUTER[1:]):
        for i in range(sides):
            t0, t1 = math.tau * i / sides, math.tau * (i + 1) / sides
            p0 = (CX + ra * math.cos(t0), CY + ra * math.sin(t0), za)
            p1 = (CX + ra * math.cos(t1), CY + ra * math.sin(t1), za)
            q1 = (CX + rb * math.cos(t1), CY + rb * math.sin(t1), zb)
            q0 = (CX + rb * math.cos(t0), CY + rb * math.sin(t0), zb)
            uv = [
                (i / sides, 1 - za / HEIGHT),
                ((i + 1) / sides, 1 - za / HEIGHT),
                ((i + 1) / sides, 1 - zb / HEIGHT),
                (i / sides, 1 - zb / HEIGHT),
            ]
            _face(mesh, [p0, p1, q1, q0], material, uv)


def _revolve_inner(mesh, material="pail_inner", sides=32):
    levels = list(reversed(INNER))
    for (ra, za), (rb, zb) in zip(levels, levels[1:]):
        for i in range(sides):
            t0, t1 = math.tau * i / sides, math.tau * (i + 1) / sides
            p0 = (CX + ra * math.cos(t0), CY + ra * math.sin(t0), za)
            p1 = (CX + ra * math.cos(t1), CY + ra * math.sin(t1), za)
            q1 = (CX + rb * math.cos(t1), CY + rb * math.sin(t1), zb)
            q0 = (CX + rb * math.cos(t0), CY + rb * math.sin(t0), zb)
            uv = [
                (i / sides, 1 - za / HEIGHT),
                (i / sides, 1 - zb / HEIGHT),
                ((i + 1) / sides, 1 - zb / HEIGHT),
                ((i + 1) / sides, 1 - za / HEIGHT),
            ]
            _face(mesh, [p0, q0, q1, p1], material, uv)


def _bottoms(mesh, sides=32):
    outer_r, outer_z = OUTER[0]
    inner_r, inner_z = INNER[-1]
    outer_center = (CX, CY, outer_z)
    inner_center = (CX, CY, inner_z)
    for i in range(sides):
        a, b = math.tau * i / sides, math.tau * (i + 1) / sides
        oa = (CX + outer_r * math.cos(a), CY + outer_r * math.sin(a), outer_z)
        ob = (CX + outer_r * math.cos(b), CY + outer_r * math.sin(b), outer_z)
        ia = (CX + inner_r * math.cos(a), CY + inner_r * math.sin(a), inner_z)
        ib = (CX + inner_r * math.cos(b), CY + inner_r * math.sin(b), inner_z)
        _face(mesh, [outer_center, ob, oa], "pail_body", [(0.5, 0.5)] * 3)
        v = 1 - inner_z / HEIGHT
        _face(
            mesh,
            [inner_center, ia, ib],
            "pail_inner",
            [(0.5, v), (i / sides, v), ((i + 1) / sides, v)],
        )


def _side_tab(mesh, theta, material="hf_storage02_26_tab"):
    radial = (math.cos(theta), math.sin(theta))
    tangent = (-math.sin(theta), math.cos(theta))
    r0, r1 = 0.170, 0.232
    t0, t1 = -0.020, 0.020
    z0, z1 = 0.230, 0.365

    def pt(r, t, z):
        return (
            CX + radial[0] * r + tangent[0] * t,
            CY + radial[1] * r + tangent[1] * t,
            z,
        )

    surfaces = [
        (
            [pt(r0, t0, z0), pt(r1, t0, z0), pt(r1, t0, z1), pt(r0, t0, z1)],
            (-tangent[0], -tangent[1], 0),
        ),
        (
            [pt(r0, t1, z0), pt(r1, t1, z0), pt(r1, t1, z1), pt(r0, t1, z1)],
            (tangent[0], tangent[1], 0),
        ),
        (
            [pt(r0, t0, z0), pt(r0, t1, z0), pt(r0, t1, z1), pt(r0, t0, z1)],
            (-radial[0], -radial[1], 0),
        ),
        (
            [pt(r1, t0, z0), pt(r1, t1, z0), pt(r1, t1, z1), pt(r1, t0, z1)],
            (radial[0], radial[1], 0),
        ),
        ([pt(r0, t0, z0), pt(r1, t0, z0), pt(r1, t1, z0), pt(r0, t1, z0)], (0, 0, -1)),
        ([pt(r0, t0, z1), pt(r1, t0, z1), pt(r1, t1, z1), pt(r0, t1, z1)], (0, 0, 1)),
    ]
    camera = (0.6123724357, 0.6123724357, 0.5)
    for points, expected in surfaces:
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(normal[i] * expected[i] for i in range(3)) < 0:
            points = list(reversed(points))
            uv = list(reversed(uv))
        _face(mesh, points, material, uv)


def _make_mesh(images, source):
    body_key, inside_key, rim_key, tab_key = (
        "pail_body",
        "pail_inner",
        "hf_storage02_26_rim",
        "hf_storage02_26_tab",
    )
    if body_key not in images:
        images[body_key] = _body_texture(source, body_key)
    if inside_key not in images:
        images[inside_key] = _interior_texture(source)
    if rim_key not in images:
        images[rim_key] = _rim_texture(source)
    if tab_key not in images:
        images[tab_key] = _tab_texture(source)

    mesh = Mesh()
    _revolve_outer(mesh)
    # The rolled lip is a real annular bridge between the exterior and inner wall.
    _annulus(
        mesh, CX, CY, OUTER[-1][1], OUTER[-1][0], INNER[0][0], "hf_storage02_26_rim"
    )
    _revolve_inner(mesh)
    _bottoms(mesh)
    _side_tab(mesh, math.radians(135))
    _side_tab(mesh, math.radians(-45))
    # Circular base bead ties the thin wall into the ground-bearing bottom.
    # It is represented by the low profile changes in the closed outer shell.
    mesh.smooth({"pail_body", "pail_inner"})
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != NAME:
        return None
    source_values, source_image = (values, image)
    if source_art and name in source_art:
        source_values, source_image = source_art[name]
    source = {
        "values": source_values,
        "pixels": _sample_source(source_values, source_image),
    }
    mesh = _make_mesh(images, source)
    return (
        mesh,
        "Open tapered galvanised pail with rolled annular rim, formed reinforcing bands and a finite inner cavity; no carry handle is visible in the assigned source facing.",
    )
