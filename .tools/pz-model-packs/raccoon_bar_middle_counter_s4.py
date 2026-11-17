"""Source-painted sloping purple counter with a ridged footstep and recessed ashtray."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_bar_29"}
PREFIX = "bar_middle_counter_s4_"
K = 78.383666
TOP = 87 / K
UNDER = 81 / K
SHOULDER = 60 / K
STEP = 21.5 / K
FRONT_BASE = -0.4375
FRONT_TOP = -0.03125
BACK = -0.46875
SIDE_MIN = -0.484375
XL = 0.5
PROFILE = [
    (FRONT_BASE, 0),
    (FRONT_TOP, UNDER),
    (-0.34375, UNDER),
    (BACK, SHOULDER),
    (-0.484375, 0),
]
ASH = (0.03125, 0)


def project(x, y, z):
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def front(z):
    return FRONT_BASE + (FRONT_TOP - FRONT_BASE) * z / UNDER


def inside(p, poly):
    count = 0
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            count += 1
    return bool(count % 2)


def hull(ps):
    ps = sorted(set(ps))

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    out = []
    for seq in (ps, ps[::-1]):
        part = []
        for p in seq:
            while len(part) > 1 and cross(part[-2], part[-1], p) <= 0:
                part.pop()
            part.append(p)
        out.extend(part[:-1])
    return out


def materials(images, art):
    if PREFIX + "top" in images:
        return
    v, im = art["shisan_bar_29"]
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(im, (v[4], v[5]))
    rail = hull(
        [
            project(x, y, z)
            for x in (-XL, XL)
            for y in (-0.265625, -0.140625)
            for z in (STEP - 0.027, STEP + 0.006)
        ]
    )
    colors = {
        "rim": (145, 148, 137),
        "purple": (54, 22, 71),
        "back": (51, 24, 66),
        "metal": (145, 151, 144),
        "ridges": (177, 181, 167),
        "mount": (91, 61, 39),
        "ceramic": (217, 218, 210),
        "pink": (174, 113, 183),
    }
    for key, c in colors.items():
        images[PREFIX + key] = Image.new("RGBA", (4, 4), c + (255,))

    def recover(key, size, point, valid, base, domain):
        data = []
        seeds = []
        for v in range(size[1]):
            for u in range(size[0]):
                p = point((u + 0.5) / size[0], (v + 0.5) / size[1])
                px, py = project(*p)
                ix, iy = round(px), round(py)
                col = (
                    source.getpixel((ix, iy))
                    if 0 <= ix < 128 and 0 <= iy < 256
                    else (0, 0, 0, 0)
                )
                good = domain(p) and col[3] > 220 and valid(col)
                if good:
                    seeds.append(col[:3])
                data.append(col[:3] if good else None)
        assert seeds, key
        wood = [
            c for c in seeds if c[0] > 110 and c[0] > c[1] * 1.08 and c[1] > c[2] * 1.1
        ]
        fallback = (
            tuple(sorted(c[j] for c in wood)[len(wood) // 2] for j in range(3))
            if key == "top"
            else base
        )
        tex = Image.new("RGBA", size)
        tex.putdata([(c or fallback) + (255,) for c in data])
        tex.info["seed_count"] = len(seeds)
        tex.info["domain"] = "restricted physical " + key + " surface"
        images[PREFIX + key] = tex

    recover(
        "top",
        (128, 64),
        lambda u, v: (-0.5 + u, -0.34375 + 0.46875 * v, TOP),
        lambda c: True,
        (177, 140, 96),
        lambda p: math.hypot(p[0] - ASH[0], p[1] - ASH[1]) > 0.066,
    )
    recover(
        "front",
        (128, 128),
        lambda u, v: (-0.5 + u, front(UNDER * (1 - v)), UNDER * (1 - v)),
        lambda c: True,
        colors["purple"],
        lambda p: p[2] < UNDER - 0.035 and not inside(project(*p), rail),
    )
    recover(
        "side",
        (64, 128),
        lambda u, v: (XL, SIDE_MIN + (FRONT_TOP - SIDE_MIN) * u, UNDER * (1 - v)),
        lambda c: True,
        colors["purple"],
        lambda p: inside((p[1], p[2]), PROFILE)
        and p[2] < UNDER - 0.035
        and not inside(project(*p), rail),
    )
    recover(
        "front_rim",
        (128, 16),
        lambda u, v: (-0.5 + u, 0.125, UNDER + (TOP - UNDER) * (1 - v)),
        lambda c: True,
        colors["rim"],
        lambda p: True,
    )
    recover(
        "side_rim",
        (48, 16),
        lambda u, v: (XL, -0.34375 + 0.46875 * u, UNDER + (TOP - UNDER) * (1 - v)),
        lambda c: True,
        colors["rim"],
        lambda p: True,
    )
    recover(
        "step",
        (96, 24),
        lambda u, v: (-0.5 + u, -0.265625 + 0.125 * v, STEP),
        lambda c: max(c[:3]) - min(c[:3]) < 45 and min(c[:3]) > 70,
        colors["metal"],
        lambda p: True,
    )

    step = images.pop(PREFIX + "step")
    stepcolors = sorted(step.getdata(), key=lambda c: sum(c[:3]))
    for key, fraction in [("metal", 0.30), ("ridges", 0.72)]:
        tex = Image.new(
            "RGBA", (4, 4), stepcolors[round((len(stepcolors) - 1) * fraction)]
        )
        tex.info.update(step.info)
        tex.info["source_quantile"] = fraction
        images[PREFIX + key] = tex


def whole_mesh(images):
    m = Mesh()

    def face(ps, key, uv=None):
        m.face(ps, PREFIX + key, uv)

    def box(x0, x1, y0, y1, z0, z1, key, top=None):
        q = Mesh()
        q.box(x0, x1, y0, y1, z0, z1, PREFIX + key)
        for j, (ps, ma, uv) in enumerate(q.faces):
            k = (
                top
                if top and j == 1
                else (
                    "front_rim"
                    if top == "top" and j == 3
                    else "side_rim" if top == "top" and j == 5 else key
                )
            )
            if k == "top":
                uv = [((x + 0.5), (y + 0.34375) / 0.46875) for x, y, z in ps]
            elif k == "front_rim":
                uv = [(x + 0.5, 1 - (z - UNDER) / (TOP - UNDER)) for x, y, z in ps]
            elif k == "side_rim":
                uv = [
                    ((y + 0.34375) / 0.46875, 1 - (z - UNDER) / (TOP - UNDER))
                    for x, y, z in ps
                ]
            elif k == "step":
                uv = [((x + 0.5), (y + 0.265625) / 0.125) for x, y, z in ps]
            else:
                uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
            face(ps, k, uv)

    # One closed tapered case keeps the source artwork on its actual sloping front.
    for x, rev, key in [(-XL, True, "back"), (XL, False, "side")]:
        ps = [(x, y, z) for y, z in PROFILE]
        ps = ps[::-1] if rev else ps
        face(
            ps,
            key,
            [
                ((y - SIDE_MIN) / (FRONT_TOP - SIDE_MIN), 1 - z / UNDER)
                for x, y, z in ps
            ],
        )
    for j, (a, b) in enumerate(zip(PROFILE, PROFILE[1:] + PROFILE[:1])):
        ps = [(-XL, *a), (-XL, *b), (XL, *b), (XL, *a)]
        key = "front" if j == 0 else "back"
        face(
            ps,
            key,
            (
                [((x + XL) / (2 * XL), 1 - z / UNDER) for x, y, z in ps]
                if j == 0
                else [(0, 1), (0, 0), (1, 0), (1, 1)]
            ),
        )
    # Metal-edged slab is one closed solid, avoiding a duplicate interface below the wood.
    box(-0.5, 0.5, -0.34375, 0.125, UNDER, TOP, "rim", top="top")
    box(-XL, XL, -0.265625, -0.140625, STEP - 0.027, STEP, "metal")
    for i in range(22):
        x = -0.48 + i * 0.96 / 21
        box(x - 0.004, x + 0.004, -0.258, -0.147, STEP, STEP + 0.005, "ridges")
    # The footstep's two real mounting bars overlap the case rather than floating in front.
    for x in (-0.455, 0.455):
        box(x - 0.018, x + 0.018, -0.375, -0.18, STEP - 0.038, STEP - 0.012, "mount")
    # Shallow ceramic ashtray retains the visible pink center as a true recess.
    cx, cy = ASH
    loops = []
    sides = 16
    for z, r in [
        (TOP, 0.040),
        (TOP + 0.020, 0.052),
        (TOP + 0.020, 0.040),
        (TOP + 0.006, 0.031),
    ]:
        loops.append(
            [
                (
                    cx + r * math.cos(j * math.tau / sides),
                    cy + r * math.sin(j * math.tau / sides),
                    z,
                )
                for j in range(sides)
            ]
        )
    face(loops[0][::-1], "ceramic")
    face(loops[-1], "pink")
    for row, (aa, bb) in enumerate(zip(loops, loops[1:])):
        for j in range(sides):
            k = (j + 1) % sides
            face([aa[j], aa[k], bb[k], bb[j]], "ceramic" if row < 2 else "pink")
    m.smooth({PREFIX + "ceramic", PREFIX + "pink"})
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, source_art or {name: (values, image)})
    return (
        whole_mesh(images),
        "Source-marked tan and purple tapered counter with original front decals, raised ridged footstep and pink-centered ceramic ashtray",
    )
