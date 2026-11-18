"""The two original wall-poster sections on one finite paper sheet."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {"shisan_poster_0", "shisan_poster_1"}
PREFIX = "kunkun_poster3_1_"
K = 78.383666
BACK = -0.5
FRONT = BACK + 0.001
LEFT = -0.5
RIGHT = 1.5
BOTTOM = 0.0
TOP = 2.4494896
SOURCE_REFERENCE_Y = -0.4375
LIFT = 0.0


def original(art):
    src = Image.new("RGBA", (256, 320))
    for n in sorted(NAMES):
        v, im = art[n]
        gx = int(n.rsplit("_", 1)[1])
        src.alpha_composite(im, (v[4] + 64 * gx, v[5] + 32 * gx))
    return src


def materials(images, art):
    if PREFIX + "print" in images:
        return
    src = original(art)
    known = {}
    queue = deque()
    # Recover only actual paper pixels, not an unrelated rectangular image area.
    for y in range(src.height):
        for x in range(src.width):
            c = src.getpixel((x, y))
            if c[3] >= 220:
                known[x, y] = c[:3] + (255,)
                queue.append((x, y))
    assert known
    seeds = list(known)
    while queue:
        x, y = queue.popleft()
        for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= p[0] < src.width and 0 <= p[1] < src.height and p not in known:
                known[p] = known[x, y]
                queue.append(p)
    src.putdata([known[x, y] for y in range(src.height) for x in range(src.width)])
    rect = src.crop((60, 2, 188, 258)).transpose(Image.Transpose.ROTATE_270)
    rect.putdata(
        [
            tuple(min(255, round(c / 0.79)) for c in p[:3]) + (255,)
            for p in rect.getdata()
        ]
    )
    tex = Image.new("RGBA", (258, 130))
    tex.paste(rect, (1, 1))
    tex.paste(rect.crop((0, 0, 1, 128)), (0, 1))
    tex.paste(rect.crop((255, 0, 256, 128)), (257, 1))
    tex.paste(tex.crop((0, 1, 258, 2)), (0, 0))
    tex.paste(tex.crop((0, 128, 258, 129)), (0, 129))
    tex.info["source_seeds"] = seeds
    images[PREFIX + "print"] = tex
    # The thin edge and unseen paper back continue the observed pale printed paper.
    pale = [
        c for c in src.getdata() if min(c[:3]) > 130 and max(c[:3]) - min(c[:3]) < 65
    ]
    assert pale
    rgb = tuple(round(sum(c[j] for c in pale) / len(pale)) for j in range(3))
    images[PREFIX + "edge"] = Image.new("RGBA", (2, 2), rgb + (255,))
    images[PREFIX + "back"] = Image.new("RGBA", (2, 2), rgb + (255,))


def whole():
    m = Mesh()
    front = [
        (LEFT, FRONT, BOTTOM),
        (LEFT, FRONT, TOP),
        (RIGHT, FRONT, TOP),
        (RIGHT, FRONT, BOTTOM),
    ]
    back = [(x, BACK, z) for x, y, z in front]
    uv = [
        (64.5 / 257, 0.5 / 129),
        (256.5 / 257, 0.5 / 129),
        (192.5 / 257, 128.5 / 129),
        (0.5 / 257, 128.5 / 129),
    ]

    def face(ps, key, coords):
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
                [ps[0], ps[i], ps[i + 1]],
                PREFIX + key,
                [coords[0], coords[i], coords[i + 1]],
                [n] * 3,
            )

    face(front, "print", uv)
    face(back[::-1], "back", [(0.5, 0.5)] * 4)
    for i in range(4):
        j = (i + 1) % 4
        face(
            [front[j], front[i], back[i], back[j]],
            "edge",
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original poster grid sections are required")
    materials(images, source_art)
    m = whole()
    gx = int(props["SpriteGridPos"].split(",")[0])
    out = Mesh()
    limit = 0.5
    for fi, (ps, key, uv) in enumerate(m.faces):
        verts = list(zip(ps, uv))
        verts = (
            clip_polygon(verts, 1, 0, limit)
            if gx == 0
            else clip_polygon(verts, -1, 0, -limit)
        )
        verts = clean_polygon(verts)
        for i in range(1, len(verts) - 1):
            tri = [verts[0], verts[i], verts[i + 1]]
            out.face(
                [(p[0] - gx, p[1], p[2]) for p, uv in tri],
                key,
                [uv for p, uv in tri],
                [m.face_normals[fi][0]] * 3,
            )
    return (
        out,
        "Original lime/pink Korean printed poster on one thin wall-contact paper sheet, exclusive original grid section and native floor-to-storey extent with documented original drawing-plane displacement",
    )
