"""Original three-field KFC wall advertising panel with finite dark frame and recessed prints."""

from collections import deque
from PIL import Image
from model_geometry import Mesh

SOURCE_HASH = "f23f0c12808a407dedb99afa1667fb50950d07aff7f572e0e14a17b95509f348"
NAME = "shisan_kfc_11"
P = "kfc_poster4_"
K = 78.383666
WALL = -0.5
FRONT = -0.475
PAPER = -0.477
WIDTH = 26.0
HEIGHT = 91.5
Y_LEFT = FRONT + 1 - 18.5 / 64
TOP = (224 + 32 * (FRONT + Y_LEFT) - 88.25) / K
U = (0.0, 0.75, 25.25, 26.0)
V = (0.0, 1.5, 30.2, 33.2, 61.3, 64.3, 90.0, 91.5)


def filled(image):
    out = image.copy()
    seen = set()
    queue = deque()
    for y in range(image.height):
        for x in range(image.width):
            if image.getpixel((x, y))[3] > 240:
                seen.add((x, y))
                queue.append((x, y))
    assert queue, "Missing original opaque poster"
    while queue:
        x, y = queue.popleft()
        for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= a < image.width and 0 <= b < image.height and (a, b) not in seen:
                seen.add((a, b))
                out.putpixel((a, b), out.getpixel((x, y))[:3] + (255,))
                queue.append((a, b))
    return out


def materials(images, values, image):
    if all(P + k in images for k in ("art", "edge", "back")):
        return
    v = values
    c = Image.new("RGBA", (128, 256))
    c.paste(image, (v[4], v[5]))
    c = filled(c)
    quad = (19, 87.5, 19, 179, 44, 166.5, 44, 75)
    art = c.transform((64, 224), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC)
    # Compensate the standard fixed-preview diffuse term without replacing any original text.
    light = 0.65 + 0.35 * 0.3
    art.putdata(
        [
            tuple(min(255, round(q / light)) for q in p[:3]) + (255,)
            for p in art.getdata()
        ]
    )
    images[P + "art"] = art
    edge = image.getpixel((1, 20))[:3]
    for key, rgb in [
        ("edge", tuple(round(q / 0.79) for q in edge)),
        ("back", (23, 23, 21)),
    ]:
        images[P + key] = Image.new("RGBA", (4, 4), rgb + (255,))


def point(u, v, x):
    return (x, Y_LEFT - u / 64, TOP - v / K)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == SOURCE_HASH, "Original poster source drift"
    materials(images, values, image)
    m = Mesh()
    depths = {}
    for j in range(len(V) - 1):
        for i in range(len(U) - 1):
            depths[i, j] = PAPER if i == 1 and j in (1, 3, 5) else FRONT
    for (i, j), depth in depths.items():
        uv = [(U[i], V[j]), (U[i + 1], V[j]), (U[i + 1], V[j + 1]), (U[i], V[j + 1])]
        front = [point(u, v, depth) for u, v in uv]
        back = [point(u, v, WALL) for u, v in uv]
        tex = [(u / WIDTH, v / HEIGHT) for u, v in uv]
        m.face(front, P + "art", tex)
        m.face(back[::-1], P + "back", [(0, 0), (1, 0), (1, 1), (0, 1)])
        neighbors = ((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j))
        for a, neighbor in enumerate(neighbors):
            other = depths.get(neighbor, WALL)
            if depth <= other:
                continue
            b = (a + 1) % 4
            lo_a = point(*uv[a], other)
            lo_b = point(*uv[b], other)
            m.face(
                [front[a], lo_a, lo_b, front[b]],
                P + "edge",
                [(0, 0), (0, 1), (1, 1), (1, 0)],
            )
    return (
        m,
        "Original three-field KFC wall panel with finite dark backing/frame, two physical dividers and recessed original artwork/lettering",
    )
