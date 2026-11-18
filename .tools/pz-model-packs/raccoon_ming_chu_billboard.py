"""Two-cell source-art wooden billboard with genuine uprights, braces and grounded rails."""

import math
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_metalfence_{i}" for i in (24, 25, 26, 27)}
P = "ming_chu_billboard_"
K = 78.383666
X0 = -0.4375
X1 = 1.421875
FRONT = -0.015625
PRINT = FRONT - 0.008
BACK = FRONT - 0.040
TOP = 150 / K
BOTTOM = 52 / K
POSTS = (-0.441, 1.419)
POST_Y = -0.0625
ROLES = {"S": [(24, 0, 0), (25, 1, 0)], "E": [(27, 0, 0), (26, 0, 1)]}


def transformed(p, f):
    x, y, z = p
    return (x, y, z) if f == "S" else (y, 1 - x, z)


def project(p, f):
    x, y, z = transformed(p, f)
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def source_canvas(art, f):
    can = Image.new("RGBA", (320, 320))
    for i, gx, gy in ROLES[f]:
        values, im = art[f"shisan_metalfence_{i}"]
        can.alpha_composite(
            im, (values[4] + 64 * (gx - gy) + 80, values[5] + 32 * (gx + gy))
        )
    return can


def rectified(images, key, art, f, yplane):
    if key in images:
        return
    can = source_canvas(art, f)
    tex = Image.new("RGBA", (120, 99))
    seeds = []
    missing = []
    for y in range(99):
        z = TOP + (BOTTOM - TOP) * y / 98
        for x in range(120):
            xx = X0 + (X1 - X0) * x / 119
            u, v = project((xx, yplane, z), f)
            u += 80
            px = max(0, min(318, math.floor(u)))
            py = max(0, min(318, math.floor(v)))
            fx = u - px
            fy = v - py
            samples = [
                (
                    can.getpixel((px + dx, py + dy)),
                    (fx if dx else 1 - fx) * (fy if dy else 1 - fy),
                )
                for dy in (0, 1)
                for dx in (0, 1)
            ]
            alpha = sum(rgb[3] * weight for rgb, weight in samples)
            if alpha > 140:
                rgb = tuple(
                    round(
                        sum(pixel[k] * pixel[3] * weight for pixel, weight in samples)
                        / alpha
                    )
                    for k in range(3)
                ) + (255,)
                seeds.append((x, y, rgb))
                tex.putpixel((x, y), rgb)
            else:
                missing.append((x, y))
    if not seeds:
        raise ValueError("No original billboard face pixels")
    for x, y in missing:
        tex.putpixel(
            (x, y), min(seeds, key=lambda p: (x - p[0]) ** 2 + (y - p[1]) ** 2)[2]
        )
    images[key] = tex


def front_uv(points):
    return [((x - X0) / (X1 - X0), (TOP - z) / (TOP - BOTTOM)) for x, y, z in points]


def normal(points):
    a, b, c = points[:3]
    u = [b[j] - a[j] for j in range(3)]
    v = [c[j] - a[j] for j in range(3)]
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def frame():
    outer = [(X0, BOTTOM), (X1, BOTTOM), (X1, TOP), (X0, TOP)]
    inner = [
        (X0 + 0.045, BOTTOM + 0.037),
        (X1 - 0.045, BOTTOM + 0.037),
        (X1 - 0.045, TOP - 0.037),
        (X0 + 0.045, TOP - 0.037),
    ]
    m = Mesh()

    def p(q, y):
        return (q[0], y, q[1])

    fy = FRONT
    by = PRINT - 0.004
    for i in range(4):
        j = (i + 1) % 4
        front = [p(outer[i], fy), p(inner[i], fy), p(inner[j], fy), p(outer[j], fy)]
        m.face(front, P + "frame_front")
        m.face(
            [p(outer[j], by), p(inner[j], by), p(inner[i], by), p(outer[i], by)],
            P + "frame_back",
        )
        m.face(
            [p(outer[i], fy), p(outer[j], fy), p(outer[j], by), p(outer[i], by)],
            P + "frame_edge",
        )
        m.face(
            [p(inner[j], fy), p(inner[i], fy), p(inner[i], by), p(inner[j], by)],
            P + "frame_edge",
        )
    return m


def brace(a, b):
    axis = [b[j] - a[j] for j in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    u = (1, 0, 0)
    v = (0, axis[2], -axis[1])
    rings = []
    for p in (a, b):
        rings.append(
            [
                tuple(p[k] + sx * 0.018 * u[k] + sy * 0.0225 * v[k] for k in range(3))
                for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]
        )
    m = Mesh()
    m.face(rings[0][::-1], P + "support")
    m.face(rings[1], P + "support")
    for i in range(4):
        j = (i + 1) % 4
        m.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], P + "support")
    return m


def supports():
    parts = []
    for x in POSTS:
        post = Mesh()
        post.box(
            x - 0.025,
            x + 0.025,
            POST_Y - 0.025,
            POST_Y + 0.025,
            0.020,
            TOP - 0.040,
            P + "support",
        )
        parts.append(post)
        rail = Mesh()
        rail.box(x - 0.023, x + 0.023, -0.44, 0.40, 0, 0.027, P + "support")
        parts.append(rail)
        parts.append(brace((x, -0.070, BOTTOM + 0.015), (x, -0.370, 0.027)))
    return parts


