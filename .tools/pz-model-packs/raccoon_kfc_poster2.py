"""Exact original yellow KFC advertisements on finite wall-contact panels."""

import math
from pathlib import Path

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_kfc_18", "shisan_kfc_19"}
PREFIX = "kfc_poster2_"
DEPTH = 0.010
WALL = -0.500
FRONT = WALL + DEPTH
WIDTH = 42 / 64
HEIGHT = 75 / 78.383666
LEFT = FRONT + (76 - 64) / 64
RIGHT = LEFT + WIDTH
TOP = (224 + 32 * (LEFT + FRONT) - 58) / 78.383666
BOTTOM = TOP - HEIGHT


def filled(image):
    from collections import deque

    result = image.copy()
    known = set()
    queue = deque()
    for y in range(image.height):
        for x in range(image.width):
            if image.getpixel((x, y))[3] >= 240:
                known.add((x, y))
                queue.append((x, y))
    if not known:
        raise ValueError("Poster has no opaque artwork")
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= xx < image.width
                and 0 <= yy < image.height
                and (xx, yy) not in known
            ):
                known.add((xx, yy))
                result.putpixel((xx, yy), result.getpixel((x, y))[:3] + (255,))
                queue.append((xx, yy))
    result.putalpha(255)
    return result


def materials(images, art):
    if PREFIX + "print18" in images:
        return
    for suffix, quad, light in [
        ("18", [(1, 0), (1, 75), (43, 96), (43, 21)], 0.79),
        ("19", [(1, 22), (1, 97), (43, 76), (43, 1)], 0.755),
    ]:
        original = filled(art["shisan_kfc_" + suffix][1])
        print_image = original.transform(
            (64, 128),
            Image.Transform.QUAD,
            tuple(v for point in quad for v in point),
            Image.Resampling.BICUBIC,
        )
        print_image.putdata(
            [
                tuple(min(255, round(c / light)) for c in p[:3]) + (255,)
                for p in print_image.getdata()
            ]
        )
        images[PREFIX + "print" + suffix] = print_image
    source = art["shisan_kfc_18"][1]
    border = source.crop((2, 36, 4, 44))
    if border.getchannel("A").getextrema()[0] < 235:
        raise ValueError("Poster edge crop crossed alpha margin")
    border.putalpha(255)
    images[PREFIX + "edge"] = border.resize((8, 16), Image.Resampling.BILINEAR)
    colors = [p[:3] for p in border.getdata()]
    rgb = tuple(round(sum(p[j] for p in colors) / len(colors)) for j in range(3))
    images[PREFIX + "back"] = Image.new("RGBA", (8, 8), rgb + (255,))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original poster facings are required")
    materials(images, source_art)
    m = Mesh()
    front = [
        (LEFT, FRONT, BOTTOM),
        (LEFT, FRONT, TOP),
        (RIGHT, FRONT, TOP),
        (RIGHT, FRONT, BOTTOM),
    ]
    back = [(x, WALL, z) for x, y, z in front]
    uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
    if props["Facing"] == "E":
        # Reflect into the perpendicular wall while keeping the print readable.
        front = [
            (y, LEFT + RIGHT - x - 1 / 64, z - 0.5 / 78.383666) for x, y, z in front
        ]
        back = [
            (WALL, LEFT + RIGHT - x - 1 / 64, z - 0.5 / 78.383666) for x, y, z in back
        ]
    else:
        front = [(x, y, z - 0.75 / 78.383666) for x, y, z in front]
        back = [(x, y, z - 0.75 / 78.383666) for x, y, z in back]
    m.face(front, PREFIX + "print" + name.rsplit("_", 1)[1], uv)
    m.face(back[::-1], PREFIX + "back", uv[::-1])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [front[j], front[i], back[i], back[j]],
            PREFIX + "edge",
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    out = Mesh()
    for ps, key, coords in m.faces:
        for j in range(1, len(ps) - 1):
            tri = [ps[0], ps[j], ps[j + 1]]
            a, b, c = tri
            u = tuple(b[k] - a[k] for k in range(3))
            v = tuple(c[k] - a[k] for k in range(3))
            normal = (
                u[1] * v[2] - u[2] * v[1],
                u[2] * v[0] - u[0] * v[2],
                u[0] * v[1] - u[1] * v[0],
            )
            length = math.sqrt(sum(n * n for n in normal))
            normal = tuple(n / length for n in normal)
            out.face(tri, key, [coords[0], coords[j], coords[j + 1]], [normal] * 3)
    return (
        out,
        "Original yellow KFC advertisement and lettering on a shallow finite wall-contact panel with clean plain backing",
    )


if __name__ == "__main__":
    from review_family import review

    root = Path(__file__).resolve().parent
    workspace = Path.cwd()
    review(
        Path(__file__).resolve(),
        sorted(NAMES),
        root / "review-final",
        workspace / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
        workspace / "mods" / "cjsRaccoonCity3DModels",
    )
