"""Original three-cell KunKun sign graphic on a finite unframed wall sheet."""

from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_poster_{i}" for i in range(5, 8)}
PREFIX = "kunkun_sign01_"
K = 78.383666
BACK = -0.5
FRONT = -0.499
SCREEN_LEFT = 38.5
SCREEN_RIGHT = 215.5
TOP_C = 29.0
BOTTOM_C = 151.0
CUTS = (88.5, 152.5)
BOTTOM = (192 + 64 * FRONT - BOTTOM_C) / K
TOP = (192 + 64 * FRONT - TOP_C) / K


def graphics(source_art):
    from collections import deque

    src = Image.new("RGBA", (320, 320))
    for j, name in enumerate(sorted(NAMES)):
        values, image = source_art[name]
        src.alpha_composite(image, (values[4] + 64 * j, values[5] + 32 * j))
    fields = {}
    for j, name in enumerate(sorted(NAMES)):
        values, image = source_art[name]
        x = values[4] + 64 * j - 1
        y = values[5] + 32 * j - 1
        field = src.crop((x, y, x + image.width + 2, y + image.height + 2))
        w, h = field.size
        seeds = deque()
        nearest = {}
        for yy in range(h):
            for xx in range(w):
                pixel = field.getpixel((xx, yy))
                if pixel[3] >= 128:
                    nearest[xx, yy] = pixel[:3]
                    seeds.append((xx, yy))
        while seeds:
            xx, yy = seeds.popleft()
            for q in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in nearest:
                    nearest[q] = nearest[xx, yy]
                    seeds.append(q)
        for yy in range(h):
            for xx in range(w):
                pixel = field.getpixel((xx, yy))
                rgb = pixel[:3] if pixel[3] else nearest[xx, yy]
                field.putpixel(
                    (xx, yy), tuple(min(255, round(c / 0.79)) for c in rgb) + (255,)
                )
        fields[PREFIX + name] = field.transpose(Image.Transpose.ROTATE_90)
    return fields


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    key = PREFIX + name
    paper = PREFIX + "paper"
    if key not in images:
        if source_art is None:
            raise ValueError("All original sign sections are required")
        images.update(graphics(source_art))
        images[paper] = Image.new("RGBA", (4, 4), (104, 104, 105, 255))
    j = int(name.rsplit("_", 1)[1]) - 5
    screen = (SCREEN_LEFT, *CUTS, SCREEN_RIGHT)
    s0, s1 = screen[j : j + 2]
    x0 = FRONT + (s0 - 64) / 64 - j
    x1 = FRONT + (s1 - 64) / 64 - j
    m = Mesh()
    front = [
        (x0, FRONT, BOTTOM),
        (x0, FRONT, TOP),
        (x1, FRONT, TOP),
        (x1, FRONT, BOTTOM),
    ]

    def printed_uv(p):
        sx = 64 + 64 * (p[0] + j - p[1])
        sy = 224 + 32 * (p[0] + j + p[1]) - K * p[2]
        u = (sx - values[4] - 64 * j + 1) / (image.width + 1)
        v = (sy - values[5] - 32 * j + 1) / (image.height + 1)
        return (v, 1 - u)

    m.face(front, key, [printed_uv(p) for p in front])
    m.face(
        [(x0, BACK, BOTTOM), (x1, BACK, BOTTOM), (x1, BACK, TOP), (x0, BACK, TOP)],
        paper,
    )
    m.face(
        [
            (x0, BACK, BOTTOM),
            (x0, FRONT, BOTTOM),
            (x1, FRONT, BOTTOM),
            (x1, BACK, BOTTOM),
        ],
        paper,
    )
    m.face(
        [(x0, BACK, TOP), (x1, BACK, TOP), (x1, FRONT, TOP), (x0, FRONT, TOP)], paper
    )
    # Camera-column ownership preserves the authored sections without hidden seam caps.
    if j == 0:
        m.face(
            [
                (x0, BACK, BOTTOM),
                (x0, BACK, TOP),
                (x0, FRONT, TOP),
                (x0, FRONT, BOTTOM),
            ],
            paper,
        )
    if j == 2:
        m.face(
            [
                (x1, BACK, BOTTOM),
                (x1, FRONT, BOTTOM),
                (x1, FRONT, TOP),
                (x1, BACK, TOP),
            ],
            paper,
        )
    return (
        m,
        "Original KunKun sign01 printed graphic; three exclusive source-column sections of a1mm unframed north-wall sheet, continuous supported rear; mount interpretation and invisible reverse documented.",
    )
