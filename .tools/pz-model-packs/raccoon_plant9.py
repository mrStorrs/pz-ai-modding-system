"""Source-shaped finite foliage crown, forked trunk and fluted open planter."""

import math, random
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_plant_46"}
K = 78.383666
PREFIX = "plant9_"


def xyz(u, v, t=0):
    # Camera-depth changes retain the measured source projection.
    return ((u - 64) / 128 + t, -(u - 64) / 128 + t, (224 - v) / K + 64 * t / K)


def part(m, points, key, source=False):
    uv = (
        [
            ((64 + 64 * (x - y)) / 128, (224 + 32 * (x + y) - K * z) / 256)
            for x, y, z in points
        ]
        if source
        else None
    )
    m.face(points, PREFIX + key, uv)


def pot(m):
    n = 24
    cx = cy = 0
    # Folded gray sides and three feet are visible in the original.
    rows = []
    for z, r in [
        (0, 0.177),
        (0.08, 0.18),
        (0.43, 0.215),
        (0.50, 0.223),
        (0.51, 0.222),
        (0.51, 0.193),
        (0.47, 0.187),
        (0.425, 0.177),
    ]:
        row = []
        for i in range(n):
            a = math.tau * i / n
            rr = r * (1 + 0.08 * math.cos(a * 6)) if z < 0.43 else r
            # The source's lower scallops form a continuous three-lobed standing rim.
            zz = z + (0.09 * (0.5 + 0.5 * math.cos(3 * a)) if z == 0 else 0)
            row.append(
                (cx + 0.75 * rr * math.cos(a), cy + 0.75 * rr * math.sin(a), zz * 0.78)
            )
        rows.append(row)
    part(m, rows[0][::-1], "pot", True)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            (
                part(m, [a[i], a[j], b[j], b[i]], "pot", True)
                if a[i][0] + a[i][1] > 0 and a[i][2] < 0.34
                else part(m, [a[i], a[j], b[j], b[i]], "pot_plain")
            )
    part(m, rows[-1], "soil", True)


