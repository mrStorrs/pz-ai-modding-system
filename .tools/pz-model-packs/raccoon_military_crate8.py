"""Closed green plank ammunition crate with raised battens and recessed handles."""

from PIL import Image
from model_geometry import Mesh
from raccoon_cyber_crate5 import bevel_box
from raccoon_the_ring import fit_reference

PREFIX = "military_crate8_"
NAMES = {f"shisan_furniture_5_{i}" for i in range(24, 28)}


def assets(images, art):
    paint = PREFIX + "paint"
    top = PREFIX + "lid_finish"
    dark = PREFIX + "recess"
    edge = PREFIX + "handle_edge"
    if paint not in images:
        source = art["shisan_furniture_5_24"][1]
        patch = source.transform(
            (64, 32),
            Image.Transform.QUAD,
            (5, 25, 5, 39, 61, 67, 61, 53),
            Image.Resampling.BICUBIC,
        )
        if min(p[3] for p in patch.getdata()) < 245:
            raise ValueError("Paint sample crosses alpha margin")
        images[paint] = patch
        for y in range(patch.height):
            for x in range(patch.width):
                r, g, b, a = patch.getpixel((x, y))
                patch.putpixel(
                    (x, y),
                    (
                        min(255, round(r * 1.23)),
                        min(255, round(g * 1.23)),
                        min(255, round(b * 1.23)),
                        255,
                    ),
                )
        lid = source.transform(
            (96, 48),
            Image.Transform.QUAD,
            (32, 3, 4, 17, 67, 48, 95, 35),
            Image.Resampling.BICUBIC,
        )
        if min(p[3] for p in lid.getdata()) < 245:
            raise ValueError("Lid sample crosses alpha margin")
        lid.putalpha(255)
        images[top] = lid
        images[PREFIX + "batten"] = lid.crop((6, 5, 15, 40)).resize(
            (16, 32), Image.Resampling.BILINEAR
        )
        images[dark] = Image.new("RGBA", (8, 8), (24, 29, 15, 255))
        images[edge] = Image.new("RGBA", (8, 8), (70, 43, 25, 255))
    return paint, top, dark, edge


def box(m, x0, x1, y0, y1, z0, z1, key, rounded=False):
    start = len(m.faces)
    if rounded:
        bevel_box(m, x0, x1, y0, y1, z0, z1, 0.004, key)
    else:
        m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        normal = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        axis = max(range(3), key=lambda j: abs(normal[j]))
        u, v = (1, 2) if axis == 0 else (0, 2) if axis == 1 else (0, 1)
        lo = (x0, y0, z0)
        span = (x1 - x0, y1 - y0, z1 - z0)
        m.faces[i] = (
            ps,
            mat,
            [((p[u] - lo[u]) / span[u], 1 - (p[v] - lo[v]) / span[v]) for p in ps],
        )


def whole(images, art):
    paint, top, dark, edge = assets(images, art)
    m = Mesh()
    x0, x1 = -0.50, 0.53
    y0, y1 = -0.43, 0.09
    # Structural core seals the narrow plank seams without filling the handholds.
    box(m, x0 + 0.018, x1 - 0.018, y0 + 0.018, y1 - 0.018, 0.012, 0.299, paint)
    box(m, x0, x1, y0, y1, 0, 0.025, paint)
    step = (0.30 - 0.025) / 3
    gap = 0.004
    for j in range(3):
        lo = 0.025 + j * step
        hi = 0.025 + (j + 1) * step - gap
        for y in (y0, y1 - 0.018):
            box(m, x0 + 0.018, x1 - 0.018, y, y + 0.018, lo, hi, paint)
        for x, sign in ((x0, -1), (x1 - 0.018, 1)):
            if j < 2:
                box(m, x, x + 0.018, y0, y1, lo, hi, paint)
            else:
                a, b = -0.255, -0.085
                h0, h1 = 0.217, 0.270
                box(m, x, x + 0.018, y0, a, lo, hi, paint)
                box(m, x, x + 0.018, b, y1, lo, hi, paint)
                box(m, x, x + 0.018, a, b, lo, h0, paint)
                box(m, x, x + 0.018, a, b, h1, hi, paint)
                # A finite dark back sits inside the true rectangular panel opening.
                inner = x0 + 0.015 if sign < 0 else x1 - 0.017
                box(
                    m,
                    inner,
                    inner + 0.003,
                    a + 0.002,
                    b - 0.002,
                    h0 + 0.002,
                    h1 - 0.002,
                    dark,
                )
                outer = x0 - 0.002 if sign < 0 else x1 - 0.001
                for z in (h0 - 0.004, h1):
                    box(
                        m,
                        outer,
                        outer + 0.003,
                        a - 0.004,
                        b + 0.004,
                        z,
                        z + 0.004,
                        edge,
                    )
                for y in (a - 0.004, b):
                    box(m, outer, outer + 0.003, y, y + 0.004, h0, h1, edge)
    # Five longitudinal lid planks have real seams and map one source lid finish.
    depth = (y1 - y0) / 5
    for j in range(5):
        start = len(m.faces)
        box(
            m, x0, x1, y0 + j * depth, y0 + (j + 1) * depth - 0.004, 0.300, 0.326, paint
        )
        for i in range(start, len(m.faces)):
            ps, mat, uv = m.faces[i]
            if all(abs(z - 0.326) < 1e-8 for x, y, z in ps):
                m.faces[i] = (
                    ps,
                    top,
                    [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y, z in ps],
                )
    # Two actual cross-battens cover the corresponding source-painted battens.
    for x in (x0 + 0.065, x1 - 0.185):
        box(m, x, x + 0.12, y0, y1, 0.326, 0.352, PREFIX + "batten", True)
    # Source planks use coherent object-space paint/grain UVs.
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat != paint:
            continue
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        axis = max(range(3), key=lambda j: abs(n[j]))
        u, v = (1, 2) if axis == 0 else (0, 2) if axis == 1 else (0, 1)
        low = (x0, y0, 0)
        size = (x1 - x0, y1 - y0, 0.352)
        m.faces[i] = (
            ps,
            mat,
            [((p[u] - low[u]) / size[u], 1 - (p[v] - low[v]) / size[v]) for p in ps],
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Military Crate8 requires complete source_art")
    m = whole(images, source_art).transformed(
        {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    )
    return (
        fit_reference(m, values, image),
        "Closed low green wooden ammunition crate with plank seams, softly worn battens, original lid marking and recessed carry handles",
    )
