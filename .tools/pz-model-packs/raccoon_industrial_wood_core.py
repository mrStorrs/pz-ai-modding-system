"""Empty wooden cable spool with grooved plank flanges and stave barrel."""

import math
from collections import defaultdict
from PIL import Image, ImageFilter
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

PREFIX = "industrial_wood_core_"
NAME = "shisan_furniture_5_113"


def assets(images, image):
    cap = PREFIX + "flange"
    barrel = PREFIX + "stave"
    edge = PREFIX + "endgrain"
    metal = PREFIX + "steel"
    dark = PREFIX + "dark_metal"
    if cap not in images:
        for key, bounds in ((cap, (58, 9, 73, 13)), (barrel, (48, 56, 53, 83))):
            patch = image.crop(bounds)
            if min(p[3] for p in patch.getdata()) < 245:
                raise ValueError("Spool finish sample crosses alpha margin")
            images[key] = patch.resize(
                (16, 40 if key == barrel else 8), Image.Resampling.BILINEAR
            )
        images[edge] = images[cap].copy()
        # Source-projected flange grain, with photographed metal and seams removed.
        field = images[cap].resize((96, 96), Image.Resampling.BILINEAR)
        centers = (
            (48.5, 25, 10, 5),
            (48, 14, 3, 2),
            (29, 23, 3, 2),
            (68, 23, 3, 2),
            (49, 34, 3, 2),
        )

        def occupied(x, y):
            return any(
                ((x - a) / rx) ** 2 + ((y - b) / ry) ** 2 < 1.15
                for a, b, rx, ry in centers
            )

        for v in range(96):
            for u in range(96):
                q = -0.55 + 1.1 * u / 95
                p = -0.55 + 1.1 * v / 95
                if q * q + p * p > 0.536**2:
                    continue
                sx = 48.5 - 90.509668 * p * 0.93
                sy = 25 + 45.254834 * q * 0.93
                candidates = (
                    ((sx, sy),)
                    if not occupied(sx, sy)
                    else tuple((sx + d, sy) for d in (12, -12, 17, -17, 22, -22))
                )
                for x, y in candidates:
                    if occupied(x, y) or not (
                        0 <= round(x) < image.width and 0 <= round(y) < image.height
                    ):
                        continue
                    pixel = image.getpixel((round(x), round(y)))
                    if pixel[3] > 245:
                        field.putpixel((u, v), pixel)
                        break
                else:
                    raise ValueError(
                        "No clean flange-grain pixel near photographed fastener"
                    )
        images[cap] = field
        grain = Image.new("RGBA", (64, 64))
        for v in range(64):
            z = 0.63 - 0.46 * v / 63
            for u in range(64):
                a = math.pi / 2 * u / 63
                x, y = 0.255 * math.cos(a), 0.255 * math.sin(a)
                sx = round(48.5 + 64 * (x - y))
                sy = round(25 + 32 * (x + y) - 78.383666 * (z - 0.83))
                color = image.getpixel((sx, sy))
                if color[3] < 240:
                    raise ValueError("Stave projection leaves original wood")
                grain.putpixel((u, v), color)
        low = grain.filter(ImageFilter.GaussianBlur(4))
        median = tuple(sorted(p[j] for p in grain.getdata())[2048] for j in range(3))
        for v in range(64):
            for u in range(64):
                p = grain.getpixel((u, v))
                b = low.getpixel((u, v))
                grain.putpixel(
                    (u, v),
                    tuple(
                        min(
                            255,
                            max(
                                0,
                                round(
                                    (
                                        median[j]
                                        + 0.75 * (p[j] - b[j])
                                        + 0.25 * (b[j] - median[j])
                                    )
                                    * 1.12
                                ),
                            ),
                        )
                        for j in range(3)
                    )
                    + (255,),
                )
        images[barrel] = grain
        images[metal] = Image.new("RGBA", (8, 8), (119, 116, 104, 255))
        images[dark] = Image.new("RGBA", (8, 8), (47, 48, 43, 255))
    return cap, barrel, edge, metal, dark


def flange(mesh, z0, z1, angle, cap, edge, hole):
    radius = 0.535
    sides = 32
    nx, ny = math.cos(angle), math.sin(angle)
    gap = 0.009
    cuts = [-0.404, -0.166, 0.095, 0.309]
    intervals = []
    last = -0.6
    for cut in cuts:
        intervals.append((last, cut - gap / 2, z1))
        intervals.append((cut - gap / 2, cut + gap / 2, z1 - 0.007))
        last = cut + gap / 2
    intervals.append((last, 0.6, z1))
    regions = []
    for i in range(sides):
        a = i * math.tau / sides
        b = (i + 1) * math.tau / sides
        poly = [
            (radius * math.cos(a), radius * math.sin(a), 0),
            (radius * math.cos(b), radius * math.sin(b), 0),
            (hole * math.cos(b), hole * math.sin(b), 0),
            (hole * math.cos(a), hole * math.sin(a), 0),
        ]
        for low, high, z in intervals:
            vertices = list(zip(poly, [(0, 0)] * 4))
            vertices = clip_polygon(vertices, nx, ny, high)
            vertices = clip_polygon(vertices, -nx, -ny, -low)
            vertices = clean_polygon(vertices)
            if len(vertices) >= 3:
                regions.append(([p for p, uv in vertices], z))
    edges = defaultdict(list)
    for ps, z in regions:
        uv = [
            (
                (p[0] * nx + p[1] * ny + 0.55) / 1.1,
                (-p[0] * ny + p[1] * nx + 0.55) / 1.1,
            )
            for p in ps
        ]
        mesh.face([(x, y, z) for x, y, _ in ps], cap, uv)
        mesh.face([(x, y, z0) for x, y, _ in ps[::-1]], cap, uv[::-1])
        for i, a in enumerate(ps):
            b = ps[(i + 1) % len(ps)]
            aa = tuple(round(t, 7) for t in a[:2])
            bb = tuple(round(t, 7) for t in b[:2])
            edges[tuple(sorted((aa, bb)))].append((aa, bb, z))
    for owners in edges.values():
        if len(owners) == 1:
            a, b, z = owners[0]
            heights = [z0, z1 - 0.007, z] if z > z1 - 0.007 + 1e-8 else [z0, z]
            for low, high in zip(heights, heights[1:]):
                mesh.face(
                    [
                        (a[0], a[1], low),
                        (b[0], b[1], low),
                        (b[0], b[1], high),
                        (a[0], a[1], high),
                    ],
                    edge,
                    [(0, 1), (1, 1), (1, 0), (0, 0)],
                )
        elif len(owners) == 2:
            a, b, high = max(owners, key=lambda v: v[2])
            low = min(v[2] for v in owners)
            if high - low > 1e-8:
                mesh.face(
                    [
                        (a[0], a[1], high),
                        (a[0], a[1], low),
                        (b[0], b[1], low),
                        (b[0], b[1], high),
                    ],
                    edge,
                    [(0, 0), (0, 1), (1, 1), (1, 0)],
                )
        else:
            raise ValueError("Unexpected flange edge ownership")