def crown(m, source):
    # Marching triangles retain pale alpha-edge details and produce a closed rounded crown.
    step = 3
    pixels = source.load()
    cache = {}
    rear = []

    def alpha(u, v):
        return (
            pixels[max(0, min(127, int(u))), max(0, min(255, int(v)))][3] / 255
            if v < 149
            else 0
        )

    def surface(u, v, side, boundary=False):
        k = (round(u, 6), round(v, 6), side)
        if k in cache:
            return cache[k]
        rho = ((u - 66) / 40) ** 2 + ((v - 110) / 39) ** 2
        depth = 0.245 * math.sqrt(max(0.02, 1 - rho))
        # Small actual geometric relief follows the source's mottled leaflet density.
        c = pixels[max(0, min(127, int(u))), max(0, min(255, int(v)))]
        relief = ((sum(c[:3]) / 3) / 255 - 0.35) * 0.035
        t = 0 if boundary else side * (depth + relief)
        p = xyz(u, v, t + 0.00390625 * (v - 110))
        cache[k] = p
        return p

    for y in range(69, 153, step):
        for x in range(24, 109, step):
            corners = [(x, y), (x + step, y), (x + step, y + step), (x, y + step)]
            for ids in [(0, 1, 2), (0, 2, 3)]:
                tri = [corners[i] for i in ids]
                poly = []
                for a, b in zip(tri, tri[1:] + tri[:1]):
                    aa, bb = alpha(*a), alpha(*b)
                    if aa >= 0.5:
                        poly.append((*a, False))
                    if (aa >= 0.5) != (bb >= 0.5):
                        f = (0.5 - aa) / (bb - aa)
                        poly.append(
                            (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]), True)
                        )
                if len(poly) < 3:
                    continue
                # Screen clockwise is outward toward positive camera-depth.
                for side in [-1, 1]:
                    pts = [surface(u, v, side, b) for u, v, b in poly]
                    if side == -1:
                        pts.reverse()
                    a = [pts[1][k] - pts[0][k] for k in range(3)]
                    b = [pts[2][k] - pts[0][k] for k in range(3)]
                    n = [
                        a[(k + 1) % 3] * b[(k + 2) % 3]
                        - a[(k + 2) % 3] * b[(k + 1) % 3]
                        for k in range(3)
                    ]
                    length = math.sqrt(sum(q * q for q in n))
                    facing = (
                        sum(n[k] * [0.612372436, 0.612372436, 0.5][k] for k in range(3))
                        / length
                    )
                    if side == 1 and facing > 0.40:
                        part(m, pts, "foliage", True)
                    else:
                        axis = max(range(3), key=lambda k: abs(n[k]))
                        axes = [k for k in range(3) if k != axis]

                        def coord(p, k):
                            return (p[k] + 0.8) / 1.6 if k < 2 else (p[k] - 0.7) / 1.8

                        m.face(
                            pts,
                            PREFIX + "foliage_field",
                            [(coord(p, axes[0]), coord(p, axes[1])) for p in pts],
                        )
                    if side == -1:
                        for j in range(1, len(pts) - 1):
                            rear.append([pts[0], pts[j], pts[j + 1]])
    rng = random.Random(46)
    for j in range(150):
        poly = rng.choice(rear)
        weights = [rng.random(), rng.random()]
        weights.sort()
        weights = [weights[0], weights[1] - weights[0], 1 - weights[1]]
        center = tuple(sum(w * p[k] for w, p in zip(weights, poly)) for k in range(3))
        av = [poly[1][k] - poly[0][k] for k in range(3)]
        bv = [poly[2][k] - poly[0][k] for k in range(3)]
        axis = [
            av[(k + 1) % 3] * bv[(k + 2) % 3] - av[(k + 2) % 3] * bv[(k + 1) % 3]
            for k in range(3)
        ]
        ln = math.sqrt(sum(q * q for q in axis))
        axis = [q / ln for q in axis]
        ref = (0, 0, 1) if abs(axis[2]) < 0.8 else (1, 0, 0)
        a = [
            axis[(k + 1) % 3] * ref[(k + 2) % 3] - axis[(k + 2) % 3] * ref[(k + 1) % 3]
            for k in range(3)
        ]
        ln = math.sqrt(sum(q * q for q in a))
        a = [q / ln for q in a]
        b = [
            axis[(k + 1) % 3] * a[(k + 2) % 3] - axis[(k + 2) % 3] * a[(k + 1) % 3]
            for k in range(3)
        ]
        radius = rng.uniform(0.045, 0.075)

        def valid(radius):
            for i in range(12):
                p = tuple(
                    center[k]
                    + radius
                    * (
                        a[k] * math.cos(i * math.tau / 12)
                        + 0.65 * b[k] * math.sin(i * math.tau / 12)
                    )
                    for k in range(3)
                )
                u = 64 + 64 * (p[0] - p[1])
                v = 224 + 32 * (p[0] + p[1]) - K * p[2]
                if alpha(u, v) < 0.8:
                    return False
            return True

        while radius > 0.012 and not valid(radius):
            radius *= 0.75
        boundary = [
            tuple(
                center[k]
                + radius
                * (
                    a[k] * math.cos(i * math.tau / 6)
                    + 0.65 * b[k] * math.sin(i * math.tau / 6)
                )
                for k in range(3)
            )
            for i in range(6)
        ]
        top = tuple(center[k] + axis[k] * 0.012 for k in range(3))
        bottom = tuple(center[k] - axis[k] * 0.012 for k in range(3))
        for i in range(6):
            h = (i + 1) % 6
            part(m, [boundary[i], boundary[h], top], "leaf" + str(j % 16))
            part(m, [boundary[h], boundary[i], bottom], "leaf" + str(j % 16))
    return cache


