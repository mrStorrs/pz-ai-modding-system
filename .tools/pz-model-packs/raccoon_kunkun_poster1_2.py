"""Original KunKun Poster1-2 printed wall poster across three original cells."""

from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

P = "kunkun_poster1_2_"
NAMES = {"shisan_poster_18", "shisan_poster_19", "shisan_poster_20"}
BACK = -0.5
FRONT = -0.4921875
X0 = -0.5546875
X1 = X0 + 2.9921875
BOTTOM = 0
TOP = 188.5 / 78.383666


def prepare(images, art):
    if P + "print" in images:
        return
    source = Image.new("RGBA", (320, 352))
    for n, gx in (
        ("shisan_poster_18", 0),
        ("shisan_poster_19", 1),
        ("shisan_poster_20", 2),
    ):
        v, im = art[n]
        source.alpha_composite(im, (v[4] + gx * 64, v[5] + gx * 32))
    # Only the observed poster footprint supplies the print and edge colors.
    colors = source.copy()
    queue = deque()
    seen = set()
    dark = []
    for y in range(352):
        for x in range(320):
            r, g, b, a = source.getpixel((x, y))
            if a >= 160:
                queue.append((x, y))
                seen.add((x, y))
                colors.putpixel((x, y), (r, g, b, 255))
            if a >= 200 and max(r, g, b) < 65:
                dark.append((r, g, b))
    while queue:
        x, y = queue.popleft()
        c = colors.getpixel((x, y))
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < 320 and 0 <= q[1] < 352 and q not in seen:
                seen.add(q)
                colors.putpixel(q, c)
                queue.append(q)
    px = 64 + 64 * (X0 - FRONT)
    py = 224 + 32 * (X0 + FRONT) - 78.383666 * TOP
    w = 64 * (X1 - X0)
    h = 78.383666 * (TOP - BOTTOM)
    poster = colors.transform(
        (384, 378),
        Image.Transform.AFFINE,
        (w / 384, 0, px, w * 0.5 / 384, h / 378, py),
        Image.Resampling.BICUBIC,
    )
    poster = poster.point(
        lambda c: round(
            (c if c <= 150 else 150 + (c - 150) * (255 * 0.79 - 150) / 105) / 0.79
        )
    )
    poster.putalpha(255)
    images[P + "print"] = poster
    dark.sort(key=sum)
    c = dark[len(dark) // 2]
    images[P + "edge"] = Image.new("RGBA", (4, 4), c + (255,))


def whole(images):
    m = Mesh()
    box = Mesh()
    box.box(X0, X1, BACK, FRONT, BOTTOM, TOP, P + "edge")
    for ps, key, uv in box.faces:
        if all(abs(p[1] - FRONT) < 1e-9 for p in ps):
            key = P + "print"
            uv = [((p[0] - X0) / (X1 - X0), (TOP - p[2]) / (TOP - BOTTOM)) for p in ps]
        else:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        m.face(ps, key, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    prepare(images, source_art)
    gx = int(props["SpriteGridPos"].split(",")[0])
    m = whole(images).transformed(dx=-gx)
    out = Mesh()
    # Source painter divisions retain exact print ownership with shared grid origins.
    for ps, key, uv in m.faces:
        poly = list(zip(ps, uv))
        if gx > 0:
            poly = clip_polygon(poly, -1, 0, -X0)
        if gx < 2:
            poly = clip_polygon(poly, 1, 0, X0 + 1)
        poly = clean_polygon(poly)
        if len(poly) >= 3:
            out.face([p for p, u in poly], key, [u for p, u in poly])
    return (
        out,
        "Original distressed KunKun human/lettering printed poster on thin finite north-wall board, rearY-0.5, floor-clear lower edge, unique three-cell ownership",
    )
