"""Measured vertical-board crate with continuous source metal band loops."""

import math
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd7_32"
K = 78.383666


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


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def finish(mesh, ps, source, images, index):
    n = normal(ps)
    key = f"art_room_crate2_measured_{index}"
    if n[2] < -0.5:
        if key not in images:
            images[key] = Image.new("RGBA", (4, 4), (76, 60, 39, 255))
        mesh.face(ps, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
        return
    # Only one source view exists; its unlabelled grain conservatively continues
    # onto inferred opposite faces, with physical lighting applied after export.
    observed = [
        ((-x if n[0] < -0.5 else x), (-y if n[1] < -0.5 else y), z) for x, y, z in ps
    ]
    observed_n = tuple(abs(c) for c in n)
    shade = 0.65 + 0.35 * max(
        0, sum(observed_n[i] * (0.3, 0.4, 0.8660254)[i] for i in range(3))
    )
    pixels = [project(p) for p in observed]
    x0 = math.floor(min(p[0] for p in pixels)) - 1
    y0 = math.floor(min(p[1] for p in pixels)) - 1
    w = math.ceil(max(p[0] for p in pixels)) + 2 - x0
    h = math.ceil(max(p[1] for p in pixels)) + 2 - y0
    if key not in images:
        tex = Image.new("RGBA", (w, h))
        for j in range(h):
            for i in range(w):
                x = x0 + i
                y = y0 + j
                p = (
                    source.getpixel((x, y))
                    if 0 <= x < 128 and 0 <= y < 256
                    else (113, 88, 53, 0)
                )
                rgb = p[:3] if p[3] >= 96 else (113, 88, 53)
                tex.putpixel(
                    (i, j), tuple(min(255, round(c / shade)) for c in rgb) + (255,)
                )
        images[key] = tex
    mesh.face(
        ps,
        key,
        [((u - x0 - 0.5) / (w - 1), (v - y0 - 0.5) / (h - 1)) for u, v in pixels],
    )


def ring(mesh, z0, z1):
    a = 0.267
    b = 0.242
    outer = [(-a, -a), (a, -a), (a, a), (-a, a)]
    inner = [(-b, -b), (b, -b), (b, b), (-b, b)]
    lo = [(x, y, z0) for x, y in outer]
    hi = [(x, y, z1) for x, y in outer]
    il = [(x, y, z0) for x, y in inner]
    ih = [(x, y, z1) for x, y in inner]
    for i in range(4):
        j = (i + 1) % 4
        for ps in (
            [lo[i], lo[j], hi[j], hi[i]],
            [il[i], ih[i], ih[j], il[j]],
            [hi[i], hi[j], ih[j], ih[i]],
            [lo[j], lo[i], il[i], il[j]],
        ):
            mesh.face(ps, "strap")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if props.get("CustomName") != "Crate2":
        raise ValueError("Wrong crate source metadata")
    source = Image.new("RGBA", tuple(values[-2:]))
    source.alpha_composite(image, (values[4], values[5]))
    raw = Mesh()
    raw.box(-0.244, 0.244, -0.244, 0.244, 0, 0.69, "core")
    # Vertical plank relief penetrates the core and reaches the solid lid.
    count = 7
    for i in range(count):
        a = -0.25 + i * 0.5 / count
        b = -0.25 + (i + 1) * 0.5 / count - 0.002
        for y in (-0.245, 0.245):
            raw.box(a, b, y - 0.006, y + 0.006, 0.004, 0.689, "plank")
        for x in (-0.245, 0.245):
            raw.box(x - 0.006, x + 0.006, a, b, 0.004, 0.689, "plank")
    raw.box(-0.25, 0.25, -0.25, 0.25, 0.683, 0.70, "lid")
    ring(raw, 0.115, 0.138)
    ring(raw, 0.570, 0.593)
    mesh = Mesh()
    for i, (ps, _k, _uv) in enumerate(raw.faces):
        finish(mesh, ps, source, images, i)
    return (
        mesh,
        "source measured vertical-board crate, solid lid and two continuous reinforcing band loops",
    )
