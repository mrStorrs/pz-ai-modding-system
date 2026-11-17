"""Finite two-cell five-sword display rack reconstructed from four original views."""

import json, math
from pathlib import Path
from PIL import Image, ImageEnhance
from model_geometry import Mesh, Atlas
from mesh_clip import partition

SOURCE_HASHES = {
    "shisan_otherfurniture_120": "f5765de4a4bdec225987ce0e8b3b20080d097c7415be43c5717f53d49e7de3b9",
    "shisan_otherfurniture_121": "c7ef8c78c6a239f17b87551728d333572bea7c2fd48367b27d21383f78feb0a5",
    "shisan_otherfurniture_122": "dcc8950fdc6e2deac1bdcbec7a1052fc9c6e2bc259abe710feebd95c0ebc536a",
    "shisan_otherfurniture_123": "e88ee4e110558dce0ca2089a63ab7f76032f3deb0111f968063ff3f4ad536b8d",
    "shisan_otherfurniture_124": "9787df8fb72d4b29202bff536e69cdcb7a30910d1e078f5d5a1a70b672a28fe6",
    "shisan_otherfurniture_125": "d69a03fa6bef9fab82f912f75fb0ae41e959e41927c9b798592d6ba33984b1ba",
    "shisan_otherfurniture_126": "09a1c02f4203da885fc8745be8a5e36268fd28ee632f5706143716ee11d77801",
    "shisan_otherfurniture_127": "e062aa0df2f026c37ffc4459c73e81f195eccf3d65c248afb1ceaa04090d7a95",
}
NAMES = tuple("shisan_otherfurniture_" + str(i) for i in range(120, 128))
P = "sword_rack_"


def flat(images, k, c):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), c + (255,))
    return k


def textures(images, art):
    if P + "wood" in images:
        return
    canvases = {}
    for n in NAMES:
        v, im = art[n]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        canvases[n] = c
    source = Image.new("RGBA", (256, 320))
    source.alpha_composite(canvases[NAMES[0]], (0, 0))
    source.alpha_composite(canvases[NAMES[1]], (64, 32))
    # Sample opaque center strips; surrounding shadows and rails stay off the finish.
    for i, (x0, y0, x1) in enumerate(
        (
            (68, 95, 174),
            (68, 118, 167),
            (66, 139.5, 171),
            (63, 162, 160),
            (56, 185, 163),
        )
    ):
        im = Image.new("RGBA", (256, 12))
        pix = im.load()
        for xx in range(256):
            x = x0 + (x1 - x0) * xx / 255
            y = y0 + 0.5 * (x - x0)
            for yy in range(12):
                sy = y + (yy / 11 - 0.5) * 3.0
                rgb = source.getpixel((round(x), round(sy)))
                if rgb[3] < 180:
                    candidates = [
                        source.getpixel((round(x), round(sy + d)))
                        for d in (-1, 1, -2, 2)
                    ]
                    rgb = max(candidates, key=lambda c: c[3])
                pix[xx, yy] = rgb[:3] + (255,)
        images[P + "sword" + str(i)] = im
    panel = canvases[NAMES[0]].transform(
        (96, 24), Image.Transform.QUAD, (90, 212, 90, 217, 102, 223, 102, 218)
    )
    assert panel.getchannel("A").getextrema()[0] > 250
    panel.putalpha(255)
    images[P + "panel"] = ImageEnhance.Brightness(panel).enhance(1.1)
    crop = canvases[NAMES[0]].crop((77, 132, 80, 141))
    assert crop.getchannel("A").getextrema()[0] > 200
    crop.putalpha(255)
    images[P + "wood"] = ImageEnhance.Brightness(
        crop.transpose(Image.Transpose.ROTATE_90).resize((96, 12))
    ).enhance(1.5)


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        rs = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        axes = [j for j in range(3) if rs[j] > 1e-8]
        a = max(axes, key=lambda j: rs[j])
        b = next(j for j in axes if j != a)
        m.faces[i] = (
            ps,
            ma,
            [
                (
                    (p[a] - min(q[a] for q in ps)) / rs[a],
                    1 - (p[b] - min(q[b] for q in ps)) / rs[b],
                )
                for p in ps
            ],
        )


