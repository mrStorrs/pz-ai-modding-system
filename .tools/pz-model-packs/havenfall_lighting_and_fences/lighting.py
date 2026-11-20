"""Store display lights, oversize dial and physical softbox fixtures."""

from statistics import median

import numpy as np
from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_storage01_furniture.paint import paint_observed_faces
from havenfall_windows.geometry import store
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_lighting_ref_"
K = 78.383666
COLORS = {
    "wood": (132, 90, 58, 255),
    "edge": (161, 113, 80, 255),
    "black": (47, 45, 39, 255),
    "pipe": (82, 67, 48, 255),
    "brass": (109, 91, 56, 255),
    "cream": (238, 226, 192, 255),
    "glass": (189, 152, 99, 205),
    "satin": (43, 48, 49, 255),
    "diffuser": (230, 229, 220, 255),
    "reflector": (117, 121, 115, 255),
}


def place_display_lights():
    m = Mesh()

    def box(a, b, c, d, e, f, k):
        m.box(a, b, c, d, e, f, PREFIX + k)

    x0, x1 = -0.493, 0.478
    y0, y1 = -0.432, 1.454
    box(x0 + 0.013, x1 - 0.013, y0, y1, 0, 0.083, "black")
    for z in (0.068, 0.301, 0.574):
        box(x0, x1, y0, y1, z, z + 0.078, "wood")
        box(
            x1 - 0.037, x1 + 0.010, y0 - 0.006, y1 + 0.006, z + 0.019, z + 0.068, "edge"
        )
    for y in (y0, y1 - 0.063):
        box(x0, x1, y, y + 0.062, 0.062, 0.607, "black")
    box(x0, x0 + 0.055, y0 + 0.04, y1 - 0.04, 0.050, 0.613, "black")
    for y in (0.024, 0.845):
        box(x0 + 0.228, x1 - 0.236, y - 0.20, y + 0.223, 0.628, 0.798, "wood")
        box(x0 + 0.170, x1 - 0.184, y - 0.253, y + 0.267, 0.787, 0.852, "edge")

    def at_screen(u, v, y):
        x = y + (u - 64) / 64
        return x, y, (224 + 32 * (x + y) - v) / K

    roof = []
    for back, knee, front, y in (
        ((-48.1, 113.7), (-29.4, 106.4), (-13.1, 129.3), 1.393),
        ((11.0, 87.1), (30.5, 78.0), (46.7, 99.3), 0.431),
        ((74.3, 54.6), (94.4, 46.7), (109.5, 69.1), -0.397),
    ):
        rear, ridge, face = (at_screen(*pixel, y) for pixel in (back, knee, front))
        for px, py, pz in (rear, face):
            m.segment((px, py, 0.638), (px, py, pz + 0.008), 0.023, PREFIX + "black", 8)
        m.segment(rear, ridge, 0.024, PREFIX + "pipe", 8)
        m.segment(
            (ridge[0], ridge[1], ridge[2] - 0.012), face, 0.021, PREFIX + "pipe", 8
        )
        roof.extend((rear, ridge))
    for a, b in zip(roof, roof[1:]):
        start = tuple(x - 0.009 * (y - x) for x, y in zip(a, b))
        stop = tuple(y + 0.011 * (y - x) for x, y in zip(a, b))
        m.segment(start, stop, 0.011, PREFIX + "pipe", 8)
    for u, top_v, radius in (
        (-0.9, 119.7, 0.181),
        (37.0, 102.4, 0.181),
        (74.2, 83.6, 0.181),
    ):
        pair = next(
            (a, b)
            for a, b in zip(roof, roof[1:])
            if 64 + 64 * (a[0] - a[1]) <= u <= 64 + 64 * (b[0] - b[1])
        )
        a, b = pair
        start_u, stop_u = [64 + 64 * (q[0] - q[1]) for q in pair]
        weight = (u - start_u) / (stop_u - start_u)
        hook = tuple(x + (y - x) * weight for x, y in zip(a, b))
        x, y, z = at_screen(u, top_v, hook[1])
        m.segment(hook, (x, y, z - 0.030), 0.015, PREFIX + "black", 10)
        m.frustum(x, y, z - 0.188, radius, radius * 0.992, 0.195, PREFIX + "cream", 16)
        m.frustum(
            x, y, z - 0.002, radius * 0.99, radius * 0.967, 0.022, PREFIX + "cream", 16
        )
        m.frustum(
            x, y, z - 0.204, radius * 0.952, radius * 0.986, 0.024, PREFIX + "edge", 16
        )
    return m


def oil_lantern(values):
    m = Mesh()
    x = 0.220
    y = x - (64.3 - 64) / 64
    # Estimate the tiny lantern's footprint from its floor silhouette.
    base = (224 + 32 * (x + y) - (values[5] + values[3] - 3)) / K
    x -= base * K / 64
    y -= base * K / 64
    for lo, hi, z, h, c in (
        (0.088, 0.073, 0, 0.068, "black"),
        (0.074, 0.095, 0.044, 0.098, "brass"),
        (0.093, 0.076, 0.134, 0.17, "glass"),
        (0.079, 0.085, 0.292, 0.051, "black"),
        (0.083, 0.052, 0.330, 0.065, "pipe"),
        (0.057, 0.055, 0.381, 0.026, "black"),
    ):
        m.frustum(x, y, z, lo, hi, h, PREFIX + c, 10)
    for offset in (-0.073, 0.073):
        m.segment(
            (x + offset, y, 0.10), (x + offset, y, 0.325), 0.012, PREFIX + "black", 7
        )
    path = [
        (x - 0.053, y, 0.377),
        (x - 0.045, y, 0.469),
        (x, y, 0.495),
        (x + 0.045, y, 0.469),
        (x + 0.053, y, 0.377),
    ]
    for a, b in zip(path, path[1:]):
        m.segment(a, b, 0.010, PREFIX + "pipe", 7)
    return m


