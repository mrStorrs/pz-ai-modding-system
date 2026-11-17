"""Armless charcoal vinyl booth seat with raked back, rounded pads and original worn rear."""

import math
from PIL import Image
from model_geometry import Mesh

SOURCE_HASHES = {
    "shisan_bar_104": "facdbd6f960a2b328256b80e2e056b77c606267f6d45ee32dc9bb6f33b8440a7",
    "shisan_bar_105": "37dd7b065300d8b031dd98ff135471b662493af258f54925d4c6b49155a42c7f",
    "shisan_bar_106": "bee8ff7357ebd647cd8561d88a8f18c226928a06817e8f5ca058b4e105a520cc",
    "shisan_bar_107": "e84741b6dcb4768b60b8b4425a03f01d1160c201f672fa24fe0ed5ff60102681",
}
NAMES = tuple("shisan_bar_" + str(i) for i in range(104, 108))
P = "bar_couch_"
X0 = -0.565
X1 = 0.415
ANCHORS = {
    "S": (0, 0),
    "E": (-0.04375, -0.175),
    "N": (-0.1378125, -0.0734375),
    "W": (-0.0809375, 0.0034375),
}


def material(images, k, c):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (4, 4), c + (255,))
    return k


def materials(images, art):
    if all(
        P + k in images
        for k in ("side", "cap", "cap_rear", "crease", "dark", "end_L", "end_R")
    ):
        return
    canvases = {}
    for n in NAMES:
        v, im = art[n]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        canvases[n] = c
    # These fields contain upholstery or rear finish only, without foreground furniture.
    crops = [
        ("seat_S", 104, (45, 176, 12, 193, 76, 225, 109, 208), (128, 80), 0.95),
        ("seat_E", 105, (11, 204, 43, 221, 111, 187, 79, 170), (128, 80), 0.95),
        ("back_S", 104, (51, 119, 46, 170, 105, 200, 112, 149), (128, 112), 0.86),
        ("back_E", 105, (8, 144, 12, 201, 72, 171, 65, 116), (128, 112), 0.83),
        ("rear_N", 106, (62, 173, 62, 249, 2, 219, 2, 143), (96, 128), 0.79),
        ("rear_W", 107, (124, 142, 124, 219, 63, 249, 63, 172), (96, 128), 0.755),
        ("base_S", 104, (16, 202, 16, 212, 73, 241, 73, 231), (96, 24), 0.79),
        ("base_E", 105, (44, 230, 44, 240, 108, 208, 108, 198), (96, 24), 0.755),
        ("seat_front_S", 104, (13, 193, 13, 200, 75, 231, 75, 224), (96, 24), 0.83),
        ("seat_front_E", 105, (43, 221, 43, 229, 110, 195, 110, 187), (96, 24), 0.83),
    ]
    for key, idx, quad, size, shade in crops:
        c = canvases["shisan_bar_" + str(idx)].transform(
            size, Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
        )
        # Opaque interiors are extended only within a local upholstery field.
        raw = c.copy()
        px = c.load()
        for yy in range(c.height):
            for xx in range(c.width):
                rgb = raw.getpixel((xx, yy))
                if rgb[3] < 220:
                    valid = [
                        raw.getpixel((a, b))
                        for a in range(max(0, xx - 4), min(c.width, xx + 5))
                        for b in range(max(0, yy - 4), min(c.height, yy + 5))
                        if raw.getpixel((a, b))[3] >= 220
                    ]
                    if valid:
                        rgb = min(
                            valid,
                            key=lambda p: sum(abs(p[j] - rgb[j]) for j in range(3)),
                        )
                px[xx, yy] = tuple(min(255, round(q / shade)) for q in rgb[:3]) + (255,)
        images[P + key] = c
    for key, idx, box, shade in (
        ("end_R", 104, (106, 137, 124, 230), 0.755),
        ("end_L", 105, (2, 136, 21, 236), 0.79),
    ):
        crop = canvases["shisan_bar_" + str(idx)].crop(box)
        raw = crop.copy()
        opaque = [
            (x, y, raw.getpixel((x, y)))
            for y in range(raw.height)
            for x in range(raw.width)
            if raw.getpixel((x, y))[3] > 220
        ]
        for y in range(crop.height):
            for x in range(crop.width):
                c = raw.getpixel((x, y))
                if c[3] < 220:
                    c = min(opaque, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[2]
                crop.putpixel(
                    (x, y), tuple(min(255, round(v / shade)) for v in c[:3]) + (255,)
                )
        images[P + key] = crop.resize((crop.width * 2, crop.height * 2))
    side = canvases[NAMES[0]].crop((117, 155, 120, 193))
    assert side.getchannel("A").getextrema()[0] > 220
    side.putdata(
        [
            tuple(min(255, round(v / 0.77)) for v in p[:3]) + (255,)
            for p in side.getdata()
        ]
    )
    images[P + "side"] = side.resize((16, 96))
    material(images, "cap", (70, 78, 96))
    material(images, "cap_rear", (43, 39, 31))
    material(images, "crease", (20, 22, 23))
    material(images, "dark", (24, 24, 23))


def smooth(m):
    totals = {}
    for ps, k, uv in m.faces:
        a, b, c = ps[:3]
        v = [
            (b[(i + 1) % 3] - a[(i + 1) % 3]) * (c[(i + 2) % 3] - a[(i + 2) % 3])
            - (b[(i + 2) % 3] - a[(i + 2) % 3]) * (c[(i + 1) % 3] - a[(i + 1) % 3])
            for i in range(3)
        ]
        length = math.sqrt(sum(q * q for q in v))
        assert length > 1e-12
        for p in ps:
            key = tuple(round(q, 7) for q in p)
            target = totals.setdefault(key, [0, 0, 0])
            for i in range(3):
                target[i] += v[i] / length
    for j, (ps, k, uv) in enumerate(m.faces):
        normals = []
        for p in ps:
            v = totals[tuple(round(q, 7) for q in p)]
            length = math.sqrt(sum(q * q for q in v))
            normals.append(tuple(q / length for q in v))
        m.face_normals[j] = normals
    return m


def rounded(bounds, r, keys, back=False, sub=9):
    m = Mesh()
    template = Mesh()
    template.box(*bounds, "template")
    cent = [sum(bounds[2 * i : 2 * i + 2]) / 2 for i in range(3)]
    half = [(bounds[2 * i + 1] - bounds[2 * i]) / 2 for i in range(3)]
    r = min(r, min(half) * 0.95)

    def point(p):
        q = [p[i] - cent[i] for i in range(3)]
        core = [max(-half[i] + r, min(half[i] - r, q[i])) for i in range(3)]
        v = [q[i] - core[i] for i in range(3)]
        length = math.sqrt(sum(a * a for a in v))
        out = [cent[i] + core[i] + r * v[i] / length for i in range(3)]
        if back:
            h = (out[2] - 0.33) / 0.665
            out[1] += (
                0.003
                * math.sin(out[0] * 51 + h * 5)
                * math.sin(math.pi * max(0, min(1, h)))
                * max(0, q[1] / half[1])
            )
            out[1] += -0.25 - 0.27 * (out[2] - 0.33)
        else:
            out[2] += (
                0.004
                * math.sin(out[0] * 28 + out[1] * 9)
                * math.sin(math.pi * (out[1] - bounds[2]) / (bounds[3] - bounds[2]))
                * max(0, q[2] / half[2])
            )
        return tuple(out)

    for face, _, unused in template.faces:
        axis = next(
            i
            for i in range(3)
            if max(p[i] for p in face) - min(p[i] for p in face) < 1e-8
        )
        positive = face[0][axis] > cent[axis]
        key = keys.get((axis, positive), keys["other"])
        a, b, c, d = face
        rows = []
        axes = (0, 1) if axis == 2 else (0, 2) if axis == 1 else (1, 2)

        def uv(p):
            return (
                (p[axes[0]] - bounds[axes[0] * 2]) / (2 * half[axes[0]]),
                (
                    1 - (p[axes[1]] - bounds[axes[1] * 2]) / (2 * half[axes[1]])
                    if axes[1] == 2
                    else (p[1] - bounds[2]) / (2 * half[1])
                ),
            )

        for j in range(sub + 1):
            v = j / sub
            row = []
            for i in range(sub + 1):
                u = i / sub
                p = [
                    (1 - v) * ((1 - u) * a[q] + u * b[q])
                    + v * ((1 - u) * d[q] + u * c[q])
                    for q in range(3)
                ]
                row.append((point(p), uv(p)))
            rows.append(row)
        for j in range(sub):
            for i in range(sub):
                vs = [rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]]
                for ids in ((0, 1, 2), (0, 2, 3)):
                    m.face([vs[q][0] for q in ids], key, [vs[q][1] for q in ids])
    return smooth(m)


