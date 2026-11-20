"""Finite source-shaped ValuTech tabletop radio/speaker cabinet."""

import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {
    "pineville_tiles_03_38",
    "pineville_tiles_03_39",
    "pineville_tiles_03_46",
    "pineville_tiles_03_47",
}
PREFIX = "constown_valutech_mdl13h_"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
HEIGHT = 0.72


def half_x(z):
    return 0.30 - 0.04 * z / HEIGHT


def half_y(z):
    return 0.26 - 0.025 * z / HEIGHT


TURNS = {
    "pineville_tiles_03_38": -math.pi / 2,
    "pineville_tiles_03_39": 0.0,
    "pineville_tiles_03_46": math.pi,
    "pineville_tiles_03_47": math.pi / 2,
}
OFFSETS = {
    "pineville_tiles_03_38": (0.015625, 0.015625),
    "pineville_tiles_03_39": (0.046875, 0.046875),
    "pineville_tiles_03_46": (0.0, 0.09375),
    "pineville_tiles_03_47": (0.09375, 0.0),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def orient(p, name):
    x, y, z = p
    a = TURNS[name]
    c, s = math.cos(a), math.sin(a)
    dx, dy = OFFSETS[name]
    return x * c - y * s + dx, x * s + y * c + dy, z


def uv_source(p):
    u, v = project(p)
    return max(0, min(1, (u - 0.5) / 127)), max(0, min(1, (v - 0.5) / 255))


def source_field(image, values):
    ox, oy, w, h = values[4], values[5], values[6], values[7]
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    rgba = canvas.load()
    # Use sampled cabinet charcoal in transparent margins, never source RGB beneath alpha.
    for y in range(h):
        for x in range(w):
            r, g, b, a = rgba[x, y]
            if a == 0:
                rgba[x, y] = (47, 48, 50, 255)
            elif a < 255:
                rgba[x, y] = (r, g, b, 255)
    return canvas


def solid(images, key, color, size=(8, 8)):
    images.setdefault(key, Image.new("RGBA", size, tuple(color) + (255,)))


def face(mesh, points, key, name, role="outer"):
    ps = [orient(p, name) for p in points]
    material = key
    if role == "outer":
        center = tuple(sum(p[k] for p in points) / len(points) for k in range(3))
        # Cabinet outer faces are classified by their outward direction after turning.
        outward = (center[0], center[1], center[2] - 0.36)
        a = TURNS[name]
        c, s = math.cos(a), math.sin(a)
        normal = (
            outward[0] * c - outward[1] * s,
            outward[0] * s + outward[1] * c,
            outward[2],
        )
        base = key.rsplit("_", 1)[0] if key.endswith(("_source", "_rear")) else key
        material = base + ("_source" if dot(normal, CAMERA) > 0 else "_rear")
    uvs = [uv_source(p) if material.endswith("_source") else (0.5, 0.5) for p in ps]
    mesh.face(ps, material, uvs)


def box(mesh, bounds, key, name, role="solid"):
    x0, x1, y0, y1, z0, z1 = bounds
    v = {
        "000": (x0, y0, z0),
        "100": (x1, y0, z0),
        "110": (x1, y1, z0),
        "010": (x0, y1, z0),
        "001": (x0, y0, z1),
        "101": (x1, y0, z1),
        "111": (x1, y1, z1),
        "011": (x0, y1, z1),
    }
    box_index = getattr(mesh, "_feature_box_counter", 0)
    mesh._feature_box_counter = box_index + 1
    uv = (0.12 + (box_index % 16) * 0.045, 0.12 + ((box_index // 16) % 16) * 0.045)
    for ids in (
        ("000", "010", "110", "100"),
        ("001", "101", "111", "011"),
        ("000", "100", "101", "001"),
        ("010", "011", "111", "110"),
        ("000", "001", "011", "010"),
        ("100", "110", "111", "101"),
    ):
        face(mesh, [v[i] for i in ids], key, name, "solid")
        ps, material, _ = mesh.faces[-1]
        mesh.faces[-1] = (ps, material, [uv] * len(ps))


def front_piece(mesh, bounds, key, name, inside=-0.004, outside=0.012):
    x0, x1, z0, z1 = bounds
    v = {
        "000": (x0, half_y(z0) + inside, z0),
        "100": (x1, half_y(z0) + inside, z0),
        "110": (x1, half_y(z0) + outside, z0),
        "010": (x0, half_y(z0) + outside, z0),
        "001": (x0, half_y(z1) + inside, z1),
        "101": (x1, half_y(z1) + inside, z1),
        "111": (x1, half_y(z1) + outside, z1),
        "011": (x0, half_y(z1) + outside, z1),
    }
    box_index = getattr(mesh, "_feature_box_counter", 0)
    mesh._feature_box_counter = box_index + 1
    uv = (0.12 + (box_index % 16) * 0.045, 0.12 + ((box_index // 16) % 16) * 0.045)
    for ids in (
        ("000", "010", "110", "100"),
        ("001", "101", "111", "011"),
        ("000", "100", "101", "001"),
        ("010", "011", "111", "110"),
        ("000", "001", "011", "010"),
        ("100", "110", "111", "101"),
    ):
        face(mesh, [v[i] for i in ids], key, name, "solid")
        ps, material, _ = mesh.faces[-1]
        mesh.faces[-1] = (ps, material, [uv] * len(ps))


def back_piece(mesh, bounds, key, name, inside=0.004, outside=-0.010):
    x0, x1, z0, z1 = bounds
    v = {
        "000": (x0, -half_y(z0) + inside, z0),
        "100": (x1, -half_y(z0) + inside, z0),
        "110": (x1, -half_y(z0) + outside, z0),
        "010": (x0, -half_y(z0) + outside, z0),
        "001": (x0, -half_y(z1) + inside, z1),
        "101": (x1, -half_y(z1) + inside, z1),
        "111": (x1, -half_y(z1) + outside, z1),
        "011": (x0, -half_y(z1) + outside, z1),
    }
    box_index = getattr(mesh, "_feature_box_counter", 0)
    mesh._feature_box_counter = box_index + 1
    uv = (0.12 + (box_index % 16) * 0.045, 0.12 + ((box_index // 16) % 16) * 0.045)
    for ids in (
        ("000", "010", "110", "100"),
        ("001", "101", "111", "011"),
        ("000", "100", "101", "001"),
        ("010", "011", "111", "110"),
        ("000", "001", "011", "010"),
        ("100", "110", "111", "101"),
    ):
        face(mesh, [v[i] for i in ids], key, name, "solid")
        ps, material, _ = mesh.faces[-1]
        mesh.faces[-1] = (ps, material, [uv] * len(ps))


def side_with_vents(mesh, sign, source, inner, name):
    holes = [(-0.105, 0.105, 0.305, 0.352), (-0.105, 0.105, 0.425, 0.472)]
    zcuts = sorted({0, HEIGHT, 0.12, 0.53, *[q for h in holes for q in h[2:]]})

    def x(z, depth=0):
        return sign * (half_x(z) - depth)

    def patch(z0, z1, lo0, hi0, lo1, hi1):
        face(
            mesh,
            [(x(z0), lo0, z0), (x(z0), hi0, z0), (x(z1), hi1, z1), (x(z1), lo1, z1)],
            source,
            name,
            "outer",
        )

    for za, zb in zip(zcuts, zcuts[1:]):
        hole = next(
            (h for h in holes if abs(za - h[2]) < 1e-8 and abs(zb - h[3]) < 1e-8), None
        )
        ycuts = (-half_y(za), -0.105, 0.105, half_y(za))
        ycuts1 = (-half_y(zb), -0.105, 0.105, half_y(zb))
        for side in range(3):
            if hole is not None and side == 1:
                continue
            patch(za, zb, ycuts[side], ycuts[side + 1], ycuts1[side], ycuts1[side + 1])
    for ya, yb, za, zb in holes:
        depth = 0.04
        face(
            mesh,
            [
                (x(za), ya, za),
                (x(za, depth), ya, za),
                (x(zb, depth), ya, zb),
                (x(zb), ya, zb),
            ],
            inner,
            name,
            "inner",
        )
        face(
            mesh,
            [
                (x(zb), yb, zb),
                (x(zb, depth), yb, zb),
                (x(za, depth), yb, za),
                (x(za), yb, za),
            ],
            inner,
            name,
            "inner",
        )
        face(
            mesh,
            [
                (x(za), ya, za),
                (x(za, depth), ya, za),
                (x(za, depth), yb, za),
                (x(za), yb, za),
            ],
            inner,
            name,
            "inner",
        )
        face(
            mesh,
            [
                (x(zb), yb, zb),
                (x(zb, depth), yb, zb),
                (x(zb, depth), ya, zb),
                (x(zb), ya, zb),
            ],
            inner,
            name,
            "inner",
        )
        face(
            mesh,
            [
                (x(za, depth), ya, za),
                (x(zb, depth), ya, zb),
                (x(zb, depth), yb, zb),
                (x(za, depth), yb, za),
            ],
            inner,
            name,
            "inner",
        )


def front_with_speaker(mesh, source, inner, name):
    xa, xb = -0.235, 0.235
    za, zb = 0.12, 0.53
    depth = 0.038

    def front_y(z):
        return half_y(z)

    zcuts = sorted({0, HEIGHT, za, zb, 0.305, 0.352, 0.425, 0.472})
    for z0, z1 in zip(zcuts, zcuts[1:]):
        inside = z0 >= za and z1 <= zb
        intervals = (
            [(-half_x(z0), xa), (xb, half_x(z0))]
            if inside
            else [(-half_x(z0), xa), (xa, xb), (xb, half_x(z0))]
        )
        for left, right in intervals:
            left1 = (
                left if left in (xa, xb) else (-half_x(z1) if left < 0 else half_x(z1))
            )
            right1 = (
                right
                if right in (xa, xb)
                else (-half_x(z1) if right < 0 else half_x(z1))
            )
            face(
                mesh,
                [
                    (left, front_y(z0), z0),
                    (right, front_y(z0), z0),
                    (right1, front_y(z1), z1),
                    (left1, front_y(z1), z1),
                ],
                source,
                name,
                "outer",
            )
    reveal_cuts = [za, 0.305, 0.352, 0.425, 0.472, zb]
    for z0, z1 in zip(reveal_cuts, reveal_cuts[1:]):
        y0, y1 = front_y(z0), front_y(z1)
        face(
            mesh,
            [(xa, y0, z0), (xa, y0 - depth, z0), (xa, y1 - depth, z1), (xa, y1, z1)],
            inner,
            name,
            "inner",
        )
        face(
            mesh,
            [(xb, y1, z1), (xb, y1 - depth, z1), (xb, y0 - depth, z0), (xb, y0, z0)],
            inner,
            name,
            "inner",
        )
        face(
            mesh,
            [
                (xa, y0 - depth, z0),
                (xb, y0 - depth, z0),
                (xb, y1 - depth, z1),
                (xa, y1 - depth, z1),
            ],
            inner,
            name,
            "inner",
        )
    face(
        mesh,
        [
            (xb, front_y(za), za),
            (xb, front_y(za) - depth, za),
            (xa, front_y(za) - depth, za),
            (xa, front_y(za), za),
        ],
        inner,
        name,
        "inner",
    )
    face(
        mesh,
        [
            (xa, front_y(zb), zb),
            (xa, front_y(zb) - depth, zb),
            (xb, front_y(zb) - depth, zb),
            (xb, front_y(zb), zb),
        ],
        inner,
        name,
        "inner",
    )


def oriented_components(mesh):
    edges = {}
    for fi, (ps, _, _) in enumerate(mesh.faces):
        for a, b in zip(ps, ps[1:] + ps[:1]):
            a = tuple(round(q, 7) for q in a)
            b = tuple(round(q, 7) for q in b)
            edge = tuple(sorted((a, b)))
            edges.setdefault(edge, []).append((fi, a < b))
    adj = [[] for _ in mesh.faces]
    for uses in edges.values():
        if len(uses) > 2:
            raise ValueError(f"nonmanifold edge {len(uses)}")
        if len(uses) == 2:
            (a, da), (b, db) = uses
            same = da == db
            adj[a].append((b, same))
            adj[b].append((a, same))
    flips = {}
    groups = []
    for start in range(len(mesh.faces)):
        if start in flips:
            continue
        flips[start] = False
        stack = [start]
        group = []
        while stack:
            fi = stack.pop()
            group.append(fi)
            for other, same in adj[fi]:
                want = flips[fi] ^ same
                if other in flips:
                    if flips[other] != want:
                        raise ValueError("inconsistent component winding")
                else:
                    flips[other] = want
                    stack.append(other)
        groups.append(group)
    for fi, reverse in flips.items():
        if reverse:
            ps, key, uv = mesh.faces[fi]
            mesh.faces[fi] = ps[::-1], key, uv[::-1]
    for group in groups:
        volume = 0.0
        for fi in group:
            ps = mesh.faces[fi][0]
            for i in range(1, len(ps) - 1):
                a, b, c = ps[0], ps[i], ps[i + 1]
                volume += (
                    dot(
                        a,
                        (
                            b[1] * c[2] - b[2] * c[1],
                            b[2] * c[0] - b[0] * c[2],
                            b[0] * c[1] - b[1] * c[0],
                        ),
                    )
                    / 6
                )
        if volume < 0:
            for fi in group:
                ps, key, uv = mesh.faces[fi]
                mesh.faces[fi] = ps[::-1], key, uv[::-1]


def bake_source_exposure(mesh, field, source_key):
    if field.info.get("source_exposure_baked"):
        return
    depth = [-1e9] * (128 * 256)
    shade = [None] * (128 * 256)
    for points, material, _ in mesh.faces:
        if material != source_key:
            continue
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        ln = math.sqrt(dot(n, n))
        if ln < 1e-10:
            continue
        n = tuple(v / ln for v in n)
        if dot(n, CAMERA) <= 0:
            continue
        light = 0.65 + 0.35 * max(0, dot(n, LIGHT))
        pp = [project(p) + (dot(p, CAMERA),) for p in points]
        for k in range(1, len(pp) - 1):
            p0, p1, p2 = pp[0], pp[k], pp[k + 1]
            x0, y0, z0 = p0
            x1, y1, z1 = p1
            x2, y2, z2 = p2
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, math.floor(min(y0, y1, y2))),
                min(256, math.ceil(max(y0, y1, y2)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(x0, x1, x2))),
                    min(128, math.ceil(max(x0, x1, x2)) + 1),
                ):
                    sx, sy = x + 0.5, y + 0.5
                    wa = ((y1 - y2) * (sx - x2) + (x2 - x1) * (sy - y2)) / den
                    wb = ((y2 - y0) * (sx - x2) + (x0 - x2) * (sy - y2)) / den
                    wc = 1 - wa - wb
                    if min(wa, wb, wc) < 0:
                        continue
                    d = wa * z0 + wb * z1 + wc * z2
                    idx = y * 128 + x
                    if d > depth[idx]:
                        depth[idx] = d
                        shade[idx] = light
    pixels = list(field.getdata())
    for i, q in enumerate(shade):
        if q is not None:
            r, g, b, a = pixels[i]
            pixels[i] = (
                min(255, round(r / q)),
                min(255, round(g / q)),
                min(255, round(b / q)),
                a,
            )
    field.putdata(pixels)
    field.info["source_exposure_baked"] = True


def tube(mesh, points, radius, key, name, segments=8):
    # A tapered closed sweep follows the observed raised cable between real contacts.
    rows = []
    for i, p in enumerate(points):
        prev = points[max(0, i - 1)]
        nxt = points[min(len(points) - 1, i + 1)]
        tangent = tuple(nxt[k] - prev[k] for k in range(3))
        length = math.sqrt(dot(tangent, tangent))
        tangent = tuple(v / length for v in tangent)
        ref = (0, 0, 1) if abs(tangent[2]) < 0.9 else (0, 1, 0)
        side = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        ll = math.sqrt(dot(side, side))
        side = tuple(v / ll for v in side)
        up = (
            tangent[1] * side[2] - tangent[2] * side[1],
            tangent[2] * side[0] - tangent[0] * side[2],
            tangent[0] * side[1] - tangent[1] * side[0],
        )
        rows.append(
            [
                tuple(
                    p[k]
                    + radius
                    * (
                        side[k] * math.cos(j * math.tau / segments)
                        + up[k] * math.sin(j * math.tau / segments)
                    )
                    for k in range(3)
                )
                for j in range(segments)
            ]
        )
    for lower, upper in zip(rows, rows[1:]):
        for j in range(segments):
            q = (j + 1) % segments
            face(mesh, [lower[j], lower[q], upper[q]], key, name, "inner")
            face(mesh, [lower[j], upper[q], upper[j]], key, name, "inner")
    face(mesh, rows[0][::-1], key, name, "inner")
    face(mesh, rows[-1], key, name, "inner")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art and name in source_art:
        values, image = source_art[name]
    source_key = PREFIX + name + "_source"
    rear_key = PREFIX + name + "_rear"
    inner_key = PREFIX + name + "_inner"
    metal_key = PREFIX + name + "_metal"
    silver_key = PREFIX + name + "_silver"
    bezel_key = PREFIX + name + "_bezel"
    grille_key = PREFIX + name + "_grille"
    gold_key = PREFIX + name + "_gold"
    cable_key = PREFIX + name + "_cable"
    images.setdefault(source_key, source_field(image, values))
    solid(images, rear_key, (50, 51, 53))
    solid(images, inner_key, (18, 19, 21))
    solid(images, metal_key, (68, 69, 71))
    solid(images, silver_key, (154, 153, 146))
    solid(images, bezel_key, (112, 113, 111))
    solid(images, grille_key, (34, 35, 36))
    solid(images, gold_key, (176, 151, 92))
    solid(images, cable_key, (27, 28, 30))
    mesh = Mesh()
    # Closed outer cabinet: side wall slots are shallow backed recesses, not alpha cutouts.
    for z, material in ((0, rear_key), (HEIGHT, source_key)):
        hx, hy = half_x(z), half_y(z)
        xs = (-hx, -0.235, 0.235, hx)
        ys = (-hy, -0.105, 0.105, hy)
        for i in range(3):
            for j in range(3):
                face(
                    mesh,
                    [
                        (xs[i], ys[j], z),
                        (xs[i + 1], ys[j], z),
                        (xs[i + 1], ys[j + 1], z),
                        (xs[i], ys[j + 1], z),
                    ],
                    material,
                    name,
                    "inner",
                )
    front_with_speaker(mesh, source_key, inner_key, name)
    backcuts = sorted({0, HEIGHT, 0.12, 0.305, 0.352, 0.425, 0.472, 0.53})
    for za, zb in zip(backcuts, backcuts[1:]):
        xs0 = (-half_x(za), -0.235, 0.235, half_x(za))
        xs1 = (-half_x(zb), -0.235, 0.235, half_x(zb))
        for i in range(3):
            face(
                mesh,
                [
                    (xs0[i], -half_y(za), za),
                    (xs0[i + 1], -half_y(za), za),
                    (xs1[i + 1], -half_y(zb), zb),
                    (xs1[i], -half_y(zb), zb),
                ],
                source_key,
                name,
                "outer",
            )
    side_with_vents(mesh, 1, source_key, inner_key, name)
    side_with_vents(mesh, -1, source_key, inner_key, name)
    # Front speaker recess, solid bezel, and a real woven open grille.
    gx0, gx1 = -0.235, 0.235
    gz0, gz1 = 0.12, 0.53
    # Mesh cell lattice leaves open cells to the dark speaker well behind.
    for x in (gx0 + 0.004, gx1 - 0.004):
        front_piece(
            mesh, (x - 0.004, x + 0.004, gz0 - 0.003, gz1 + 0.003), bezel_key, name
        )
    for z in (gz0 + 0.004, gz1 - 0.004):
        front_piece(mesh, (-0.24, 0.24, z - 0.004, z + 0.004), bezel_key, name)
    for i in range(13):
        x = gx0 + 0.012 + i * (gx1 - gx0 - 0.024) / 12
        front_piece(
            mesh,
            (x - 0.002, x + 0.002, gz0 + 0.002, gz1 - 0.002),
            grille_key,
            name,
            -0.002,
            0.006,
        )
    for j in range(9):
        z = gz0 + 0.012 + j * (gz1 - gz0 - 0.024) / 8
        front_piece(
            mesh,
            (gx0 + 0.003, gx1 - 0.003, z - 0.0015, z + 0.0015),
            grille_key,
            name,
            -0.002,
            0.006,
        )
    # Raised upper tuning fascia with the original source print left readable.
    front_piece(mesh, (-0.265, 0.265, 0.545, 0.685), metal_key, name, -0.005, 0.012)
    front_piece(mesh, (-0.105, 0.055, 0.594, 0.651), silver_key, name, 0.008, 0.016)
    front_piece(mesh, (-0.208, -0.165, 0.603, 0.647), gold_key, name, 0.012, 0.026)
    front_piece(mesh, (0.145, 0.188, 0.603, 0.647), gold_key, name, 0.012, 0.026)
    # Top-mounted tactile controls and a short attached antenna/power lead.
    for x in (-0.105, 0.105):
        box(
            mesh,
            (x - 0.018, x + 0.018, -0.07, -0.025, HEIGHT, HEIGHT + 0.014),
            gold_key,
            name,
        )
    tube(
        mesh,
        [
            (-0.19, -0.14, HEIGHT),
            (-0.18, -0.13, 0.77),
            (-0.13, -0.08, 0.79),
            (-0.055, -0.02, 0.79),
            (0.015, -0.005, 0.75),
        ],
        0.004,
        cable_key,
        name,
    )
    # The source's fine trailing lead descends the rear edge and slackens onto
    # the floor; its facings expose different portions of the same cable.
    tube(
        mesh,
        [
            (0.18, -half_y(0.68), 0.68),
            (0.18, -half_y(0.55), 0.55),
            (0.18, -half_y(0.33), 0.33),
            (0.18, -half_y(0.15), 0.15),
            (0.19, -0.30, 0.025),
            (0.20, -0.33, 0.0045),
            (0.24, -0.34, 0.0045),
            (0.27, -0.31, 0.0045),
            (0.26, -0.28, 0.0045),
            (0.21, -0.28, 0.0045),
        ],
        0.0045,
        cable_key,
        name,
    )
    # Rear service-panel seam, finite edge rails, and visible fasteners.
    for x in (-0.255, 0.255):
        back_piece(
            mesh, (x - 0.004, x + 0.004, 0.12, 0.61), metal_key, name, 0.003, -0.006
        )
    for x in (-0.25, 0.25):
        for z in (0.10, 0.63):
            back_piece(
                mesh,
                (x - 0.008, x + 0.008, z - 0.008, z + 0.008),
                gold_key,
                name,
                0.002,
                -0.012,
            )
    # The continuous cabinet bottom is the observed finite floor/tabletop support.
    oriented_components(mesh)
    bake_source_exposure(mesh, images[source_key], source_key)
    # Viewpoint's (-x,z,-y) basis reverses handedness. Supply matching native
    # normals explicitly so its transformed face winding remains outward.
    mesh.face_normals = {}
    for index, (points, _, _) in enumerate(mesh.faces):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(dot(normal, normal))
        if length < 1e-10:
            raise ValueError("degenerate face")
        native_normal = tuple(component / length for component in normal)
        mesh.face_normals[index] = [native_normal] * len(points)
    return (
        mesh,
        "Tabletop ValuTech electronics cabinet with vented sides, tuned front panel, speaker mesh, upper controls and attached cable",
    )
