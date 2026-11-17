"""Olive medical workstation with both glass sides, open basin bay and original bottle groups."""

import json, math, hashlib
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance
from model_geometry import Mesh, Atlas

NAMES = ("shisan_otherfurniture_28", "shisan_otherfurniture_29")
P = "medical_shelves3_"
SOURCE_HASHES = {
    "shisan_otherfurniture_28": "6c6cf749d7496fa969fa64a2bffec9f142321a33ab1941af2181aaee651f6d69",
    "shisan_otherfurniture_29": "1bdddbb8afcd5cf372ab56ac0f4e46e610b2f0616b48b0d5a72e21328c41e47b",
}


def mat(images, k, rgb, alpha=255):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return k


def textures(images, art):
    if P + "surface_1" in images:
        return
    canvases = []
    for n in NAMES:
        v, im = art[n]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        canvases.append(c)
    for k, i, b, sz in [
        ("right_olive", 0, (104, 151, 108, 174), (24, 96)),
        ("left_olive", 1, (18, 151, 21, 172), (24, 96)),
        ("bottle_label", 0, (55, 112, 61, 120), (32, 48)),
        ("rim_label", 0, (85, 144, 94, 149), (64, 24)),
    ]:
        crop = canvases[i].crop(b)
        assert crop.getchannel("A").getextrema()[0] > 200, (k, "source alpha")
        crop.putalpha(255)
        images[P + k] = crop.resize(sz)

    for key, idx, points in [
        ("top_right", 0, [(81, 142), (81, 147), (99, 138), (99, 133)]),
        ("top_left", 1, [(22, 135), (22, 140), (42, 150), (42, 145)]),
        ("lower_right", 0, [(80, 202), (80, 207), (98, 198), (98, 193)]),
        ("lower_left", 1, [(28, 193), (28, 198), (49, 209), (49, 204)]),
    ]:
        crop = canvases[idx].transform(
            (96, 24),
            Image.Transform.QUAD,
            tuple(v for point in points for v in point),
            Image.Resampling.BICUBIC,
        )
        assert crop.getchannel("A").getextrema()[0] > 200, key
        crop.putalpha(255)
        images[P + key] = crop
    # Only original metal/paint remains in these surface maps; opaque props are removed.
    masks = [
        [
            (51, 102, 64, 124),
            (70, 98, 83, 121),
            (43, 120, 51, 140),
            (66, 110, 82, 137),
            (56, 117, 67, 136),
            (65, 110, 73, 132),
            (16, 156, 61, 177),
            (62, 165, 105, 187),
            (39, 180, 49, 197),
            (48, 191, 57, 207),
        ],
        [
            (40, 100, 50, 124),
            (44, 111, 54, 132),
            (76, 121, 85, 141),
            (66, 99, 79, 130),
            (56, 109, 66, 128),
            (26, 166, 68, 188),
            (69, 174, 97, 197),
            (83, 157, 113, 177),
            (84, 185, 95, 205),
        ],
    ]
    for idx in range(2):
        paint = canvases[idx].copy()
        pix = paint.load()
        for x0, y0, x1, y1 in masks[idx]:
            for y in range(y0, y1):
                for x in range(x0, x1):
                    pix[x, y] = (
                        180 + (x + y) % 5,
                        188 + (x + y) % 5,
                        195 + (x + y) % 5,
                        255,
                    )
        paint = ImageEnhance.Brightness(paint).enhance(1.07)
        raw = ImageEnhance.Brightness(canvases[idx]).enhance(1.07)
        for item in (paint, raw):
            pix = item.load()
            seen = set()
            queue = deque()
            for yy in range(256):
                for xx in range(128):
                    if pix[xx, yy][3] >= 200:
                        seen.add((xx, yy))
                        queue.append((xx, yy))
            while queue:
                xx, yy = queue.popleft()
                for x, y in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                    if 0 <= x < 128 and 0 <= y < 256 and (x, y) not in seen:
                        seen.add((x, y))
                        pix[x, y] = pix[xx, yy]
                        queue.append((x, y))
            item.putalpha(255)
        images[P + "raw_" + str(idx)] = raw
        images[P + "basin_photo_" + str(idx)] = raw.copy()
        # Metal faces never use the source's alpha silhouette as material alpha.
        paint.putalpha(255)
        images[P + "surface_" + str(idx)] = paint


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        ranges = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        a, b = [j for j in range(3) if ranges[j] > 1e-8]
        m.faces[i] = (
            ps,
            ma,
            [
                (
                    (p[a] - min(q[a] for q in ps)) / ranges[a],
                    1 - (p[b] - min(q[b] for q in ps)) / ranges[b],
                )
                for p in ps
            ],
        )


