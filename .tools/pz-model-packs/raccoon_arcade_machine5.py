"""Two-controller themed shooting arcade with preserved game/base graphics and robot crest."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_bar_stool import metal_finish
from raccoon_the_ring import fit_reference

NAMES = {"shisan_furniture_5_78", "shisan_furniture_5_79"}


def mat(images, name, rgb):
    key = "arcade_machine5_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        p, k, u = m.faces[i]
        m.faces[i] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def rect(c, w, h, pts):
    tl, tr, br, bl = pts
    p = Image.new("RGBA", (w, h))
    for j in range(h):
        v = j / (h - 1)
        for i in range(w):
            u = i / (w - 1)
            x = (1 - v) * (tl[0] * (1 - u) + tr[0] * u) + v * (
                bl[0] * (1 - u) + br[0] * u
            )
            y = (1 - v) * (tl[1] * (1 - u) + tr[1] * u) + v * (
                bl[1] * (1 - u) + br[1] * u
            )
            q = c.getpixel((round(x), round(y)))
            if q[3] < 240:
                raise ValueError(
                    f"Arcade print crop crosses source silhouette at {x},{y}: {q}, quad{pts}"
                )
            p.putpixel((i, j), q[:3] + (255,))
    return p


def textures(images, art):
    if "arcade_machine5_screen" in images:
        return
    canvases = {}
    for n in (78, 79):
        vals, pixels = art[f"shisan_furniture_5_{n}"]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(pixels, (vals[4], vals[5]))
        canvases[n] = c
    c = canvases[78]
    for key, w, h, pts in (
        ("screen", 48, 28, ((71, 115), (108, 133), (108, 152), (69, 133))),
        ("marquee", 48, 12, ((70, 98), (108, 117), (107, 124), (71, 106))),
        ("front_art", 48, 32, ((25, 198), (62, 216), (62, 237), (25, 220))),
        ("right_art", 40, 24, ((102, 197), (68, 215), (67, 230), (102, 211))),
    ):
        images["arcade_machine5_" + key] = rect(c, w, h, pts)
    images["arcade_machine5_left_art"] = rect(
        canvases[79], 40, 24, ((26, 197), (60, 215), (61, 230), (26, 211))
    )
    skull = Image.new("RGBA", (21, 24), c.getpixel((94, 79))[:3] + (255,))
    for y in range(24):
        for x in range(21):
            color = c.getpixel((86 + x, 71 + y))
            if color[3] >= 240:
                skull.putpixel((x, y), color[:3] + (255,))
    images["arcade_machine5_skull_front"] = skull
    options = []
    for y in range(173, 188):
        for x in range(27, 75):
            p = c.crop((x, y, x + 3, y + 3))
            ps = list(p.getdata())
            if min(q[3] for q in ps) > 240 and all(
                65 < sum(q[:3]) / 3 < 200 and max(q[:3]) - min(q[:3]) < 34 for q in ps
            ):
                mean = sum(sum(q[:3]) for q in ps) / 27
                var = sum((sum(q[:3]) / 3 - mean) ** 2 for q in ps)
                options.append((var, x, y))
    if not options:
        raise ValueError("No clean opaque arcade gun-metal sample")
    _, x, y = min(options)
    p = c.crop((x, y, x + 3, y + 3)).resize((32, 32), Image.Resampling.BICUBIC)
    p.putalpha(255)
    images["arcade_machine5_source_metal"] = p


def chamfer(m, x0, x1, y0, y1, z0, z1, cut, key):
    r = [
        (x0 + cut, y0),
        (x1 - cut, y0),
        (x1, y0 + cut),
        (x1, y1 - cut),
        (x1 - cut, y1),
        (x0 + cut, y1),
        (x0, y1 - cut),
        (x0, y0 + cut),
    ]
    m.face([(x, y, z0) for x, y in r[::-1]], key)
    m.face([(x, y, z1) for x, y in r], key)
    for i, (x, y) in enumerate(r):
        a, b = r[(i + 1) % len(r)]
        m.face(
            [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def face_art(m, ps, key):
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    if max(p[1] for p in ps) - min(p[1] for p in ps) < 1e-9:
        ps = ps[::-1]
        uv = uv[::-1]
    m.face(ps, "arcade_machine5_" + key, uv)


def gun_shell(m, x, key):
    rows = []
    for y, width, bottom, top in (
        (-0.105, 0.105, 0.61, 0.84),
        (-0.055, 0.135, 0.60, 0.865),
        (0.115, 0.134, 0.59, 0.80),
        (0.32, 0.115, 0.58, 0.72),
        (0.405, 0.082, 0.59, 0.675),
    ):
        cut = 0.025
        rows.append(
            [
                (x - width + cut, y, bottom),
                (x + width - cut, y, bottom),
                (x + width, y, bottom + cut),
                (x + width, y, top - cut),
                (x + width - cut, y, top),
                (x - width + cut, y, top),
                (x - width, y, top - cut),
                (x - width, y, bottom + cut),
            ]
        )
    m.face(rows[0], key)
    m.face(rows[-1][::-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face([a[i], b[i], b[j], a[j]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def controller(m, x, c, metal):
    m.frustum(x, 0.025, 0.49, 0.065, 0.065, 0.125, c["dark"], 12)
    gun_shell(m, x, metal)
    for xx in (-0.092, 0.092):
        m.segment(
            (x + xx, -0.045, 0.866), (x + xx, 0.325, 0.735), 0.018, c["bright"], 8
        )
        m.segment((x + xx, -0.055, 0.786), (x + xx, 0.355, 0.65), 0.012, c["dark"], 8)
    chamfer(m, x - 0.145, x + 0.145, 0.310, 0.425, 0.545, 0.640, 0.035, c["blue"])
    box(m, x - 0.103, x + 0.103, 0.4255, 0.428, 0.574, 0.615, c["black"])
    for xx in (-0.083, 0.083):
        m.ellipsoid(x + xx, -0.055, 0.873, 0.025, 0.036, 0.009, c["white"], 10, 4)
        m.segment((x + xx, -0.125, 0.72), (x + xx, -0.060, 0.82), 0.021, metal, 10)
    m.ellipsoid(x, 0.075, 0.813, 0.045, 0.050, 0.013, c["dark"], 12, 4)
    points = [
        (x + 0.145, 0.332, 0.643),
        (x + 0.176, 0.230, 0.708),
        (x + 0.176, 0.020, 0.79),
        (x + 0.125, -0.072, 0.795),
    ]
    for a, b in zip(points, points[1:]):
        m.segment(a, b, 0.010, c["red"], 8)
    points = [
        (x - 0.071, -0.045, 0.629),
        (x - 0.180, 0.090, 0.550),
        (x - 0.190, 0.385, 0.310),
        (x - 0.170, 0.390, 0.110),
        (x - 0.075, 0.350, 0.070),
    ]
    for a, b in zip(points, points[1:]):
        m.segment(a, b, 0.008, c["dark"], 8)
    for z in (0.569, 0.603):
        box(m, x - 0.080, x + 0.080, 0.429, 0.432, z, z + 0.007, c["bright"])


def crest(m, c, metal):
    chamfer(m, -0.34, 0.34, -0.49, -0.35, 1.393, 1.425, 0.025, c["dark"])
    for sign in (-1, 1):
        m.segment(
            (sign * 0.265, -0.430, 1.44), (sign * 0.060, -0.43, 1.53), 0.032, metal, 12
        )
        m.segment(
            (sign * 0.265, -0.408, 1.435),
            (sign * 0.060, -0.408, 1.485),
            0.015,
            c["bright"],
            8,
        )
        m.ellipsoid(sign * 0.265, -0.43, 1.46, 0.043, 0.044, 0.045, metal, 12, 5)
        m.segment(
            (sign * 0.20, -0.46, 1.425), (sign * 0.155, -0.465, 1.49), 0.025, metal, 10
        )
    m.frustum(0, -0.433, 1.425, 0.034, 0.034, 0.14, c["dark"], 12)
    for z in (1.45, 1.478, 1.506):
        m.frustum(0, -0.433, z, 0.040, 0.040, 0.012, metal, 12)
    head_start = len(m.faces)
    m.ellipsoid(0, -0.443, 1.670, 0.080, 0.064, 0.109, metal, 16, 8)
    for i in range(head_start, len(m.faces)):
        ps, key, uv = m.faces[i]
        cx = sum(p[0] for p in ps) / len(ps)
        cy = sum(p[1] + 0.443 for p in ps) / len(ps)
        if cx + cy > 0:
            coords = [
                (
                    (64 * (x - y) + 64 + 5.5 - 86) / 21,
                    (224 + 32 * (x + y) - 78.383666 * z + 1 - 71) / 24,
                )
                for x, y, z in ps
            ]
            if all(0 <= u <= 1 and 0 <= v <= 1 for u, v in coords):
                m.faces[i] = (ps, "arcade_machine5_skull_front", coords)
    m.ellipsoid(0, -0.417, 1.607, 0.065, 0.050, 0.052, metal, 16, 6)
    for sign in (-1, 1):
        m.segment(
            (sign * 0.010, -0.363, 1.681),
            (sign * 0.062, -0.377, 1.674),
            0.010,
            metal,
            10,
        )
        m.ellipsoid(sign * 0.056, -0.381, 1.615, 0.021, 0.016, 0.021, metal, 10, 5)
        m.segment(
            (sign * 0.050, -0.407, 1.588),
            (sign * 0.038, -0.374, 1.555),
            0.009,
            metal,
            8,
        )
    m.face(
        [(-0.012, -0.359, 1.636), (0.012, -0.359, 1.636), (0, -0.355, 1.612)],
        c["black"],
    )
    box(m, -0.042, 0.042, -0.377, -0.373, 1.568, 1.594, c["black"])
    for i in range(7):
        x = -0.037 + i * 0.011
        box(m, x, x + 0.006, -0.372, -0.369, 1.583, 1.596, metal)
        box(m, x, x + 0.006, -0.373, -0.370, 1.566, 1.579, metal)
    m.segment((-0.041, -0.383, 1.559), (0.041, -0.383, 1.559), 0.010, metal, 10)


def cabinet_base(m, c):
    count = 32
    ring = []
    for i in range(count):
        a = math.tau * i / count
        ca, sa = math.cos(a), math.sin(a)
        ring.append(
            (
                0.42 * math.copysign(abs(ca) ** 0.38, ca),
                -0.01 + 0.45 * math.copysign(abs(sa) ** 0.38, sa),
            )
        )
    m.face([(x, y, 0) for x, y in ring[::-1]], c["black"])
    m.face([(x, y, 0.50) for x, y in ring], c["black"])
    for i, (x, y) in enumerate(ring):
        xx, yy = ring[(i + 1) % count]
        mx, my = (x + xx) / 2, (y + yy) / 2
        ps = [(x, y, 0), (xx, yy, 0), (xx, yy, 0.50), (x, y, 0.50)]
        if my > 0.22:
            key = "front_art"
            uv = [((p[0] + 0.42) / 0.84, 1 - p[2] / 0.5) for p in ps]
        elif abs(mx) > 0.3:
            key = "right_art" if mx > 0 else "left_art"
            uv = [((p[1] + 0.46) / 0.9, 1 - p[2] / 0.5) for p in ps]
            if mx < 0:
                uv = [(1 - u, v) for u, v in uv]
        else:
            m.face(ps, c["black"])
            continue
        m.face(ps, "arcade_machine5_" + key, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Arcade needs original game and themed panel graphics")
    textures(images, source_art)
    m = Mesh()
    metal = "arcade_machine5_source_metal"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "black": (15, 19, 20),
            "dark": (30, 35, 36),
            "frame": (59, 61, 54),
            "bright": (158, 164, 157),
            "white": (189, 192, 179),
            "red": (131, 39, 28),
            "blue": (24, 47, 64),
        }.items()
    }
    cabinet_base(m, c)
    box(m, -0.315, 0.315, -0.495, -0.390, 0.500, 0.835, c["dark"])
    box(m, -0.355, 0.355, -0.505, -0.385, 0.800, 1.390, c["black"])
    for x in (-0.385, 0.385):
        box(m, x - 0.030, x + 0.030, -0.490, -0.365, 0.610, 1.395, c["frame"])
        m.ellipsoid(x, -0.355, 1.210, 0.045, 0.032, 0.045, metal, 8, 4)
    # Exact original game image and blank marquee, each on its recessed face.
    face_art(
        m,
        [
            (-0.323, -0.382, 0.835),
            (0.323, -0.382, 0.835),
            (0.323, -0.382, 1.140),
            (-0.323, -0.382, 1.140),
        ],
        "screen",
    )
    face_art(
        m,
        [
            (-0.355, -0.382, 1.165),
            (0.355, -0.382, 1.165),
            (0.355, -0.382, 1.385),
            (-0.355, -0.382, 1.385),
        ],
        "marquee",
    )
    for z in (0.812, 1.140, 1.385):
        box(m, -0.375, 0.375, -0.388, -0.366, z, z + 0.020, c["frame"])
    for x in (-0.337, 0.337):
        box(m, x - 0.008, x + 0.008, -0.388, -0.366, 0.830, 1.160, c["frame"])
    controller(m, -0.215, c, metal)
    controller(m, 0.215, c, metal)
    for sign in (-1, 1):
        m.ellipsoid(sign * 0.385, -0.351, 0.68, 0.045, 0.025, 0.045, c["black"], 12, 5)
        m.segment(
            (sign * 0.37, -0.43, 0.04),
            (sign * 0.37, -0.43, 0.80),
            0.025,
            c["frame"],
            10,
        )
        m.segment(
            (sign * 0.37, -0.43, 0.04),
            (sign * 0.51, -0.52, 0.022),
            0.022,
            c["frame"],
            10,
        )
        m.segment(
            (sign * 0.37, -0.43, 0.36),
            (sign * 0.37, -0.29, 0.53),
            0.018,
            c["bright"],
            8,
        )
        m.ellipsoid(sign * 0.385, -0.347, 1.205, 0.025, 0.012, 0.025, c["black"], 12, 5)
    crest(m, c, metal)
    m = fit_reference(m.transformed({"S": 0, "E": 270}[props["Facing"]]), values, image)
    metal_finish(m, images, metal)
    m.smooth(
        (
            "bar_stool_polished_silver",
            "arcade_machine5_skull_front",
            c["bright"],
            c["white"],
            c["red"],
        )
    )
    return (
        m,
        "Themed two-gun shooting arcade with original screen/base graphics, finite framed display/blank marquee, mounted controllers/cables and silver robot head crest",
    )
