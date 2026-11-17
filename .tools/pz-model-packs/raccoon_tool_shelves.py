"""Weathered timber shelves over a low two-knob drawer cabinet."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_70", "shisan_otherfurniture_71"}
P = "tool_shelves_"


def projection(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def textures(images, art):
    if P + "wood" in images:
        return
    originals = {}
    for n in (70, 71):
        v, im = art["shisan_otherfurniture_" + str(n)]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        originals[n] = c
    c = originals[70]
    pixels = [v for v in c.crop((48, 207, 54, 214)).getdata() if v[3] >= 240]
    if not pixels:
        raise ValueError("Missing original drawer wood")
    color = tuple(round(sum(v[j] for v in pixels) / len(pixels)) for j in range(3)) + (
        255,
    )
    images[P + "wood"] = Image.new("RGBA", (8, 8), color)
    for n, c in originals.items():
        # A solid board cannot inherit a cutout from the sprite silhouette or antialiasing margin.
        base = Image.new("RGBA", c.size, color)
        base.alpha_composite(c)
        base.putalpha(255)
        images[P + "source" + str(n)] = base
    c = originals[70]
    grain = Image.new("RGBA", (64, 24))
    for j in range(24):
        z = 0.31 - (j + 0.5) * 0.285 / 24
        for i in range(64):
            x = -0.45 + (i + 0.5) * 0.85 / 64
            sx, sy = projection((x, 0.04, z))
            # The rear/undersides share actual horizontal wood grain, without printed knobs.
            if -0.10 < x < 0.08 and 0.225 < z < 0.285:
                sx, sy = projection((x + 0.19, 0.04, z))
            v = c.getpixel((round(sx), round(sy)))
            if v[3] < 220:
                raise ValueError("Rectified solid wood crosses source edge")
            grain.putpixel((i, j), v[:3] + (255,))
    images[P + "grain"] = grain
    for n, rect in [(70, (71, 104, 75, 115)), (71, (55, 106, 57, 111))]:
        strip = originals[n].crop(rect)
        if min(strip.getchannel("A").getdata()) < 220:
            raise ValueError("Clean post finish crosses source silhouette")
        for side in (0, 1):
            q = Image.new("RGBA", (4, 64))
            for j in range(64):
                z = 1.245 - (j + 0.5) * 0.91 / 64
                gain = 1 if z > 1.07 else 0.80
                for i in range(4):
                    v = strip.getpixel(
                        (min(strip.width - 1, i * strip.width // 4), j % strip.height)
                    )
                    q.putpixel((i, j), tuple(round(a * gain) for a in v[:3]) + (255,))
            images[P + "post" + str(n) + "_" + str(side)] = q
    gold = [
        v
        for v in c.crop((54, 202, 65, 211)).getdata()
        if v[3] >= 240 and v[0] > v[1] > v[2] and v[0] > 90 and v[1] > 65
    ]
    if not gold:
        raise ValueError("Missing original brass knob paint")
    images[P + "brass"] = Image.new(
        "RGBA",
        (8, 8),
        tuple(round(sum(v[j] for v in gold) / len(gold)) for j in range(3)) + (255,),
    )


def box(m, x0, x1, y0, y1, z0, z1, key="grain"):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, P + key)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
    return start


def paint(m, i, angle=0, source=70):
    ps, k, u = m.faces[i]
    a = math.radians(angle)
    uv = []
    for x, y, z in ps:
        sx, sy = projection(
            (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
        )
        uv.append((sx / 127, sy / 255))
    m.faces[i] = (ps, P + "source" + str(source), uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original timber shelf facings required")
    textures(images, source_art)
    m = Mesh()
    # Low drawer cabinet is one finite body; its recessed front has an attached frame and panel.
    b = box(m, -0.50, 0.45, -0.47, 0.025, 0, 0.335)
    paint(m, b + 1)
    paint(m, b + 5)
    paint(m, b + 4, 270, 71)
    # Front frame belongs to the cabinet, with a real inset center drawer face.
    for args in [
        (-0.50, -0.475, 0.025, 0.049, 0.025, 0.330),
        (0.425, 0.45, 0.025, 0.049, 0.025, 0.330),
        (-0.475, 0.425, 0.025, 0.049, 0.025, 0.045),
        (-0.475, 0.425, 0.025, 0.049, 0.305, 0.330),
    ]:
        b = box(m, *args)
        paint(m, b + 3)
    b = box(m, -0.475, 0.425, 0.025, 0.040, 0.045, 0.305)
    paint(m, b + 3)
    # The two rear posts support both boards and rise above the upper shelf.
    for side, x in enumerate((-0.32, 0.31)):
        b = box(m, x - 0.032, x + 0.032, -0.475, -0.410, 0.335, 1.245)
        paint(m, b + 1)
        for j in (2, 3, 4, 5):
            ps, k, u = m.faces[b + j]
            coord = 0 if j in (2, 3) else 1
            lo = min(q[coord] for q in ps)
            hi = max(q[coord] for q in ps)
            m.faces[b + j] = (
                ps,
                P + ("post71_" if j == 4 else "post70_") + str(side),
                [((q[coord] - lo) / (hi - lo), (1.245 - q[2]) / 0.91) for q in ps],
            )
    # Two full-width real timber shelves, with unobstructed air below each board.
    for z in (0.700, 1.055):
        b = box(m, -0.49, 0.45, -0.47, -0.10, z - 0.032, z)
        for j in (1, 3, 5):
            paint(m, b + j)
        paint(m, b + 4, 270, 71)
    # Source-observed pair of small round brass knobs near the drawer's upper center.
    for x in (-0.065, 0.035):
        m.segment((x, 0.040, 0.255), (x, 0.060, 0.255), 0.010, P + "brass", 8)
        m.ellipsoid(x, 0.063, 0.255, 0.016, 0.009, 0.016, P + "brass", 8, 4)
    m.smooth([P + "brass"])
    return (
        m.transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Weathered timber tool shelves with two open full-width boards, two tall attached rear posts, low framed drawer cabinet and two small brass knobs; original opposing-side grain recovered",
    )
