"""Source-shaped freestanding rusted frame and finite cutout gold lettering."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient

NAMES = {f"shisan_furniture_3_{i}" for i in (64, 65, 66, 72, 73, 74)}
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
    key = "navy_seals_plaque1_letters"
    if key not in images:
        image = Image.new("RGBA", (256, 330))
        for j, i in enumerate((64, 65, 66)):
            v, im = art[f"shisan_furniture_3_{i}"]
            c = Image.new("RGBA", (128, 256))
            c.paste(im, (v[4], v[5]))
            image.alpha_composite(c, (64 * j, 32 * j))
        images[key] = image
        images["navy_seals_plaque1_edge"] = Image.new(
            "RGBA", (16, 16), (143, 104, 21, 255)
        )
        images["navy_seals_plaque1_rust"] = Image.new(
            "RGBA", (16, 16), (64, 36, 20, 255)
        )
    return key, images[key]


def whole(images, art):
    key, image = assets(images, art)
    w, h = image.size
    mask = [[image.getpixel((x, y))[3] > 150 for x in range(w)] for y in range(h)]
    m = Mesh()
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
        # Screen Y inversion and the isometric shear preserve source silhouette exactly.
        m.face([point(x, y) for x, y in xy], key, uv)
        m.face([point(x, y, True) for x, y in reversed(xy)], key, uv[::-1])
    edges = {}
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
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < h and mask[yy][xx]):
                    edges[(a, b)] = True
    for a, b in edges:
        m.face(
            [point(*a), point(*a, True), point(*b, True), point(*b)],
            "navy_seals_plaque1_edge",
            [(0, 0), (0, 1), (1, 1), (1, 0)],
        )
    # Source E reveals the left end's triangular floor stand behind the lettering.
    rust = "navy_seals_plaque1_rust"
    x = -0.24
    for a, b in (
        ((x, Y - 0.025, 0.025), (x, -0.27, 0.025)),
        ((x, -0.27, 0.03), (x, Y - 0.025, 1.08)),
        ((x, Y - 0.025, 0.03), (x, Y - 0.025, 1.08)),
    ):
        m.segment(a, b, 0.025, rust, 4)
    # The adjoining family continues these surfaces without an internal cap.
    m.faces = [
        (ps, k, u)
        for ps, k, u in m.faces
        if not all(abs(p[0] - 2.462) < 1e-8 for p in ps)
    ]
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Plaque1 requires complete original source_art")
    p = dict(props)
    p["_GridCells"] = (
        ((0, 0), (1, 0), (2, 0)) if p["Facing"] == "S" else ((0, 0), (0, 1), (0, 2))
    )
    return (
        orient(whole(images, source_art), p),
        "Freestanding rusted frame with finite original yellow cutout United S / Navy S lettering; continuation belongs to Plaque2",
    )
