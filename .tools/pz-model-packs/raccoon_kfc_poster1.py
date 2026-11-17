"""Original KFC poster artwork on a finite wall-mounted printed panel."""

from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_kfc_16", "shisan_kfc_17"}
DEPTH = 0.010
FRONT_Y = -0.5 + DEPTH
X0 = 11 / 64 + FRONT_Y
WIDTH = 42 / 64
TOP = (224 + 32 * (X0 + FRONT_Y) - 58) / 78.383666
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
    prefix = "kfc_poster1_"
    keys = ("edge", "back", "print_16", "print_17")
    if all(prefix + k in images for k in keys):
        return {k: prefix + k for k in keys}
    pixels = []
    for n in sorted(NAMES):
        for r, g, b, a in art[n][1].getdata():
            if a > 240 and max(r, g, b) < 40:
                pixels.append((r, g, b))
    if not pixels:
        raise ValueError("Missing observed dark poster edge")
    rgb = tuple(round(sum(p[j] for p in pixels) / len(pixels) / 0.85) for j in range(3))
    for key in ("edge", "back"):
        images[prefix + key] = Image.new("RGBA", (8, 8), rgb + (255,))
    quads = {
        "16": [(1, 0), (1, 75), (43, 96), (43, 21)],
        "17": [(1, 22), (1, 97), (43, 76), (43, 1)],
    }
    for suffix, quad in quads.items():
        im = filled_source(art["shisan_kfc_" + suffix][1])
        tex = im.transform(
            (64, 128),
            Image.Transform.QUAD,
            tuple(c for p in quad for c in p),
            Image.Resampling.BICUBIC,
        )
        light = 0.65 + 0.35 * (0.4 if suffix == "16" else 0.3)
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
            t["edge"],
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    if props["Facing"] == "E":
        uv = [(1, 1), (0, 1), (0, 0), (1, 0)]
    m.face(front[::-1], t["print_" + name.rsplit("_", 1)[1]], uv[::-1])
    if props["Facing"] == "E":
        out = Mesh()
        for ps, k, uv in m.faces:
            out.face([(y, x + 0.03125, z) for x, y, z in ps[::-1]], k, uv[::-1])
        m = out
    return (
        m,
        "Thin wall-mounted KFC advertising panel with exact original poster artwork and lettering, finite dark edges and backing",
    )
