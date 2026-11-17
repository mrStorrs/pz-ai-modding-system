"""Printed cement sacks with true rounded volumes on an open blue timber pallet."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from raccoon_the_ring import fit_reference
from mesh_clip import partition

NAMES = {"shisan_furniture_5_" + str(i) for i in range(108, 112)}
PREFIX = "industrial_cement_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def plank(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, k, _ = m.faces[i]
        spans = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        axes = sorted(range(3), key=lambda j: spans[j], reverse=True)
        u, v = axes[:2]
        if key == PREFIX + "pallet_blue" and spans[2] > 1e-8:
            k = PREFIX + "pallet_edge"
        m.faces[i] = (
            ps,
            k,
            [
                (
                    (p[u] - min(q[u] for q in ps)) / spans[u],
                    (p[v] - min(q[v] for q in ps)) / spans[v],
                )
                for p in ps
            ],
        )


def rounded_ring(hx, hy, z):
    e = 0.040
    return [
        (-hx + e, -hy, z),
        (hx - e, -hy, z),
        (hx, -hy + e, z),
        (hx, hy - e, z),
        (hx - e, hy, z),
        (-hx + e, hy, z),
        (-hx, hy - e, z),
        (-hx, -hy + e, z),
    ]


def sack(key):
    m = Mesh()
    rows = [
        rounded_ring(hx, hy, z)
        for hx, hy, z in (
            (0.247, 0.140, 0),
            (0.280, 0.175, 0.041),
            (0.265, 0.162, 0.100),
            (0.243, 0.138, 0.125),
        )
    ]

    def uv(points):
        return [((x + 0.280) / 0.560, (y + 0.175) / 0.350) for x, y, z in points]

    m.face(rows[0][::-1], key, uv(rows[0][::-1]))
    m.face(rows[-1], key, uv(rows[-1]))
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            ps = [a[i], a[j], b[j], b[i]]
            m.face(ps, key, [((x + 0.280) / 0.560, 1 - z / 0.125) for x, y, z in ps])
    m.smooth({key})
    for i, (ps, material, coords) in enumerate(m.faces):
        if max(p[2] for p in ps) - min(p[2] for p in ps) < 0.02:
            continue
        cx = sum(x for x, y, z in ps) / len(ps)
        cy = sum(y for x, y, z in ps) / len(ps)
        if abs(cx) > 0.245:
            material = PREFIX + "paper_end"
            coords = [((y + 0.175) / 0.350, 1 - z / 0.125) for x, y, z in ps]
        else:
            material = PREFIX + ("paper_side_blue" if cy < 0 else "paper_side_cream")
            coords = [((x + 0.280) / 0.560, 1 - z / 0.125) for x, y, z in ps]
        m.faces[i] = (ps, material, coords)
    return m


def whole(images, source_art, image):
    paper = PREFIX + "paper_wrap"
    blue = PREFIX + "pallet_blue"
    if paper not in images:
        sample = (
            source_art["shisan_furniture_5_109"][1]
            if source_art and "shisan_furniture_5_109" in source_art
            else image
        )
        quad = [(61, 21), (33, 37), (60, 51), (89, 36)]
        wrap = sample.transform(
            (48, 32),
            Image.Transform.QUAD,
            tuple(v for p in quad for v in p),
            Image.Resampling.BICUBIC,
        ).convert("RGBA")
        if wrap.getchannel("A").getextrema()[0] < 240:
            raise ValueError("paper finish crossed source silhouette")
        wrap.putalpha(255)
        images[paper] = wrap
        blue_pixels = [
            wrap.getpixel((x, y))
            for y in range(2, 12)
            for x in range(8, 47)
            if wrap.getpixel((x, y))[2] > wrap.getpixel((x, y))[0] * 0.95
            and max(wrap.getpixel((x, y))[:3]) - min(wrap.getpixel((x, y))[:3]) < 35
        ]
        cream_pixels = [
            wrap.getpixel((x, y)) for y in range(15, 30) for x in range(38, 47)
        ]
        if len(blue_pixels) < 30:
            raise ValueError("Original blue sack field missing")
        median = lambda colors: tuple(
            sorted(q[j] for q in colors)[len(colors) // 2] for j in range(3)
        ) + (255,)
        blue_rgb = median(blue_pixels)
        cream_rgb = median(cream_pixels)
        side = Image.new("RGBA", (48, 12), cream_rgb)
        words = sample.transform(
            (36, 8),
            Image.Transform.QUAD,
            (35, 49, 35, 52, 57, 63, 57, 60),
            Image.Resampling.BICUBIC,
        )
        if words.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Sack side print crosses alpha")
        for y in range(8):
            for x in range(36):
                r, g, b, a = words.getpixel((x, y))
                if b > r * 0.90 and r < 175 and max(r, g, b) - min(r, g, b) < 80:
                    side.putpixel((x + 6, y + 2), (r, g, b, 255))
        images[PREFIX + "paper_side_cream"] = side
        images[PREFIX + "paper_side_blue"] = Image.new("RGBA", (8, 8), blue_rgb)
        end = Image.new("RGBA", (32, 12), cream_rgb)
        for x in range(11):
            for y in range(12):
                end.putpixel((x, y), blue_rgb)
        images[PREFIX + "paper_end"] = end
        paint = sample.crop((95, 52, 99, 55)).convert("RGBA")
        if paint.getchannel("A").getextrema()[0] < 240:
            raise ValueError("pallet finish crossed source silhouette")
        paint.putalpha(255)
        images[blue] = (
            ImageEnhance.Brightness(paint)
            .enhance(1.10)
            .resize((16, 8), Image.Resampling.BICUBIC)
        )
    if PREFIX + "pallet_edge" not in images:
        sample = source_art["shisan_furniture_5_109"][1]
        edge = sample.transform(
            (40, 6),
            Image.Transform.QUAD,
            (12, 62, 12, 65, 42, 80, 42, 77),
            Image.Resampling.BICUBIC,
        )
        if edge.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Pallet worn edge crosses alpha")
        edge.putalpha(255)
        images[PREFIX + "pallet_edge"] = ImageEnhance.Brightness(edge).enhance(1.18)
    wood = material(images, "pallet_endgrain", (91, 68, 38))
    m = Mesh()
    # Three bottom runners, nine blocks and crossbearers leave real fork gaps.
    for y in (-0.300, 0, 0.300):
        plank(m, -0.40, 1.36, y - 0.048, y + 0.048, 0, 0.023, blue)
    for x in (-0.30, 0.48, 1.26):
        for y in (-0.296, 0, 0.296):
            plank(m, x - 0.065, x + 0.065, y - 0.058, y + 0.058, 0.023, 0.092, wood)
        plank(m, x - 0.067, x + 0.067, -0.370, 0.370, 0.092, 0.108, blue)
    for y in (-0.279, -0.093, 0.093, 0.279):
        plank(m, -0.40, 1.36, y - 0.088, y + 0.088, 0.108, 0.132, blue)
    bag = sack(paper)
    # Visible top arrangement is six sacks; seams motivate three tight courses.
    for level in range(3):
        for col, x in enumerate((-0.105, 0.475, 1.055)):
            for row, y in enumerate((-0.184, 0.184)):
                turn = 180 if (level + col + row) % 2 else 0
                m.add(bag.transformed(turn, dx=x, dy=y, dz=0.132 + level * 0.118))
    m = m.transformed(dx=0.030, dy=-0.030)

    return m


def interpolate_normal(p, tri, normals):
    a, b, c = tri
    u = [b[j] - a[j] for j in range(3)]
    v = [c[j] - a[j] for j in range(3)]
    w = [p[j] - a[j] for j in range(3)]
    dot = lambda x, y: sum(a * b for a, b in zip(x, y))
    uu, uv, vv, wu, wv = dot(u, u), dot(u, v), dot(v, v), dot(w, u), dot(w, v)
    den = uu * vv - uv * uv
    t = (vv * wu - uv * wv) / den
    s = (uu * wv - uv * wu) / den
    weights = (1 - t - s, t, s)
    n = [sum(weights[i] * normals[i][j] for i in range(3)) for j in range(3)]
    length = math.sqrt(sum(q * q for q in n))
    return tuple(q / length for q in n)


def partition_normals(mesh, props):
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    out = Mesh()
    # Clip triangles so smooth normals interpolate over exactly the same facets.
    for index, (ps, key, uv) in enumerate(mesh.faces):
        source_normals = mesh.face_normals.get(index)
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            tri = [ps[k] for k in ids]
            tuv = [uv[k] for k in ids]
            piece = Mesh()
            piece.face(tri, key, tuv)
            clipped = partition(piece, props)
            for points, mat, coords in clipped.faces:
                ns = (
                    [
                        interpolate_normal(p, tri, [source_normals[k] for k in ids])
                        for p in points
                    ]
                    if source_normals
                    else None
                )
                out.face(points, mat, coords, ns)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = whole(images, source_art, image).transformed(
        0 if props["Facing"] == "S" else 90
    )
    facing = props["Facing"]
    canvas = Image.new("RGBA", (512, 512))
    for n in sorted(NAMES):
        idx = int(n.rsplit("_", 1)[1])
        if (idx < 110) != (facing == "S"):
            continue
        gx, gy = (idx - 108, 0) if facing == "S" else (0, 111 - idx)
        v, im = source_art[n]
        canvas.alpha_composite(
            im, (180 + 64 * (gx - gy) + v[4], 30 + 32 * (gx + gy) + v[5])
        )
    before = [p for ps, _, _ in m.faces for p in ps]
    original_normals = m.face_normals
    fitted = fit_reference(m, [0, 0, 512, 512, -180, -30, 512, 512], canvas)
    after = [p for ps, _, _ in fitted.faces for p in ps]
    scale = []
    for j in range(3):
        scale.append(
            (max(p[j] for p in after) - min(p[j] for p in after))
            / (max(p[j] for p in before) - min(p[j] for p in before))
        )
    for i, normals in original_normals.items():
        transformed = []
        for n in normals:
            q = [n[j] / scale[j] for j in range(3)]
            length = math.sqrt(sum(v * v for v in q))
            transformed.append(tuple(v / length for v in q))
        fitted.face_normals[i] = transformed
    m = fitted
    cells = [(0, 0), (1, 0)] if props["Facing"] == "S" else [(0, 0), (0, 1)]
    return (
        partition_normals(m, dict(props, _GridCells=cells)),
        "Printed pale-yellow and blue-grey cement sacks in three courses on a blue slatted timber pallet; source E90 assembly",
    )