def stave(mesh, a, b, key):
    inner = 0.205
    outer = 0.255
    z0 = 0.065
    z1 = 0.765
    angles = (a, (a + b) / 2, b)
    for lo, hi in zip(angles, angles[1:]):
        x0, y0 = math.cos(lo), math.sin(lo)
        x1, y1 = math.cos(hi), math.sin(hi)
        for radius, reverse in ((outer, False), (inner, True)):
            ps = [
                (radius * x0, radius * y0, z0),
                (radius * x1, radius * y1, z0),
                (radius * x1, radius * y1, z1),
                (radius * x0, radius * y0, z1),
            ]
            if reverse:
                ps = ps[::-1]
            uv = [
                ((angle % (math.pi / 2)) / (math.pi / 2), 1 - (height - z0) / (z1 - z0))
                for angle, height in ((lo, z0), (hi, z0), (hi, z1), (lo, z1))
            ]
            if reverse:
                uv = uv[::-1]
            mesh.face(ps, key, uv)
        for z, reverse in ((z0, True), (z1, False)):
            ps = [
                (outer * x0, outer * y0, z),
                (outer * x1, outer * y1, z),
                (inner * x1, inner * y1, z),
                (inner * x0, inner * y0, z),
            ]
            if reverse:
                ps = ps[::-1]
            mesh.face(ps, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for t, reverse in ((a, False), (b, True)):
        c, s = math.cos(t), math.sin(t)
        ps = [
            (inner * c, inner * s, z0),
            (outer * c, outer * s, z0),
            (outer * c, outer * s, z1),
            (inner * c, inner * s, z1),
        ]
        if reverse:
            ps = ps[::-1]
        mesh.face(ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def collar(mesh, z0, z1, outer, inner, key, sides=24):
    for i in range(sides):
        a = i * math.tau / sides
        b = (i + 1) * math.tau / sides
        for radius, reverse in ((outer, False), (inner, True)):
            ps = [
                (radius * math.cos(a), radius * math.sin(a), z0),
                (radius * math.cos(b), radius * math.sin(b), z0),
                (radius * math.cos(b), radius * math.sin(b), z1),
                (radius * math.cos(a), radius * math.sin(a), z1),
            ]
            if reverse:
                ps = ps[::-1]
            mesh.face(ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
        for z, reverse in ((z0, True), (z1, False)):
            ps = [
                (outer * math.cos(a), outer * math.sin(a), z),
                (outer * math.cos(b), outer * math.sin(b), z),
                (inner * math.cos(b), inner * math.sin(b), z),
                (inner * math.cos(a), inner * math.sin(a), z),
            ]
            if reverse:
                ps = ps[::-1]
            mesh.face(ps, key, [(0, 0), (1, 0), (1, 1), (0, 1)])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    cap, barrel, edge, metal, dark = assets(images, image)
    m = Mesh()
    flange(m, 0, 0.065, -math.pi / 4, cap, edge, 0.070)
    flange(m, 0.765, 0.830, math.pi / 4, cap, edge, 0.087)
    for i in range(12):
        stave(m, i * math.tau / 12 + 0.004, (i + 1) * math.tau / 12 - 0.004, barrel)
    collar(m, 0.800, 0.842, 0.087, 0.045, dark)
    collar(m, 0.837, 0.845, 0.087, 0.073, metal)
    collar(m, 0.001, 0.025, 0.070, 0.045, dark)
    for x, y in ((-0.17, -0.17), (-0.18, 0.13), (0.13, -0.18), (0.14, 0.14)):
        m.frustum(x, y, 0.830, 0.024, 0.024, 0.005, metal, 12)
        m.frustum(x, y, 0.835, 0.014, 0.014, 0.010, dark, 6)
    # Original spool has one fixed presentation, with no Facing/grid properties.
    pts = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for ps, _, _ in m.faces
        for x, y, z in ps
    ]
    bounds = [min(p[j] for p in pts) for j in (0, 1)] + [
        max(p[j] for p in pts) for j in (0, 1)
    ]
    a = (values[4] + values[2] / 2 - (bounds[0] + bounds[2]) / 2) / 64
    b = (values[5] + values[3] / 2 - (bounds[1] + bounds[3]) / 2) / 32
    return (
        m.transformed(dx=(a + b) / 2, dy=(b - a) / 2),
        "Empty wooden cable spool with crossed grooved plank flanges, vertical stave barrel, open metal-lined axle bore and four upper fasteners",
    )
