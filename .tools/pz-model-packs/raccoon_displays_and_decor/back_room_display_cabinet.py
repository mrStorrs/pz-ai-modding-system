"""Volumetric back-room display cabinet with its curled-tail animal sculpture."""

import math
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd7_75"
OWNER = "RaccoonCityB42"
PREFIX = "back_room_display_"


def projection(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def source_uv(p):
    u, v = projection(p)
    return (max(0, min(1, (u - 0.5) / 127)), max(0, min(1, (v - 0.5) / 255)))


def _rgba_crop(source, rect):
    colors = [p[:3] for p in source.crop(rect).getdata() if p[3] > 240]
    if not colors:
        raise ValueError(f"No opaque samples in {rect}")
    return tuple(round(sum(p[i] for p in colors) / len(colors)) for i in range(3))


def finish(images, art):
    key = PREFIX + "source"
    if key in images:
        return
    values, crop = art[NAME]
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    projected = canvas.copy()
    projected.putdata(
        [
            (
                min(255, round(r * 1.15)),
                min(255, round(g * 1.15)),
                min(255, round(b * 1.15)),
                a,
            )
            for r, g, b, a in canvas.getdata()
        ]
    )
    images[key] = projected
    rgb = _rgba_crop(canvas, (27, 118, 33, 123))
    sculpture = Image.new("RGBA", canvas.size, rgb + (255,))
    sculpture.alpha_composite(projected)
    images[PREFIX + "sculpture"] = sculpture
    colors = {
        "wood": _rgba_crop(canvas, (34, 218, 43, 227)),
        "woodlight": _rgba_crop(canvas, (34, 203, 43, 208)),
        "wooddark": _rgba_crop(canvas, (35, 212, 43, 216)),
        "white": (225, 219, 198),
        "stone": _rgba_crop(canvas, (27, 118, 33, 123)),
        "footwood": _rgba_crop(canvas, (20, 226, 25, 230)),
    }
    for name, rgb in colors.items():
        images[PREFIX + name] = Image.new("RGBA", (8, 8), rgb + (255,))


def add_face(mesh, pts, material, mapped=False):
    uv = [source_uv(p) for p in pts] if mapped else None
    mesh.face(pts, material, uv)


def _normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def box(mesh, bounds, side, front=None, top=None, bottom=None, skip_front=False):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        (a, d, c, b, bottom or side, False),
        (e, f, g, h, top or side, False),
        (a, b, f, e, side, False),
        (d, h, g, c, front or side, front is not None),
        (a, e, h, d, side, False),
        (b, c, g, f, side, False),
    ]
    for p0, p1, p2, p3, material, mapped in faces:
        if skip_front and (p0, p1, p2, p3) == (d, h, g, c):
            continue
        add_face(mesh, [p0, p1, p2, p3], material, mapped)


def triangle(mesh, pts, material, mapped=True, outward=None):
    pts = [tuple(p) for p in pts]
    n = _normal(*pts)
    if outward is not None and sum(n[i] * outward[i] for i in range(3)) < 0:
        pts[1], pts[2] = pts[2], pts[1]
    add_face(mesh, pts, material, mapped)


