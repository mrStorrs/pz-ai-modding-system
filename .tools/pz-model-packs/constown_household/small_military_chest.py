"""Source-fitted physical model for Constown's small military chest."""

from __future__ import annotations

import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "constown_small_military_chest_"
NAMES = {"pineville_tiles_02_42", "pineville_tiles_02_43"}
CAMERA = (1.0, 1.0, 0.8164966)
SOURCE_UV_SHIFT = {"W": 0, "S": 0}


def _material(images, key, rgb, size=16):
    name = PREFIX + key
    if name not in images:
        im = Image.new("RGBA", (size, size), tuple(rgb) + (255,))
        images[name] = im
    return name


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    faces = (
        ((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)),
        ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
        ((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)),
        ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
        ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
    )
    start = len(mesh.faces)
    for pts in faces:
        mesh.face(pts, material, [(0, 1), (1, 1), (1, 0), (0, 0)])
    mesh._shells = getattr(mesh, "_shells", []) + [(start, len(mesh.faces), "box")]


def _tube(mesh, start, end, radius, material, sides=8):
    if radius <= 0.009:
        sides = min(sides, 5)
    ax, ay, az = start
    bx, by, bz = end
    axis = (bx - ax, by - ay, bz - az)
    length = math.sqrt(sum(x * x for x in axis))
    if length < 1e-8:
        return
    axis = tuple(v / length for v in axis)
    helper = (0, 0, 1) if abs(axis[2]) < 0.9 else (0, 1, 0)
    u = (
        axis[1] * helper[2] - axis[2] * helper[1],
        axis[2] * helper[0] - axis[0] * helper[2],
        axis[0] * helper[1] - axis[1] * helper[0],
    )
    un = math.sqrt(sum(x * x for x in u))
    u = tuple(v / un for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for center in (start, end):
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    face_start = len(mesh.faces)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            (rings[0][i], rings[0][j], rings[1][j], rings[1][i]),
            material,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    mesh.face(list(reversed(rings[0])), material)
    mesh.face(rings[1], material)
    mesh._shells = getattr(mesh, "_shells", []) + [
        (face_start, len(mesh.faces), "tube")
    ]


def _rotate(mesh, degrees):
    a = math.radians(degrees)
    ca, sa = math.cos(a), math.sin(a)
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [(ca * x - sa * y, sa * x + ca * y, z) for x, y, z in points], material, uv
        )
    out._shells = list(getattr(mesh, "_shells", []))
    return out


def _bounds(mesh):
    ps = [p for face, _, _ in mesh.faces for p in face]
    return (
        min(p[0] for p in ps),
        max(p[0] for p in ps),
        min(p[1] for p in ps),
        max(p[1] for p in ps),
        min(p[2] for p in ps),
        max(p[2] for p in ps),
    )


def _project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def _source_fit(mesh, values, image):
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 32 else 0)
    bb = alpha.getbbox()
    if not bb:
        raise ValueError("Empty source alpha")
    ox, oy = values[4], values[5]
    target = (ox + bb[0], oy + bb[1], ox + bb[2], oy + bb[3])
    pts = [p for face, _, _ in mesh.faces for p in face]
    ps = [_project(p) for p in pts]
    sx = (target[2] - target[0]) / (max(p[0] for p in ps) - min(p[0] for p in ps))
    # Preserve a real round XY cross section; solve actual projected vertical extent.
    max(p[2] for p in pts) - min(p[2] for p in pts)
    target_h = target[3] - target[1]

    def projected_h(scale_z):
        q = [32 * sx * (x + y) - 78.383666 * scale_z * z for x, y, z in pts]
        return max(q) - min(q)

    if projected_h(0) >= target_h:
        raise ValueError("XY footprint exceeds source height")
    low, high = 0.0, 1.0
    while projected_h(high) < target_h:
        high *= 2
    for _ in range(56):
        mid = (low + high) / 2
        if projected_h(mid) < target_h:
            low = mid
        else:
            high = mid
    sz = (low + high) / 2
    # Align projected U center and bottom V using XY translation only, retaining floor Z=0.
    scaled = [(x * sx, y * sx, z * sz) for x, y, z in pts]
    projected = [_project(p) for p in scaled]
    du = (target[0] + target[2]) / 2 - (
        min(p[0] for p in projected) + max(p[0] for p in projected)
    ) / 2
    dv = target[3] - max(p[1] for p in projected)
    dx = (du / 64 + dv / 32) / 2
    dy = (dv / 32 - du / 64) / 2
    out = Mesh()
    for face, mat, uv in mesh.faces:
        out.face([(x * sx + dx, y * sx + dy, z * sz) for x, y, z in face], mat, uv)
    out._shells = list(getattr(mesh, "_shells", []))
    return out


