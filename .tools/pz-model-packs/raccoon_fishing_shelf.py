"""Empty fishing retail pegboard with curved wooden canopy and tray base."""

from PIL import Image
from model_geometry import Mesh

PREFIX = "fishing_shelf_"
NAMES = {f"shisan_furniture_4_{i}" for i in range(112, 116)}


def assets(images, art):
    wood = PREFIX + "wood"
    peg = PREFIX + "pegboard"
    label = PREFIX + "header"
    trim = PREFIX + "trim"
    if wood not in images:
        front = art["shisan_furniture_4_112"][1]
        rear = art["shisan_furniture_4_114"][1]
        finish = rear.transform(
            (96, 192),
            Image.Transform.QUAD,
            (5, 37, 5, 173, 57, 199, 57, 63),
            Image.Resampling.BICUBIC,
        )
        if min(p[3] for p in finish.getdata()) < 245:
            raise ValueError("Rear wood sample crosses alpha margin")
        finish = (
            finish.convert("RGB")
            .point(lambda v: min(255, round(v * 1.15)))
            .convert("RGBA")
        )
        images[wood] = finish
        panel = front.transform(
            (128, 256),
            Image.Transform.QUAD,
            (24, 33, 24, 154, 83, 183, 83, 62),
            Image.Resampling.BICUBIC,
        )
        if min(p[3] for p in panel.getdata()) < 245:
            raise ValueError("Pegboard sample crosses alpha margin")
        panel.putalpha(255)
        images[peg] = panel
        header = front.transform(
            (256, 48),
            Image.Transform.QUAD,
            (2, 2, 3, 14, 70, 48, 70, 35),
            Image.Resampling.BICUBIC,
        )
        base = finish.resize(header.size)
        for y in range(header.height):
            for x in range(header.width):
                p = header.getpixel((x, y))
                if p[3] > 220:
                    base.putpixel((x, y), p[:3] + (255,))
        images[label] = base
        images[trim] = Image.new("RGBA", (8, 8), (128, 117, 96, 255))
    return wood, peg, label, trim


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        m.faces[i] = (ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def plinth(m, wood):
    a = [(-0.54, -0.50, 0), (0.56, -0.50, 0), (0.56, -0.06, 0), (-0.54, -0.06, 0)]
    b = [
        (-0.51, -0.47, 0.19),
        (0.53, -0.47, 0.19),
        (0.53, -0.09, 0.19),
        (-0.51, -0.09, 0.19),
    ]
    m.face(a[::-1], wood, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.face(b, wood, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        m.face([a[i], a[j], b[j], b[i]], wood, [(0, 1), (1, 1), (1, 0), (0, 0)])


def canopy(m, wood, label):
    profile = [
        (-0.48, 2.16),
        (-0.38, 2.112),
        (-0.27, 2.105),
        (-0.16, 2.145),
        (-0.06, 2.28),
    ]
    controls = profile
    profile = []
    for j in range(len(controls) - 1):
        a, b, c, d = (
            controls[max(0, j - 1)],
            controls[j],
            controls[j + 1],
            controls[min(len(controls) - 1, j + 2)],
        )
        for q in range(4):
            u = q / 4
            profile.append(
                tuple(
                    0.5
                    * (
                        (2 * b[k])
                        + (-a[k] + c[k]) * u
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u
                        + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * u * u * u
                    )
                    for k in range(2)
                )
            )
    profile.append(controls[-1])
    lower = [
        (y, z - 0.11 - 0.06 * (i / (len(profile) - 1)) ** 6)
        for i, (y, z) in enumerate(profile)
    ]
    for i in range(len(profile) - 1):
        y, z = profile[i]
        yy, zz = profile[i + 1]
        a, b = lower[i], lower[i + 1]
        m.face(
            [(-0.54, y, z), (0.56, y, z), (0.56, yy, zz), (-0.54, yy, zz)],
            wood,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        m.face(
            [
                (-0.54, a[0], a[1]),
                (-0.54, b[0], b[1]),
                (0.56, b[0], b[1]),
                (0.56, a[0], a[1]),
            ],
            wood,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
        )
        m.face(
            [(-0.54, y, z), (-0.54, yy, zz), (-0.54, b[0], b[1]), (-0.54, a[0], a[1])],
            wood,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        m.face(
            [(0.56, a[0], a[1]), (0.56, b[0], b[1]), (0.56, yy, zz), (0.56, y, z)],
            wood,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    y, z = profile[0]
    a = lower[0]
    m.face(
        [(-0.54, a[0], a[1]), (0.56, a[0], a[1]), (0.56, y, z), (-0.54, y, z)],
        wood,
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    y, z = profile[-1]
    a = lower[-1]
    m.face(
        [(-0.54, a[0], a[1]), (-0.54, y, z), (0.56, y, z), (0.56, a[0], a[1])],
        label,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )


def model(images, art):
    wood, peg, label, trim = assets(images, art)
    m = Mesh()
    plinth(m, wood)
    # Full wooden back and side posts support the canopy over the empty display.
    box(m, -0.51, 0.53, -0.48, -0.445, 0.19, 2.105, wood)
    for x in (-0.51, 0.495):
        box(m, x, x + 0.035, -0.445, -0.415, 0.19, 2.105, wood)
    box(m, -0.475, 0.495, -0.445, -0.430, 0.205, 2.095, wood)
    # Perforation/rust finish belongs only to the actual flat pegboard face.
    m.face(
        [
            (-0.475, -0.429, 0.205),
            (-0.475, -0.429, 2.095),
            (0.495, -0.429, 2.095),
            (0.495, -0.429, 0.205),
        ],
        peg,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    # The base is a shallow tray with a raised rim, not a flat printed wedge.
    for x in (-0.505, 0.512):
        box(m, x, x + 0.013, -0.465, -0.10, 0.19, 0.214, trim)
    box(m, -0.492, 0.512, -0.465, -0.452, 0.19, 0.214, trim)
    box(m, -0.492, 0.512, -0.113, -0.10, 0.19, 0.214, trim)
    canopy(m, wood, label)
    # Wood grain follows physical boards rather than primitive diamond UVs.
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat != wood:
            continue
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        axis = max(range(3), key=lambda j: abs(n[j]))
        u, v = (1, 2) if axis == 0 else (0, 2) if axis == 1 else (0, 1)
        low = (-0.54, -0.50, 0)
        size = (1.10, 0.44, 2.28)
        m.faces[i] = (
            ps,
            mat,
            [((p[u] - low[u]) / size[u], 1 - (p[v] - low[v]) / size[v]) for p in ps],
        )

    return m


def fit_reference(mesh, values, image):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = (bounds[i] + values[4 + i % 2] for i in range(4))

    def projected(m):
        points = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points),
            max(p[1] for p in points),
        )

    a, b, c, d = projected(mesh)
    xy = (x1 - x0) / (c - a)
    mesh.faces = [
        ([(x * xy, y * xy, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    original = mesh
    lo, hi = 0.4, 1.4
    for _ in range(40):
        factor = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * factor) for x, y, z in ps], k, u)
            for ps, k, u in original.faces
        ]
        a, b, c, d = projected(trial)
        if d - b < y1 - y0:
            lo = factor
        else:
            hi = factor
    a, b, c, d = projected(trial)
    screen_x = ((x0 + x1 - a - c) / 2) / 64
    screen_y = ((y0 + y1 - b - d) / 2) / 32
    return trial.transformed(dx=(screen_x + screen_y) / 2, dy=(screen_y - screen_x) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Fishing Shelf requires original front and rear source art")
    m = model(images, source_art)
    m.faces = [
        ([(x * 0.934, y * 0.934, z * 0.99) for x, y, z in ps], mat, uv)
        for ps, mat, uv in m.faces
    ]
    m = m.transformed({"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]])
    return (
        fit_reference(m, values, image),
        "Empty freestanding wood fishing-gear pegboard display with smoothly curved labeled canopy and tray plinth",
    )
