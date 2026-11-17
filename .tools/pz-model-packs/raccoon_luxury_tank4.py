"""Dry reptile terrarium with finite glass and reference-observed contents."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_4_64", "shisan_furniture_4_65"}
FOOT_CONTACTS = {
    (-0.05, -1): (-0.04, -0.186787879, 0.3135),
    (-0.05, 1): (-0.04, -0.156787879, 0.2836),
    (0.065, -1): (0.075, -0.162393939, 0.2523),
    (0.065, 1): (0.075, -0.132393939, 0.2526),
}


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def textures(images, art):
    p = "luxury_fish_tank4_"
    colors = {
        "black": (26, 28, 27),
        "glass": (174, 184, 167),
        "glassedge": (102, 111, 103),
        "rock": (99, 112, 103),
        "rocklight": (126, 133, 119),
        "wood": (162, 136, 91),
        "woodlight": (191, 165, 115),
        "lizard": (145, 116, 38),
        "spine": (166, 138, 56),
        "eye": (17, 20, 13),
        "dish": (106, 131, 128),
        "dishinside": (48, 73, 67),
    }
    for k, c in colors.items():
        if p + k not in images:
            images[p + k] = Image.new(
                "RGBA", (8, 8), c + (34 if k == "glass" else 255,)
            )
    a = art["shisan_furniture_4_64"][1]
    b = art["shisan_furniture_4_65"][1]
    for k, s, q, size in [
        ("hood", a, (42, 15, 65, 21), (96, 32)),
        ("backing", b, (8, 58, 20, 76), (64, 96)),
        ("sand", b, (45, 86, 54, 90), (64, 32)),
    ]:
        if p + k not in images:
            im = s.crop(q)
            assert im.getchannel("A").getextrema()[0] >= 230, (
                k,
                im.getchannel("A").getextrema(),
            )
            im = im.resize(size)
            im.putalpha(255)
            images[p + k] = im
    if p + "clean_backing" not in images:
        clean = b.transform(
            (64, 48),
            Image.Transform.QUAD,
            (4, 43, 4, 58, 29, 70, 29, 55),
            Image.Resampling.BICUBIC,
        )
        if clean.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Terrarium backing crosses alpha")
        images[p + "clean_backing"] = clean.convert("RGB").convert("RGBA")
        wood = b.crop((32, 60, 35, 69))
        if wood.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Driftwood finish crosses alpha")
        hood = b.transform(
            (128, 64),
            Image.Transform.QUAD,
            (10, 31, 43, 46, 91, 22, 63, 8),
            Image.Resampling.BICUBIC,
        )
        if hood.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Hood source crosses alpha")
        images[p + "hood"] = hood.convert("RGB").convert("RGBA")
        rock = b.crop((17, 73, 23, 78))
        if rock.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Rock finish crosses alpha")
        images[p + "rock"] = (
            rock.convert("RGB")
            .convert("RGBA")
            .resize((24, 20), Image.Resampling.BILINEAR)
        )
        images[p + "woodlight"] = (
            wood.convert("RGB")
            .point(lambda v: min(255, round(v * 1.1)))
            .convert("RGBA")
            .resize((12, 36), Image.Resampling.BILINEAR)
        )
    result = {k: p + k for k in [*colors, "hood", "backing", "sand"]}
    result["backing"] = p + "clean_backing"
    return result


def reptile(m, t):
    m.ellipsoid(0.015, -0.12, 0.325, 0.105, 0.045, 0.035, t["lizard"], 12, 5)
    m.ellipsoid(0.105, -0.12, 0.340, 0.048, 0.035, 0.028, t["lizard"], 10, 5)
    for side in (-1, 1):
        m.ellipsoid(
            0.118, -0.12 + side * 0.029, 0.351, 0.006, 0.005, 0.005, t["eye"], 6, 4
        )
        for x in (-0.05, 0.065):
            hip = (x, -0.12 + side * 0.034, 0.315)
            foot = FOOT_CONTACTS[x, side]
            elbow = tuple(
                (hip[j] + foot[j]) / 2 + (0, side * 0.018, 0.004)[j] for j in range(3)
            )
            m.segment(hip, elbow, 0.008, t["lizard"], 6)
            m.segment(elbow, foot, 0.006, t["lizard"], 6)
            for d in (-1, 0, 1):
                end = (
                    foot[0] + 0.018,
                    foot[1] + d * 0.004,
                    foot[2] - 0.10 / 0.33 * 0.018,
                )
                m.segment(foot, end, 0.0025, t["spine"], 5)
    pts = [
        (-0.08, -0.12, 0.323),
        (-0.16, -0.10, 0.27),
        (-0.23, -0.04, 0.18),
        (-0.20, 0.035, 0.12),
        (-0.12, 0.065, 0.111),
        (-0.07, 0.04, 0.100),
    ]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        m.segment(a, b, 0.017 * (1 - i / 6), t["lizard"], 8)
    for i in range(8):
        x = -0.07 + i * 0.021
        z = 0.325 + 0.035 * (1 - ((x - 0.015) / 0.105) ** 2) ** 0.5
        m.frustum(x, -0.12, z - 0.002, 0.004, 0, 0.014, t["spine"], 5)


def whole(images, art):
    t = textures(images, art)
    m = Mesh()
    x0, x1 = -0.52, 0.52
    y0, y1 = -0.47, 0.08
    box(m, x0, x1, y0, y1, 0, 0.065, t["black"])
    box(m, x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, 0.065, 0.095, t["sand"])
    box(m, x0, x1, y0, y1, 0.69, 0.75, t["black"])
    box(m, x0 + 0.008, x1 - 0.008, y0 + 0.008, y1 - 0.008, 0.75, 0.758, t["hood"])
    box(m, x0 + 0.012, x1 - 0.012, y0 + 0.012, y0 + 0.025, 0.095, 0.69, t["backing"])
    for x in (x0, x1):
        box(m, x - 0.003, x + 0.003, y0 + 0.012, y1 - 0.012, 0.065, 0.69, t["glass"])
    box(m, x0 + 0.004, x1 - 0.004, y1 - 0.006, y1, 0.065, 0.69, t["glass"])
    for x in (x0 + 0.004, x1 - 0.004):
        for y in (y0 + 0.015, y1 - 0.003):
            box(
                m,
                x - 0.002,
                x + 0.002,
                y - 0.002,
                y + 0.002,
                0.065,
                0.69,
                t["glassedge"],
            )
    # Reference rocks vary in height; the tallest stand against the textured rear.
    for x, y, z, rx, ry, rz in [
        (-0.35, -0.36, 0.21, 0.065, 0.06, 0.12),
        (0.35, -0.35, 0.25, 0.075, 0.06, 0.16),
        (0.23, -0.015, 0.14, 0.08, 0.05, 0.045),
        (-0.39, -0.02, 0.12, 0.06, 0.045, 0.025),
        (0.07, -0.39, 0.13, 0.09, 0.055, 0.035),
    ]:
        start = len(m.faces)
        m.ellipsoid(x, y, z, rx, ry, rz, t["rock"], 10, 5)
        for i in range(start, len(m.faces)):
            ps, key, uv = m.faces[i]
            a, b, c = ps[:3]
            u = [b[j] - a[j] for j in range(3)]
            v = [c[j] - a[j] for j in range(3)]
            n = [
                u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
                for j in range(3)
            ]
            axis = 0 if abs(n[1]) >= abs(n[0]) else 1
            center = x if axis == 0 else y
            radius = rx if axis == 0 else ry
            m.faces[i] = (
                ps,
                key,
                [
                    (
                        (p[axis] - center) / (2 * radius) + 0.5,
                        1 - ((p[2] - z) / (2 * rz) + 0.5),
                    )
                    for p in ps
                ],
            )
    # Actual branching driftwood, including a low horizontal perch and raised fork.
    branches = [
        ((-0.24, -0.24, 0.12), (-0.15, -0.20, 0.37), 0.026),
        ((-0.15, -0.20, 0.37), (0.0, -0.23, 0.33), 0.024),
        ((0.0, -0.23, 0.33), (0.14, -0.31, 0.38), 0.020),
        ((-0.15, -0.20, 0.30), (0.18, -0.13, 0.20), 0.025),
        ((0.18, -0.13, 0.20), (0.37, -0.20, 0.19), 0.022),
        ((-0.15, -0.20, 0.24), (-0.07, 0.01, 0.14), 0.020),
        ((-0.07, 0.01, 0.14), (0.02, 0.04, 0.12), 0.016),
        ((0.14, -0.31, 0.38), (0.22, -0.26, 0.29), 0.014),
    ]
    for index, (a, b, r) in enumerate(branches):
        radius = r * 1.25
        nodes = [
            a,
            tuple(
                a[j] + (b[j] - a[j]) * 0.35 + (0.008, -0.009, 0.009)[j]
                for j in range(3)
            ),
            tuple(
                a[j] + (b[j] - a[j]) * 0.70 + (-0.006, 0.008, -0.005)[j]
                for j in range(3)
            ),
            b,
        ]
        for k, (start, end) in enumerate(zip(nodes, nodes[1:])):
            m.segment(start, end, radius * (1 - 0.08 * k), t["woodlight"], 8)
        if index in (0, 1, 3, 5):
            x, y, z = nodes[1]
            m.ellipsoid(
                x, y, z, radius * 1.35, radius * 1.1, radius * 1.4, t["woodlight"], 8, 4
            )
    m.torus(-0.32, 0.012, 0.112, 0.040, 0.012, t["dish"], 12, 4)
    m.frustum(-0.32, 0.012, 0.098, 0.038, 0.038, 0.008, t["dishinside"], 12)
    reptile(m, t)
    return m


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
        raise ValueError("Terrarium needs original source artwork")
    return (
        fit_reference(
            whole(images, source_art).transformed({"S": 0, "E": 270}[props["Facing"]]),
            values,
            image,
        ),
        "Dry glass reptile terrarium with sand, rocks, branching driftwood, shallow dish and yellow-brown lizard",
    )
