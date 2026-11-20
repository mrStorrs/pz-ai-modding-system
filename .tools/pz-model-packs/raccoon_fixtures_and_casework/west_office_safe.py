"""Finite, source-sampled West District Office safe and four authored facings."""

import math, random
from PIL import Image

from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd6_{i}" for i in range(104, 108)}
EXPECTED = {
    "shisan_rpd6_104": "S",
    "shisan_rpd6_105": "E",
    "shisan_rpd6_106": "N",
    "shisan_rpd6_107": "W",
}
PREFIX = "west_safe_"


def _patch(key, rgba, box):
    crop = rgba.crop(box).convert("RGB")
    med = []
    for channel in range(3):
        values = sorted(crop.getdata(band=channel))
        med.append(values[len(values) // 2])
    image = Image.new("RGBA", (16, 16))
    rng = random.Random(sum(ord(c) for c in key))
    for y in range(16):
        for x in range(16):
            n = rng.randrange(-4, 5)
            image.putpixel((x, y), tuple(max(0, min(255, c + n)) for c in med) + (255,))
    return image


def _materials(images, source_art):
    if PREFIX + "body" in images:
        return
    canvases = {}
    for name, (values, img) in source_art.items():
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(img, (values[4], values[5]))
        canvases[name] = c
    images[PREFIX + "body"] = _patch(
        PREFIX + "body", canvases["shisan_rpd6_106"], (8, 155, 55, 220)
    )
    images[PREFIX + "side"] = _patch(
        PREFIX + "side", canvases["shisan_rpd6_106"], (63, 155, 90, 220)
    )
    images[PREFIX + "top"] = _patch(
        PREFIX + "top", canvases["shisan_rpd6_106"], (30, 135, 70, 155)
    )
    images[PREFIX + "door"] = _patch(
        PREFIX + "door", canvases["shisan_rpd6_104"], (39, 150, 78, 195)
    )
    images[PREFIX + "edge"] = _patch(
        PREFIX + "edge", canvases["shisan_rpd6_104"], (40, 190, 90, 215)
    )
    images[PREFIX + "dial"] = _patch(
        PREFIX + "dial", canvases["shisan_rpd6_104"], (55, 169, 61, 176)
    )
    images[PREFIX + "steel"] = _patch(
        PREFIX + "steel", canvases["shisan_rpd6_104"], (44, 182, 47, 184)
    )
    images[PREFIX + "brass"] = _patch(
        PREFIX + "brass", canvases["shisan_rpd6_104"], (67, 191, 71, 195)
    )
    images[PREFIX + "brass"] = images[PREFIX + "brass"].point(
        lambda c: min(255, round(c * 1.35 + 9))
    )


def _quad(m, points, mat, uv=None):
    if uv is None:
        uv = (
            [(0, 0), (1, 0), (1, 1), (0, 1)]
            if len(points) == 4
            else [
                (
                    0.5 + 0.46 * math.cos(i * math.tau / len(points)),
                    0.5 + 0.46 * math.sin(i * math.tau / len(points)),
                )
                for i in range(len(points))
            ]
        )
    m.face(points, PREFIX + mat, uv)


def _box(m, x0, x1, y0, y1, z0, z1, mat, face_mats=None):
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    mats = face_mats or {}
    for key, pts in [
        ("bottom", [a, d, c, b]),
        ("top", [e, f, g, h]),
        ("front", [a, b, f, e]),
        ("back", [d, h, g, c]),
        ("left", [a, e, h, d]),
        ("right", [b, c, g, f]),
    ]:
        _quad(m, pts, mats.get(key, mat))


def _beveled_body(m, x0, x1, y0, y1, z0, z1, b):
    ring = [
        (x0 + b, y0),
        (x1 - b, y0),
        (x1, y0 + b),
        (x1, y1 - b),
        (x1 - b, y1),
        (x0 + b, y1),
        (x0, y1 - b),
        (x0, y0 + b),
    ]
    low = [(x, y, z0 + b) for x, y in ring]
    high = [(x, y, z1 - b) for x, y in ring]
    for i in range(8):
        j = (i + 1) % 8
        mat = "door" if i == 4 else "side" if i in (0, 2, 6) else "body"
        _quad(m, [low[i], low[j], high[j], high[i]], mat)
    inner = [
        (x0 + 2 * b, y0 + b),
        (x1 - 2 * b, y0 + b),
        (x1 - b, y0 + 2 * b),
        (x1 - b, y1 - 2 * b),
        (x1 - 2 * b, y1 - b),
        (x0 + 2 * b, y1 - b),
        (x0 + b, y1 - 2 * b),
        (x0 + b, y0 + 2 * b),
    ]
    top = [(x, y, z1) for x, y in inner]
    bottom = [(x, y, z0) for x, y in inner]
    top_uv = [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in inner]
    _quad(m, top, "top", top_uv)
    _quad(m, bottom[::-1], "edge", top_uv)

    def ring_inset(z):
        points = [
            (x0 + 2 * b, y0 + b),
            (x1 - 2 * b, y0 + b),
            (x1 - b, y0 + 2 * b),
            (x1 - b, y1 - 2 * b),
            (x1 - 2 * b, y1 - b),
            (x0 + 2 * b, y1 - b),
            (x0 + b, y1 - 2 * b),
            (x0 + b, y0 + 2 * b),
        ]
        return [(x, y, z) for x, y in points]

    upper = ring_inset(z1)
    lower = ring_inset(z0)
    for i in range(8):
        j = (i + 1) % 8
        _quad(m, [high[i], high[j], upper[j], upper[i]], "top")
        _quad(m, [lower[i], lower[j], low[j], low[i]], "edge")


def _cylinder(m, a, b, r, mat, sides=12):
    axis = tuple(b[i] - a[i] for i in range(3))
    L = math.sqrt(sum(x * x for x in axis))
    axis = tuple(x / L for x in axis)
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ll = math.sqrt(sum(x * x for x in u))
    u = tuple(x / ll for x in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    lo = []
    hi = []
    for i in range(sides):
        ang = math.tau * i / sides
        off = tuple(r * (u[k] * math.cos(ang) + v[k] * math.sin(ang)) for k in range(3))
        lo.append(tuple(a[k] + off[k] for k in range(3)))
        hi.append(tuple(b[k] + off[k] for k in range(3)))
    _quad(m, lo[::-1], mat)
    _quad(m, hi, mat)
    for i in range(sides):
        j = (i + 1) % sides
        _quad(m, [lo[i], lo[j], hi[j], hi[i]], mat)


def _canonical():
    m = Mesh()
    x0, x1 = -0.38, 0.38
    y0, y1 = -0.31, 0.31
    z0, z1 = 0.025, 0.955
    _beveled_body(m, x0, x1, y0, y1, z0, z1, 0.014)
    # A closed, inset door slab is joined to a raised perimeter bezel on the +Y face.
    fy = y1
    _box(m, -0.315, 0.315, fy - 0.004, fy + 0.012, 0.105, 0.835, "edge")
    _box(m, -0.294, 0.294, fy + 0.008, fy + 0.024, 0.125, 0.815, "door")
    # raised inner door reveal; four rails meet at their corners.
    for x0r, x1r, z0r, z1r in (
        (-0.299, -0.284, 0.12, 0.82),
        (0.284, 0.299, 0.12, 0.82),
        (-0.286, 0.286, 0.122, 0.135),
        (-0.286, 0.286, 0.805, 0.818),
    ):
        _box(m, x0r, x1r, fy + 0.022, fy + 0.028, z0r, z1r, "edge")
    # Hinges along the left edge are real joined hardware barrels and plates.
    for z in (0.205, 0.735):
        _box(m, -0.326, -0.295, fy - 0.005, fy + 0.045, z - 0.038, z + 0.038, "edge")
        _cylinder(
            m,
            (-0.309, fy + 0.046, z - 0.033),
            (-0.309, fy + 0.046, z + 0.033),
            0.012,
            "top",
            10,
        )
    # A circular dial escutcheon, central lock, short lever, and lower handle.
    _cylinder(
        m, (0.025, fy + 0.020, 0.755), (0.025, fy + 0.052, 0.755), 0.054, "edge", 16
    )
    _cylinder(
        m, (0.025, fy + 0.045, 0.755), (0.025, fy + 0.059, 0.755), 0.040, "dial", 16
    )
    _cylinder(
        m, (0.025, fy + 0.055, 0.755), (0.025, fy + 0.077, 0.755), 0.024, "brass", 12
    )
    _box(m, -0.174, -0.143, fy + 0.020, fy + 0.047, 0.47, 0.57, "edge")
    _box(m, -0.194, -0.124, fy + 0.043, fy + 0.065, 0.495, 0.524, "steel")
    _cylinder(
        m, (0.11, fy + 0.020, 0.495), (0.11, fy + 0.054, 0.495), 0.037, "edge", 12
    )
    _cylinder(
        m, (0.11, fy + 0.050, 0.495), (0.11, fy + 0.068, 0.495), 0.021, "brass", 12
    )
    # Base plinth and corner feet are in contact with the ground plane.
    _box(m, x0 - 0.018, x1 + 0.018, y0 - 0.018, y1 + 0.018, 0, 0.055, "edge")
    return m


def _rotate(m, degrees):
    r = math.radians(degrees)
    c = math.cos(r)
    s = math.sin(r)
    out = Mesh()
    for points, mat, uv in m.faces:
        out.face([(c * x - s * y, s * x + c * y, z) for x, y, z in points], mat, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four source facings are required")
    if props.get("Facing") != EXPECTED[name]:
        raise ValueError("Unexpected facing for " + name)
    _materials(images, source_art)
    m = _canonical()
    # Preserve the source camera convention: S is canonical, then rotate through the recorded cardinal facings.
    degrees = {"S": 0, "E": -90, "N": 180, "W": 90}[props["Facing"]]
    m = _rotate(m, degrees)
    narrowed = Mesh()
    for pts, mat, uv in m.faces:
        narrowed.face([(x * 0.946, y * 0.946, z) for x, y, z in pts], mat, uv)
    m = narrowed
    # Each original trim has a different local anchor; translations follow the unscaled fixed source camera.
    anchors = {
        "S": (-0.0084, -0.2114),
        "E": (-0.2114, -0.0084),
        "N": (-0.0077, 0.1953),
        "W": (0.1875, 0.0001),
    }
    dx, dy = anchors[props["Facing"]]
    out = Mesh()
    for pts, mat, uv in m.faces:
        out.face([(x + dx, y + dy, z) for x, y, z in pts], mat, uv)
    return (
        out,
        "Closed floor-standing steel safe with hinged door, rotary lock, handle, source-sampled mottled finish and grounded plinth",
    )