def invert(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return (s + d) / 2, (s - d) / 2, z


def shell(m, front, back, side, rear, surface):
    center = np.mean(front + back, axis=0)

    def put(ps, k):
        a, b, c = np.asarray(ps[:3])
        out = np.asarray(ps).mean(axis=0) - center
        if np.dot(np.cross(b - a, c - a), out) < 0:
            ps = ps[::-1]
        m.face(ps, PREFIX + k)

    put(front, surface)
    put(back, rear)
    for i in range(4):
        j = (i + 1) % 4
        put([front[i], front[j], back[j], back[i]], side)


def lamp_softbox(facing):
    m = Mesh()

    def rod(a, b, r, k, s=8):
        m.segment(a, b, r, PREFIX + k, s)

    mast = invert(50.0, 232, 0.02)
    hub = (mast[0], mast[1], 0.538)
    tip = (mast[0], mast[1], 1.999)
    rod(mast, hub, 0.024, "black")
    rod(hub, tip, 0.0115, "pipe")
    rod(
        (mast[0], mast[1], 1.39),
        (tip[0] + 0.002, tip[1], tip[2] + 0.006),
        0.008,
        "black",
    )
    for y, r in ((0.517, 0.038), (1.085, 0.025), (1.602, 0.027), (1.984, 0.041)):
        rod((mast[0], mast[1], y - 0.028), (mast[0], mast[1], y + 0.024), r, "black")
    for u, v in ((17.8, 222.9), (69, 242.5), (68.3, 208.1)):
        foot = invert(u, v, 0.020)
        x, y, _ = foot
        m.box(x - 0.018, x + 0.018, y - 0.015, y + 0.015, 0, 0.038, PREFIX + "black")
        rod(hub, foot, 0.0125, "black", 8)
        link = tuple(0.58 * a + 0.42 * b for a, b in zip(hub, foot))
        rod((mast[0], mast[1], 0.135), link, 0.008, "pipe", 7)

    face = []
    for u, v in ((67.4, 112), (97.0, 85), (114.5, 22), (68.4, 45)):
        x = 0.299
        y = x - (u - 64) / 64
        face.append((x, y, (224 + 32 * (x + y) - v) / K))
    inner = np.mean(face, axis=0)
    seat = invert(44, 46, 2.297)
    back = [tuple(np.asarray(seat) + 0.235 * (np.asarray(q) - inner)) for q in face]
    shell(m, face, back, "satin", "black", "diffuser")
    inner_face = [
        tuple(0.965 * np.asarray(p) + 0.035 * inner + (0.009, 0, 0)) for p in face
    ]
    shell(
        m,
        inner_face,
        [tuple(np.asarray(q) - (0.016, 0, 0)) for q in inner_face],
        "reflector",
        "satin",
        "diffuser",
    )
    for a, b in zip(face, face[1:] + face[:1]):
        rod(a, b, 0.013, "reflector", 6)
    rear = invert(34.6, 36, 2.38)
    rod(rear, seat, 0.092, "black", 14)
    rod(tip, (seat[0], seat[1], seat[2] + 0.004), 0.027, "pipe", 9)
    if facing == "S":
        m.faces = [
            ([(y, x + 0.021, z) for x, y, z in reversed(ps)], key, uv[::-1])
            for ps, key, uv in m.faces
        ]
    return m


def wall_fixture(name, num, facing, values, image, images):
    light_face = "S" if facing == "S" else "E"
    px = [v for v in image.getdata() if v[3] > 128]
    tone = tuple(
        max(18, min(108, round(median(p[i] for p in px) * 0.63))) for i in range(3)
    )
    light = store(images, "light_face", finish(image, light_face))
    rim = store(images, "light_edge", Image.new("RGBA", (1, 1), (*tone, 255)))
    m = Mesh()
    front = -0.452 if num in (17, 18) else -0.458
    add_panel(
        m,
        _components(image),
        name,
        values,
        light_face,
        front,
        -0.50,
        light,
        rim,
        image.size,
    )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-lighting-01_"):
        return None
    n = int(name.rsplit("_", 1)[1])
    for c, rgba in COLORS.items():
        images[PREFIX + c] = Image.new("RGBA", (1, 1), rgba)
    if n in (8, 9):
        y = int(props["SpriteGridPos"].split(",")[1])
        m = place_display_lights().transformed(dy=-y)
        m = partition(m, {**props, "_GridCells": ((0, 0), (0, 1))})
        desc = "Two-cell illuminated merchandising counter with separate open shelves and supported hanging globes"
    elif n == 16:
        m = oil_lantern(values)
        desc = "Small metal tabletop lantern with a loop handle, guarded glass, and a supported burner"
    elif 17 <= n <= 22:
        m = wall_fixture(name, n, props["Facing"], values, image, images)
        return (
            m,
            "Wall-seated illuminated sign or brass clock segment carrying its original dial and raised edge",
        )
    elif n in (24, 25):
        m = lamp_softbox(props["Facing"])
        desc = "Studio softbox with a closed cloth enclosure, separate diffuser, telescoping stand and three grounded feet"
    else:
        return None
    paint_observed_faces(m, name, values, image, images)
    return m, desc
