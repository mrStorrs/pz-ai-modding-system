"""Three stacked source-corner cases with continuous recessed timber shells."""

import math
from statistics import median
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAME = "shisan_rpd7_34"
K = 78.383666


def floor(u, v, z=0):
    a = (u - 64) / 64
    b = (v + K * z - 224) / 32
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


def case(u, v, du, dv, z0, height, depth):
    origin = floor(u, v, z0)
    end = floor(u + du, v + dv, z0)
    dx = end[0] - origin[0]
    dy = end[1] - origin[1]
    width = math.hypot(dx, dy)
    ex = (dx / width, dy / width)
    ey = (-ex[1], ex[0])

    def world(p):
        x, y, z = p
        return (origin[0] + ex[0] * x + ey[0] * y, origin[1] + ex[1] * x + ey[1] * y, z)

    box = Mesh()
    box.box(0, width, -depth, 0, z0, z0 + height, "outer")
    shell = Mesh()
    for ps, k, uv in box.faces:
        n = normal(ps)
        if n[2] < -0.5:
            shell.face(ps, k, uv)
            continue
        center = tuple(sum(p[a] for p in ps) / 4 for a in range(3))
        inner = []
        for p in ps:
            q = []
            for a in range(3):
                delta = p[a] - center[a]
                q.append(
                    p[a]
                    if abs(delta) < 1e-8
                    else p[a] - math.copysign(min(0.065, abs(delta) * 0.35), delta)
                )
            inner.append(tuple(q))
        recess = [tuple(p[a] - 0.014 * n[a] for a in range(3)) for p in inner]
        for i in range(4):
            j = (i + 1) % 4
            shell.face([ps[i], ps[j], inner[j], inner[i]], "frame")
            shell.face([inner[i], inner[j], recess[j], recess[i]], "reveal")
        shell.face(recess, "panel")
    # The side walls have an observed central rail, supported through the inset.
    if height > 0.4:
        for x in (0, width):
            a, b = (x + 0.001, x + 0.020) if x == 0 else (x - 0.020, x - 0.001)
            shell.box(
                a,
                b,
                -depth + 0.060,
                -0.060,
                z0 + height * 0.49,
                z0 + height * 0.49 + 0.040,
                "end_beam",
            )
    out = Mesh()
    for ps, k, uv in shell.faces:
        out.face([world(p) for p in ps], k, uv)
    return out


def finish(out, ps, label, source, paints, mask, images, index):
    paint = paints["panel" if label in ("panel", "outer") else "frame"]
    n = normal(ps)
    key = f"art_room_crate4_measured_{index}"
    observed = sum(n[i] * (0.6123724357, 0.6123724357, 0.5)[i] for i in range(3)) > 0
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
                ok = (
                    observed
                    and 0 <= x < 128
                    and 0 <= y < 256
                    and not mask.getpixel((x, y))
                )
                p = source.getpixel((x, y)) if ok else (0, 0, 0, 0)
                if p[3] >= 96:
                    rgb = tuple(min(255, round(c / shade)) for c in p[:3])
                else:
                    rgb = paint.getpixel((x % paint.width, y % paint.height))[:3]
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
    if props.get("CustomName") != "Crate4":
        raise ValueError("Wrong stacked crate source")
    source = Image.new("RGBA", tuple(values[-2:]))
    source.alpha_composite(image, (values[4], values[5]))
    low = 55 / K
    mid = 49 / K
    cases = [
        case(11, 214, 41, 31, 0, low, 0.57),
        case(11, 159, 47, 31, low, mid, 0.60),
        case(11, 109, 20, 27, low + mid, 15 / K, 0.61),
    ]
    patch = source.crop((18, 134, 34, 157))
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
        raise ValueError("No unlabelled source timber field")
    median_wood = tuple(median([p[2][k] for p in valid]) for k in range(3))
    paint = Image.new("RGBA", patch.size)
    for j in range(patch.height):
        for i in range(patch.width):
            rgb = min(valid, key=lambda p: (p[0] - i) ** 2 + (p[1] - j) ** 2)[2]
            paint.putpixel(
                (i, j),
                tuple(
                    min(
                        255,
                        round(
                            (median_wood[k] + 0.40 * (rgb[k] - median_wood[k])) / 0.79
                        ),
                    )
                    for k in range(3)
                )
                + (255,),
            )
    bright = [
        (r, g, b)
        for r, g, b, a in source.getdata()
        if a >= 220
        and 150 < r < 235
        and 70 < g < 155
        and 15 < b < 90
        and r > g * 1.25
        and g > b * 1.5
    ]
    if not bright:
        raise ValueError("No observed outer timber paint")
    frame_rgb = tuple(median([p[k] for p in bright]) for k in range(3))
    frame_paint = Image.new("RGBA", paint.size)
    for j in range(paint.height):
        for i in range(paint.width):
            grain = paint.getpixel((i, j))[:3]
            frame_paint.putpixel(
                (i, j),
                tuple(
                    min(
                        255,
                        round(
                            frame_rgb[k] / 0.79
                            + 1.0 * (grain[k] - median_wood[k] / 0.79)
                        ),
                    )
                    for k in range(3)
                )
                + (255,),
            )
    paints = {"panel": paint, "frame": frame_paint}
    out = Mesh()
    index = 0
    for ci, m in enumerate(cases):
        mask = Image.new("1", (128, 256))
        draw = ImageDraw.Draw(mask)
        for higher in cases[ci + 1 :]:
            for ps, k, uv in higher.faces:
                draw.polygon([project(p) for p in ps], fill=1)
        for ps, k, uv in m.faces:
            finish(out, ps, k, source, paints, mask, images, index)
            index += 1
    return (
        out,
        "three source-corner stacked timber cases with continuous recessed shells, side rails and conservative own-source hidden wood",
    )
