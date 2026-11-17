"""Closed dark wheelie bin with tapered body, sculpted lid and source white stencil."""

from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_4_96", "shisan_furniture_4_97"}


def mat(images, name, rgb):
    key = "street_bin5_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def corners(x0, x1, y0, y1, cut, z):
    return [
        (x0 + cut, y0, z),
        (x1 - cut, y0, z),
        (x1, y0 + cut, z),
        (x1, y1 - cut, z),
        (x1 - cut, y1, z),
        (x0 + cut, y1, z),
        (x0, y1 - cut, z),
        (x0, y0 + cut, z),
    ]


def loft(m, a, b, key):
    m.face(a[::-1], key, [(0, 1), (1, 1), (1, 0), (0, 0)] * 2)
    m.face(b, key, [(0, 1), (1, 1), (1, 0), (0, 0)] * 2)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        m.face([a[i], a[j], b[j], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def textures(images, art):
    if "street_bin5_paint" in images:
        return
    v, im = art["shisan_furniture_4_96"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    p = Image.new("RGBA", (48, 64))
    for j in range(64):
        for i in range(48):
            x = -0.080 + 0.16 * i / 47
            y = -0.030
            z = 0.40 - 0.24 * j / 63
            q = c.getpixel(
                (round(64 * (x - y) + 64), round(224 + 32 * (x + y) - 78.383666 * z))
            )
            if q[3] < 240:
                raise ValueError("Street bin clean paint crosses source silhouette")
            p.putpixel(
                (i, j), tuple(min(255, round(v * 1.20 + 5)) for v in q[:3]) + (255,)
            )
    images["street_bin5_paint"] = p
    decal = Image.new("RGBA", (128, 128))
    for j in range(128):
        for i in range(128):
            x = -0.225 + 0.450 * i / 127
            y = -0.025
            z = 1.01 - 0.43 * j / 127
            r, g, b, a = c.getpixel(
                (round(64 * (x - y) + 64), round(224 + 32 * (x + y) - 78.383666 * z))
            )
            lum = (r + g + b) / 3
            aa = round(max(0, min(1, (lum - 70) / 85)) * a)
            if aa:
                decal.putpixel((i, j), (r, g, b, aa))
    images["street_bin5_source_stencil"] = decal


def fit_reference(mesh, values, image):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = (bounds[i] + values[4 + i % 2] for i in range(4))

    def projected(m):
        points = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points),
            max(p[1] for p in points),
        )

    a, b, c, d = projected(mesh)
    xy = (x1 - x0) / (c - a)
    mesh.faces = [
        ([(x * xy, y * xy, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    original = mesh
    lo, hi = 0.4, 1.4
    for _ in range(40):
        factor = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * factor) for x, y, z in ps], k, u)
            for ps, k, u in original.faces
        ]
        a, b, c, d = projected(trial)
        if d - b < y1 - y0:
            lo = factor
        else:
            hi = factor
    a, b, c, d = projected(trial)
    screen_x = ((x0 + x1 - a - c) / 2) / 64
    screen_y = ((y0 + y1 - b - d) / 2) / 32
    return trial.transformed(dx=(screen_x + screen_y) / 2, dy=(screen_y - screen_x) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("StreetBin5 needs original paint and white stencil")
    textures(images, source_art)
    m = Mesh()
    paint = "street_bin5_paint"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "lid": (48, 64, 72),
            "edge": (57, 76, 86),
            "rib": (63, 83, 94),
            "seam": (18, 25, 24),
            "rubber": (25, 27, 23),
            "wheel": (68, 67, 52),
            "hub": (51, 56, 50),
        }.items()
    }
    loft(
        m,
        corners(-0.210, 0.210, -0.420, -0.035, 0.014, 0.025),
        corners(-0.230, 0.230, -0.445, -0.025, 0.014, 1.010),
        paint,
    )
    # A slight source taper, closed lid split and stepped flange distinguish the shell.
    loft(
        m,
        corners(-0.233, 0.233, -0.448, -0.022, 0.014, 1.010),
        corners(-0.235, 0.235, -0.450, -0.020, 0.014, 1.025),
        c["seam"],
    )
    loft(
        m,
        corners(-0.280, 0.280, -0.490, 0.020, 0.020, 1.025),
        corners(-0.280, 0.280, -0.490, 0.020, 0.020, 1.055),
        c["lid"],
    )
    # Four shallow pyramidal panels form the source lid's X-shaped relief.
    x0, x1, y0, y1 = -0.247, 0.247, -0.457, -0.013
    z = 1.055
    center = (0, -0.235, 1.095)
    p = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    m.face(p[::-1], c["lid"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [p[i], p[j], center],
            c["edge" if i % 2 else "lid"],
            [(0, 1), (1, 1), (0.5, 0)],
        )
        m.segment(p[i], center, 0.004, c["rib"], 4)
    # Raised thin perimeter rails sit on short actual stops.
    for x in (-0.247, 0.247):
        for y in (-0.457, -0.013):
            box(m, x - 0.007, x + 0.007, y - 0.007, y + 0.007, 1.055, 1.108, c["edge"])
    for y in (-0.457, -0.013):
        m.segment((-0.247, y, 1.105), (0.247, y, 1.105), 0.006, c["rib"], 6)
    for x in (-0.247, 0.247):
        m.segment((x, -0.457, 1.105), (x, -0.013, 1.105), 0.006, c["rib"], 6)
    for x in (-0.145, 0.145):
        m.segment(
            (x - 0.045, -0.455, 1.037), (x + 0.045, -0.455, 1.037), 0.013, c["hub"], 8
        )
    # Rear axle joins both tires to the shell; small front shoes carry the other side.
    m.segment((-0.258, -0.370, 0.061), (0.258, -0.370, 0.061), 0.012, c["hub"], 8)
    for side in (-1, 1):
        w = Mesh()
        w.frustum(0, 0, 0, 0.061, 0.061, 0.035, c["rubber"], 12)
        w.frustum(0, 0, -0.002, 0.027, 0.027, 0.039, c["wheel"], 8)
        w.frustum(0, 0, -0.003, 0.012, 0.012, 0.041, c["hub"], 8)
        for ps, k, uv in w.faces:
            m.face(
                [
                    (side * 0.238 + zz - 0.0175, -0.370 + xx, 0.061 + yy)
                    for xx, yy, zz in ps
                ],
                k,
                uv,
            )
    for x in (-0.155, 0.155):
        box(m, x - 0.035, x + 0.035, -0.095, -0.035, 0, 0.028, c["seam"])
    wear = mat(images, "lower_edge_wear", (73, 70, 39))
    lower = corners(-0.210, 0.210, -0.420, -0.035, 0.014, 0.027)
    for i in (2, 3, 4, 5):
        m.segment(lower[i], lower[(i + 1) % 8], 0.0035, wear, 5)
    # Isolated original graphic retains its imperfect recycling/arrow/number marks.
    ps = [
        (0.225, -0.028865, 0.58),
        (-0.225, -0.028865, 0.58),
        (-0.225, -0.0245, 1.01),
        (0.225, -0.0245, 1.01),
    ]
    m.face(ps, "street_bin5_source_stencil", [(1, 1), (0, 1), (0, 0), (1, 0)])
    return (
        fit_reference(
            m.transformed({"S": 0, "E": 270}[props["Facing"]]), values, image
        ),
        "Closed tapered dark wheelie bin with sculpted stepped X-relief lid, raised rails, hinges, rear wheels/axle, grounded front shoes and original white stencil",
    )
