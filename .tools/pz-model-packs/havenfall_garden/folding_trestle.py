from __future__ import annotations

import math
import re

import numpy as np
from PIL import Image
from model_geometry import Mesh

PREFIX = "HavenFall-f_wallvines-02_"
NAMES = {PREFIX + "80", PREFIX + "81"}
CAMERA_K = 78.383666
TOP_Z = 30.0 / 96.0 * 2.4494896
LONG = 0.96
WIDTH = 0.66
_IMAGES = {}


def _source_uv(point, values, image):
    x, y, z = point
    px = 64.0 + 64.0 * (x - y) - values[4]
    py = 224.0 + 32.0 * (x + y) - CAMERA_K * z - values[5]
    return (
        max(0.0, min(image.width - 1.0, px - 0.5)) / max(1, image.width - 1),
        max(0.0, min(image.height - 1.0, py - 0.5)) / max(1, image.height - 1),
    )


def _rgba_source(image):
    arr = np.asarray(image.convert("RGBA")).copy()
    rgb, alpha = arr[:, :, :3], arr[:, :, 3]
    valid = alpha > 128
    if not valid.any():
        raise ValueError("table source contains no opaque wood pixels")
    fill = tuple(np.median(rgb[valid], axis=0).astype(np.uint8))
    rgb[~valid] = fill
    arr[:, :, 3] = 255
    return Image.fromarray(arr, "RGBA")


def _face(mesh, points, material, uv, outward):
    a, b, c = points[:3]
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    n = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(n[i] * outward[i] for i in range(3)) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
    a, b, c = points[:3]
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    n = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    if length < 1e-12:
        raise ValueError("degenerate table face")
    normal = tuple(v / length for v in n)
    mesh.face(points, material, uv, [normal] * len(points))


def _transform(s, t, z, facing):
    if facing == "E":
        return (t, -s, z)
    return (s, t, z)


def _projected_face(mesh, points, material, image, values, outward):
    _face(
        mesh, points, material, [_source_uv(p, values, image) for p in points], outward
    )


def _prism(
    mesh, corners, material, source_key, image, values, facing, top_source=False
):
    a, b, c, d, e, f, g, h = corners
    faces = [
        ([a, d, c, b], (0, 0, -1), False),
        ([e, f, g, h], (0, 0, 1), top_source),
        ([a, b, f, e], (0, -1, 0), False),
        ([d, h, g, c], (0, 1, 0), False),
        ([a, e, h, d], (-1, 0, 0), False),
        ([b, c, g, f], (1, 0, 0), False),
    ]
    for face, n, project in faces:
        if project:
            _projected_face(mesh, face, source_key, image, values, n)
        else:
            _face(mesh, face, material, [(0, 1), (1, 1), (1, 0), (0, 0)], n)


def _board(mesh, s0, s1, t0, t1, z0, z1, wood, source_key, image, values, facing):
    pts = [
        _transform(s, t, z, facing)
        for s, t, z in (
            (s0, t0, z0),
            (s1, t0, z0),
            (s1, t1, z0),
            (s0, t1, z0),
            (s0, t0, z1),
            (s1, t0, z1),
            (s1, t1, z1),
            (s0, t1, z1),
        )
    ]
    # Face order in _prism follows the local s/t/z axes; use the source for every outward board face.
    a, b, c, d, e, f, g, h = pts
    quads = [
        ([a, d, c, b], (0, 0, -1), False),
        ([e, f, g, h], (0, 0, 1), True),
        ([a, b, f, e], (0, -1, 0), False),
        ([d, h, g, c], (0, 1, 0), False),
        ([a, e, h, d], (-1, 0, 0), False),
        ([b, c, g, f], (1, 0, 0), False),
    ]
    for face, local_normal, top in quads:
        normal = local_normal
        if facing == "E":
            normal = (local_normal[1], -local_normal[0], local_normal[2])
        _projected_face(mesh, face, source_key, image, values, normal)


