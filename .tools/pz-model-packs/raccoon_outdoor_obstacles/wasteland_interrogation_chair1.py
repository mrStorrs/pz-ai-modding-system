"""Source-fitted finite wood-and-metal interrogation chair pair."""

import hashlib
import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_wasteland_118", "shisan_wasteland_119"}
PROPS = {
    "BedType": "badBed",
    "BlocksPlacement": "",
    "CustomName": "Chair1",
    "Facing": None,
    "GroupName": "Interrogation",
    "IsLow": "",
    "IsMoveAble": "",
    "PickUpWeight": "75",
    "bed": "",
    "solidtrans": "",
}
VALUES = {
    "shisan_wasteland_118": (259, 62, 112, 148, 12, 103, 128, 256),
    "shisan_wasteland_119": (374, 0, 111, 149, 6, 101, 128, 256),
}
HASHES = {
    "shisan_wasteland_118": "41d0896f8be890969f48ec3919ed6a010793679ddeb2c8b3afad2de3cf8ef697",
    "shisan_wasteland_119": "51f71fe5f519dc581ebbb71c4a8da5085aaa8dc86dc41db357deab4176747ab9",
}
P = "wasteland_interrogation_chair1_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def mat(images, key, color):
    name = P + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return name


def sampled(images, key, source, rect, size=(48, 48), bright=1.0):
    name = P + key
    if name not in images:
        im = source.crop(rect).convert("RGBA")
        if im.getchannel("A").getextrema()[0] < 220:
            raise ValueError(f"finish crop {rect} crosses transparent source for {key}")
        im = im.resize(size, Image.Resampling.BICUBIC)
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                px[x, y] = tuple(min(255, round(c * bright)) for c in px[x, y][:3]) + (
                    255,
                )
        images[name] = im
    return name


def sampled_flat(images, key, source, rect, bright=1.0):
    name = P + key
    if name not in images:
        im = source.crop(rect).convert("RGBA")
        if im.getchannel("A").getextrema()[0] < 220:
            raise ValueError(f"flat finish crop {rect} crosses transparent source")
        rgb = tuple(
            round(sum(p[i] for p in im.getdata()) / (im.width * im.height) * bright)
            for i in range(3)
        )
        images[name] = Image.new(
            "RGBA", (8, 8), tuple(min(255, c) for c in rgb) + (255,)
        )
    return name


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (ps, k, UV)


