"""Original KFC poster artwork on a finite wall-mounted printed panel."""

from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_kfc_20", "shisan_kfc_21"}
DEPTH = 0.006
FRONT_Y = -0.5 + DEPTH
X0 = 12 / 64 + FRONT_Y
WIDTH = 41.5 / 64
TOP = (224 + 32 * (X0 + FRONT_Y) - 58.5) / 78.383666
HEIGHT = 75 / 78.383666
BOTTOM = TOP - HEIGHT


def filled_source(im):
    out = im.copy()
    seen = set()
    queue = deque()
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y))[3] > 240:
                seen.add((x, y))
                queue.append((x, y))
    if not queue:
        raise ValueError("Missing opaque source poster")
    while queue:
        x, y = queue.popleft()
        for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= a < im.width and 0 <= b < im.height and (a, b) not in seen:
                seen.add((a, b))
                out.putpixel((a, b), out.getpixel((x, y))[:3] + (255,))
                queue.append((a, b))
    return out


def materials(images, art):
    prefix = "kfc_poster3_"
    keys = ("edge_20", "edge_21", "back", "print_20", "print_21")
    if all(prefix + k in images for k in keys):
        return {k: prefix + k for k in keys}
    pooled = []
    for n in sorted(NAMES):
        im = art[n][1]
        pixels = []
        for y in range(28, 70):
            for x in (1, 42):
                r, g, b, a = im.getpixel((x, y))
                if a > 240 and b > g * 1.3 and g > r * 2:
                    pixels.append((r, g, b))
        if not pixels:
            raise ValueError("Missing observed blue poster edge")
        pooled.extend(pixels)
        rgb = tuple(
            round(sum(p[j] for p in pixels) / len(pixels) / 0.85) for j in range(3)
        )
        images[prefix + "edge_" + n.rsplit("_", 1)[1]] = Image.new(
            "RGBA", (8, 8), rgb + (255,)
        )
    rgb = tuple(round(sum(p[j] for p in pooled) / len(pooled) / 0.85) for j in range(3))
    images[prefix + "back"] = Image.new("RGBA", (8, 8), rgb + (255,))
    quads = {
        "20": [(1, 0.5), (1, 75.5), (42.5, 96.25), (42.5, 21.25)],
        "21": [(1.5, 21), (1.5, 96), (43, 75.25), (43, 0.25)],
    }
    for suffix, quad in quads.items():
        im = filled_source(art["shisan_kfc_" + suffix][1])
        tex = im.transform(
            (64, 128),
            Image.Transform.QUAD,
            tuple(c for p in quad for c in p),
            Image.Resampling.BICUBIC,
        )
        light = 0.65 + 0.35 * (0.4 if suffix == "20" else 0.3)
        tex.putdata(
            [
                tuple(min(255, round(c / light)) for c in p[:3]) + (255,)
                for p in tex.getdata()
            ]
        )
        images[prefix + "print_" + suffix] = tex
    return {k: prefix + k for k in keys}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original poster facings are required")
    t = materials(images, source_art)
    m = Mesh()
    front = [
        (X0, FRONT_Y, BOTTOM),
        (X0 + WIDTH, FRONT_Y, BOTTOM),
        (X0 + WIDTH, FRONT_Y, TOP),
        (X0, FRONT_Y, TOP),
    ]
    rear = [(x, -0.5, z) for x, y, z in front]
    m.face(rear, t["back"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [front[i], front[j], rear[j], rear[i]],
            t["edge_" + name.rsplit("_", 1)[1]],
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    if props["Facing"] == "E":
        uv = [(1, 1), (0, 1), (0, 0), (1, 0)]
    m.face(front[::-1], t["print_" + name.rsplit("_", 1)[1]], uv[::-1])
    if props["Facing"] == "E":
        out = Mesh()
        for ps, k, uv in m.faces:
            out.face([(y, x + 0.015625, z) for x, y, z in ps[::-1]], k, uv[::-1])
        m = out
    return (
        m,
        "Thin wall-mounted KFC advertising panel with exact original poster artwork and lettering, finite blue edges and backing",
    )
