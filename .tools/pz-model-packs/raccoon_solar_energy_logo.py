"""Continuous six-cell cutout logo, with finite normal-depth wall relief."""

from collections import deque
from statistics import median
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon
from raccoon_hospital_sign1 import contours
from raccoon_bar_crane import area, inside, triangulate

NAMES = {f"shisan_poster_{i}" for i in range(24, 30)}
P = "solar_logo_parent_"
K = 78.383666
FRONT = -0.475
BACK = -0.5


def point(p):
    u, v = p
    x = (u - 64) / 64 + FRONT
    return x, FRONT, (224 + 32 * (x + FRONT) - v) / K


def prepare(images, art):
    if P + "front" in images:
        return
    full = Image.new("RGBA", (448, 416))
    for name in sorted(NAMES):
        values, im = art[name]
        gx = int(name.rsplit("_", 1)[1]) - 24
        full.alpha_composite(im, (values[4] + 64 * gx, values[5] + 32 * gx))
    alpha = full.getchannel("A").resize((1792, 1664), Image.Resampling.BILINEAR)
    bbox = alpha.getbbox()
    raw = {
        (x, y)
        for y in range(bbox[1], bbox[3])
        for x in range(bbox[0], bbox[2])
        if alpha.getpixel((x, y)) >= 128
    }
    mask = {p for p in raw if (p[0] + 6, p[1] - 3) in raw}
    loops = [[(x / 4, y / 4) for x, y in r] for r in contours(mask)]
    outers = [r for r in loops if area(r) > 0.15]
    holes = [r for r in loops if area(r) < -0.15]
    pieces = []
    for outer in outers:
        hh = [h for h in holes if inside(h[0], outer)]
        poly, ts = triangulate(outer, hh)
        pieces.append((outer, hh, poly, ts))
    x0, y0, x1, y1 = full.getbbox()
    x0 -= 2
    y0 -= 2
    x1 += 2
    y1 += 2
    source = full.crop((x0, y0, x1, y1))
    filled = source.copy()
    queue = deque()
    seen = set()
    edge = []
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = source.getpixel((x, y))
            if a >= 96:
                queue.append((x, y))
                seen.add((x, y))
                filled.putpixel((x, y), (r, g, b, 255))
            if a >= 220 and max(r, g, b) - min(r, g, b) < 35 and min(r, g, b) > 80:
                edge.append((r, g, b))
    while queue:
        x, y = queue.popleft()
        c = filled.getpixel((x, y))
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < filled.width and 0 <= q[1] < filled.height and q not in seen:
                seen.add(q)
                filled.putpixel(q, c)
                queue.append(q)
    filled = filled.point(lambda c: min(255, round(c / 0.79)))
    filled.putalpha(255)
    images[P + "front"] = filled
    rgb = tuple(round(median(q[i] for q in edge)) for i in range(3))
    images[P + "edge"] = Image.new("RGBA", (4, 4), rgb + (255,))
    images[P + "rear"] = Image.new(
        "RGBA", (4, 4), tuple(round(c * 0.55) for c in rgb) + (255,)
    )

    def uv(p):
        return (
            (p[0] - x0 - 0.5) / (filled.width - 1),
            (p[1] - y0 - 0.5) / (filled.height - 1),
        )

    m = Mesh()
    for outer, hh, poly, ts in pieces:
        for ids in ts:
            front = [point(poly[i]) for i in ids]
            back = [(p[0], BACK, p[2]) for p in front]
            m.face(front, P + "front", [uv(poly[i]) for i in ids])
            m.face(back[::-1], P + "rear", [(0.5, 0.5)] * 3)
        for ring in [outer] + hh:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                f, g = point(a), point(b)
                fb = (f[0], BACK, f[2])
                gb = (g[0], BACK, g[2])
                m.face([g, f, fb, gb], P + "edge", [(0.5, 0.5)] * 4)
    images[P + "front"].info["whole"] = m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All six original logo cells required")
    index = int(name.rsplit("_", 1)[1]) - 24
    gx = index % 3
    if (
        props.get("Facing") != "S"
        or props.get("SpriteGridPos") != f"{gx},0"
        or "WallOverlay" not in props
    ):
        raise ValueError("Logo source/grid changed")
    prepare(images, source_art)
    whole = images[P + "front"].info["whole"]
    m = Mesh()
    # Source trims meet at U124+64*i, slightly before each tile's center boundary.
    lower = index - 0.5375
    upper = index + 0.4625
    for ps, key, uv in whole.faces:
        if index and all(abs(q[0] - lower) < 1e-9 for q in ps):
            continue
        poly = list(zip(ps, uv))
        if index:
            poly = clip_polygon(poly, -1, 0, -lower)
        if index < 5:
            poly = clip_polygon(poly, 1, 0, upper)
        poly = clean_polygon(poly)
        if len(poly) >= 3:
            m.face(
                [(q[0] - index, q[1], q[2]) for q, uv in poly],
                key,
                [uv for q, uv in poly],
            )
    if m.triangles() > 5000:
        raise ValueError("Logo cell triangle budget exceeded")
    return (
        m,
        "Continuous source-shaped wall logo letters, mascot, panel and cables, finite normal-depth relief and wall-contact back; exclusive six-cell sections",
    )