def extrude(m, profile, y0, y1, k):
    # Convex sections only; bevels/cut profiles are modeled as connected finite sections.
    m.face([(x, y1, z) for x, z in profile[::-1]], k)
    m.face([(x, y0, z) for x, z in profile], k)
    for i, (x, z) in enumerate(profile):
        xx, zz = profile[(i + 1) % len(profile)]
        m.face(
            [(x, y1, z), (xx, y1, zz), (xx, y0, zz), (x, y0, z)],
            k,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def axis_body(m, x0, x1, y, z, ry, rz, k, u0=0, u1=1, curve=0.018, n=8):
    rows = []
    steps = 8 if curve else 1
    for j in range(steps + 1):
        t = j / steps
        x = x0 + (x1 - x0) * t
        zz = z + curve * (t - 0.5) ** 2 * 4
        # Rounded oval scabbards keep real depth rather than billboard silhouettes.
        rows.append(
            [
                (
                    x,
                    y + ry * math.cos(a * math.tau / n),
                    zz + rz * math.sin(a * math.tau / n),
                )
                for a in range(n)
            ]
        )
    m.face(rows[0][::-1], k)
    m.face(rows[-1], k)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            q = (i + 1) % n
            u = u0 + (u1 - u0) * j / steps
            v = u0 + (u1 - u0) * (j + 1) / steps
            m.face(
                [a[i], a[q], b[q], b[i]],
                k,
                [
                    (u, (math.sin(i * math.tau / n) + 1) / 2),
                    (u, (math.sin(q * math.tau / n) + 1) / 2),
                    (v, (math.sin(q * math.tau / n) + 1) / 2),
                    (v, (math.sin(i * math.tau / n) + 1) / 2),
                ],
            )


def collar(m, x, y, z, ry, rz, w, k):
    axis_body(m, x - w / 2, x + w / 2, y, z, ry, rz, k, curve=0, n=8)


def whole(images, art, back=False, side=False):
    textures(images, art)
    wood = P + "wood"
    gold = flat(images, "gold", (161, 124, 45))
    steel = flat(images, "steel", (171, 173, 172))
    dark = flat(images, "dark", (27, 24, 23))
    red = flat(images, "red", (137, 22, 20))
    m = Mesh()
    for x in (0.20, 1.40):
        extrude(
            m,
            [
                (x - 0.045, 0),
                (x + 0.045, 0),
                (x + 0.045, 1.80),
                (x + 0.024, 1.85),
                (x - 0.030, 1.85),
                (x - 0.045, 1.80),
            ],
            -0.19,
            -0.11,
            wood,
        )
        # Feet extend across the shallow rack depth and taper up into each post.
        part = Mesh()
        profile = [
            (-0.20, 0),
            (0.14, 0),
            (0.12, 0.065),
            (0.045, 0.16),
            (-0.045, 0.16),
            (-0.17, 0.065),
        ]
        extrude(part, profile, x - 0.045, x + 0.045, wood)
        # Profile extrusion axes are swapped with a proper rotation into the foot direction.
        for ps, k, uv in part.faces:
            m.face([(b, -a - 0.15, z) for a, b, z in ps], k, uv)
        for zz in (0.12, 0.36, 0.96, 1.77):
            m.segment((x, -0.12, zz), (x, -0.105, zz), 0.008, steel, 6)
    for z, h in ((0.10, 0.25), (0.89, 0.065), (1.73, 0.065)):
        box(m, 0.20, 1.40, -0.20, -0.14, z, z + h, P + "panel" if z == 0.10 else wood)
    for x in [0.22 + i * 0.15 for i in range(8)]:
        box(
            m,
            x,
            x + 0.004,
            -0.139,
            -0.136,
            0.10,
            0.35,
            flat(images, "board_joint", (101, 44, 21)),
        )
    # The timber frame stands behind the swords; upper posts lean slightly toward their hooks.
    frame = Mesh()
    for ps, k, uv in m.faces:
        frame.face([(x - 0.1 + 0.04 * z, y - 0.1, z * 0.935) for x, y, z in ps], k, uv)
    m = frame
    frame_count = len(m.faces)
    for x in (0.17, 1.37):
        for z in (0.54, 0.84, 1.13, 1.43, 1.73):
            points = [
                (x, -0.25, z - 0.04),
                (x, 0.07, z - 0.04),
                (x, 0.14, z + 0.025),
                (x, 0.14, z + 0.065),
            ]
            for a, b in zip(points, points[1:]):
                m.segment(a, b, 0.026, wood, 6)
    sword_start = len(m.faces)
    specs = [
        (0.18, 1.79, 1.73, 1),
        (0.18, 1.68, 1.43, 0),
        (0.16, 1.73, 1.13, 0),
        (0.05, 1.56, 0.84, 1),
        (0.04, 1.61, 0.54, 0),
    ]
    for i, (a, b, z, right) in enumerate(specs):
        y = 0.07
        material = P + "sword" + str(i)
        g = gold if i in (0, 2, 3) else steel
        guard = b - 0.31 if right else a + 0.30
        if right:
            axis_body(
                m, a, guard - 0.007, y, z, 0.022, 0.040, material, 0, 0.80, curve=0.018
            )
            axis_body(
                m, guard + 0.007, b, y, z, 0.024, 0.029, material, 0.80, 1, curve=0
            )
            tip = a + 0.015
            pom = b - 0.012
        else:
            axis_body(
                m, guard + 0.007, b, y, z, 0.022, 0.040, material, 0.19, 1, curve=0.018
            )
            axis_body(
                m, a, guard - 0.007, y, z, 0.024, 0.030, material, 0, 0.19, curve=0
            )
            tip = b - 0.015
            pom = a + 0.012
        collar(m, guard, y, z, 0.041, 0.052, 0.018, g)
        collar(m, pom, y, z, 0.031, 0.043, 0.035, g)
        collar(m, tip, y, z + 0.016, 0.024, 0.036, 0.045, g)
        # Grip wraps retain bounded metal decoration without baking the entire weapon shadow.
        for j in range(5):
            xx = (guard + 0.045 + j * 0.045) if right else (a + 0.045 + j * 0.045)
            collar(m, xx, y, z, 0.025, 0.031, 0.008, g if i != 1 else dark)
    # Red tassel is visible on the top sword in both source fronts and backs.
    for xx in (0.99, 1.03):
        m.segment((xx, 0.10, 1.73), (xx - 0.01, 0.105, 1.55), 0.006, red, 5)
        m.segment((xx - 0.01, 0.105, 1.55), (xx + 0.005, 0.105, 1.51), 0.010, red, 5)
    if back:
        for i in range(frame_count, len(m.faces)):
            ps, k, uv = m.faces[i]
            m.faces[i] = ([(x, y, z - 0.30) for x, y, z in ps], k, uv)
    if side:
        for i in range(sword_start, len(m.faces)):
            ps, k, uv = m.faces[i]
            m.faces[i] = ([(x - 0.25, y, z) for x, y, z in ps], k, uv)
    return m.smooth([P + "sword" + str(i) for i in range(5)])


def partition_smooth(mesh, props):
    out = Mesh()
    for i, (points, k, uv) in enumerate(mesh.faces):
        face = Mesh()
        face.face(points, k, uv)
        part = partition(face, props)
        normals = mesh.face_normals.get(i)
        for ps, ma, tex in part.faces:
            ns = None
            if normals:
                ns = []
                for point in ps:
                    found = None
                    for j, a in enumerate(points):
                        b = points[(j + 1) % len(points)]
                        d = [b[q] - a[q] for q in range(3)]
                        dd = sum(v * v for v in d)
                        if dd < 1e-16:
                            continue
                        t = sum((point[q] - a[q]) * d[q] for q in range(3)) / dd
                        if (
                            -0.00001 <= t <= 1.00001
                            and sum((point[q] - a[q] - t * d[q]) ** 2 for q in range(3))
                            < 1e-10
                        ):
                            v = [
                                normals[j][q]
                                + t
                                * (normals[(j + 1) % len(points)][q] - normals[j][q])
                                for q in range(3)
                            ]
                            length = math.sqrt(sum(a * a for a in v))
                            found = tuple(a / length for a in v)
                            break
                    assert found is not None, ("normal interpolation", point)
                    ns.append(found)
            out.face(ps, ma, tex, ns)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert source_art is not None
    assert art_hash(values, image) == SOURCE_HASHES[name], (name, "source drift")
    f = props["Facing"]
    mesh = whole(images, source_art, f in ("N", "W"), f in ("E", "W"))
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0))
    if f == "E":
        mesh = mesh.transformed(270)
        cells = ((0, 0), (0, 1))
    elif f == "N":
        mesh = mesh.transformed(180)
    elif f == "W":
        mesh = mesh.transformed(90)
        cells = ((0, 0), (0, 1))
    calibration = {
        "S": (0.95, 1.02, 0.001171875, 0.051953125),
        "E": (0.90, 0.9945, 0.031640625, 1.394921875),
        "N": (0.975, 0.882, 1.2453125, 0.13984375),
        "W": (0.95, 0.8925, 0.1357421875, -0.2060546875),
    }
    xy, sz, dx, dy = calibration[f]
    out = Mesh()
    for i, (ps, k, uv) in enumerate(mesh.faces):
        normals = None
        if i in mesh.face_normals:
            normals = []
            for nx, ny, nz in mesh.face_normals[i]:
                v = (nx / xy, ny / xy, nz / sz)
                length = math.sqrt(sum(a * a for a in v))
                normals.append(tuple(a / length for a in v))
        out.face([(x * xy + dx, y * xy + dy, z * sz) for x, y, z in ps], k, uv, normals)
    mesh = out
    p = dict(props)
    p["_GridCells"] = cells
    return (
        partition_smooth(mesh.transformed(dx=-gx, dy=-gy), p),
        "Finite five-sword decorated display rack with separate sheath/grip/guard/cord fittings",
    )
