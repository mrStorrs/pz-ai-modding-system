"""Two independently grounded narrow art shipping cases measured from source corners."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAME = "shisan_rpd7_33"
K = 78.383666


def floor(u, v):
    a = (u - 64) / 64
    b = (v - 224) / 32
    return ((a + b) / 2, (b - a) / 2)


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def normal(ps):
    a, b, c = ps[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    d = math.sqrt(sum(x * x for x in n))
    return tuple(x / d for x in n)


def case(u, v, du, dv, height, depth, rear_case=False):
    origin = floor(u, v)
    end = floor(u + du, v + dv)
    dx = end[0] - origin[0]
    dy = end[1] - origin[1]
    width = math.hypot(dx, dy)
    ex = (dx / width, dy / width)
    ey = (-ex[1], ex[0])

    def world(p):
        x, y, z = p
        return (origin[0] + ex[0] * x + ey[0] * y, origin[1] + ex[1] * x + ey[1] * y, z)

    raw = Mesh()
    raw.box(0, width, -depth, -0.018, 0, height, "core")
    # The continuous annular rail has finite joined corners and a recessed board.
    outer = [(0, 0), (width, 0), (width, height), (0, height)]
    inner = [
        (0.075, 0.075),
        (width - 0.075, 0.075),
        (width - 0.075, height - 0.075),
        (0.075, height - 0.075),
    ]
    front = [(x, 0, z) for x, z in outer]
    rear = [(x, -0.026, z) for x, z in outer]
    inf = [(x, 0, z) for x, z in inner]
    inr = [(x, -0.026, z) for x, z in inner]
    for i in range(4):
        j = (i + 1) % 4
        for ps in (
            [front[i], front[j], inf[j], inf[i]],
            [rear[j], rear[i], inr[i], inr[j]],
            [front[j], front[i], rear[i], rear[j]],
            [inf[i], inf[j], inr[j], inr[i]],
        ):
            raw.face(list(reversed(ps)), "frame")
    raw.box(0.070, width - 0.070, -0.025, -0.012, 0.070, height - 0.070, "panel")
    # Two shallow lid cleats overlap the supporting timber lid.
    for x in ((0.07 if rear_case else 0.12), width - 0.22):
        raw.box(
            x,
            x + 0.10,
            -depth,
            0.004,
            height - 0.008,
            height + (0.050 if rear_case else 0.023),
            "cleat",
        )
    for z in (0.17, 0.45):
        raw.box(0, 0.032, -0.004, 0.020, z, z + 0.035, "observed_clip")
    out = Mesh()
    for ps, k, uv in raw.faces:
        out.face([world(p) for p in ps], k, uv)
    return out


def finish(out, ps, label, source, hidden, mask, images, index, is_rear):
    n = normal(ps)
    key = f"art_room_crate3_measured_{index}"
    if sum(n[i] * (0.6123724357, 0.6123724357, 0.5)[i] for i in range(3)) <= 0:
        if key not in images:
            w = max(
                8,
                math.ceil(
                    max(math.hypot(a[0] - b[0], a[1] - b[1]) for a in ps for b in ps)
                    * 64
                ),
            )
            h = max(8, math.ceil((max(p[2] for p in ps) - min(p[2] for p in ps)) * 78))
            tex = Image.new("RGBA", (w, h))
            for j in range(h):
                for i in range(w):
                    tex.putpixel(
                        (i, j), hidden.getpixel((i % hidden.width, j % hidden.height))
                    )
            images[key] = tex
        out.face(ps, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
        return
    pixels = [project(p) for p in ps]
    x0 = math.floor(min(p[0] for p in pixels)) - 1
    y0 = math.floor(min(p[1] for p in pixels)) - 1
    w = math.ceil(max(p[0] for p in pixels)) + 2 - x0
    h = math.ceil(max(p[1] for p in pixels)) + 2 - y0
    shade = 0.65 + 0.35 * max(0, sum(n[i] * (0.3, 0.4, 0.8660254)[i] for i in range(3)))
    if key not in images:
        tex = Image.new("RGBA", (w, h))
        for j in range(h):
            for i in range(w):
                x = x0 + i
                y = y0 + j
                inside = 0 <= x < 128 and 0 <= y < 256
                observed = inside and not (is_rear and mask.getpixel((x, y)))
                p = source.getpixel((x, y)) if observed else (0, 0, 0, 0)
                if p[3] < 96:
                    c = hidden.getpixel((i % hidden.width, j % hidden.height))[:3]
                    # The hidden patch is already intrinsic wood paint.
                    rgb = c
                else:
                    rgb = tuple(min(255, round(c / shade)) for c in p[:3])
                tex.putpixel((i, j), rgb + (255,))
        images[key] = tex
    out.face(
        ps,
        key,
        [((u - x0 - 0.5) / (w - 1), (v - y0 - 0.5) / (h - 1)) for u, v in pixels],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if props.get("CustomName") != "Crate3":
        raise ValueError("Wrong source art case")
    source = Image.new("RGBA", tuple(values[-2:]))
    source.alpha_composite(image, (values[4], values[5]))
    front = case(13, 203, 96, 33, 71 / K, 0.195)
    rear = case(7, 181, 102, 34, 71 / K, 0.195, True)
    # The front case occludes part of the rear case in the only source view.
    # Excluding that footprint prevents its UP stencil from ghosting onto the rear.
    mask = Image.new("1", (128, 256))
    draw = ImageDraw.Draw(mask)
    for ps, k, uv in front.faces:
        draw.polygon([project(p) for p in ps], fill=1)
    patch = source.crop((48, 180, 75, 208)).convert("RGBA")
    hidden = Image.new("RGBA", patch.size)
    valid = []
    for j in range(patch.height):
        for i in range(patch.width):
            r, g, b, a = patch.getpixel((i, j))
            if (
                a >= 200
                and 50 < r < 200
                and 20 < g < 120
                and b < 60
                and r > g * 1.35
                and g > b * 1.4
            ):
                valid.append((i, j, (r, g, b)))
    if not valid:
        raise ValueError("No clean original timber paint")
    for j in range(patch.height):
        for i in range(patch.width):
            c = min(valid, key=lambda p: (p[0] - i) ** 2 + (p[1] - j) ** 2)[2]
            hidden.putpixel(
                (i, j), tuple(min(255, round(v / 0.79)) for v in c) + (255,)
            )
    out = Mesh()
    index = 0
    for is_rear, m in ((True, rear), (False, front)):
        for ps, k, uv in m.faces:
            finish(out, ps, k, source, hidden, mask, images, index, is_rear)
            index += 1
    return (
        out,
        "two source-corner narrow art shipping cases with recessed original UP panel and separate finite floor supports",
    )
