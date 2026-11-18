"""Raw-source-positioned two-cell printed sheet, flush against the actual north wall."""

from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {"shisan_poster_30", "shisan_poster_31"}
P = "kunkun_sign04_"
K = 78.383666
WALL = -0.5
DEPTH = 0.002
FRONT = WALL + DEPTH


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def layout(art):
    a, im = art["shisan_poster_30"]
    b, other = art["shisan_poster_31"]
    occupied = [y for y in range(im.height) if im.getpixel((0, y))[3] > 128]
    if not occupied:
        raise ValueError("Original left source edge is missing")
    left = a[4]
    right = b[4] + 64 + other.width - 0.5
    split = b[4] + 64
    ytop = a[5] + min(occupied) - 0.5
    ybottom = a[5] + max(occupied) + 1
    # Tangential geometry comes from raw screen coordinates on the true wall, never normalized UV parameters.
    x0 = WALL + (left - 64) / 64
    x1 = WALL + (right - 64) / 64
    cut = WALL + (split - 64) / 64
    ztop = (224 + 32 * (x0 + WALL) - ytop) / K
    zbottom = (224 + 32 * (x0 + WALL) - ybottom) / K
    return x0, x1, zbottom, ztop, cut


def source_canvas(art):
    out = Image.new("RGBA", (320, 320))
    for name, gx in [("shisan_poster_30", 0), ("shisan_poster_31", 1)]:
        v, im = art[name]
        out.alpha_composite(im, (v[4] + 64 * gx + 80, v[5] + 32 * gx))
    return out


def texture_bounds(art):
    box = source_canvas(art).getchannel("A").getbbox()
    return box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1


def texture(images, art):
    key = P + "original_art"
    if key in images:
        return
    can = source_canvas(art)
    bounds = texture_bounds(art)
    tex = can.crop(bounds)
    ready = set()
    queue = deque()
    for y in range(tex.height):
        for x in range(tex.width):
            r, g, b, a = tex.getpixel((x, y))
            if a > 100:
                tex.putpixel((x, y), (r, g, b, 255))
                ready.add((x, y))
                queue.append((x, y))
    if not queue:
        raise ValueError("No original sign artwork")
    # Extend only this sheet's valid colors into unused transparent margins before forcing opaque paper.
    while queue:
        x, y = queue.popleft()
        rgb = tex.getpixel((x, y))
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < tex.width and 0 <= ny < tex.height and (nx, ny) not in ready:
                ready.add((nx, ny))
                queue.append((nx, ny))
                tex.putpixel((nx, ny), rgb)
    # A lossless quarter-turn keeps the original pixels while fitting the shared atlas compactly.
    images[key] = tex.transpose(Image.Transpose.ROTATE_90)
    images[P + "paper_back"] = Image.new("RGBA", (4, 4), (198, 197, 191, 255))


def art_uv(points, bounds):
    left, top, right, bottom = bounds
    w = right - left
    h = bottom - top
    uv = []
    for p in points:
        x, y = project(p)
        sx = x + 80 - left
        sy = y - top
        uv.append((sy / (h - 1), 1 - sx / (w - 1)))
    return uv


def whole(art, images):
    texture(images, art)
    x0, x1, z0, z1, cut = layout(art)
    bounds = texture_bounds(art)
    m = Mesh()
    raw = Mesh()
    raw.box(x0, x1, WALL, FRONT, z0, z1, P + "body")
    for ps, k, u in raw.faces:
        back = all(abs(y - WALL) < 1e-10 for x, y, z in ps)
        key = P + "paper_back" if back else P + "original_art"
        uv = art_uv(ps, bounds)
        m.face(ps, key, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original sign04 sections required")
    m = whole(source_art, images)
    cut = layout(source_art)[4]
    left = name == "shisan_poster_30"
    result = Mesh()
    for ps, key, uv in m.faces:
        # The two source painters share an edge column; geometry gives that boundary one owner and adds no caps.
        if not left and all(abs(p[0] - cut) < 1e-10 for p in ps):
            continue
        vertices = clip_polygon(
            list(zip(ps, uv)), 1 if left else -1, 0, cut if left else -cut
        )
        vertices = clean_polygon(vertices)
        if len(vertices) >= 3:
            result.face([p for p, u in vertices], key, [u for p, u in vertices])
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    result = result.transformed(dx=-gx, dy=-gy)
    return (
        result,
        "Original two-cell sign04 artwork on a finite 2mm wall sheet; raw lateral overhang and authored seam retained, rear exactly Y=-.5",
    )
