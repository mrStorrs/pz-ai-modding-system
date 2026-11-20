"""Two-cell source-fitted discard obstacle with pallet, burlap bags, tires, and debris."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_wasteland_{i}" for i in range(4)}
P = "wasteland_discard_obstacle4_"
VALUES = {
    "shisan_wasteland_0": (887, 0, 75, 138, 35, 104, 128, 256),
    "shisan_wasteland_1": (373, 228, 105, 157, 23, 78, 128, 256),
    "shisan_wasteland_2": (256, 228, 115, 147, 0, 88, 128, 256),
    "shisan_wasteland_3": (256, 377, 90, 126, 30, 120, 128, 256),
}
HASHES = {
    "shisan_wasteland_0": "fe4960ebedf45223d46c173892e6561b7ac648a129a8f2b3b35197d65d48419f",
    "shisan_wasteland_1": "4392ccdcff840b5f95a2d4a519853140f5b1591435a6c087bb50dfe572c0a500",
    "shisan_wasteland_2": "690a70bacbc04d657958f8adacd13a34817cba1d39df8143ab6d640e72bf2ff0",
    "shisan_wasteland_3": "936128b94b1c90e51f735ef18dcb5d1223ea74762c7fa85ee9b439b2691d908a",
}
PROPS = {
    "shisan_wasteland_0": {
        "CustomName": "Obstacle4",
        "Facing": "S",
        "GroupName": "Discard",
        "IsMoveAble": "",
        "PickUpWeight": "100",
        "SpriteGridPos": "0,0",
        "solidtrans": "",
    },
    "shisan_wasteland_1": {
        "CustomName": "Obstacle4",
        "Facing": "S",
        "GroupName": "Discard",
        "IsMoveAble": "",
        "PickUpWeight": "100",
        "SpriteGridPos": "1,0",
        "solidtrans": "",
    },
    "shisan_wasteland_2": {
        "CustomName": "Obstacle4",
        "Facing": "E",
        "GroupName": "Discard",
        "IsMoveAble": "",
        "PickUpWeight": "100",
        "SpriteGridPos": "0,1",
        "solidtrans": "",
    },
    "shisan_wasteland_3": {
        "CustomName": "Obstacle4",
        "Facing": "E",
        "GroupName": "Discard",
        "IsMoveAble": "",
        "PickUpWeight": "100",
        "SpriteGridPos": "0,0",
        "solidtrans": "",
    },
}
CELLS = {"S": ((0, 0), (1, 0)), "E": ((0, 0), (0, 1))}
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def orient_outward(m, start):
    volume = 0.0
    for pts, _, _ in m.faces[start:]:
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    if abs(volume) < 1e-12:
        raise ValueError("closed component has zero signed volume")
    if volume < 0:
        for i in range(start, len(m.faces)):
            pts, key, uv = m.faces[i]
            m.faces[i] = (pts[::-1], key, uv[::-1])
            if i in m.face_normals:
                m.face_normals[i] = m.face_normals[i][::-1]


def sampled(images, key, source, rect, size=(48, 48), bright=1.0, background=None):
    name = P + key
    if name not in images:
        im = source.crop(rect).convert("RGBA")
        if im.getchannel("A").getextrema()[0] < 220:
            if background is None:
                raise ValueError(f"{key} crop crosses transparent pixels: {rect}")
            base = Image.new("RGBA", im.size, tuple(background) + (255,))
            base.alpha_composite(im)
            im = base
        im = im.resize(size, Image.Resampling.NEAREST)
        pix = im.load()
        for y in range(im.height):
            for x in range(im.width):
                pix[x, y] = tuple(
                    min(255, round(c * bright)) for c in pix[x, y][:3]
                ) + (255,)
        images[name] = im
    return name


def solid(images, key, color):
    name = P + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return name


def materials(art, images):
    burlap = art["shisan_wasteland_0"][1]
    debris = art["shisan_wasteland_1"][1]
    sign = art["shisan_wasteland_2"][1]
    tire = art["shisan_wasteland_0"][1]
    scrap = art["shisan_wasteland_3"][1]
    t = {
        "burlap": sampled(images, "burlap", burlap, (25, 52, 43, 63), (48, 48), 1.0),
        "burlap2": sampled(
            images,
            "burlap2",
            art["shisan_wasteland_1"][1],
            (58, 65, 76, 85),
            (48, 48),
            1.0,
            (120, 100, 75),
        ),
        "wood": sampled(images, "wood", burlap, (17, 83, 32, 95), (48, 48), 0.72),
        "signface": sampled(
            images, "signface", sign, (77, 5, 94, 23), (48, 48), 1.0, (78, 49, 31)
        ),
        "tire": sampled(images, "tire", tire, (50, 126, 60, 134), (32, 32), 0.90),
        "hub": sampled(images, "hub", tire, (60, 123, 68, 130), (40, 40), 1.0),
        "metal": sampled(
            images, "metal", scrap, (35, 113, 45, 123), (40, 40), 1.0, (120, 120, 115)
        ),
        "dirt": sampled(images, "dirt", debris, (45, 115, 65, 135), (48, 48), 1.08),
    }
    t["wooddark"] = solid(images, "wooddark", (65, 42, 29))
    t["shadow"] = solid(images, "shadow", (29, 26, 22))
    t["rust"] = solid(images, "rust", (81, 56, 43))
    t["rim"] = t["hub"]
    images[P + "rim"] = images[P + "hub"]
    t["stone"] = solid(images, "stone", (91, 83, 68))
    t["red"] = solid(images, "red", (93, 41, 30))
    t["can"] = solid(images, "can", (91, 88, 78))
    return {k: P + k for k in t}


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, k, _ = m.faces[i]
        # Each box face maps its material field over the full face.
        m.faces[i] = (ps, k, UV)


def sack(m, x, y, z, rx, ry, rz, key, angle=0.0, seed=0):
    sides = 16
    phis = (-1.42, -1.12, -0.78, -0.43, -0.08, 0.28, 0.62, 0.94, 1.22, 1.42)
    rows = []
    ca, sa = math.cos(angle), math.sin(angle)
    for ri, phi in enumerate(phis):
        f = math.cos(phi)
        h = math.sin(phi)
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            wobble = 1 + 0.035 * math.sin(3 * a + seed) + 0.02 * math.sin(5 * a - seed)
            co = math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a))
            si = math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a))
            xx = rx * f * co * wobble
            yy = ry * f * si * wobble
            row.append(
                (
                    x + ca * xx - sa * yy,
                    y + sa * xx + ca * yy,
                    z + rz * h + 0.009 * math.sin(2 * a + seed) * f,
                )
            )
        rows.append(row)
    bottom = (x, y, z - rz)
    top = (x, y, z + rz)
    for i in range(sides):
        j = (i + 1) % sides
        m.face(
            [bottom, rows[0][j], rows[0][i]],
            key,
            [(0.5, 0.5), ((j + 0.5) / sides, 0.5), ((i + 0.5) / sides, 0.5)],
        )
        m.face(
            [top, rows[-1][i], rows[-1][j]],
            key,
            [(0.5, 0.5), ((i + 0.5) / sides, 0.5), ((j + 0.5) / sides, 0.5)],
        )
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            k = (i + 1) % sides
            u0 = i / sides
            u1 = (i + 1) / sides
            v0 = j / (len(rows) - 1)
            v1 = (j + 1) / (len(rows) - 1)
            m.face([a[i], a[k], b[k]], key, [(u0, v0), (u1, v0), (u1, v1)])
            m.face([a[i], b[k], b[i]], key, [(u0, v0), (u1, v1), (u0, v1)])


def slanted_board(m, x0, x1, z0, z1, y0, lean, thick, key):
    # Board is a closed cuboid in a sloped pallet plane.
    start = len(m.faces)
    f = [
        (x0, y0 + lean * z0, z0),
        (x1, y0 + lean * z0, z0),
        (x1, y0 + lean * z1, z1),
        (x0, y0 + lean * z1, z1),
    ]
    b = [(x, y + thick, z) for x, y, z in f]
    m.face(f[::-1], key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.face(b, key)
    for i in range(4):
        j = (i + 1) % 4
        m.face([f[i], f[j], b[j], b[i]], key, UV)
    orient_outward(m, start)


def oriented_box(m, x, y, z0, z1, width, thick, key, front_key=None):
    start = len(m.faces)
    # Pallet/sign faces present their broad surface to S; the E set shows their reverse/edge.
    u = (math.sqrt(0.5), -math.sqrt(0.5))
    n = (math.sqrt(0.5), math.sqrt(0.5))

    def at(a, b, z):
        return (x + u[0] * a + n[0] * b, y + u[1] * a + n[1] * b, z)

    front = [
        at(-width / 2, thick / 2, z0),
        at(-width / 2, thick / 2, z1),
        at(width / 2, thick / 2, z1),
        at(width / 2, thick / 2, z0),
    ]
    back = [
        at(-width / 2, -thick / 2, z0),
        at(-width / 2, -thick / 2, z1),
        at(width / 2, -thick / 2, z1),
        at(width / 2, -thick / 2, z0),
    ]
    m.face(front[::-1], front_key or key, UV)
    m.face(back, key)
    for i in range(4):
        j = (i + 1) % 4
        m.face([front[i], front[j], back[j], back[i]], key, UV)
    orient_outward(m, start)


def sign_board(m, x, y, z, keywood, keyface):
    # The print faces S; the E view sees the weathered reverse and edge.
    box(m, x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, z + 0.12, keywood)
    oriented_box(m, x, y, z, z + 0.46, 0.37, 0.05, keywood)
    u = math.sqrt(0.5) * 0.04
    oriented_box(m, x + u, y + u, z + 0.08, z + 0.37, 0.26, 0.006, keywood, keyface)
    oriented_box(m, x + u, y + u, z + 0.035, z + 0.08, 0.33, 0.035, keywood)
    oriented_box(m, x + u, y + u, z + 0.37, z + 0.415, 0.33, 0.035, keywood)
    oriented_box(m, x + u, y + u, z + 0.08, z + 0.37, 0.035, 0.035, keywood)
    # The print and trim sit proud of the board so the face remains visible.
    # The upright stake continues through the board into the supported pile.
    box(m, x - 0.016, x + 0.016, y - 0.016, y + 0.016, z - 0.02, z + 0.13, keywood)


def wheel_hub(m, x, y, z, radius, depth, key, sides=24):
    start = len(m.faces)
    back = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y - depth / 2,
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    front = [(px, y + depth / 2, pz) for px, py, pz in back]
    m.face(back, key)
    m.face(front[::-1], key)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([back[j], back[i], front[i], front[j]], key, UV)
    orient_outward(m, start)


def cylinder_between(m, a, b, radius, key, sides=16):
    start = len(m.faces)
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(q * q for q in axis))
    axis = [q / length for q in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ln = math.sqrt(sum(q * q for q in u))
    u = [q / ln for q in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for p in (a, b):
        rings.append(
            [
                tuple(
                    p[j]
                    + radius
                    * (
                        u[j] * math.cos(i * math.tau / sides)
                        + v[j] * math.sin(i * math.tau / sides)
                    )
                    for j in range(3)
                )
                for i in range(sides)
            ]
        )
    lo, hi = rings
    m.face(lo[::-1], key)
    m.face(hi, key)
    for i in range(sides):
        j = (i + 1) % sides
        m.face(
            [lo[i], lo[j], hi[j], hi[i]],
            key,
            [
                (i / sides, 0),
                ((i + 1) / sides, 0),
                ((i + 1) / sides, 1),
                (i / sides, 1),
            ],
        )
    orient_outward(m, start)


def wheel_annulus(m, x, y, z, outer, inner, depth, key, sides=32):
    rings = []
    for radius, yy in (
        (outer, y - depth / 2),
        (inner, y - depth / 2),
        (inner, y + depth / 2),
        (outer, y + depth / 2),
    ):
        rings.append(
            [
                (
                    x + radius * math.cos(i * math.tau / sides),
                    yy,
                    z + radius * math.sin(i * math.tau / sides),
                )
                for i in range(sides)
            ]
        )
    back_outer, back_inner, front_inner, front_outer = rings
    for i in range(sides):
        j = (i + 1) % sides
        u0 = i / sides
        u1 = (i + 1) / sides
        m.face(
            [front_outer[i], front_inner[i], front_inner[j], front_outer[j]],
            key,
            [(u0, 1), (u0, 0), (u1, 0), (u1, 1)],
        )
        m.face(
            [back_inner[i], back_outer[i], back_outer[j], back_inner[j]],
            key,
            [(u0, 0), (u0, 1), (u1, 1), (u1, 0)],
        )
        m.face(
            [back_outer[j], back_outer[i], front_outer[i], front_outer[j]],
            key,
            [(u1, 0), (u0, 0), (u0, 1), (u1, 1)],
        )
        m.face(
            [back_inner[i], back_inner[j], front_inner[j], front_inner[i]],
            key,
            [(u0, 0), (u1, 0), (u1, 1), (u0, 1)],
        )


def tire(m, x, y, z, key, hub):
    # Upright tire and center hub are perpendicular to the ground, with tire bottom at Z=0.
    center = z + 0.235
    wheel_annulus(m, x, y, center, 0.235, 0.095, 0.082, key)
    wheel_hub(m, x, y + 0.047, center, 0.097, 0.025, hub)


def whole(images, art):
    t = materials(art, images)
    m = Mesh()
    # Irregular low debris base is a cluster of individually closed rounded rubble forms.
    rubble = [
        (-0.18, -0.13, 0.11, 0.34, 0.25, 0.11),
        (0.23, 0.12, 0.12, 0.34, 0.27, 0.12),
        (0.64, 0.12, 0.12, 0.35, 0.27, 0.12),
        (1.02, 0.06, 0.12, 0.38, 0.28, 0.12),
        (1.00, -0.15, 0.09, 0.24, 0.22, 0.09),
        (0.22, -0.30, 0.07, 0.18, 0.13, 0.07),
    ]
    for i, (x, y, z, rx, ry, rz) in enumerate(rubble):
        sack(m, x, y, z, rx, ry, rz, t["dirt"], i * 0.38, i * 0.6)
    # Eleven discrete sandbags rest on the debris and one another.
    for i, bag in enumerate(
        (
            (-0.25, 0.08, 0.24, 0.24, 0.17, 0.12, t["burlap"], -0.20),
            (0.02, 0.10, 0.37, 0.24, 0.17, 0.12, t["burlap2"], 0.12),
            (0.27, 0.14, 0.53, 0.24, 0.17, 0.11, t["burlap"], 0.08),
            (0.47, 0.10, 0.43, 0.25, 0.17, 0.12, t["burlap2"], -0.15),
            (0.83, 0.16, 0.31, 0.27, 0.17, 0.12, t["burlap"], 0.18),
            (1.12, 0.13, 0.42, 0.29, 0.18, 0.12, t["burlap2"], -0.22),
            (1.40, 0.15, 0.29, 0.27, 0.16, 0.12, t["burlap"], 0.10),
            (1.02, -0.04, 0.59, 0.26, 0.16, 0.11, t["burlap2"], 0.26),
            (1.38, -0.06, 0.52, 0.27, 0.17, 0.12, t["burlap"], -0.14),
            (0.58, 0.18, 0.66, 0.22, 0.14, 0.10, t["burlap2"], 0.04),
        )
    ):
        x, y, z, rx, ry, rz, key, a = bag
        sack(m, x, y, z, rx, ry, rz, key, a, i * 0.71)
    # A weathered slatted shipping pallet leans against the pile, with actual gaps and rear runners.
    plank_w = 0.080
    gap = 0.019
    left = -0.52
    for i in range(7):
        x0 = left + i * (plank_w + gap)
        slanted_board(m, x0, x0 + plank_w, 0.055, 0.89, -0.30, 0.27, 0.035, t["wood"])
    for z in (0.19, 0.56, 0.84):
        slanted_board(m, -0.52, 0.17, z, z + 0.055, -0.32, 0.27, 0.045, t["wooddark"])
    # Pallet feet give its lower edge real ground support.
    for x in (-0.43, -0.10, 0.12):
        slanted_board(
            m, x - 0.045, x + 0.045, 0, 0.14, -0.35, 0.27, 0.060, t["wooddark"]
        )
    # Back sign and stake sit behind the bags; its inset is source-sampled artwork, not a flat object proxy.
    sign_board(m, 0.516, -0.047, 1.10, t["wood"], t["signface"])
    # Two grounded tires carry source-like rusted hubs, with one partially buried among the bags.
    tire(m, 0.14, 0.12, 0, t["tire"], t["rim"])
    tire(m, 0.92, 0.08, 0, t["tire"], t["rim"])
    # Torn metal scrap/can and a broken dark plank are distinct finite objects at the debris edge.
    cylinder_between(
        m, (0.11, -0.41, 0.055), (0.33, -0.31, 0.055), 0.055, t["metal"], 16
    )
    # Small colored trash chips remain bounded and rest directly on the debris forms.
    for x, y, z, rx, ry, rz, key in (
        (-0.38, 0.01, 0.18, 0.06, 0.05, 0.035, t["red"]),
        (0.05, 0.29, 0.19, 0.05, 0.04, 0.03, t["stone"]),
        (0.54, -0.266, 0.135, 0.05, 0.04, 0.033, t["stone"]),
        (0.98, 0.30, 0.17, 0.06, 0.05, 0.03, t["red"]),
    ):
        m.ellipsoid(x, y, z, rx, ry, rz, key, 8, 4)
    m.smooth((t["burlap"], t["burlap2"], t["dirt"]))
    return m, t


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All original Obstacle4 facings required")
    if tuple(values) != VALUES[name]:
        raise ValueError(f"Obstacle4 source values changed for {name}")
    if props != PROPS[name]:
        raise ValueError(f"Obstacle4 properties changed for {name}: {props}")
    if hashlib.sha256(image.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Obstacle4 source pixels changed for {name}")
    base, _ = whole(images, source_art)
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    oriented = base.transformed(90 if facing == "E" else 0)
    cells = CELLS[facing]
    section = partition(
        oriented.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells)
    )
    if section.triangles() > 5000:
        raise ValueError(f"{name} exceeds triangle budget: {section.triangles()}")
    return (
        section,
        "Partitioned two-cell discard obstacle of a leaning open-slat pallet, source-finished sacks, paired tires, inset sign and finite debris/scrap; exact source grid cell only",
    )