def _source_texture(images, name, source_art):
    key = PREFIX + "projected_" + name
    if key not in images:
        art = source_art[name][1].convert("RGBA")
        pix = art.load()
        w, h = art.size
        opaque = [
            (x, y, pix[x, y][:3])
            for y in range(h)
            for x in range(w)
            if pix[x, y][3] > 0
        ]
        if not opaque:
            raise ValueError("Source image has no opaque pixels")
        # Fill transparent texels from the closest visible source texel; the UV field
        # is only used on the chest's physical source-camera-visible surfaces.
        for y in range(h):
            for x in range(w):
                if pix[x, y][3] == 0:
                    _, _, rgb = min(
                        opaque, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2
                    )
                    pix[x, y] = rgb + (255,)
                else:
                    pix[x, y] = pix[x, y][:3] + (255,)
        images[key] = art
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Constown source art is required")
    olive = _material(images, "olive", (111, 123, 89))
    edge = _material(images, "edge", (76, 83, 61))
    metal = _material(images, "metal", (155, 159, 143))
    dark = _material(images, "dark", (44, 47, 37))
    pale = _material(images, "pale_hardware", (218, 216, 192))
    m = Mesh()

    # One-piece lower body with a closed base; lid overlaps it at the actual seam.
    _box(m, (-0.46, 0.46, -0.35, 0.35, 0.035, 0.385), olive)
    _box(m, (-0.48, 0.48, -0.37, 0.37, 0.345, 0.455), edge)
    # Broad lid plank seams and top perimeter battens.
    for x in (-0.26, 0, 0.26):
        _box(m, (x - 0.006, x + 0.006, -0.365, 0.365, 0.451, 0.456), dark)
    for y in (-0.355, 0.355):
        _box(m, (-0.465, 0.465, y - 0.012, y + 0.012, 0.438, 0.468), olive)
    # Reinforced vertical corners and bottom skids form real finite supports.
    for x in (-0.438, 0.438):
        for y in (-0.328, 0.328):
            _box(m, (x - 0.022, x + 0.022, y - 0.022, y + 0.022, 0.055, 0.438), edge)
            for z in (0.10, 0.22, 0.39, 0.435):
                _tube(
                    m,
                    (x, y, z),
                    (x + (-0.030 if x < 0 else 0.030), y, z),
                    0.008,
                    metal,
                    8,
                )
                _tube(
                    m,
                    (x, y, z),
                    (x, y + (-0.030 if y < 0 else 0.030), z),
                    0.008,
                    metal,
                    8,
                )
            _tube(m, (x, y, 0.447), (x, y, 0.463), 0.008, metal, 8)
    for y in (-0.285, 0.285):
        _box(m, (-0.45, 0.45, y - 0.055, y + 0.055, 0.0, 0.055), edge)

    # Source-visible broad face: closed hasp plate and bent loop handle.
    _box(m, (-0.065, 0.065, 0.348, 0.390, 0.285, 0.385), metal)
    _box(m, (-0.050, 0.050, 0.387, 0.405, 0.300, 0.368), pale)
    for x in (-0.041, 0.041):
        _tube(m, (x, 0.404, 0.302), (x, 0.404, 0.348), 0.008, pale, 8)
    _tube(m, (-0.041, 0.404, 0.302), (0.041, 0.404, 0.302), 0.008, pale, 8)
    # End carrying handles, plus source-inferred rear lid hinges.
    for x, sign in ((-0.48, -1), (0.48, 1)):
        _box(m, (x - sign * 0.025, x + sign * 0.015, -0.09, 0.09, 0.19, 0.285), edge)
        _tube(
            m,
            (x + sign * 0.014, -0.055, 0.225),
            (x + sign * 0.029, -0.055, 0.225),
            0.014,
            dark,
            8,
        )
        _tube(
            m,
            (x + sign * 0.029, -0.055, 0.225),
            (x + sign * 0.029, 0.055, 0.225),
            0.014,
            dark,
            8,
        )
        _tube(
            m,
            (x + sign * 0.014, 0.055, 0.225),
            (x + sign * 0.029, 0.055, 0.225),
            0.014,
            dark,
            8,
        )
    for x in (-0.30, 0.30):
        _box(m, (x - 0.035, x + 0.035, -0.372, -0.345, 0.355, 0.438), metal)
        for z in (0.375, 0.420):
            _tube(m, (x, -0.382, z), (x, -0.340, z), 0.008, metal, 8)

    facing = props.get("Facing")
    if facing not in ("S", "W"):
        raise ValueError(f"Unexpected chest facing {facing!r}")
    m = _rotate(m, 90 if facing == "W" else 0)
    m = _source_fit(m, values, image)
    tex = _source_texture(images, name, source_art)
    ox, oy = values[4], values[5]
    out = Mesh()
    for face, base, uv in m.faces:
        a, b, c = face[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        n = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(n[i] * CAMERA[i] for i in range(3)) > 1e-9:
            texuv = []
            for p in face:
                u, v = _project(p)
                texuv.append(
                    ((u - ox + 0.5) / image.width, (v - oy + 0.5) / image.height)
                )
            texuv = [
                (
                    min(1 - 0.5 / image.width, max(0.5 / image.width, u)),
                    min(1 - 0.5 / image.height, max(0.5 / image.height, v)),
                )
                for u, v in texuv
            ]
            out.face(face, tex, texuv)
        else:
            out.face(face, base, uv)
    out._shells = list(getattr(m, "_shells", []))
    return (
        out,
        "Constown closed olive military chest with split plank lid, reinforced body, front hasp, end carry handles and inferred rear hinges; visible paint and stencil sampled by exact source-camera projection",
    )
