"""Right continuation of the original finite cutout-letter Navy Seals sign."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient

NAMES = {f"shisan_furniture_3_{i}" for i in (67, 68, 75, 76)}
Y = 0.462
DEPTH = 0.028


def point(x, y, back=False):
    xx = (x - 64) / 64 + Y
    return (
        xx,
        Y - DEPTH if back else Y,
        (224 + 32 * (xx + Y) - y) / 78.383666 + 0.0118903,
    )


def assets(images, art):
    key = "navy_seals_plaque2_letters"
    if key not in images:
        picture = Image.new("RGBA", (192, 300))
        for j, i in enumerate((67, 68)):
            v, im = art[f"shisan_furniture_3_{i}"]
            c = Image.new("RGBA", (128, 256))
            c.paste(im, (v[4], v[5]))
            # The source right rear leg is rebuilt in depth instead of flattened.
            if i == 68:
                for y in range(256):
                    for x in range(60, 128):
                        c.putpixel((x, y), (0, 0, 0, 0))
            picture.alpha_composite(c, (64 * j, 32 * j))
        images[key] = picture
        images["navy_seals_plaque2_edge"] = Image.new(
            "RGBA", (8, 8), (143, 104, 21, 255)
        )
        images["navy_seals_plaque2_rust"] = Image.new("RGBA", (8, 8), (64, 36, 20, 255))
    return key, images[key]


def whole(images, art):
    key, picture = assets(images, art)
    w, h = picture.size
    mask = [[picture.getpixel((x, y))[3] > 150 for x in range(w)] for y in range(h)]
    mesh = Mesh()
    active = {}
    rect = []
    for y, row in enumerate(mask + [[]]):
        runs = []
        x = 0
        while x < len(row):
            if not row[x]:
                x += 1
                continue
            left = x
            while x < len(row) and row[x]:
                x += 1
            runs.append((left, x))
        new = {}
        for run in runs:
            new[run] = active.pop(run, y)
        rect.extend((a, b, top, y) for (a, b), top in active.items())
        active = new
    for a, b, top, bottom in rect:
        xy = [(a, top), (b, top), (b, bottom), (a, bottom)]
        uv = [(x / w, y / h) for x, y in xy]
        mesh.face([point(x, y) for x, y in xy], key, uv)
        mesh.face([point(x, y, True) for x, y in reversed(xy)], key, uv[::-1])
    for y, row in enumerate(mask):
        for x, opaque in enumerate(row):
            if not opaque:
                continue
            for dx, dy, a, b in (
                (0, -1, (x, y), (x + 1, y)),
                (1, 0, (x + 1, y), (x + 1, y + 1)),
                (0, 1, (x + 1, y + 1), (x, y + 1)),
                (-1, 0, (x, y + 1), (x, y)),
            ):
                # Plaque1 owns the continuation on the left: no new end cap here.
                if x == 0 and dx == -1:
                    continue
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < h and mask[yy][xx]):
                    mesh.face(
                        [point(*a), point(*a, True), point(*b, True), point(*b)],
                        "navy_seals_plaque2_edge",
                        [(0, 0), (0, 1), (1, 1), (1, 0)],
                    )
    # Match Plaque1's plane and end-stand construction, with only the true right end.
    rust = "navy_seals_plaque2_rust"
    x = 1.30
    for a, b in (
        ((x, Y - 0.025, 0.025), (x, -0.27, 0.025)),
        ((x, -0.27, 0.03), (x, Y - 0.025, 1.10)),
    ):
        mesh.segment(a, b, 0.025, rust, 4)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Plaque2 requires complete original source_art")
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if p["Facing"] == "S" else ((0, 0), (0, 1))
    return (
        orient(whole(images, source_art), p),
        "Right continuation of freestanding rusted cutout-letter United States / Navy Seals sign, with true right end stand and open joining boundary",
    )