def ellipsoid(mesh, center, radii, material, sides=12, rings=6):
    cx, cy, cz = center
    rx, ry, rz = radii
    rows = []
    for r in range(1, rings):
        phi = -math.pi / 2 + math.pi * r / rings
        rows.append(
            [
                (
                    cx + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                    cy + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                    cz + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
        )
    bottom = (cx, cy, cz - rz)
    top = (cx, cy, cz + rz)
    for i in range(sides):
        j = (i + 1) % sides
        triangle(mesh, [bottom, rows[0][j], rows[0][i]], material, outward=(0, 0, -1))
        triangle(mesh, [top, rows[-1][i], rows[-1][j]], material, outward=(0, 0, 1))
    for lo, hi in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            for tri in ([lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]]):
                center_tri = tuple(sum(p[k] for p in tri) / 3 for k in range(3))
                outward = tuple(
                    (center_tri[k] - (cx, cy, cz)[k]) / (radii[k] or 1)
                    for k in range(3)
                )
                triangle(mesh, tri, material, outward=outward)


def sculpted_body(mesh, material):
    cx, cy = 0.045, 0.425
    profile = [
        (0.78, 0.045, 0.05),
        (0.88, 0.13, 0.09),
        (1.02, 0.20, 0.12),
        (1.18, 0.21, 0.12),
        (1.34, 0.15, 0.095),
        (1.42, 0.065, 0.06),
    ]
    rings = []
    sides = 14
    for z, rx, ry in profile:
        rings.append(
            [
                (
                    cx + rx * math.cos(i * math.tau / sides),
                    cy + ry * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    for lo, hi in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            for tri in ([lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]]):
                center_tri = tuple(sum(p[k] for p in tri) / 3 for k in range(3))
                outward = (center_tri[0] - cx, center_tri[1] - cy, 0)
                triangle(mesh, tri, material, outward=outward)
    bottom = (cx, cy, profile[0][0])
    top = (cx, cy, profile[-1][0])
    for i in range(sides):
        j = (i + 1) % sides
        triangle(mesh, [bottom, rings[0][j], rings[0][i]], material, outward=(0, 0, -1))
        triangle(mesh, [top, rings[-1][i], rings[-1][j]], material, outward=(0, 0, 1))


def curved_tube(mesh, centers, radius, material, sides=8):
    rings = []
    for i, p in enumerate(centers):
        before = centers[max(0, i - 1)]
        after = centers[min(len(centers) - 1, i + 1)]
        tangent = [after[k] - before[k] for k in range(3)]
        length = math.sqrt(sum(v * v for v in tangent))
        tangent = [v / length for v in tangent]
        u = [0, 1, 0]
        dot = sum(u[k] * tangent[k] for k in range(3))
        u = [u[k] - dot * tangent[k] for k in range(3)]
        length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        v = [
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        ]
        rings.append(
            [
                tuple(
                    p[k]
                    + radius
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    for i in range(len(rings) - 1):
        for j in range(sides):
            k = (j + 1) % sides
            for tri in (
                [rings[i][j], rings[i][k], rings[i + 1][k]],
                [rings[i][j], rings[i + 1][k], rings[i + 1][j]],
            ):
                midpoint = tuple(sum(p[q] for p in tri) / 3 for q in range(3))
                axis = tuple(centers[i + 1][q] - centers[i][q] for q in range(3))
                length = math.sqrt(sum(v * v for v in axis))
                axis = tuple(v / length for v in axis)
                radial = tuple(
                    midpoint[q] - (centers[i][q] + centers[i + 1][q]) * 0.5
                    for q in range(3)
                )
                along = sum(radial[q] * axis[q] for q in range(3))
                outward = tuple(radial[q] - along * axis[q] for q in range(3))
                triangle(mesh, tri, material, outward=outward)
    for index, ring in ((0, rings[0]), (len(rings) - 1, rings[-1])):
        center = centers[index]
        centers[0]
        b = centers[1] if index == 0 else centers[-2]
        tangent = (
            tuple(center[q] - b[q] for q in range(3))
            if index
            else tuple(b[q] - center[q] for q in range(3))
        )
        outward = tuple(-v for v in tangent) if index == 0 else tangent
        for i in range(sides):
            j = (i + 1) % sides
            triangle(mesh, [center, ring[i], ring[j]], material, outward=outward)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Original source pixels are required")
    finish(images, source_art)
    m = Mesh()
    source = PREFIX + "source"
    wood = PREFIX + "wood"
    lightwood = PREFIX + "woodlight"
    dark = PREFIX + "wooddark"
    white = PREFIX + "white"
    stone = PREFIX + "stone"
    footwood = PREFIX + "footwood"

    # Lower cabinet: four feet, framed sides, closed back, and two real open shelves.
    xl, xr, yb, yf, _z0, zt = -0.325, 0.015, 0.05, 0.39, 0.09, 0.68
    for x in (xl + 0.035, xr - 0.035):
        for y in (yb + 0.022, yf - 0.022):
            box(
                m, (x - 0.036, x + 0.036, y - 0.018, y + 0.018, 0, 0.13), footwood, wood
            )
    box(
        m,
        (xl - 0.01, xr + 0.01, yb - 0.01, yf + 0.01, 0, 0.07),
        wood,
        source,
        lightwood,
    )
    # Deep side uprights and rear panel frame the openings without filling them.
    box(m, (xl, xl + 0.055, yb, yf, 0.03, zt), wood, source)
    box(m, (xr - 0.055, xr, yb, yf, 0.03, zt), wood, source)
    box(m, (xl + 0.04, xr - 0.04, yb, yb + 0.035, 0.08, zt - 0.045), dark)
    box(m, (xl + 0.035, xr - 0.035, yb, yf, 0.035, 0.095), wood, source, lightwood)
    box(m, (xl + 0.035, xr - 0.035, yb, yf, 0.345, 0.385), wood, source, lightwood)
    box(m, (xl + 0.035, xr - 0.035, yb, yf, 0.57, 0.615), wood, source, lightwood)
    # Front rails and narrow corner posts leave two open bays visible.
    for x in (xl + 0.035, xr - 0.035):
        box(m, (x - 0.018, x + 0.018, yf - 0.018, yf, 0.145, 0.67), wood, source)
    # Recessed cabinet back is dark and opaque, not a cutout texture.
    # Small upper fascia joins the wood cabinet to the pale display body.
    box(
        m,
        (xl - 0.018, xr + 0.018, yb - 0.025, yf + 0.025, 0.615, 0.70),
        wood,
        source,
        lightwood,
    )

    # Pale rectangular open-front display housing: white back, top, bottom and sides.
    cx0, cx1, cy0, cy1, cz0, cz1 = -0.36, 0.07, 0.07, 0.37, 0.67, 1.20
    box(m, (cx0, cx0 + 0.035, cy0, cy1, 0.71, 1.16), white, white)
    box(m, (cx1 - 0.035, cx1, cy0, cy1, 0.71, 1.16), white, white)
    box(m, (cx0 + 0.025, cx1 - 0.025, cy0, cy0 + 0.035, 0.71, 1.16), white)
    box(m, (-0.045, -0.015, 0.095, 0.325, 0.985, 1.025), white)
    box(m, (cx0, cx1, cy0, cy1, cz0, cz0 + 0.045), white, white, white)
    box(m, (cx0, cx1, cy0, cy1, cz1 - 0.045, cz1), white, white, white)

    # Low-relief but volumetric stylized curled-tail animal sculpture.
    # The species cannot be identified from this single small source view.
    def sculpt_point(x, y, z):
        return (x + 0.30, y, z + 0.12)

    skin = PREFIX + "sculpture"
    sculpted_body(m, skin)
    ellipsoid(m, sculpt_point(-0.36, 0.425, 1.15), (0.22, 0.105, 0.23), skin, 12, 6)
    ellipsoid(m, sculpt_point(-0.33, 0.425, 1.27), (0.105, 0.09, 0.22), skin, 12, 6)
    ellipsoid(m, sculpt_point(-0.465, 0.425, 1.48), (0.108, 0.095, 0.112), skin, 12, 6)
    ellipsoid(m, sculpt_point(-0.61, 0.43, 1.455), (0.13, 0.052, 0.035), skin, 10, 5)
    ellipsoid(m, sculpt_point(-0.48, 0.425, 1.585), (0.043, 0.055, 0.055), skin, 8, 4)
    ellipsoid(m, sculpt_point(-0.455, 0.50, 1.51), (0.058, 0.035, 0.026), stone, 8, 4)
    curved_tube(
        m,
        [
            sculpt_point(*p)
            for p in [(-0.335, 0.47, 1.20), (-0.34, 0.47, 0.98), (-0.29, 0.47, 0.72)]
        ],
        0.032,
        skin,
        8,
    )
    curved_tube(
        m,
        [
            sculpt_point(*p)
            for p in [(-0.19, 0.39, 1.15), (-0.14, 0.39, 0.98), (-0.12, 0.39, 0.72)]
        ],
        0.03,
        skin,
        8,
    )
    ellipsoid(m, sculpt_point(-0.28, 0.47, 0.70), (0.046, 0.055, 0.025), stone, 8, 4)
    ellipsoid(m, sculpt_point(-0.11, 0.39, 0.70), (0.043, 0.05, 0.022), stone, 8, 4)
    # A closed, bounded tail tube leaves the source-visible loop opening.
    curved_tube(
        m,
        [
            sculpt_point(*p)
            for p in [
                (-0.17, 0.405, 1.27),
                (-0.08, 0.405, 1.31),
                (-0.015, 0.405, 1.40),
                (-0.015, 0.405, 1.50),
                (-0.065, 0.405, 1.57),
                (-0.15, 0.405, 1.59),
                (-0.22, 0.405, 1.55),
                (-0.24, 0.405, 1.48),
            ]
        ],
        0.036,
        skin,
        10,
    )

    description = (
        "Open two-bay wooden display cabinet with four floor feet, a pale-backed "
        "upper display housing and a volumetric curled-tail animal sculpture. "
        "The sculpture species is intentionally left unidentified."
    )
    return m, description