def clean_foliage_patch(source, box):
    patch = source.crop(box).convert("RGBA")
    w, h = patch.size
    seeds = [
        (x, y, patch.getpixel((x, y))[:3] + (255,))
        for y in range(h)
        for x in range(w)
        if patch.getpixel((x, y))[3] > 200
    ]
    if not seeds:
        raise ValueError("Missing opaque foliage finish samples")
    for y in range(h):
        for x in range(w):
            c = patch.getpixel((x, y))
            if c[3] <= 200:
                _, _, c = min(seeds, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
            patch.putpixel((x, y), c[:3] + (255,))
    return patch


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(image, (values[4], values[5]))
    if PREFIX + "foliage" not in images:
        # Keep physical surface colors; transparent RGB never becomes paint.
        colors = {}
        for key, box, default in [
            ("pot", (51, 198, 81, 224), (95, 99, 97)),
            ("soil", (55, 192, 77, 198), (81, 49, 24)),
            ("bark", (60, 150, 70, 184), (126, 117, 81)),
        ]:
            cs = [
                source.getpixel((x, y))[:3]
                for y in range(box[1], box[3])
                for x in range(box[0], box[2])
                if source.getpixel((x, y))[3] > 220
            ]
            colors[key] = (
                tuple(sorted(c[i] for c in cs)[len(cs) // 2] for i in range(3))
                if cs
                else default
            )
            images[PREFIX + key + "_plain"] = Image.new(
                "RGBA", (8, 8), colors[key] + (255,)
            )
        for key in ["foliage", "pot", "bark"]:
            out = source.copy()
            fallback = colors.get(key, (100, 104, 72))
            for y in range(256):
                for x in range(128):
                    c = source.getpixel((x, y))
                    valid = c[3] > 200 and (
                        y < 149
                        if key == "foliage"
                        else y >= 196 if key == "pot" else 149 <= y < 189
                    )
                    if key == "pot" and 196 <= y <= 200 and 61 <= x <= 69:
                        valid = False
                    out.putpixel(
                        (x, y),
                        (
                            c[:3] + ((c[3],) if key == "foliage" else (255,))
                            if valid
                            else fallback + ((0,) if key == "foliage" else (255,))
                        ),
                    )
            images[PREFIX + key] = out
        soil = Image.new("RGBA", (128, 256), colors["soil"] + (255,))
        for v in range(188, 204):
            for u in range(51, 82):
                c = source.getpixel((u, v))
                if c[3] > 220 and c[0] > c[1] * 1.1 and c[1] > c[2] * 1.1:
                    soil.putpixel((u, v), c[:3] + (255,))
        images[PREFIX + "soil"] = soil
        field = Image.new("RGBA", (96, 96))
        patch = clean_foliage_patch(source, (48, 96, 80, 128))
        for fy in range(3):
            for fx in range(3):
                field.paste(patch, (fx * 32, fy * 32))
        images[PREFIX + "foliage_field"] = field
        spots = [
            (44, 100),
            (60, 95),
            (72, 96),
            (79, 115),
            (55, 124),
            (68, 131),
            (86, 109),
            (47, 116),
            (66, 82),
            (83, 96),
            (48, 137),
            (74, 122),
            (91, 114),
            (57, 104),
            (67, 115),
            (39, 110),
        ]
        for j, (u, v) in enumerate(spots):
            patch = clean_foliage_patch(source, (u - 2, v - 2, u + 2, v + 2))
            cs = list(patch.getdata())
            rgb = tuple(sum(c[k] for c in cs) // len(cs) for k in range(3))
            images[PREFIX + "leaf" + str(j)] = (
                Image.new("RGBA", (4, 4), rgb + (255,))
                if j == 0
                else patch.convert("RGB").convert("RGBA")
            )
    m = Mesh()
    pot(m)

    def branch(a, b, r):
        a = tuple(a)
        b = tuple(b)
        pa = xyz(a[0], a[1], a[2] + (0.00390625 * (a[1] - 110) if a[1] < 150 else 0))
        pb = xyz(b[0], b[1], b[2] + (0.00390625 * (b[1] - 110) if b[1] < 150 else 0))
        q = Mesh()
        q.segment(pa, pb, r, PREFIX + "bark", 8)
        for ps, mat, _ in q.faces:
            part(m, ps, "bark", True)

    # Each fork overlaps the main trunk and penetrates the physical crown.
    for a, b, r in [
        ((65, 199, 0.00), (65, 175, 0.00), 0.026),
        ((65, 175, 0.00), (64, 145, 0.00), 0.023),
        ((65, 177, 0.00), (70, 166, 0.01), 0.020),
        ((70, 166, 0.01), (71, 143, 0.01), 0.017),
        ((63, 165, 0.00), (59, 157, 0.00), 0.014),
        ((59, 157, 0.00), (59, 140, 0.00), 0.012),
    ]:
        branch(a, b, r)
    crown(m, source)
    m.segment(
        xyz(63, 137, 0.00390625 * (137 - 110)),
        (0.11077408902916872, 0.17535617542905169, 1.1039480294382809),
        0.003,
        PREFIX + "bark_plain",
        6,
    )
    tri = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            tri.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    tri.smooth({PREFIX + "leaf" + str(j) for j in range(16)})
    # Crease-aware smoothing avoids mixing opposite sides of sharp crown silhouette folds.
    face_vectors = {}
    adj = {}
    for i, (ps, key, uv) in enumerate(tri.faces):
        if key != PREFIX + "foliage_field":
            continue
        a = [ps[1][k] - ps[0][k] for k in range(3)]
        b = [ps[2][k] - ps[0][k] for k in range(3)]
        n = [
            a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
            for k in range(3)
        ]
        length = math.sqrt(sum(v * v for v in n))
        n = tuple(v / length for v in n)
        face_vectors[i] = n
        for p in ps:
            adj.setdefault(p, []).append(n)
    for i, n in face_vectors.items():
        normals = []
        for p in tri.faces[i][0]:
            nearby = [q for q in adj[p] if sum(a * b for a, b in zip(n, q)) > 0.5]
            total = [sum(q[k] for q in nearby) for k in range(3)]
            length = math.sqrt(sum(v * v for v in total))
            normals.append(tuple(v / length for v in total))
        tri.face_normals[i] = normals
    return (
        tri,
        "Source-shaped olive/tan dense finite foliage crown, forked trunk, gray folded/scalloped open planter with inset soil; inferred hidden crown depth, original sampled finishes.",
    )
