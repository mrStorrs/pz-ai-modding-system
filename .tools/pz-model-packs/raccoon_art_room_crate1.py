"""Source-corner shipping crates with original all-around timber finishes."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = tuple(f"shisan_rpd7_{i}" for i in range(28, 32))
POSES = {
    NAMES[0]: (0, 88, 241),
    NAMES[1]: (-90, 38, 241),
    NAMES[2]: (180, 60, 254),
    NAMES[3]: (90, 64, 254),
}
K = 78.383666


def transform(p, name):
    angle, u, v = POSES[name]
    a = math.radians(angle)
    c = round(math.cos(a))
    s = round(math.sin(a))
    a0 = (u - 64) / 64
    b0 = (v - 224) / 32
    xmax = (a0 + b0) / 2
    ymax = (b0 - a0) / 2
    hx, hy = (0.453125, 0.2734375) if angle in (0, 180) else (0.2734375, 0.453125)
    x, y, z = p
    return (c * x - s * y + xmax - hx, s * x + c * y + ymax - hy, z * 0.965)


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


def finish(mesh, ps, name, images, art, index):
    current = [transform(p, name) for p in ps]
    # Use the opposite original facing for a genuinely observed hidden panel.
    order = (name,) + tuple(n for n in NAMES if n != name)
    selected = next(
        (
            n
            for n in order
            if sum(
                normal([transform(p, n) for p in ps])[i]
                * (0.6123724357, 0.6123724357, 0.5)[i]
                for i in range(3)
            )
            > 0
        ),
        None,
    )
    key = f"art_crate1_measured_{name}_{index}"
    if selected is None:
        if key not in images:
            images[key] = Image.new("RGBA", (4, 4), (77, 54, 31, 255))
        mesh.face(current, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
        return
    pixels = [project(transform(p, selected)) for p in ps]
    x0 = math.floor(min(p[0] for p in pixels)) - 1
    y0 = math.floor(min(p[1] for p in pixels)) - 1
    w = math.ceil(max(p[0] for p in pixels)) + 2 - x0
    h = math.ceil(max(p[1] for p in pixels)) + 2 - y0
    if key not in images:
        v, im = art[selected]
        source = Image.new("RGBA", tuple(v[-2:]))
        source.alpha_composite(im, (v[4], v[5]))
        observed_n = normal([transform(p, selected) for p in ps])
        shade = 0.65 + 0.35 * max(
            0, sum(observed_n[i] * (0.3, 0.4, 0.8660254)[i] for i in range(3))
        )
        tex = Image.new("RGBA", (w, h))
        for j in range(h):
            for i in range(w):
                x = x0 + i
                y = y0 + j
                p = (
                    source.getpixel((x, y))
                    if 0 <= x < 128 and 0 <= y < 256
                    else (115, 83, 46, 0)
                )
                rgb = p[:3] if p[3] >= 96 else (115, 83, 46)
                tex.putpixel(
                    (i, j), tuple(min(255, round(c / shade)) for c in rgb) + (255,)
                )
        images[key] = tex
    mesh.face(
        current,
        key,
        [((u - x0 - 0.5) / (w - 1), (v - y0 - 0.5) / (h - 1)) for u, v in pixels],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All original crate facings required")
    if props.get("CustomName") != "Crate1":
        raise ValueError("Wrong source crate")
    raw = Mesh()
    # The original three floor corners recover a .90625 by .546875 case.
    raw.box(-0.445, 0.445, -0.265, 0.265, 0, 0.535, "body")
    raw.box(-0.453125, 0.453125, -0.2734375, 0.2734375, 0.525, 0.585, "lid")
    # Joined shallow runners and corner protectors retain the original relief.
    for y in (-0.266, 0.266):
        for z in (0.065, 0.29):
            raw.box(-0.447, 0.447, y - 0.010, y + 0.010, z, z + 0.028, "runner")
    for x in (-0.446, 0.446):
        for z in (0.065, 0.29):
            raw.box(x - 0.010, x + 0.010, -0.267, 0.267, z, z + 0.028, "end_runner")
    for x in (-0.428, 0.428):
        for y in (-0.253, 0.253):
            raw.box(x - 0.019, x + 0.019, y - 0.019, y + 0.019, 0.018, 0.539, "corner")
    # Narrow raised lid braces follow the source timber rather than extra iron.
    for x in (-0.30, 0, 0.30):
        raw.box(x - 0.013, x + 0.013, -0.270, 0.270, 0.583, 0.594, "lid_brace")
    mesh = Mesh()
    for i, (ps, _key, _uv) in enumerate(raw.faces):
        finish(mesh, ps, name, images, source_art, i)
    return (
        mesh,
        "measured solid timber crate with observed four-facing finishes and joined board relief",
    )