def bevel_box(m, x0, x1, y0, y1, z0, z1, k, edge):
    ring = [
        (x0 + edge, y0),
        (x1 - edge, y0),
        (x1, y0 + edge),
        (x1, y1 - edge),
        (x1 - edge, y1),
        (x0 + edge, y1),
        (x0, y1 - edge),
        (x0, y0 + edge),
    ]
    m.face([(x, y, z0) for x, y in ring[::-1]], k)
    m.face([(x, y, z1) for x, y in ring], k)
    for i, (x, y) in enumerate(ring):
        xx, yy = ring[(i + 1) % 8]
        m.face(
            [(x, y, z0), (xx, yy, z0), (xx, yy, z1), (x, y, z1)],
            k,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def worktop_rim(m, k):
    def ring(x, y, e):
        return [
            (-x + e, -y),
            (x - e, -y),
            (x, -y + e),
            (x, y - e),
            (x - e, y),
            (-x + e, y),
            (-x, y - e),
            (-x, -y + e),
        ]

    outer = ring(0.44, 0.40, 0.025)
    inner = ring(0.40, 0.36, 0.018)
    lo, hi = 1.075, 1.12
    for i in range(8):
        j = (i + 1) % 8
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        m.face(
            [(a[0], a[1], hi), (b[0], b[1], hi), (d[0], d[1], hi), (c[0], c[1], hi)],
            k,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        m.face(
            [(a[0], a[1], lo), (c[0], c[1], lo), (d[0], d[1], lo), (b[0], b[1], lo)], k
        )
        m.face(
            [(a[0], a[1], lo), (b[0], b[1], lo), (b[0], b[1], hi), (a[0], a[1], hi)], k
        )
        m.face(
            [(c[0], c[1], lo), (c[0], c[1], hi), (d[0], d[1], hi), (d[0], d[1], lo)], k
        )


def front(m, x0, x1, y, z0, z1, k):
    m.face(
        [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)],
        k,
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )


def basin(m, x, y, z, r, h, k, light, photo=None, ratio=(1, 1)):
    # Closed stainless vessel with a genuine open concave interior and thin rolled lip.
    profile = [
        (0, 0),
        (0.42 * r, 0),
        (0.80 * r, 0.22 * h),
        (r, 0.91 * h),
        (0.99 * r, h),
        (0.94 * r, h),
        (0.76 * r, 0.26 * h),
        (0.34 * r, 0.10 * h),
        (0, 0.10 * h),
    ]
    n = 24
    rows = [
        [
            (
                x + rr * ratio[0] * math.cos(i * math.tau / n),
                y + rr * ratio[1] * math.sin(i * math.tau / n),
                z + zz,
            )
            for i in range(n)
        ]
        for rr, zz in profile
    ]
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            if profile[j][0] == 0:
                ps = [a[i], b[q], b[i]]
            elif profile[j + 1][0] == 0:
                ps = [a[i], a[q], b[i]]
            else:
                ps = [a[i], a[q], b[q], b[i]]
            if photo is None:
                m.face(ps, light if j >= 4 and i % 3 == 0 else k)
            else:
                idx, sx, sy = photo
                uv = []
                for xx, yy, zz in ps:
                    rx, ry = xx - x, yy - y
                    if idx == 1:
                        rx, ry = ry, -rx
                    uv.append(
                        (
                            (sx + 64 * (rx - ry)) / 128,
                            (sy + 32 * (rx + ry) - 45 * (zz - z - h)) / 256,
                        )
                    )
                m.face(ps, P + "basin_photo_" + str(idx), uv)


def bottle(m, x, y, z, r, h, k, white, label=None):
    n = 12
    profile = [
        (r, 0),
        (r, 0.72 * h),
        (0.56 * r, 0.85 * h),
        (0.56 * r, 0.95 * h),
        (0.65 * r, 0.95 * h),
        (0.65 * r, h),
    ]
    rings = [
        [
            (
                x + rr * math.cos(i * math.tau / n),
                y + rr * math.sin(i * math.tau / n),
                z + zz,
            )
            for i in range(n)
        ]
        for rr, zz in profile
    ]
    m.face(rings[0][::-1], k)
    m.face(rings[-1], white)
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            q = (i + 1) % n
            m.face(
                [a[i], a[q], b[q], b[i]],
                white if j >= 3 else k,
                [(i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0), (i / n, 0)],
            )
    if label:
        for i in range(3, 7):
            a = i * math.tau / 12
            b = (i + 1) * math.tau / 12
            rl = r + 0.0004
            ps = [
                (x + rl * math.cos(a), y + rl * math.sin(a), z + h * 0.17),
                (x + rl * math.cos(b), y + rl * math.sin(b), z + h * 0.17),
                (x + rl * math.cos(b), y + rl * math.sin(b), z + h * 0.66),
                (x + rl * math.cos(a), y + rl * math.sin(a), z + h * 0.66),
            ]
            m.face(
                ps,
                label,
                [
                    ((i - 3) / 4, 1),
                    ((i - 2) / 4, 1),
                    ((i - 2) / 4, 0),
                    ((i - 3) / 4, 0),
                ],
            )


def whole(images, art):
    textures(images, art)
    olive = mat(images, "olive", (75, 80, 58))
    right = P + "right_olive"
    left = P + "left_olive"
    silver = mat(images, "steel", (182, 192, 195))
    bright = mat(images, "bright_steel", (223, 230, 230))
    dark = mat(images, "dark", (33, 39, 35))
    orange = mat(images, "clips", (180, 90, 35))
    white = mat(images, "white", (242, 244, 237))
    amber = mat(images, "amber", (111, 45, 36))
    yellow = mat(images, "vial", (223, 157, 36))
    glass = mat(images, "glass", (132, 144, 139), 115)
    m = Mesh()
    # Four substantial feet/base, lower tray and stainless uprights leave the front bay open.
    box(m, -0.43, 0.43, -0.38, 0.38, 0.19, 0.31, olive)
    box(m, -0.38, 0.38, -0.33, 0.40, 0.31, 0.335, silver)
    for x in (-0.35, 0.35):
        for y in (-0.30, 0.37):
            bevel_box(
                m, x - 0.06, x + 0.06, y - 0.065, y + 0.065, 0.035, 0.23, olive, 0.012
            )
            wheel = Mesh()
            wheel.frustum(0, 0, -0.025, 0.036, 0.036, 0.05, dark, 10)
            for ps, k, uv in wheel.faces:
                m.face([(a + x, c + y, b + 0.036) for a, b, c in ps[::-1]], k, uv[::-1])
            box(m, x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.30, 0.98, silver)
    # Both opposite sides have olive window frames, as shown independently in S and E.
    for x, k in ((-0.411, left), (0.411, right)):
        box(m, x - 0.018, x + 0.018, -0.37, 0.37, 0.32, 0.37, k)
        box(m, x - 0.018, x + 0.018, -0.37, 0.37, 0.88, 0.97, k)
        for y in (-0.35, 0.35):
            box(m, x - 0.018, x + 0.018, y - 0.022, y + 0.022, 0.37, 0.88, k)
        box(m, x - 0.003, x + 0.003, -0.328, 0.328, 0.37, 0.88, glass)
    box(
        m,
        -0.38,
        0.38,
        -0.37,
        -0.345,
        0.34,
        0.97,
        mat(images, "inside_metal", (81, 90, 93)),
    )
    # Thick olive counter housing surrounds the recessed stainless work tray.
    bevel_box(m, -0.44, 0.44, -0.40, 0.40, 0.97, 1.07, olive, 0.025)
    box(m, -0.40, 0.40, -0.36, 0.36, 1.07, 1.085, silver)
    worktop_rim(m, silver)
    # Front storage pull and lower drawer hardware are attached to their housings.
    box(m, -0.34, 0.34, 0.400, 0.407, 0.985, 1.050, dark)
    box(m, -0.28, 0.28, 0.405, 0.423, 1.012, 1.030, silver)
    box(m, -0.29, 0.29, 0.381, 0.397, 0.155, 0.258, olive)
    box(m, -0.25, 0.25, 0.395, 0.416, 0.232, 0.247, silver)
    for x in (-0.25, 0.25):
        box(m, x - 0.009, x + 0.009, 0.395, 0.417, 0.18, 0.245, silver)
    # Opposite physical sides retain distinct observed original labels.
    for rotation, toplabel, lowerlabel in (
        (-90, "top_right", "lower_right"),
        (90, "top_left", "lower_left"),
    ):
        side = Mesh()
        front(side, -0.14, 0.18, 0.442, 1.022, 1.066, P + toplabel)
        front(side, -0.14, 0.18, 0.432, 0.35, 0.39, P + lowerlabel)
        m.add(side.transformed(rotation))
    box(m, 0.315, 0.385, 0.386, 0.389, 0.855, 0.97, white)
    for x in (-0.30, 0.30):
        line = [(x, 0.43, 1.075), (x, 0.43, 1.01), (x, 0.41, 0.99)]
        for a, b in zip(line, line[1:]):
            m.segment(a, b, 0.005, orange, 5)
    for x in (-0.31, 0.31):
        m.segment((x, 0.405, 0.35), (x, 0.405, 0.43), 0.005, orange, 5)
        # Sloped silver toe guard over each front foot.
        ps = [
            (x - 0.06, 0.365, 0.23),
            (x + 0.06, 0.365, 0.23),
            (x + 0.06, 0.49, 0.15),
            (x - 0.06, 0.49, 0.15),
        ]
        m.face(ps, silver, [(0, 0), (1, 0), (1, 1), (0, 1)])
        m.face([(a, b, c - 0.008) for a, b, c in ps[::-1]], silver)
        for i, a in enumerate(ps):
            b = ps[(i + 1) % len(ps)]
            m.face(
                [a, (a[0], a[1], a[2] - 0.008), (b[0], b[1], b[2] - 0.008), b], silver
            )
    # The two actual basins explain both facings; lower source ellipses are tray reflections.
    for x, y, z, r, h, photo, ratio in (
        (-0.23, 0.02, 0.445, 0.20, 0.195, (1, 48, 178), (0.7, 1.2)),
        (0.205, -0.10, 0.39, 0.18, 0.185, (0, 84, 178), (1, 1)),
    ):
        m.frustum(x, y, 0.335, 0.055, 0.035, z - 0.335, silver, 12)
        basin(
            m,
            x,
            y,
            z,
            r,
            h,
            mat(images, "basin_steel", (177, 187, 190)),
            bright,
            photo,
            ratio,
        )
    bottle(m, -0.164, -0.070, 1.086, 0.047, 0.18, amber, white, P + "bottle_label")
    bottle(m, -0.039, -0.258, 1.086, 0.049, 0.18, amber, white, P + "bottle_label")
    bottle(m, -0.008, 0.258, 1.086, 0.031, 0.135, amber, white, P + "bottle_label")
    bottle(m, 0.141, -0.016, 1.086, 0.061, 0.205, white, white)
    bottle(m, 0.047, 0.094, 1.086, 0.039, 0.125, white, white)
    bottle(m, 0.016, -0.063, 1.086, 0.032, 0.15, yellow, white)
    bottle(m, -0.14, 0.1725, 0.336, 0.032, 0.135, yellow, white)
    bottle(m, 0.1094, 0.2969, 0.336, 0.031, 0.16, yellow, white, white)
    floor = min(p[2] for ps, _, _ in m.faces for p in ps)
    out = Mesh()
    for ps, k, uv in m.faces:
        out.face([(x, y, (z - floor) * 1.125) for x, y, z in ps], k, uv)
    return out


def source_finish(mesh, images, facing):
    out = Mesh()
    visible = {P + "olive", P + "right_olive", P + "left_olive"}
    for ps, k, uv in mesh.faces:
        if k in visible or k == P + "steel":
            a = [ps[1][i] - ps[0][i] for i in range(3)]
            b = [ps[2][i] - ps[0][i] for i in range(3)]
            n = [
                a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3]
                for i in range(3)
            ]
            axis = max(range(3), key=lambda j: abs(n[j]))
            idx = None
            if axis == 0:
                idx = 0 if n[0] > 0 else 1
            elif axis == 1 and n[1] > 0:
                idx = 0
            elif axis == 2 and n[2] > 0:
                idx = 0 if facing == "S" else 1
            if k == P + "steel" and not (
                axis == 2
                and n[2] > 0
                and len(ps) == 4
                and (max(p[0] for p in ps) - min(p[0] for p in ps))
                * (max(p[1] for p in ps) - min(p[1] for p in ps))
                > 0.02
            ):
                idx = None
            if idx is not None:
                coords = (
                    [(x - 0.0052083333, y - 0.0052083333, z) for x, y, z in ps]
                    if idx == 0
                    else [(y, -x + 0.03125, z) for x, y, z in ps]
                )
                uv = [
                    (
                        (64 * (x - y) + 64) / 128,
                        (224 + 32 * (x + y) - 78.383666 * z) / 256,
                    )
                    for x, y, z in coords
                ]
                k = P + ("surface_" if k == P + "steel" else "raw_") + str(idx)
        out.face(ps, k, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass both original facings"
    actual = hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()
    assert actual == SOURCE_HASHES[name], "Original source art changed: " + name
    m = source_finish(whole(images, source_art), images, props.get("Facing"))
    m.smooth({P + "basin_photo_0", P + "basin_photo_1"})
    if props.get("Facing") == "E":
        m = m.transformed(270, dy=0.03125)
    else:
        m = m.transformed(dx=-0.0052083333, dy=-0.0052083333)
    return (
        m,
        "Olive medical cart with two windowed sides, open front basin bay, recessed top tray and source bottle/vial groups",
    )
