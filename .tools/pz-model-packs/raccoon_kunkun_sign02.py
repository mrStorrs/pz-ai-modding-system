"""Three original graphic sign sections on one shallow supported panel."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {f"shisan_poster_{i}" for i in range(13, 16)}
PREFIX = "kunkun_sign02_"
K = 78.383666
BACK = -0.5
FRONT = BACK + 0.001
LEFT = FRONT + (24 - 64) / 64
RIGHT = FRONT + (217 - 64) / 64
BOTTOM = (192 + 64 * FRONT - 151.5) / K
TOP = (192 + 64 * FRONT - 29.25) / K
SOURCE_PLANE_Y = FRONT
LIFT = 0.0


def original(art):
    src = Image.new("RGBA", (320, 384))
    for n in sorted(NAMES):
        v, im = art[n]
        gx = int(n.rsplit("_", 1)[1]) - 13
        src.alpha_composite(im, (v[4] + 64 * gx, v[5] + 32 * gx))
    return src


def materials(images, art):
    if PREFIX + "print13" in images:
        return
    pale = []
    for name in sorted(NAMES):
        values, original_image = art[name]
        src = original_image.copy()
        w, h = src.size
        known = {}
        queue = deque()
        for y in range(h):
            for x in range(w):
                c = src.getpixel((x, y))
                if c[3] >= 220:
                    known[x, y] = c[:3] + (255,)
                    queue.append((x, y))
                    if min(c[:3]) > 130 and max(c[:3]) - min(c[:3]) < 65:
                        pale.append(c)
        assert known
        seeds = list(known)
        while queue:
            x, y = queue.popleft()
            for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in known:
                    known[p] = known[x, y]
                    queue.append(p)
        src.putdata(
            [
                tuple(min(255, round(c / 0.79)) for c in known[x, y][:3]) + (255,)
                for y in range(h)
                for x in range(w)
            ]
        )
        rect = src.transpose(Image.Transpose.ROTATE_270)
        tex = Image.new("RGBA", (h + 2, w + 2))
        tex.paste(rect, (1, 1))
        tex.paste(rect.crop((0, 0, 1, w)), (0, 1))
        tex.paste(rect.crop((h - 1, 0, h, w)), (h + 1, 1))
        tex.paste(tex.crop((0, 1, h + 2, 2)), (0, 0))
        tex.paste(tex.crop((0, w, h + 2, w + 1)), (0, w + 1))
        gx = int(name.rsplit("_", 1)[1]) - 13
        tex.info.update(
            source_seeds=seeds,
            source_rect=(values[4] + 64 * gx, values[5] + 32 * gx, w, h),
        )
        images[PREFIX + "print" + name.rsplit("_", 1)[1]] = tex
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
    uv = [(0, 1), (0, 0), (1, 0), (1, 1)]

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
        raise ValueError("All three original sign grid sections are required")
    materials(images, source_art)
    m = whole()
    gx = int(props["SpriteGridPos"].split(",")[0])
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        verts = list(zip(ps, uv))
        if gx < 2:
            verts = clip_polygon(verts, 1, -1, ((89 if gx == 0 else 152) - 64) / 64)
        if gx > 0:
            verts = clip_polygon(verts, -1, 1, -((89 if gx == 1 else 152) - 64) / 64)
        verts = clean_polygon(verts)
        if key == PREFIX + "print":
            key = PREFIX + "print" + name.rsplit("_", 1)[1]
            x0, y0, w, h = images[key].info["source_rect"]
            verts = [
                (
                    p,
                    (
                        (0.5 + h - (224 + 32 * (p[0] + p[1]) - K * p[2] - y0))
                        / (h + 1),
                        (0.5 + (64 + 64 * (p[0] - p[1]) - x0)) / (w + 1),
                    ),
                )
                for p, old_uv in verts
            ]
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
        "Original colorful graphic sign on one shallow wall-contact printed panel, exclusive original grid section and direct original-source projection with measured lateral overhang",
    )
