"""White/red slatted construction barrier with two round lamps and grounded feet."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_24", "shisan_otherfurniture_25"}
P = "obstacle_construction_"


def projection(q):
    x, y, z = q
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def textures(images, art):
    if P + "white" in images:
        return
    canvases = {}
    for n in (24, 25):
        v, im = art["shisan_otherfurniture_" + str(n)]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        canvases[n] = c
    for key, rect, condition in [
        (
            "white",
            (64, 171, 68, 186),
            lambda v: v[0] > 95 and max(v[:3]) - min(v[:3]) < 30,
        ),
        ("dark", (70, 199, 82, 205), lambda v: v[0] < 85 and v[2] >= v[0]),
        ("lens", (71, 150, 76, 157), lambda v: min(v[:3]) > 140),
        ("red", (88, 181, 94, 193), lambda v: v[0] > v[1] * 1.5 and v[0] > 65),
    ]:
        vals = [
            v for v in canvases[24].crop(rect).getdata() if v[3] > 230 and condition(v)
        ]
        if not vals:
            raise ValueError("No opaque original finish " + key)
        if key in ("lens", "dark"):
            vals = sorted(vals, key=lambda v: sum(v[:3]), reverse=True)[
                : max(1, len(vals) // 2)
            ]
        images[P + key] = Image.new(
            "RGBA",
            (8, 8),
            tuple(round(sum(v[j] for v in vals) / len(vals)) for j in range(3))
            + (255,),
        )
    for n, c in canvases.items():
        base = Image.new("RGBA", (128, 256), images[P + "white"].getpixel((0, 0)))
        base.alpha_composite(c)
        for y in range(256):
            for x in range(128):
                v = c.getpixel((x, y))
                if v[3] >= 64:
                    base.putpixel((x, y), v[:3] + (255,))
        base.putalpha(255)
        images[P + "source" + str(n)] = base


def paint(m, index, name, reverse=False):
    ps, k, u = m.faces[index]
    angle = 270 if name.endswith("25") else 0
    a = math.radians(angle)
    uv = []
    for x, y, z in ps:
        if reverse:
            y = -0.95 - y
        sx, sy = projection(
            (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
        )
        uv.append((max(0, min(1, sx / 127)), max(0, min(1, sy / 255))))
    m.faces[index] = (ps, P + "source" + ("25" if angle else "24"), uv)


def box(m, b, key="white"):
    start = len(m.faces)
    m.box(*b, P + key)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
    return start


def shoulder(m, x0, z0, x1, z1, name):
    # Finite rectangular sweep along the sloping end frame.
    dx = x1 - x0
    dz = z1 - z0
    l = math.hypot(dx, dz)
    h = 0.015
    ox = -dz / l * h
    oz = dx / l * h
    ring = [
        (x0 + ox, z0 + oz),
        (x0 - ox, z0 - oz),
        (x1 - ox, z1 - oz),
        (x1 + ox, z1 + oz),
    ]
    # Choose front winding so its normal is +Y.
    area = sum(
        ring[i][0] * ring[(i + 1) % 4][1] - ring[(i + 1) % 4][0] * ring[i][1]
        for i in range(4)
    )
    if area > 0:
        ring.reverse()
    front = [(x, -0.4625, z) for x, z in ring]
    back = [(x, -0.4875, z) for x, z in ring]
    m.face(front, P + "white")
    paint(m, len(m.faces) - 1, name)
    m.face(back[::-1], P + "white")
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [front[j], front[i], back[i], back[j]],
            P + "white",
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original barrier facings required")
    textures(images, source_art)
    m = Mesh()
    # Two low longitudinal rubber/metal feet anchor the thin barrier at the tile boundary.
    for x in (-0.29, 0.29):
        box(m, (x - 0.055, x + 0.055, -0.60, -0.39, 0, 0.035), "dark")
    b = box(m, (-0.4625, 0.4375, -0.4875, -0.4625, 0.035, 0.060))
    paint(m, b + 3, name)
    for x in (-0.450, 0.425):
        b = box(m, (x - 0.0125, x + 0.0125, -0.4875, -0.4625, 0.060, 0.350))
        paint(m, b + 3, name)
    shoulder(m, -0.450, 0.350, -0.370, 0.480, name)
    shoulder(m, 0.300, 0.480, 0.425, 0.350, name)
    # The real solid header carries the observed red diagonal ends and central sign artwork.
    b = box(m, (-0.37, 0.30, -0.4875, -0.4625, 0.340, 0.490))
    paint(m, b + 3, name)
    paint(m, b + 2, name, True)
    # Small source-visible coupling lugs extend beyond each end post.
    for x0, x1 in ((-0.475, -0.450), (0.425, 0.450)):
        for z in (0.035, 0.280):
            b = box(m, (x0, x1, -0.4875, -0.4625, z, z + 0.020))
            paint(m, b + 3, name)
    # Five separate bars preserve all six actual openings, including the wide end bays.
    for x in (-0.25, -0.132, -0.014, 0.104, 0.222):
        b = box(m, (x - 0.019, x + 0.019, -0.4775, -0.4625, 0.060, 0.340))
        # Carry the observed stripe paint around each thin slat; its AA fringe is not white metal.
        angle = math.radians(270 if name.endswith("25") else 0)
        for j in range(6):
            ps, k, u = m.faces[b + j]
            uv = []
            for px, py, pz in ps:
                sx = x + (px - x) * 0.60
                sy = -0.4625
                qx = sx * math.cos(angle) - sy * math.sin(angle)
                qy = sx * math.sin(angle) + sy * math.cos(angle)
                u1, v1 = projection((qx, qy, pz))
                uv.append((max(0, min(1, u1 / 127)), max(0, min(1, v1 / 255))))
            m.faces[b + j] = (
                ps,
                P + "source" + ("25" if name.endswith("25") else "24"),
                uv,
            )

    for x in (-0.31, 0.29):
        b = box(m, (x - 0.012, x + 0.012, -0.490, -0.460, 0.490, 0.543), "dark")
        m.ellipsoid(x, -0.475, 0.579, 0.044, 0.018, 0.052, P + "dark", 12, 6)
        m.ellipsoid(x, -0.449, 0.579, 0.038, 0.018, 0.046, P + "lens", 12, 6)
    m.smooth([P + "dark", P + "lens"])
    return (
        m.transformed({"S": 0, "E": 270}[props["Facing"]]),
        "White metal construction barrier with finite striped header/sign, five striped vertical slats and six open bays, sloped end shoulders, two round supported lamp housings and grounded dark feet",
    )
