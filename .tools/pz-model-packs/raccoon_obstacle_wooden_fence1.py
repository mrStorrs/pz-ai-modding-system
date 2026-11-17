"""Eight leaning sharpened stakes on a crossed-prop and ground-runner timber frame."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_16", "shisan_otherfurniture_17"}
P = "obstacle_wooden_fence1_"


def project(q):
    x, y, z = q
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def textures(images, art):
    if P + "bark" in images:
        return
    canvases = {}
    for n in (16, 17):
        v, im = art["shisan_otherfurniture_" + str(n)]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        canvases[n] = c
    c = canvases[16]
    for key, rect, condition in [
        ("bark", (36, 170, 49, 196), lambda v: 25 < min(v[:3]) and max(v[:3]) < 155),
        (
            "cut",
            (34, 142, 47, 160),
            lambda v: v[0] > 120 and v[1] > 100 and v[0] > v[2],
        ),
        ("cut_dark", (34, 142, 47, 160), lambda v: 70 < v[0] < 130 and v[0] > v[2]),
    ]:
        vals = [v for v in c.crop(rect).getdata() if v[3] >= 220 and condition(v)]
        if not vals:
            raise ValueError("Missing opaque source wood " + key)
        images[P + key] = Image.new(
            "RGBA",
            (8, 16),
            tuple(round(sum(v[j] for v in vals) / len(vals)) for j in range(3))
            + (255,),
        )
    # Rectify an actual interior strip along one stake; exclude silhouettes and adjacent gaps.
    grain = Image.new("RGBA", (8, 64))
    for j in range(64):
        z = 0.49 - (j + 0.5) * 0.25 / 64
        for i in range(8):
            x = -0.22 - 0.006 + (i + 0.5) * 0.012 / 8
            y = 0.30 - 0.50 * z + 0.010
            sx, sy = project((x, y, z))
            v = c.getpixel((round(sx), round(sy)))
            if v[3] < 200:
                v = images[P + "bark"].getpixel((0, 0))
            grain.putpixel((i, j), v[:3] + (255,))
    images[P + "bark"] = grain
    for n, c in canvases.items():
        bg = Image.new("RGBA", (128, 256), grain.getpixel((3, 32)))
        bg.alpha_composite(c)
        for y in range(256):
            for x in range(128):
                v = c.getpixel((x, y))
                if v[3] >= 64:
                    bg.putpixel((x, y), v[:3] + (255,))
        bg.putalpha(255)
        images[P + "source" + str(n)] = bg


def painted_face(m, ps, name, uv=None):
    # Only source-facing body facets receive projected bark; hidden faces use clean original grain.
    a = [ps[1][j] - ps[0][j] for j in range(3)]
    b = [ps[2][j] - ps[0][j] for j in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    angle = math.radians(270 if name.endswith("17") else 0)
    nn = (
        n[0] * math.cos(angle) - n[1] * math.sin(angle),
        n[0] * math.sin(angle) + n[1] * math.cos(angle),
        n[2],
    )
    if (
        nn[0] * 0.612372 + nn[1] * 0.612372 + nn[2] * 0.5 > 0
        and nn[0] * -0.519615 + nn[1] * -0.692820 + nn[2] * 0.5 <= 0
    ):
        coords = []
        for x, y, z in ps:
            sx, sy = project(
                (
                    x * math.cos(angle) - y * math.sin(angle),
                    x * math.sin(angle) + y * math.cos(angle),
                    z,
                )
            )
            coords.append((max(0, min(1, sx / 127)), max(0, min(1, sy / 255))))
        m.face(ps, P + "source" + ("17" if name.endswith("17") else "16"), coords)
    else:
        m.face(ps, P + "bark", uv)


def stake(m, x, back, name, n=8):
    height = 0.84 if back else (0.87 if name.endswith("17") else 0.80)
    y0 = -0.31 if back else 0.30
    slope = 0.39 / 0.84 if back else (-0.33 / 0.87 if name.endswith("17") else -0.50)
    stretch = math.sqrt(1 + slope * slope)
    if not back and name.endswith("17"):
        x += 0.030
    levels = [
        (0, 0.031),
        (0.12, 0.032),
        (0.38, 0.029),
        (0.64, 0.032),
        (height - 0.085, 0.030),
    ]
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / n),
                y0 + slope * z + stretch * r * math.sin(i * math.tau / n),
                z,
            )
            for i in range(n)
        ]
        for z, r in levels
    ]
    m.face(rings[0][::-1], P + "bark")
    for row, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            v0 = 1 - levels[row][0] / (height - 0.085)
            v1 = 1 - levels[row + 1][0] / (height - 0.085)
            painted_face(
                m,
                [a[i], a[j], b[j], b[i]],
                name,
                [(i / n, v0), ((i + 1) / n, v0), ((i + 1) / n, v1), (i / n, v1)],
            )
    tip = (x, y0 + slope * height, height)
    for i in range(n):
        m.face(
            [rings[-1][i], rings[-1][(i + 1) % n], tip],
            P + ("cut" if i in (0, 1, 2, 3, 4, 7) else "cut_dark"),
            [(0, 1), (1, 1), (0.5, 0)],
        )


def timber(m, a, b, radius, name, n=8, photo=True, cap="cut_dark"):
    p = Mesh()
    p.segment(a, b, radius, P + "bark", n)
    for index, (ps, key, uv) in enumerate(p.faces):
        if index < 2:
            m.face(ps, P + cap, uv)
        else:
            i = index - 2
            uv = [(i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0), (i / n, 0)]
            if photo:
                painted_face(m, ps, name, uv)
            else:
                m.face(ps, P + "bark", uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original pointed timber fence facings required")
    textures(images, source_art)
    m = Mesh()
    for x in (-0.50, -0.36, -0.22, -0.08, 0.06, 0.20, 0.34, 0.48):
        stake(m, x, False, name)
    for x in (-0.50, 0.48):
        stake(m, x, True, name)
    upper_y, upper_z = (0.026, 0.730) if name.endswith("17") else (-0.018, 0.640)
    lower_y, lower_z = (0.252, 0.180) if name.endswith("17") else (0.260, 0.120)
    timber(m, (-0.56, upper_y, upper_z), (0.55, upper_y, upper_z), 0.027, name)
    timber(m, (-0.56, lower_y, lower_z), (0.55, lower_y, lower_z), 0.027, name)
    for x in (-0.50, 0.52):
        timber(
            m, (x, -0.30, 0.080), (x, 0.25, 0.080), 0.032, name, photo=False, cap="cut"
        )
    for x in (-0.50, 0.48):
        timber(
            m,
            (x, -0.31 + (0.39 / 0.84) * 0.22, 0.22),
            (x, 0.30 - ((0.33 / 0.87) if name.endswith("17") else 0.50) * 0.22, 0.22),
            0.022,
            name,
            photo=False,
        )
    m.smooth([P + "bark", P + "source16", P + "source17"])
    return (
        m.transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Eight inclined rough-bark stakes with finite pale sharpened tips, two roundwood cross rails, two counter-leaning pointed end props and two ground runners; all openings and triangular support spaces real",
    )