def part_mask(mesh, f):
    mask = Image.new("1", (320, 320))
    d = ImageDraw.Draw(mask)
    for ps, k, u in mesh.faces:
        d.polygon([(x + 80, y) for x, y in (project(p, f) for p in ps)], fill=1)
    return mask


def below_board(u, v, f):
    x = FRONT + (u - 64) / 64 if f == "S" else u / 64 - FRONT
    bottom = project((x, FRONT, BOTTOM), f)[1]
    return v > bottom + 3


def support_finish(images, key, art, m, f):
    q = [project(p, f) for ps, k, u in m.faces for p in ps]
    x0 = math.floor(min(x for x, y in q))
    y0 = math.floor(min(y for x, y in q))
    w = max(1, math.ceil(max(x for x, y in q)) - x0)
    h = max(1, math.ceil(max(y for x, y in q)) - y0)
    rect = x0, y0, w, h
    if key in images:
        return rect
    can = source_canvas(art, f)
    foot = part_mask(m, f)
    tex = can.crop((x0 + 80, y0, x0 + 80 + w, y0 + h))
    seeds = []
    missing = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = tex.getpixel((x, y))
            valid = (
                a > 70
                and foot.getpixel((x + x0 + 80, y + y0))
                and below_board(x + x0, y + y0, f)
                and r > g * 1.05
                and g > b * 1.05
                and r > 18
            )
            if valid:
                seeds.append((x, y, (r, g, b, 255)))
            else:
                missing.append((x, y))
    if not seeds:
        raise ValueError("No own original support finish " + key)
    for x, y in missing:
        tex.putpixel(
            (x, y), min(seeds, key=lambda p: (x - p[0]) ** 2 + (y - p[1]) ** 2)[2]
        )
    tex.putalpha(255)
    images[key] = tex
    return rect


def wood_palette(images, art, f):
    key = P + "edge_" + f
    if key in images:
        return
    tex = images[P + "frame_art_" + f]
    colors = []
    for y in range(tex.height):
        for x in range(tex.width):
            if x > 2 and x < tex.width - 3 and y > 2 and y < tex.height - 3:
                continue
            r, g, b, a = tex.getpixel((x, y))
            if r >= g * 0.9 and g >= b * 0.85 and b > r * 0.25 and max(r, g, b) > 30:
                colors.append((x, y, (r, g, b, 255)))
    if not colors:
        raise ValueError("No original timber frame colors")
    out = Image.new("RGBA", (8, 64))
    for y in range(64):
        target = y * (tex.height - 1) / 63
        near = sorted(colors, key=lambda p: abs(p[1] - target))[:24]
        rgb = tuple(round(sum(p[2][k] for p in near) / len(near)) for k in range(3))
        for x in range(8):
            out.putpixel((x, y), rgb + (255,))
    images[key] = out.filter(ImageFilter.GaussianBlur(1))
    back = images[key].copy()
    for y in range(64):
        for x in range(8):
            r, g, b, a = back.getpixel((x, y))
            back.putpixel(
                (x, y), (round(r * 0.72), round(g * 0.72), round(b * 0.72), 255)
            )
    images[P + "back_" + f] = back


def whole(f, art, images):
    for sf in ("S", "E"):
        rectified(images, P + "print_" + sf, art, sf, PRINT)
        rectified(images, P + "frame_art_" + sf, art, sf, FRONT)
        wood_palette(images, art, sf)
    m = Mesh()
    core = Mesh()
    core.box(
        X0 + 0.010, X1 - 0.010, BACK, PRINT, BOTTOM + 0.010, TOP - 0.010, P + "panel"
    )
    for ps, k, u in core.faces:
        n = normal(ps)
        if all(abs(p[1] - PRINT) < 1e-9 for p in ps):
            key = P + "print_" + f
        else:
            key = (
                P
                + ("back_" if n[1] < 0 else "edge_")
                + ("S" if n[0] > 0 else "E" if n[0] < 0 else f)
            )
        m.face(ps, key, front_uv(ps))
    for ps, k, u in frame().faces:
        n = normal(ps)
        sf = "S" if n[0] > 0 else "E" if n[0] < 0 else f
        key = P + "frame_art_" + f if k == P + "frame_front" else P + "edge_" + sf
        m.face(ps, key, front_uv(ps))
    for i, part in enumerate(supports()):
        rects = {
            sf: support_finish(images, P + "support" + str(i) + "_" + sf, art, part, sf)
            for sf in ("S", "E")
        }
        for ps, k, u in part.faces:
            n = normal(ps)
            sf = "S" if n[0] > 0 else "E" if n[0] < 0 else f
            key = P + "support" + str(i) + "_" + sf
            x, y, w, h = rects[sf]
            m.face(
                ps,
                key,
                [((a - x) / w, (b - y) / h) for a, b in (project(p, sf) for p in ps)],
            )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All original billboard sections/facings are required")
    f = props["Facing"]
    m = whole(f, source_art, images)
    if f == "E":
        m = m.transformed(270, dy=1)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    local = m.transformed(dx=-gx, dy=-gy)
    cells = [(0, 0), (1, 0)] if f == "S" else [(0, 0), (0, 1)]
    part = partition(local, dict(props, _GridCells=cells))
    return (
        part,
        "Exclusive two-cell original Ming Chu artwork billboard, finite raised timber frame/panel and two braced uprights on grounded rails",
    )
