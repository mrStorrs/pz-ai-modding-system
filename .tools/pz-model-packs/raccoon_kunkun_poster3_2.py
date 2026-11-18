"""Original three-cell printed mural on thin wall-contact paper."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_poster_{i}" for i in range(2, 5)}
P = "kunkun_poster3_2_"
BACK = -0.5
FRONT = -0.499
SOURCE_Q = -0.4375
LEFT = -0.5
RIGHT = 2.5
BOTTOM = 0.0
TOP = 2.4494896
K = 78.383666


def original(art):
    im = Image.new("RGBA", (320, 350))
    for i in range(3):
        v, src = art[f"shisan_poster_{i+2}"]
        im.alpha_composite(src, (v[4] + 64 * i, v[5] + 32 * i))
    return im


def materials(images, art):
    if P + "print" in images:
        return
    src = original(art)
    pixels = {}
    queue = deque()
    colors = []
    for y in range(src.height):
        for x in range(src.width):
            c = src.getpixel((x, y))
            if c[3] >= 220:
                pixels[x, y] = c[:3] + (255,)
                queue.append((x, y))
                colors.append(c[:3])
    assert pixels, "No original paper print"
    while queue:
        x, y = queue.popleft()
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < src.width and 0 <= q[1] < src.height and q not in pixels:
                pixels[q] = pixels[x, y]
                queue.append(q)
    src.putdata([pixels[x, y] for y in range(src.height) for x in range(src.width)])
    rect = src.crop((60, 2, 252, 290))
    rect = rect.point(lambda c: min(255, round(c / 0.79)))
    rect.putalpha(255)
    tex = Image.new("RGBA", (194, 290))
    tex.paste(rect, (1, 1))
    tex.paste(rect.crop((0, 0, 1, 288)), (0, 1))
    tex.paste(rect.crop((191, 0, 192, 288)), (193, 1))
    tex.paste(tex.crop((0, 1, 194, 2)), (0, 0))
    tex.paste(tex.crop((0, 288, 194, 289)), (0, 289))
    images[P + "print"] = tex
    # The unseen paper reverse continues the pale stock visible in the print.
    pale = [c for c in colors if min(c) > 200 and max(c) - min(c) < 12]
    assert pale
    rgb = tuple(round(sum(c[j] for c in pale) / len(pale)) for j in range(3))
    images[P + "back"] = Image.new("RGBA", (2, 2), rgb + (255,))
    images[P + "edge"] = Image.new("RGBA", (2, 2), rgb + (255,))


def source_uv(p):
    x, y, z = p
    px = 64 * (x - SOURCE_Q) + 64
    py = 224 + 32 * (x + SOURCE_Q) - K * z
    return ((px - 60 + 1) / 193, (py - 2 + 1) / 289)


def whole():
    m = Mesh()

    def face(ps, key, uv):
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(q * q for q in n))
        n = tuple(q / length for q in n)
        for i in range(1, len(ps) - 1):
            m.face(
                [ps[0], ps[i], ps[i + 1]], P + key, [uv[0], uv[i], uv[i + 1]], [n] * 3
            )

    for i in range(3):
        x0 = LEFT + i
        x1 = x0 + 1
        front = [
            (x0, FRONT, BOTTOM),
            (x0, FRONT, TOP),
            (x1, FRONT, TOP),
            (x1, FRONT, BOTTOM),
        ]
        back = [(x, BACK, z) for x, y, z in front]
        face(front, "print", [source_uv(p) for p in front])
        face(back[::-1], "back", [(0.5, 0.5)] * 4)
        for edge in [1, 3] + ([0] if i == 0 else []) + ([2] if i == 2 else []):
            j = (edge + 1) % 4
            face(
                [front[j], front[edge], back[edge], back[j]],
                "edge",
                [(0, 0), (1, 0), (1, 1), (0, 1)],
            )

    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All three original sections are required")
    materials(images, source_art)
    gx = int(props["SpriteGridPos"].split(",")[0])
    out = Mesh()
    m = whole()
    for fi, (ps, key, uv) in enumerate(m.faces):
        center = sum(p[0] for p in ps) / len(ps)
        if (
            gx - 0.5 < center < gx + 0.5
            or gx == 0
            and abs(center - LEFT) < 1e-8
            or gx == 2
            and abs(center - RIGHT) < 1e-8
        ):
            out.face([(p[0] - gx, p[1], p[2]) for p in ps], key, uv, m.face_normals[fi])
    return (
        out,
        "Original continuous KunKun lime/pink portrait and lettering printed on finite floor-to-storey north-wall paper; exclusive three-cell ownership; source drawing-plane q differs explicitly from physical wall-contact p",
    )
