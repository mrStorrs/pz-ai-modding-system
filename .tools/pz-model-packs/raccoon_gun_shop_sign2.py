"""Finite extruded contour of the source's cutout Patriot logo and lettering."""

from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh
from mesh_clip import partition

NAMES = tuple(
    "shisan_furniture_3_" + str(i) for i in (116, 117, 118, 119, 124, 125, 126, 127)
)
P = "gun_shop_sign2_"
STEP = 1
Y = 0.49
BACK = 0.43
H = 288
W = 288


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def source_sheet(art):
    sheet = Image.new("RGBA", (W, 480))
    for i, n in enumerate(NAMES[:4]):
        v, im = art[n]
        sheet.alpha_composite(im, (64 * i + v[4], 32 * i + v[5]))
    return sheet


def rectified(art):
    src = source_sheet(art)
    raw = src.transform(
        (W, H), Image.Transform.AFFINE, (1, 0, 0, 0.5, 1, 0), Image.Resampling.BICUBIC
    )
    keep = Image.new("1", (W, H))
    draw = ImageDraw.Draw(keep)
    draw.polygon(
        [
            (204, 132),
            (245, 132),
            (265, 142),
            (271, 158),
            (267, 176),
            (254, 189),
            (231, 194),
            (224, 218),
            (202, 218),
        ],
        fill=1,
    )
    # Remove the projected end brace behind the final letter; rebuild it in depth.
    for y in range(H):
        for x in range(228, W):
            if not keep.getpixel((x, y)):
                raw.putpixel((x, y), (0, 0, 0, 0))
    return raw


def filled_texture(im):
    # Nearest opaque color extends under the finite edge without adding alpha fringes.
    pix = im.load()
    seen = set()
    queue = deque()
    for y in range(im.height):
        for x in range(im.width):
            if pix[x, y][3] >= 160:
                seen.add((x, y))
                queue.append((x, y))
                pix[x, y] = pix[x, y][:3] + (255,)
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < im.width and 0 <= yy < im.height and (xx, yy) not in seen:
                seen.add((xx, yy))
                pix[xx, yy] = pix[x, y]
                queue.append((xx, yy))
    return im


def mask_from(im):
    a = im.getchannel("A")
    return [
        [
            a.getpixel((x * STEP + STEP // 2, y * STEP + STEP // 2)) >= 160
            for x in range(W // STEP)
        ]
        for y in range(H // STEP)
    ]


def pt(u, v, y):
    return ((u - 64) / 64 + Y, y, (224 + 32 * (2 * Y - 1) - v) / 78.383666)


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        m.faces[i] = (ps, ma, [(0, 1), (1, 1), (1, 0), (0, 0)])


def whole(images, art):
    raw = rectified(art)
    mask = mask_from(raw)
    if P + "face" not in images:
        images[P + "face"] = filled_texture(raw.copy())
    steel = mat(images, "edge", (104, 111, 116))
    rear = mat(images, "back", (70, 77, 80))
    m = Mesh()
    rows = len(mask)
    cols = len(mask[0])
    active = {}
    rects = []
    # Merge equal horizontal runs across rows to keep the opaque faces economical.
    for y in range(rows + 1):
        runs = []
        x = 0
        while y < rows and x < cols:
            if not mask[y][x]:
                x += 1
                continue
            start = x
            while x < cols and mask[y][x]:
                x += 1
            runs.append((start, x))
        for run in list(active):
            if run not in runs:
                rects.append((run[0], active.pop(run), run[1], y))
        for run in runs:
            active.setdefault(run, y)
    for x0, y0, x1, y1 in rects:
        uv = [
            (x0 * STEP / W, y0 * STEP / H),
            (x1 * STEP / W, y0 * STEP / H),
            (x1 * STEP / W, y1 * STEP / H),
            (x0 * STEP / W, y1 * STEP / H),
        ]
        ps = [
            pt(x0 * STEP, y0 * STEP, Y),
            pt(x1 * STEP, y0 * STEP, Y),
            pt(x1 * STEP, y1 * STEP, Y),
            pt(x0 * STEP, y1 * STEP, Y),
        ]
        m.face(ps, P + "face", uv)
        m.face([(x, BACK, z) for x, y, z in ps[::-1]], rear, uv[::-1])
    edges = []
    for y, row in enumerate(mask):
        for x, on in enumerate(row):
            if not on:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.append(((x, y), (x + 1, y)))
            if x == cols - 1 or not mask[y][x + 1]:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y == rows - 1 or not mask[y + 1][x]:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not mask[y][x - 1]:
                edges.append(((x, y + 1), (x, y)))
    for a, b in edges:
        aa = pt(a[0] * STEP, a[1] * STEP, Y)
        bb = pt(b[0] * STEP, b[1] * STEP, Y)
        m.face(
            [aa, (aa[0], BACK, aa[2]), (bb[0], BACK, bb[2]), bb],
            steel,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    # Steel rails and triangular rear braces give the thin sign a real mounting frame.
    for z in (0.28, 0.94, 1.70):
        box(m, -0.51, 3.05, 0.34, 0.435, z - 0.025, z + 0.025, steel)
    for x in (2.93,):
        m.segment((x, 0.36, 0.08), (x, 0.36, 1.70), 0.025, rear, 4)
        m.segment((x, -0.469, 0.025), (x, 0.35, 1.65), 0.025, rear, 4)
        m.segment((x, -0.469, 0.025), (x, 0.36, 0.025), 0.025, steel, 4)
    m.faces = [
        (ps, k, u)
        for ps, k, u in m.faces
        if not all(abs(p[0] + 0.51) < 1e-8 for p in ps)
    ]
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass all assigned source art"
    mesh = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if props["Facing"] == "E":
        mesh = mesh.transformed(270, dy=3)
        cells = ((0, 0), (0, 1), (0, 2), (0, 3))
    else:
        cells = ((0, 0), (1, 0), (2, 0), (3, 0))
    local = mesh.transformed(dx=-gx, dy=-gy)
    p = dict(props)
    p["_GridCells"] = cells
    return (
        partition(local, p),
        "Finite distressed yellow cutout lettering continuing Patriot Gun Shop sign, with counters, steel edges, rails and final triangular brace",
    )
