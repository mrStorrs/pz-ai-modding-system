"""Source-shaped glossy strap-leaf plant in a ribbed beige hollow cylindrical pot."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_plant_40"}
P = "plant3_"
K = 78.383666
C = 0.0390625
H = 0.535
# Centreline samples carry actual image positions, half-widths and individual depth/roll.
LEAVES = [
    (
        [
            (65, 156, 0.5),
            (61, 145, 2.5),
            (57, 131, 4.0),
            (56, 120, 3.1),
            (57, 116, 0.08),
        ],
        -0.04,
        0.20,
    ),
    (
        [
            (63, 157, 0.5),
            (55, 143, 2.4),
            (44, 131, 3.4),
            (33, 124, 2.5),
            (24, 122, 0.08),
        ],
        -0.09,
        -0.35,
    ),
    (
        [
            (67, 158, 0.5),
            (73, 144, 2.0),
            (80, 131, 2.9),
            (87, 124, 2.0),
            (90, 122, 0.08),
        ],
        -0.06,
        0.35,
    ),
    (
        [
            (67, 158, 0.5),
            (79, 145, 2.3),
            (91, 137, 2.6),
            (102, 135, 1.6),
            (112, 137, 0.08),
        ],
        -0.10,
        -0.25,
    ),
    ([(68, 157, 0.3), (76, 143, 1.0), (84, 134, 1.0), (90, 133, 0.05)], -0.12, 0.50),
    (
        [
            (61, 159, 0.4),
            (49, 148, 1.7),
            (35, 141, 2.7),
            (24, 140, 2.0),
            (12, 145, 0.06),
        ],
        -0.06,
        0.30,
    ),
    ([(61, 154, 0.4), (52, 142, 2.0), (41, 138, 2.4), (33, 138, 0.06)], -0.04, -0.30),
    (
        [
            (61, 166, 0.3),
            (48, 155, 1.3),
            (36, 152, 1.7),
            (24, 154, 1.1),
            (12, 160, 0.06),
        ],
        -0.03,
        -0.40,
    ),
    (
        [
            (59, 165, 0.3),
            (47, 155, 1.2),
            (38, 154, 1.3),
            (31, 157, 1.0),
            (27, 160, 0.05),
        ],
        -0.02,
        0.40,
    ),
    (
        [
            (68, 166, 0.4),
            (79, 155, 1.9),
            (88, 150, 2.0),
            (94, 153, 1.0),
            (96, 157, 0.06),
        ],
        0.02,
        0.35,
    ),
    (
        [
            (68, 167, 0.5),
            (82, 154, 2.0),
            (94, 157, 3.4),
            (102, 167, 2.6),
            (114, 182, 0.06),
        ],
        0.04,
        -0.25,
    ),
    (
        [
            (66, 169, 0.5),
            (80, 170, 3.7),
            (95, 176, 4.4),
            (104, 181, 1.7),
            (108, 183, 0.05),
        ],
        0.15,
        0.15,
    ),
    ([(66, 165, 0.4), (76, 173, 2.1), (84, 184, 2.7), (86, 190, 0.07)], 0.12, -0.50),
    ([(64, 167, 0.4), (63, 175, 2.5), (61, 184, 2.6), (59, 190, 0.06)], 0.18, 0.30),
    (
        [
            (62, 163, 0.5),
            (53, 167, 2.8),
            (46, 177, 3.8),
            (40, 185, 1.7),
            (38, 187, 0.05),
        ],
        0.16,
        -0.25,
    ),
]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(p):
    l = math.sqrt(dot(p, p))
    return tuple(v / l for v in p)


def screen(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def point(px, py, d):
    u = (px - 64) / 64
    return ((d + u) / 2, (d - u) / 2, (224 + 32 * d - py) / K)


def curve(points, steps=3):
    out = []
    for i in range(len(points) - 1):
        a = points[max(0, i - 1)]
        b = points[i]
        c = points[i + 1]
        d = points[min(len(points) - 1, i + 2)]
        for j in range(steps):
            t = j / steps
            out.append(
                tuple(
                    0.5
                    * (
                        2 * b[k]
                        + (-a[k] + c[k]) * t
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t
                    )
                    for k in range(len(b))
                )
            )
    return out + [points[-1]]


def tube(m, pts, r, key, sides=6):
    rows = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        axis = unit(tuple(b[j] - a[j] for j in range(3)))
        u = unit(cross(axis, (1, 0, 0)))
        v = cross(axis, u)
        rows.append(
            [
                tuple(
                    p[k]
                    + r
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    m.face(rows[0][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rows[-1], key)


def leaf(samples, depth, roll, key):
    ps = []
    for i, (px, py, w) in enumerate(samples):
        t = i / (len(samples) - 1)
        d = 2 * C + (depth - 2 * C) * math.sin(t * math.pi / 2)
        ps.append(point(px, py, d) + (w,))
    centers = curve(ps, 3)
    m = Mesh()
    rows = []
    normal = unit((0.612372436, 0.612372436, 0.5))
    for i, p in enumerate(centers):
        a = centers[max(0, i - 1)]
        b = centers[min(len(centers) - 1, i + 1)]
        axis = unit(tuple(b[k] - a[k] for k in range(3)))
        sa = screen(a[:3])
        sb = screen(b[:3])
        dx, dy = sb[0] - sa[0], sb[1] - sa[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        w = (
            nx * 0.70710678 + ny * 0.30151134 + normal[0] * roll,
            -nx * 0.70710678 + ny * 0.30151134 + normal[1] * roll,
            -ny * 0.90453403 + normal[2] * roll,
        )
        dp = dot(w, axis)
        w = unit(tuple(w[k] - dp * axis[k] for k in range(3)))
        n = unit(cross(axis, w))
        if dot(n, normal) < 0:
            n = tuple(-v for v in n)
        projected = screen(tuple(p[k] + w[k] for k in range(3)))
        at = screen(p[:3])
        scale = max(0.0006, p[3]) / math.hypot(
            projected[0] - at[0], projected[1] - at[1]
        )
        thick = 0.0016
        ridge = 0.0018
        # A slight transverse fold and thickness give each strap a real midrib and edge.
        ring = []
        for side, level in [(-1, 0), (0, ridge), (1, 0), (1, -thick), (-1, -thick)]:
            ring.append(
                tuple(p[k] + side * scale * w[k] + level * n[k] for k in range(3))
            )
        rows.append(ring)
    # Determine section winding from the actual sweep tangent.
    axis = unit(tuple(centers[1][k] - centers[0][k] for k in range(3)))
    n = cross(
        tuple(rows[0][1][k] - rows[0][0][k] for k in range(3)),
        tuple(rows[0][2][k] - rows[0][0][k] for k in range(3)),
    )
    if dot(n, axis) < 0:
        rows = [r[::-1] for r in rows]
    m.face(rows[0][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(5):
            j = (i + 1) % 5
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rows[-1], key)
    return m, centers


def pot(key):
    m = Mesh()
    profile = [(0.113, 0), (0.118, 0.012)]
    for j in range(1, 26):
        z = 0.012 + (H - 0.029) * j / 25
        r = 0.119 + 0.0013 * math.cos(z * math.tau / 0.040)
        profile.append((r, z))
    profile += [
        (0.123, H - 0.008),
        (0.123, H),
        (0.106, H),
        (0.106, H - 0.015),
        (0.102, 0.035),
    ]
    rows = [
        [
            (
                C + r * math.cos(i * math.tau / 20),
                C + r * math.sin(i * math.tau / 20),
                z,
            )
            for i in range(20)
        ]
        for r, z in profile
    ]
    m.face(rows[0][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(20):
            j = (i + 1) % 20
            m.face([a[i], a[j], b[j], b[i]], key)
    m.face(rows[-1], key)
    return m


def mask(m):
    im = Image.new("1", (128, 256))
    d = ImageDraw.Draw(im)
    for ps, k, u in m.faces:
        d.polygon([screen(p) for p in ps], fill=1)
    return im


def texture(images, key, art, m, kind, exclude=None):
    q = [screen(p) for ps, k, u in m.faces for p in ps]
    x0 = math.floor(min(x for x, y in q))
    y0 = math.floor(min(y for x, y in q))
    w = max(1, math.ceil(max(x for x, y in q)) - x0)
    h = max(1, math.ceil(max(y for x, y in q)) - y0)
    rect = x0, y0, w, h
    if key in images:
        return rect
    v, im = art["shisan_plant_40"]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    foot = mask(m)
    tex = can.crop((x0, y0, x0 + w, y0 + h))
    seeds = []
    missing = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = tex.getpixel((x, y))
            valid = (
                a > 90
                and foot.getpixel((x + x0, y + y0))
                and (exclude is None or not exclude.getpixel((x + x0, y + y0)))
            )
            if kind == "pot":
                valid = (
                    valid
                    and r > 45
                    and g > 40
                    and b > 30
                    and max(r, g, b) - min(r, g, b) < 65
                )
            if valid:
                seeds.append((x, y, (r, g, b, 255)))
            else:
                missing.append((x, y))
    if not seeds:
        raise ValueError("No actual surface samples " + key)
    for x, y in missing:
        tex.putpixel(
            (x, y), min(seeds, key=lambda q: (x - q[0]) ** 2 + (y - q[1]) ** 2)[2]
        )
    tex.putalpha(255)
    images[key] = tex
    return rect


def mapped(dst, m, key, rect):
    x, y, w, h = rect
    for i, (ps, k, u) in enumerate(m.faces):
        dst.face(
            ps,
            key,
            [((screen(p)[0] - x) / w, (screen(p)[1] - y) / h) for p in ps],
            m.face_normals.get(i),
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Original plant artwork required")
    leaves = []
    stems = Mesh()
    allfoliage = Mesh()
    rolls = [
        0.2,
        -1.1,
        1.3,
        -0.8,
        0.5,
        1.4,
        -1.3,
        0.8,
        -1.1,
        1.1,
        -1.2,
        1.0,
        -1.5,
        0.6,
        -1.2,
    ]
    depths = [
        -0.04,
        -0.25,
        0.15,
        -0.40,
        -0.28,
        0.32,
        -0.35,
        -0.40,
        0.22,
        0.30,
        -0.15,
        0.40,
        0.30,
        0.25,
        0.35,
    ]
    for i, (samples, depth, roll) in enumerate(LEAVES):
        depth = depths[i]
        roll = rolls[i]
        lm, centers = leaf(samples, depth, roll, P + "leaf")
        leaves.append(lm)
        allfoliage.add(lm)
        root = (C + (i % 3 - 1) * 0.014, C + ((i * 3) % 5 - 2) * 0.009, 0.502)
        tip = centers[1][:3]
        tube(
            stems,
            [root, tuple((root[j] + tip[j]) * 0.5 for j in range(3)), tip],
            0.0035,
            P + "stem",
        )
    container = pot(P + "pot")
    soil = Mesh()
    soil.frustum(C, C, 0.034, 0.103, 0.103, H - 0.023 - 0.034, P + "soil", 32)
    if P + "soil" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        top = Mesh()
        top.face(soil.faces[1][0], P + "soil")
        foot = mask(top)
        colors = []
        for y in range(177, 193):
            for x in range(51, 78):
                r, g, b, a = can.getpixel((x, y))
                if (
                    foot.getpixel((x, y))
                    and a > 230
                    and max(r, g, b) < 35
                    and max(r, g, b) - min(r, g, b) < 15
                ):
                    colors.append((r, g, b))
        if not colors:
            raise ValueError("No original dark soil samples")
        rgb = tuple(round(sum(p[k] for p in colors) / len(colors)) for k in range(3))
        images[P + "soil"] = Image.new("RGBA", (4, 4), rgb + (255,))
    out = Mesh()
    pkey = P + "clay"
    if pkey not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        exclude = mask(allfoliage)
        tex = Image.new("RGBA", (65, 65))
        seeds = []
        todo = []
        for j in range(65):
            z = H * (1 - j / 64)
            for i in range(65):
                theta = i * math.tau / 64
                delta = theta - math.pi / 4
                visible = math.pi / 4 + math.atan2(
                    math.sin(delta), abs(math.cos(delta))
                )
                q = (C + 0.119 * math.cos(visible), C + 0.119 * math.sin(visible), z)
                px, py = screen(q)
                px = max(0, min(127, round(px)))
                py = max(0, min(255, round(py)))
                r, g, b, a = can.getpixel((px, py))
                valid = (
                    a > 180
                    and not exclude.getpixel((px, py))
                    and r > 40
                    and g > 35
                    and b > 25
                    and r >= g * 0.97
                    and b <= g * 1.08
                )
                if valid:
                    seeds.append((i, j, (r, g, b, 255)))
                    tex.putpixel((i, j), (r, g, b, 255))
                else:
                    todo.append((i, j))
        if not seeds:
            raise ValueError("No clean original container finish")
        for i, j in todo:
            tex.putpixel(
                (i, j),
                min(seeds, key=lambda p: (i - p[0]) ** 2 + 4 * (j - p[1]) ** 2)[2],
            )
        tex = tex.point(lambda c: min(255, round(c * 1.25)) if c < 255 else 255)
        images[pkey] = tex
        mean = tuple(round(sum(p[2][k] for p in seeds) / len(seeds)) for k in range(3))
        images[P + "clay_base"] = Image.new(
            "RGBA", (4, 4), tuple(min(255, round(c * 1.25)) for c in mean) + (255,)
        )
        images[P + "inner"] = Image.new(
            "RGBA", (4, 4), tuple(min(255, round(c * 0.875)) for c in mean) + (255,)
        )
    container.smooth({P + "pot"})
    for i, (ps, k, u) in enumerate(container.faces):
        if len(ps) > 4:
            out.face(ps, P + "clay_base")
            continue
        angles = [(math.atan2(p[1] - C, p[0] - C) % math.tau) / math.tau for p in ps]
        if max(angles) - min(angles) > 0.5:
            angles = [1 if a < 1e-7 else a for a in angles]
        key = (
            P + "inner"
            if all(math.hypot(p[0] - C, p[1] - C) < 0.108 for p in ps)
            else pkey
        )
        out.face(
            ps,
            key,
            list(zip(angles, [max(0, min(1, 1 - p[2] / H)) for p in ps])),
            container.face_normals.get(i),
        )
    if P + "stem" not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        foot = mask(stems)
        colors = []
        for y in range(150, 193):
            for x in range(52, 77):
                r, g, b, a = can.getpixel((x, y))
                if (
                    foot.getpixel((x, y))
                    and a > 90
                    and g > r * 1.15
                    and g > b * 1.25
                    and g > 15
                ):
                    colors.append((r, g, b))
        if not colors:
            raise ValueError("No actual green petiole samples")
        rgb = tuple(round(sum(p[k] for p in colors) / len(colors)) for k in range(3))
        images[P + "stem"] = Image.new("RGBA", (4, 4), rgb + (255,))
    out.add(soil)
    out.add(stems)
    # Foreground leaves have exclusive finish seeds; pale highlights are retained by alpha, never a green-only filter.
    for i, lm in enumerate(leaves):
        front = Image.new("1", (128, 256))
        for j, other in enumerate(leaves):
            if depths[j] > depths[i]:
                front = Image.composite(mask(other), front, mask(other))
        key = P + "leaf_" + str(i)
        rect = texture(images, key, source_art, lm, "leaf", front)
        lm.smooth({P + "leaf"})
        for j, (ps, k, u) in enumerate(lm.faces):
            if len(ps) > 4:
                lm.face_normals.pop(j, None)
        under = key + "_under"
        if under not in images:
            tex = images[key].copy()
            seeds = [
                (x, y, tex.getpixel((x, y)))
                for y in range(tex.height)
                for x in range(tex.width)
                if tex.getpixel((x, y))[1] > tex.getpixel((x, y))[0] * 1.15
                and tex.getpixel((x, y))[1] > tex.getpixel((x, y))[2] * 1.3
            ]
            if not seeds:
                raise ValueError("No own-leaf green underside samples")
            for y in range(tex.height):
                for x in range(tex.width):
                    rgb = (
                        min(seeds, key=lambda p: (x - p[0]) ** 2 + (y - p[1]) ** 2)[2]
                        if tex.getpixel((x, y))[1] < tex.getpixel((x, y))[0] * 1.15
                        else tex.getpixel((x, y))
                    )
                    tex.putpixel(
                        (x, y), tuple(round(c * 0.85) for c in rgb[:3]) + (255,)
                    )
            images[under] = tex
        rx, ry, rw, rh = rect
        for j, (ps, k, u) in enumerate(lm.faces):
            a, b, c = ps[:3]
            normal = cross(
                tuple(b[k] - a[k] for k in range(3)),
                tuple(c[k] - a[k] for k in range(3)),
            )
            side = key if dot(normal, (0.612372436, 0.612372436, 0.5)) > 0 else under
            out.face(
                ps,
                side,
                [((screen(p)[0] - rx) / rw, (screen(p)[1] - ry) / rh) for p in ps],
                lm.face_normals.get(j),
            )
    return (
        out,
        "Glossy long curved strap leaves on individual petioles above dark soil in open ribbed beige cylindrical pot",
    )