def ear(profile):
    todo = list(range(len(profile)))
    out = []
    while len(todo) > 3:
        found = False
        for j, b in enumerate(todo):
            a = todo[j - 1]
            c = todo[(j + 1) % len(todo)]
            p, q, r = [profile[k] for k in (a, b, c)]
            cross = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (
                w[0] - u[0]
            )
            if cross(p, q, r) <= 1e-12:
                continue
            if any(
                all(
                    cross(u, v, profile[k]) >= -1e-12
                    for u, v in ((p, q), (q, r), (r, p))
                )
                for k in todo
                if k not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            todo.pop(j)
            found = True
            break
        assert found, "non-simple frame profile"
    return out + [tuple(todo)]


def frame(m, rear):
    profile = [
        (-0.525, 0),
        (-0.27, 0),
        (-0.27, 0.20),
        (-0.43, 1.015),
        (-0.455, 1.015),
        (-0.48, 0.998),
        (-0.497, 1.01),
        (-0.51, 1.025),
        (-0.525, 1.015),
    ]
    for x, reverse in ((X0, True), (X1, False)):
        for ids in ear(profile):
            ps = [(x, *profile[i]) for i in ids]
            ps = ps[::-1] if reverse else ps
            uv = []
            for xx, y, z in ps:
                if reverse:
                    dx, dy = ANCHORS["E"]
                    sx = 64 * (xx + y) + 64 + 64 * (dx - dy)
                    sy = 224 + 32 * (y - xx) - 78.383666 * z + 32 * (dx + dy)
                    u = (sx - 2) / 19
                    v = (sy - 136) / 100
                else:
                    dx, dy = ANCHORS["S"]
                    sx = 64 * (xx - y) + 64 + 64 * (dx - dy)
                    sy = 224 + 32 * (xx + y) - 78.383666 * z + 32 * (dx + dy)
                    u = (sx - 106) / 18
                    v = (sy - 137) / 93
                uv.append((max(0, min(1, u)), max(0, min(1, v))))
            m.face(ps, P + ("end_L" if reverse else "end_R"), uv)
    for j, (y, z) in enumerate(profile):
        yy, zz = profile[(j + 1) % len(profile)]
        ps = [(X0, y, z), (X0, yy, zz), (X1, yy, zz), (X1, y, z)]
        key = (
            rear
            if j == 8
            else (
                P + "cap"
                if j in (3, 4)
                else (
                    P + "crease" if j == 5 else P + "cap_rear" if j >= 6 else P + "dark"
                )
            )
        )
        m.face(
            ps,
            key,
            (
                [((x - X0) / (X1 - X0), 1 - z / 1.015) for x, y, z in ps]
                if j == 8
                else [(0, 1), (1, 1), (1, 0), (0, 0)]
            ),
        )


def whole(images, art, facing):
    materials(images, art)
    view = "S" if facing in ("S", "N") else "E"
    m = Mesh()
    frame(m, P + ("rear_N" if view == "S" else "rear_W"))
    for i, (ps, k, uv) in enumerate(m.faces):
        m.faces[i] = ([(x, y, z * 1.01) for x, y, z in ps], k, uv)
    base = Mesh()
    base.box(X0 + 0.025, X1 - 0.025, -0.485, 0.255, 0, 0.19, P + "base_" + view)
    for ps, k, uv in base.faces:
        if all(abs(p[1] - 0.255) < 1e-8 for p in ps):
            uv = [((x - X0 - 0.025) / (0.93), 1 - z / 0.19) for x, y, z in ps]
        else:
            uv = (
                [((y + 0.485) / 0.74, 1 - z / 0.19) for x, y, z in ps]
                if max(p[0] for p in ps) - min(p[0] for p in ps) < 1e-8
                else [(0, 0), (1, 0), (1, 1), (0, 1)]
            )
        m.face(ps, k, uv)
    seat = rounded(
        (X0, X1, -0.29, 0.29, 0.17, 0.34),
        0.05,
        {
            "other": P + "side",
            (2, True): P + "seat_" + view,
            (2, False): P + "dark",
            (1, True): P + "seat_front_" + view,
        },
    )
    m.add(seat)
    back = rounded(
        (X0 + 0.035, X1 - 0.035, -0.06, 0.06, 0.33, 0.995),
        0.045,
        {"other": P + "side", (1, True): P + "back_" + view, (1, False): P + "dark"},
        True,
    )
    m.add(back)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert source_art is not None
    assert art_hash(values, image) == SOURCE_HASHES[name], (name, "source drift")
    facing = props["Facing"]
    m = whole(images, source_art, facing)
    angle = {"S": 0, "E": 270, "N": 180, "W": 90}[facing]
    dx, dy = ANCHORS[facing]
    return (
        m.transformed(angle, dx=dx, dy=dy),
        "Charcoal vinyl armless booth seat with rounded raked pads, head seam/channel, original worn rear and floor-seated plinth",
    )