def _beam(
    mesh,
    start,
    end,
    width,
    depth,
    material,
    source_key,
    image,
    values,
    facing,
    project=True,
):
    s0, t0, z0 = start
    s1, t1, z1 = end
    ds, dt, dz = s1 - s0, t1 - t0, z1 - z0
    length = math.sqrt(ds * ds + dt * dt + dz * dz)
    if length < 1e-8:
        raise ValueError("zero-length support beam")
    axis = (ds / length, dt / length, dz / length)
    # The brace width lies in the trestle plane; its depth follows the table's long axis.
    perp = (0.0, -axis[2], axis[1])
    pl = math.sqrt(perp[1] ** 2 + perp[2] ** 2)
    perp = (0.0, perp[1] / pl, perp[2] / pl)
    halfd = depth * 0.5
    halfw = width * 0.5
    v = []
    for s, t, z in (start, end):
        for q in (-1, 1):
            for along in (-1, 1):
                v.append(
                    _transform(
                        s + along * halfd,
                        t + perp[1] * q * halfw,
                        z + perp[2] * q * halfw,
                        facing,
                    )
                )
    faces = [
        [v[0], v[2], v[3], v[1]],
        [v[4], v[5], v[7], v[6]],
        [v[0], v[4], v[6], v[2]],
        [v[1], v[3], v[7], v[5]],
        [v[0], v[1], v[5], v[4]],
        [v[2], v[6], v[7], v[3]],
    ]
    center = _transform((s0 + s1) / 2, (t0 + t1) / 2, (z0 + z1) / 2, facing)
    for points in faces:
        fc = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
        n = tuple(fc[i] - center[i] for i in range(3))
        if project:
            _projected_face(mesh, points, source_key, image, values, n)
        else:
            _face(mesh, points, material, [(0, 1), (1, 1), (1, 0), (0, 0)], n)


def _wood_color(image):
    arr = np.asarray(image.convert("RGBA"))
    rgb = arr[:, :, :3].astype(float)
    a = arr[:, :, 3] > 128
    r, g, b = rgb.transpose(2, 0, 1)
    wood = a & (r > g * 1.02) & (g > b * 1.01) & (r > 45) & (g > 25)
    if wood.sum() < 12:
        wood = a
    return tuple(np.median(rgb[wood], axis=0).astype(int))


def _model(name, props, values, image):
    facing = props.get("Facing", "S")
    if facing not in ("E", "S"):
        raise ValueError(f"unexpected table facing {facing}")
    image = _rgba_source(image)
    tag = re.sub(r"[^A-Za-z0-9_]", "_", name)
    src = f"hf80_source_{tag}"
    wood = f"hf80_wood_{tag}"
    _IMAGES[src] = image
    _IMAGES[wood] = Image.new("RGBA", (8, 8), _wood_color(image) + (255,))
    m = Mesh()
    hs = LONG / 2
    hw = WIDTH / 2
    z1 = TOP_Z
    z0 = z1 - 0.04
    # Four separated top planks follow the long grain and preserve the narrow observed seams.
    plank_w = (WIDTH - 0.018 * 3) / 4
    for i in range(4):
        t0 = -hw + i * (plank_w + 0.018)
        t1 = t0 + plank_w
        _board(m, -hs, hs, t0, t1, z0, z1, wood, src, image, values, facing)
    # End trestles: two crossing, square-section legs at each end, with feet on the floor.
    foot_center_z = 0.019081565615041755
    for s in (-0.34, 0.34):
        _beam(
            m,
            (s, -0.285, foot_center_z),
            (s, 0.205, z0 - 0.015),
            0.066,
            0.045,
            wood,
            src,
            image,
            values,
            facing,
        )
        _beam(
            m,
            (s, 0.285, foot_center_z),
            (s, -0.205, z0 - 0.015),
            0.066,
            0.045,
            wood,
            src,
            image,
            values,
            facing,
        )
        _beam(
            m,
            (s, -0.255, z0 - 0.015),
            (s, 0.255, z0 - 0.015),
            0.052,
            0.052,
            wood,
            src,
            image,
            values,
            facing,
        )
    # Longitudinal lower stretchers join both trestles and brace the folding stand.
    for t in (-0.17, 0.17):
        _board(
            m,
            -0.34,
            0.34,
            t - 0.027,
            t + 0.027,
            0.205,
            0.255,
            wood,
            src,
            image,
            values,
            facing,
        )
    return (
        m,
        f"Source-shaped four-plank wooden folding table ({facing}); two crossing trestle end frames, lower longitudinal braces and four floor-contact feet; tabletop top Z={z1:.6f}.",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    mesh, description = _model(name, props, values, image)
    images.update(_IMAGES)
    return mesh, description
