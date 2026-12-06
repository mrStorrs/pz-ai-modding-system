"""Original yellow/blue food menu on a finite inset west-wall display."""

import math
from pathlib import Path
from PIL import Image

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from model_geometry import Mesh

NAMES = {"shisan_kfc_44"}
ORDER = ["shisan_kfc_44"]
PREFIX = "kfc_product_display5_"
BACK = -0.5
FRONT = -0.45
Y0 = -0.540859375
Y1 = 0.453359375
TOP = 186.95 / 78.383666
BOTTOM = (186.95 - 47.43) / 78.383666
RAIL = 0.018
BOARD_BACK = BACK + 0.002
BOARD_FRONT = FRONT - 0.002
OVERLAP = 0.002


def filled(image):
    from collections import deque

    out = image.copy()
    known = set()
    queue = deque()
    for y in range(image.height):
        for x in range(image.width):
            if image.getpixel((x, y))[3] >= 240:
                known.add((x, y))
                queue.append((x, y))
    if not queue:
        raise ValueError("Original display has no opaque artwork")
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= xx < image.width
                and 0 <= yy < image.height
                and (xx, yy) not in known
            ):
                known.add((xx, yy))
                queue.append((xx, yy))
                out.putpixel((xx, yy), out.getpixel((x, y)))
    out.putalpha(255)
    return out


def materials(images, image):
    if PREFIX + "print" in images:
        return
    source = filled(image)
    source.putdata(
        [
            tuple(min(255, round(c / 0.755)) for c in p[:3]) + (255,)
            for p in source.getdata()
        ]
    )
    images[PREFIX + "print"] = source
    for key, rgb in [
        ("frame", (16, 16, 14)),
        ("side", (14, 13, 10)),
        ("top", (32, 33, 37)),
        ("rear", (13, 13, 12)),
    ]:
        images[PREFIX + key] = Image.new("RGBA", (8, 8), rgb + (255,))


def rect(x, y0, y1, z0, z1):
    return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]


def tri(m, ps, key, uv):
    a, b, c = ps
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    if length < 1e-12:
        raise ValueError("Degenerate display triangle")
    m.face(ps, key, uv, [tuple(q / length for q in n)] * 3)


def quad(m, ps, key, uv=None):
    uv = uv or [(0, 1), (1, 1), (1, 0), (0, 0)]
    tri(m, ps[:3], key, uv[:3])
    tri(m, [ps[0], ps[2], ps[3]], key, [uv[0], uv[2], uv[3]])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, image)
    m = Mesh()
    outer = rect(FRONT, Y0, Y1, BOTTOM, TOP)
    inner = rect(FRONT, Y0 + RAIL, Y1 - RAIL, BOTTOM + RAIL, TOP - RAIL)
    rear_outer = rect(BACK, Y0, Y1, BOTTOM, TOP)
    rear_inner = rect(BACK, Y0 + RAIL, Y1 - RAIL, BOTTOM + RAIL, TOP - RAIL)
    for i in range(4):
        j = (i + 1) % 4
        quad(m, [outer[i], outer[j], inner[j], inner[i]], PREFIX + "frame")
        quad(
            m,
            [rear_outer[j], rear_outer[i], rear_inner[i], rear_inner[j]],
            PREFIX + "rear",
        )
        quad(
            m,
            [outer[j], outer[i], rear_outer[i], rear_outer[j]],
            PREFIX + ("top" if i == 2 else "side"),
        )
        quad(m, [inner[i], inner[j], rear_inner[j], rear_inner[i]], PREFIX + "frame")
    board = Mesh()
    board.box(
        BOARD_BACK,
        BOARD_FRONT,
        Y0 + RAIL - OVERLAP,
        Y1 - RAIL + OVERLAP,
        BOTTOM + RAIL - OVERLAP,
        TOP - RAIL + OVERLAP,
        PREFIX + "rear",
    )
    for ps, key, uv in board.faces:
        if all(abs(p[0] - BOARD_FRONT) < 1e-9 for p in ps):
            key = PREFIX + "print"
            uv = []
            for x, y, z in ps:
                px = 64 * (x - y) + 64 - values[4]
                py = 224 + 32 * (x + y) - 78.383666 * z - values[5]
                uv.append(
                    (
                        max(0, min(1, (px - 0.5) / (image.width - 1))),
                        max(0, min(1, (py - 0.5) / (image.height - 1))),
                    )
                )
        quad(m, ps, key, uv)
    return (
        m,
        "Original yellow/blue KFC food artwork on inset opaque board in shallow finite black frame, mounted by real backing contact at west wall X-0.5",
    )


if __name__ == "__main__":
    from review_family import review

    root = Path(__file__).resolve().parent
    workspace = Path.cwd()
    review(
        Path(__file__).resolve(),
        ORDER,
        root / "review-final",
        workspace / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
        workspace / "mods" / "cjsRaccoonCity3DModels",
    )