def triangulate(poly):
    """Ear-clip a simple 2D outline, retaining its original winding."""
    area = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    orient = 1 if area > 0 else -1
    left = list(range(len(poly)))
    out = []

    def cross2(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        q = (cross2(a, b, p), cross2(b, c, p), cross2(c, a, p))
        return all(v * orient >= -1e-10 for v in q)

    while len(left) > 3:
        found = False
        for k, i in enumerate(left):
            a, b, c = left[k - 1], i, left[(k + 1) % len(left)]
            if cross2(poly[a], poly[b], poly[c]) * orient <= 1e-10:
                continue
            if any(
                inside(poly[q], poly[a], poly[b], poly[c])
                for q in left
                if q not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            left.pop(k)
            found = True
            break
        if not found:
            raise ValueError("could not triangulate source outline")
    out.append(tuple(left))
    return out


def prism_y(m, outline, yfront, yback, key, uvkey=None):
    """Closed convex side silhouette extruded along Y; outline uses (x,z)."""
    front = [(x, yfront, z) for x, z in outline]
    back = [(x, yback, z) for x, z in outline]
    # Source-facing south side is -Y; these orders make front and back outward.
    uvs = [((x + 0.4) / 0.8, 1 - z / 1.35) for x, z in outline]
    for tri in triangulate(outline):
        m.face([front[i] for i in tri], uvkey or key, [uvs[i] for i in tri])
        m.face([back[i] for i in tri[::-1]], key, [uvs[i] for i in tri[::-1]])
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.face([front[i], back[i], back[j], front[j]], key, UV)


def panel_x(m, outline, xleft, xright, key):
    """Closed vertical panel from a convex (y,z) outline."""
    left = [(xleft, y, z) for y, z in outline]
    right = [(xright, y, z) for y, z in outline]
    uvs = [((y + 0.4) / 0.8, 1 - z / 1.35) for y, z in outline]
    for tri in triangulate(outline):
        m.face([left[i] for i in tri[::-1]], key, [uvs[i] for i in tri[::-1]])
        m.face([right[i] for i in tri], key, [uvs[i] for i in tri])
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.face([left[i], left[j], right[j], right[i]], key, UV)


def tube_path(m, points, radius, key, sides=10):
    # Swept closed circular wood rail; neighboring segments meet at shared end rings.
    rows = []
    for i, p in enumerate(points):
        if i == 0:
            axis = [points[1][j] - p[j] for j in range(3)]
        elif i == len(points) - 1:
            axis = [p[j] - points[i - 1][j] for j in range(3)]
        else:
            axis = [points[i + 1][j] - points[i - 1][j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in axis))
        axis = [v / length for v in axis]
        ref = (0, 1, 0) if abs(axis[1]) < 0.85 else (1, 0, 0)
        u = (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
        length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        rows.append(
            [
                tuple(
                    p[j]
                    + radius
                    * (
                        u[j] * math.cos(k * math.tau / sides)
                        + v[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    rows = [[tuple(q) for q in row] for row in rows]
    m.face(list(reversed(rows[0])), key)
    m.face(rows[-1], key)
    for s, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            u0 = i / sides
            u1 = (i + 1) / sides
            v0 = 1 - s / (len(rows) - 1)
            v1 = 1 - (s + 1) / (len(rows) - 1)
            m.face([a[i], a[j], b[j]], key, [(u0, v0), (u1, v0), (u1, v1)])
            m.face([a[i], b[j], b[i]], key, [(u0, v0), (u1, v1), (u0, v1)])


def ring_y(m, cx, y, z, rx, rz, tube, key, sides=16, rings=6):
    # Closed toroidal restraint loop oriented in X/Z, lying across the chair-front axis.
    rows = []
    for i in range(sides):
        a = i * math.tau / sides
        row = []
        for j in range(rings):
            b = j * math.tau / rings
            row.append(
                (
                    cx + (rx + tube * math.cos(b)) * math.cos(a),
                    y + tube * math.sin(b),
                    z + (rz + tube * math.cos(b)) * math.sin(a),
                )
            )
        rows.append(row)
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(rings):
            nj = (j + 1) % rings
            m.face([rows[i][j], rows[ni][nj], rows[ni][j]], key)
            m.face([rows[i][j], rows[i][nj], rows[ni][nj]], key)


def screw(m, x, y, z, r, key):
    m.ellipsoid(x, y, z, r, r * 0.42, r, key, 8, 4)


def textures(src, images):
    sampled(images, "wood", src, (84, 76, 98, 94), (48, 48), 1.0)
    sampled(images, "sidewood", src, (85, 38, 99, 53), (48, 48), 1.0)
    sampled_flat(images, "trimflat", src, (63, 5, 76, 9), 1.0)
    sampled_flat(images, "metalflat", src, (52, 105, 68, 108), 1.0)
    sampled_flat(images, "copperflat", src, (47, 119, 57, 122), 1.0)
    sampled(images, "trim", src, (63, 5, 76, 9), (48, 20), 1.05)
    sampled(images, "dark", src, (44, 26, 67, 48), (48, 48), 1.08)
    sampled(images, "seat", src, (35, 62, 77, 68), (48, 24), 1.0)
    sampled(images, "blackmetal", src, (52, 105, 68, 108), (24, 12), 1.0)
    sampled(images, "copper", src, (47, 119, 57, 122), (24, 12), 1.0)
    return {
        k: P + k
        for k in (
            "wood",
            "sidewood",
            "trim",
            "trimflat",
            "dark",
            "seat",
            "blackmetal",
            "metalflat",
            "copper",
            "copperflat",
        )
    } | {
        "darkwood": mat(images, "darkwood", (40, 29, 21)),
        "darkmetal": mat(images, "darkmetal", (37, 37, 34)),
        "inset": mat(images, "inset", (27, 25, 21)),
        "iron": mat(images, "iron", (65, 61, 52)),
        "rivet": mat(images, "rivet", (145, 102, 62)),
        "shadow": mat(images, "shadow", (17, 18, 17)),
        "topwood": mat(images, "topwood", (92, 57, 35)),
    }


def whole(images, art):
    src = art["shisan_wasteland_118"][1]
    t = textures(src, images)
    m = Mesh()
    # Four heavy supports and a true open under-seat frame.
    for x in (-0.285, 0.285):
        for y in (-0.255, 0.255):
            box(m, x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.025, 0.655, t["wood"])
            box(m, x - 0.044, x + 0.044, y - 0.044, y + 0.044, 0, 0.075, t["darkwood"])
    for z in (0.19,):
        box(m, -0.29, 0.29, -0.27, -0.22, z, z + 0.045, t["darkwood"])
        box(m, -0.29, 0.29, 0.22, 0.27, z, z + 0.045, t["darkwood"])
        box(m, -0.31, -0.265, -0.22, 0.22, z, z + 0.045, t["darkwood"])
        box(m, 0.265, 0.31, -0.22, 0.22, z, z + 0.045, t["darkwood"])
    # Back's central arched dark panel: closed volume with its own real horizontal boards and center stile.
    back_outline = [
        (-0.28, 0.66),
        (0.28, 0.66),
        (0.28, 1.02),
        (0.24, 1.12),
        (0.17, 1.205),
        (0, 1.245),
        (-0.17, 1.205),
        (-0.24, 1.12),
        (-0.28, 1.02),
    ]
    prism_y(m, back_outline, 0.205, 0.285, t["dark"], t["dark"])
    # Panel planks/straps and center batten are individual physical pieces over the back shell.
    box(m, -0.015, 0.015, 0.168, 0.196, 0.70, 1.205, t["wood"])
    # Two substantial tapered side cheeks carry the arms and join back, seat, and legs.
    cheek = [
        (-0.255, 0.64),
        (0.22, 0.64),
        (0.22, 1.19),
        (0.12, 1.16),
        (0.01, 1.075),
        (-0.10, 0.975),
        (-0.23, 0.93),
    ]
    panel_x(m, cheek, -0.315, -0.27, t["sidewood"])
    panel_x(m, cheek, 0.27, 0.315, t["sidewood"])
    # Dark inset field on each cheek, within the source-observed side board boundaries.
    for side in (-1, 1):
        box(
            m, 0.308, 0.33, -0.205, 0.105, 0.73, 0.92, t["darkwood"]
        ) if side > 0 else box(
            m, -0.33, -0.308, -0.205, 0.105, 0.73, 0.92, t["darkwood"]
        )
        # Outer side boards include a lighter wooden edge and a lower brace.
        box(
            m,
            side * 0.315 - 0.007,
            side * 0.315 + 0.007,
            -0.22,
            0.20,
            0.63,
            0.675,
            t["trim"],
        )
    # Rounded arched crown rail over the dark back and end-cap blocks.
    crown = [
        (-0.255, 0.21, 1.16),
        (-0.205, 0.21, 1.20),
        (-0.12, 0.21, 1.24),
        (0, 0.21, 1.255),
        (0.12, 0.21, 1.24),
        (0.205, 0.21, 1.20),
        (0.255, 0.21, 1.16),
    ]
    tube_path(m, crown, 0.026, t["trim"], 10)
    for x in (-0.27, 0.27):
        box(m, x - 0.045, x + 0.045, 0.16, 0.31, 1.15, 1.205, t["wood"])
        for dx in (-0.018, 0.018):
            screw(m, x + dx, 0.165, 1.194, 0.008, t["rivet"])
    # Swept leathered wooden arm standards follow the observed curved sloping silhouette.
    for side in (-1, 1):
        x = side * 0.315
        rail = [
            (x, 0.13, 1.16),
            (x, 0.07, 1.10),
            (x, -0.005, 1.01),
            (x, -0.105, 0.93),
            (x, -0.225, 0.91),
            (x, -0.30, 0.925),
        ]
        tube_path(m, rail, 0.020, t["trim"], 10)
        # Metal cuff loop at the arm's front and a mounted hinge/pin.
        ring_y(m, x, -0.305, 0.963, 0.037, 0.040, 0.006, t["darkwood"], 14, 6)
        screw(m, x, -0.285, 0.93, 0.014, t["rivet"])
    # Seat pan: stout shell, dark top, visible front lip and source-fitted plank seams.
    box(m, -0.27, 0.27, -0.245, 0.235, 0.615, 0.685, t["darkwood"])
    box(m, -0.255, 0.255, -0.23, 0.22, 0.675, 0.704, t["seat"])
    for x in (-0.16, -0.055, 0.055, 0.16):
        box(m, x - 0.006, x + 0.006, -0.22, 0.20, 0.704, 0.708, t["darkwood"])
    # Front cross apron and two side aprons carry the restraint assembly.
    box(m, -0.29, 0.29, -0.285, -0.225, 0.43, 0.615, t["wood"])
    box(m, -0.29, -0.245, -0.22, 0.22, 0.43, 0.615, t["darkwood"])
    box(m, 0.245, 0.29, -0.22, 0.22, 0.43, 0.615, t["darkwood"])
    # Source-visible front crossbar, foot board and projecting paired restraint/adjustment rods.
    tube_path(
        m,
        [
            (-0.30, -0.30, 0.255),
            (-0.20, -0.31, 0.245),
            (0, -0.31, 0.238),
            (0.20, -0.31, 0.245),
            (0.30, -0.30, 0.255),
        ],
        0.027,
        t["metalflat"],
        12,
    )
    box(m, -0.235, 0.235, -0.275, -0.20, 0.18, 0.235, t["darkwood"])
    for x in (-0.225, 0.225):
        tube_path(
            m,
            [(x, -0.30, 0.22), (x, -0.38, 0.185), (x, -0.46, 0.155)],
            0.018,
            t["copperflat"],
            10,
        )
        m.ellipsoid(x, -0.46, 0.155, 0.026, 0.028, 0.019, t["copperflat"], 10, 4)
    # Lower frame foot crossbar and rear tie keep chair grounded and rigid.
    box(m, -0.31, 0.31, -0.28, -0.22, 0.085, 0.13, t["darkmetal"])
    box(m, -0.31, 0.31, 0.22, 0.28, 0.085, 0.13, t["darkmetal"])
    # Repeated hardware is attached directly to its support surfaces.
    for side in (-1, 1):
        x = side * 0.285
        for y in (-0.20, -0.07, 0.09, 0.20):
            screw(m, x, y, 0.47, 0.008, t["rivet"])
        screw(m, side * 0.278, 0.18, 1.13, 0.009, t["rivet"])
    # keep the low-poly hard-edge normals on joinery surfaces
    return m, t


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original Chair1 facings required")
    if tuple(values) != VALUES[name]:
        raise ValueError("Chair1 packed source values changed")
    expected = PROPS.copy()
    expected["Facing"] = "S" if name.endswith("118") else "E"
    if props != expected:
        raise ValueError(f"Chair1 properties changed for {name}: {props}")
    if hashlib.sha256(image.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError("Chair1 art identity changed")
    base, _ = whole(images, source_art)
    turn = {"S": 180, "E": 90}[props["Facing"]]
    rotated = base.transformed(180).transformed(turn - 180)
    mesh = Mesh()
    for points, key, uv in rotated.faces:
        mesh.face(
            [
                (
                    x * 1.28 + ({"S": 0.0625, "E": -0.0488}[props["Facing"]]),
                    y * 1.28 - ({"S": 0.0625, "E": -0.0488}[props["Facing"]]),
                    max(0, z * 1.10 - 0.08 * min(1, max(0, (z - 0.90) / 0.35))),
                )
                for x, y, z in points
            ],
            key,
            uv,
        )
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {mesh.triangles()}")
    return (
        mesh,
        "Finite dark-stained wood interrogation chair with arched board back, curved side cheeks/arms, seat, open leg frame, footrest bar and paired restraints",
    )
