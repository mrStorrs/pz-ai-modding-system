"""Two-cell metal workbench with drill press, vise, toolboard and shelf contents."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_furniture_3_" + str(i) for i in range(40, 44)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    pre = "metal_tool_table_"
    if pre + "green" not in images:
        if source_art is None:
            raise ValueError("Workbench requires both original source cells")
        c = Image.new("RGBA", (256, 320))
        for index, gx in ((40, 0), (41, 1)):
            v, im = source_art[f"shisan_furniture_3_{index}"]
            c.alpha_composite(im, (v[4] + gx * 64, v[5] + gx * 32))

        def finish(points, size, shrink):
            cx = sum(points[::2]) / 4
            cy = sum(points[1::2]) / 4
            points = tuple(
                (cx if i % 2 == 0 else cy) + (v - (cx if i % 2 == 0 else cy)) * shrink
                for i, v in enumerate(points)
            )
            out = c.transform(
                size, Image.Transform.QUAD, points, Image.Resampling.BICUBIC
            )
            if out.getchannel("A").getextrema()[0] < 240:
                raise ValueError("Workbench finish crosses source alpha")
            out.putalpha(255)
            return out

        images[pre + "green"] = finish(
            (24, 180, 24, 210, 46, 221, 46, 191), (64, 96), 0.94
        )
        images[pre + "canopy"] = finish(
            (74, 56, 56, 65, 168, 122, 186, 113), (256, 64), 0.90
        )
        wood = c.crop((90, 117, 96, 120))
        if wood.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Shelf wood sample crosses source alpha")
        wood.putalpha(255)
        images[pre + "wood"] = wood.resize((48, 24))
    colors = {
        "darkgreen": (24, 56, 34),
        "palegreen": (107, 130, 95),
        "silver": (150, 157, 146),
        "dark": (35, 42, 44),
        "orange": (209, 133, 24),
        "orangeedge": (164, 93, 18),
        "steel": (105, 114, 111),
        "rust": (109, 68, 39),
        "wood": (161, 135, 84),
        "toolbox": (115, 59, 49),
        "blue": (40, 96, 134),
        "red": (117, 38, 26),
        "paper": (183, 180, 157),
    }
    for k, col in colors.items():
        if pre + k not in images:
            images[pre + k] = Image.new("RGBA", (16, 16), col + (255,))
    images[pre + "motor_cover"] = images[pre + "orange"]
    m = Mesh()

    def X(x):
        return 0.845 * x + 0.0925

    def Y(y):
        return 1.25 * y - 0.0975

    def Z(z):
        return 0.884 * z

    def P(p):
        return X(p[0]), Y(p[1]), Z(p[2])

    def box(x0, x1, y0, y1, z0, z1, k):
        start = len(m.faces)
        m.box(X(x0), X(x1), Y(y0), Y(y1), Z(z0), Z(z1), pre + k)
        for j in range(start, len(m.faces)):
            ps, ma, _ = m.faces[j]
            sp = [max(p[a] for p in ps) - min(p[a] for p in ps) for a in range(3)]
            aa, bb = [a for a in range(3) if sp[a] > 1e-8]
            lo = [min(p[a] for p in ps) for a in range(3)]
            m.faces[j] = (
                ps,
                ma,
                [
                    ((p[aa] - lo[aa]) / sp[aa], 1 - (p[bb] - lo[bb]) / sp[bb])
                    for p in ps
                ],
            )

    def seg(a, b, r, k, s=8):
        m.segment(P(a), P(b), r * 0.95, pre + k, s)

    def tor(x, y, z, r, t, k):
        m.torus(X(x), Y(y), Z(z), r * 0.95, t * 0.95, pre + k, 10, 4)

    def round_column(x, y, z, r0, r1, h, key, n):
        m.frustum(X(x), Y(y), Z(z), r0 * 0.95, r1 * 0.95, Z(h), key, n)

    def round_body(x, y, z, rx, ry, rz, key, n, rings):
        m.ellipsoid(X(x), Y(y), Z(z), rx * 0.95, ry * 0.95, rz * 0.95, key, n, rings)

    def wrench(a, b):
        seg(a, b, 0.012, "steel", 6)
        for p in (a, b):
            q = Mesh()
            q.torus(0, 0, 0, 0.027 * 0.95, 0.008 * 0.95, pre + "silver", 8, 4)
            for ps, ma, uv in q.faces:
                m.face(
                    [(x + X(p[0]), y + Y(p[1]), z + Z(p[2])) for x, y, z in ps], ma, uv
                )

    # Two separate cabinet supports leave the reference knee bay open.
    for x0, x1 in ((-0.48, 0.20), (1.0, 1.48)):
        box(x0, x1, -0.39, 0.35, 0.08, 0.88, "green")
        box(x0 + 0.01, x1 - 0.01, 0.351, 0.362, 0.12, 0.855, "dark")
        for x in (x0 + 0.04, x1 - 0.04):
            for y in (-0.34, 0.30):
                box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, 0.09, "rust")
    box(-0.48, 1.48, -0.39, -0.35, 0.10, 0.17, "green")
    box(-0.50, 1.50, -0.41, 0.39, 0.88, 0.925, "silver")
    box(-0.475, 1.475, -0.385, 0.365, 0.925, 0.951, "darkgreen")
    box(-0.455, 0.18, 0.363, 0.385, 0.135, 0.84, "green")
    box(0.18, 0.20, 0.363, 0.385, 0.135, 0.84, "silver")
    box(0.135, 0.162, 0.384, 0.402, 0.43, 0.57, "silver")
    for z in (0.14, 0.37, 0.60):
        box(1.01, 1.455, 0.363, 0.390, z, z + 0.21, "green")
        box(1.005, 1.46, 0.389, 0.404, z, z + 0.012, "silver")
        box(1.12, 1.34, 0.389, 0.419, z + 0.12, z + 0.143, "silver")
    # A continuous rear toolboard and canopy keep both grid pieces aligned.
    box(0.12, 1.46, -0.385, -0.345, 0.95, 1.915, "dark")
    for x in (-0.46, 0.12, 1.46):
        box(x - 0.018, x + 0.018, -0.345, -0.31, 0.95, 1.926, "green")
    box(-0.647, 1.424, -0.410, -0.185, 1.906, 1.926, "palegreen")
    ps, key, uv = m.faces[-5]
    m.faces[-5] = (ps, pre + "canopy", [(0, 0), (1, 0), (1, 1), (0, 1)])
    box(-0.18, 1.48, -0.33, -0.04, 1.44, 1.47, "wood")
    box(-0.19, 1.49, -0.04, -0.015, 1.43, 1.48, "green")
    # Distinct hanging tools, not pictures on the backing panel.
    for i in range(10):
        x = 0.20 + i * 0.132
        top = 1.89
        bottom = 1.61 - (i % 3) * 0.035
        seg((x, -0.345, top - 0.01), (x, -0.305, top - 0.01), 0.006, "steel", 6)
        seg((x, -0.315, top), (x, -0.315, bottom), 0.008, "steel", 6)
        seg(
            (x, -0.313, bottom),
            (x, -0.313, bottom + 0.10),
            0.017,
            "blue" if i % 3 == 0 else "red" if i % 3 == 1 else "dark",
            6,
        )
        if i % 3 == 2:
            q = Mesh()
            q.torus(0, 0, 0, 0.024 * 0.95, 0.007 * 0.95, pre + "silver", 8, 4)
            for ps, ma, uv in q.faces:
                m.face(
                    [(a + X(x), Y(-0.315) - c, b + Z(top - 0.025)) for a, b, c in ps],
                    ma,
                    uv,
                )
    for i in range(10):
        x = 0.14 + i * 0.128
        seg((x, -0.345, 1.38), (x, -0.305, 1.38), 0.006, "steel", 6)
        seg((x, -0.314, 1.39), (x, -0.314, 1.11), 0.010, "steel", 6)
        seg((x, -0.31, 1.11), (x, -0.31, 1.23), 0.018, "red" if i % 2 else "blue", 6)
    # Shelf toolbox with lid, latch and joined handle; two aerosol cans beside it.
    box(0.82, 1.25, -0.30, -0.07, 1.47, 1.67, "toolbox")
    box(0.805, 1.265, -0.31, -0.06, 1.64, 1.68, "toolbox")
    box(1.015, 1.055, -0.071, -0.043, 1.54, 1.59, "silver")
    for x in (0.94, 1.12):
        box(x - 0.01, x + 0.01, -0.21, -0.18, 1.68, 1.72, "dark")
    box(0.93, 1.13, -0.21, -0.18, 1.71, 1.73, "dark")
    for x, k in ((0.59, "paper"), (0.72, "silver")):
        round_column(x, -0.19, 1.47, 0.033, 0.033, 0.17, pre + k, 12)
        round_column(x, -0.19, 1.64, 0.025, 0.025, 0.035, pre + "dark", 8)
        round_column(x, -0.19, 1.675, 0.009, 0.009, 0.018, pre + "red", 8)
    # Drill press: joined foot, column, adjustable table, spindle, curved motor housing.
    box(-0.37, -0.03, -0.38, 0.24, 0.951, 0.997, "orange")
    round_column(-0.20, -0.275, 0.997, 0.058, 0.058, 0.65, pre + "steel", 12)
    round_column(-0.20, -0.275, 1.04, 0.078, 0.078, 0.04, pre + "orangeedge", 12)
    box(-0.30, -0.10, -0.30, 0.14, 1.17, 1.205, "orangeedge")
    box(-0.38, -0.01, 0.055, 0.32, 1.205, 1.24, "dark")
    box(-0.36, 0.015, -0.31, 0.30, 1.59, 1.77, "orange")
    ring = [
        (-0.40, 1.35),
        (-0.40, 1.83),
        (-0.38, 1.91),
        (-0.32, 1.96),
        (-0.25, 1.975),
        (-0.17, 1.95),
        (-0.12, 1.89),
        (-0.12, 1.35),
    ]
    # Extruded convex silhouette follows the reference motor's rounded crown.
    # Reverse the clockwise profile so front and rear caps face outward.
    ring = ring[::-1]
    rows = []
    for y, scale in ((0.08, 0.94), (0.10, 1), (0.28, 1), (0.30, 0.94)):
        rows.append(
            [
                P((-0.26 + (x + 0.26) * scale, y, 1.66 + (z - 1.66) * scale))
                for x, z in ring
            ]
        )
    m.face(rows[0], pre + "motor_cover")
    m.face(rows[-1][::-1], pre + "motor_cover")
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], b[i], b[j], a[j]], pre + "motor_cover")
    for x in (-0.35, -0.20):
        box(x, x + 0.017, 0.297, 0.303, 1.42, 1.84, "orangeedge")
    seg((0.015, 0.13, 1.66), (0.055, 0.13, 1.66), 0.045, "orangeedge", 12)
    seg((0.055, 0.13, 1.66), (0.09, 0.13, 1.66), 0.021, "dark", 10)
    round_column(-0.16, 0.24, 1.48, 0.037, 0.037, 0.16, pre + "steel", 10)
    round_column(-0.16, 0.24, 1.43, 0.025, 0.037, 0.05, pre + "dark", 10)
    seg((-0.16, 0.24, 1.37), (-0.16, 0.24, 1.43), 0.006, "steel", 6)
    for a in (0, 2.1, 4.2):
        end = (0.085, 0.13 + 0.12 * math.cos(a), 1.66 + 0.12 * math.sin(a))
        seg((0.085, 0.13, 1.66), end, 0.008, "steel", 6)
        round_body(*end, 0.018, 0.018, 0.018, pre + "dark", 8, 4)
    seg((-0.37, 0.12, 1.88), (-0.37, 0.36, 1.88), 0.008, "steel", 6)
    round_column(-0.08, -0.02, 1.77, 0.06, 0.055, 0.055, pre + "steel", 12)
    round_column(-0.08, -0.02, 1.825, 0.025, 0.025, 0.018, pre + "dark", 10)
    # Orange vise, attached by its base to the counter; opposing jaws and screw are volumes.
    box(0.87, 1.39, 0.06, 0.36, 0.951, 0.99, "orange")
    box(0.96, 1.30, 0.08, 0.30, 0.99, 1.10, "orange")
    box(0.96, 1.30, 0.06, 0.13, 1.07, 1.19, "dark")
    box(0.96, 1.30, 0.26, 0.33, 1.07, 1.19, "dark")
    seg((1.13, 0.01, 1.06), (1.13, 0.39, 1.06), 0.018, "steel", 10)
    seg((1.13, 0.385, 0.98), (1.13, 0.385, 1.17), 0.009, "silver", 8)
    for z in (0.98, 1.17):
        round_body(1.13, 0.385, z, 0.018, 0.018, 0.018, pre + "dark", 8, 4)
    # Counter hand tools and left-bay brown metal case are separate simple solids.
    box(0.10, 0.40, -0.17, 0.07, 0.951, 0.975, "rust")
    for x0, x1 in ((0.10, 0.115), (0.385, 0.40)):
        box(x0, x1, -0.17, 0.07, 0.975, 1.10, "rust")
    for y0, y1 in ((-0.17, -0.155), (0.055, 0.07)):
        box(0.115, 0.385, y0, y1, 0.975, 1.10, "rust")
    box(0.115, 0.385, -0.155, 0.055, 0.972, 0.978, "wood")
    lid = Mesh()
    width = X(0.4) - X(0.1)
    depth = Y(0.07) - Y(-0.17)
    lid.box(-width / 2, width / 2, 0, depth, 0, 0.016, pre + "rust")
    ps, key, uv = lid.faces[0]
    lid.faces[0] = (ps, pre + "wood", uv)
    angle = math.radians(115)
    cs, sn = math.cos(angle), math.sin(angle)
    for ps, key, uv in lid.faces:
        m.face(
            [
                (X(0.25) + x, Y(-0.17) + y * cs - z * sn, Z(1.10) + y * sn + z * cs)
                for x, y, z in ps
            ],
            key,
            uv,
        )
    for x in (0.15, 0.35):
        box(x - 0.012, x + 0.012, 0.069, 0.095, 0.98, 1.08, "silver")
        seg((x - 0.025, -0.17, 1.10), (x + 0.025, -0.17, 1.10), 0.006, "silver", 8)
    # The actual counter has a hammer rather than a pair of generic ring heads.
    seg((0.55, 0.23, 0.968), (0.79, 0.10, 0.968), 0.016, "wood", 8)
    head = Mesh()
    head.box(-0.025, 0.025, -0.055, 0.055, -0.02, 0.02, pre + "steel")
    for sign in (-1, 1):
        head.segment(
            (sign * 0.016, 0.045, 0.006),
            (sign * 0.022, 0.095, -0.005),
            0.008,
            pre + "steel",
            6,
        )
    m.add(head.transformed(-50, dx=X(0.79), dy=Y(0.10), dz=Z(0.951) + 0.02))
    seg((0.53, -0.01, 0.968), (0.79, 0.01, 0.968), 0.014, "blue", 6)
    wrench((-0.10, -0.20, 1.484), (0.27, -0.14, 1.484))
    wrench((0.10, -0.27, 1.484), (0.37, -0.20, 1.484))
    seg((-0.30, 0.30, 0.97), (-0.13, 0.27, 0.97), 0.012, "red", 6)
    seg((-0.30, 0.30, 0.97), (-0.18, 0.17, 0.97), 0.012, "red", 6)
    seg((-0.13, 0.27, 0.97), (-0.06, 0.26, 0.97), 0.010, "steel", 6)
    # The door and its edge strip share a joined internal end cap.
    m.faces = [
        (ps, ma, uv)
        for ps, ma, uv in m.faces
        if not all(abs(p[0] - X(0.18)) < 1e-8 for p in ps)
    ]
    if props["Facing"] == "E":
        m = m.transformed(270, dy=1)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    return (
        partition(m.transformed(dx=-gx, dy=-gy), p),
        "Two-cell weathered workbench with open knee bay, drill press, vise, open tool case, hammer, shelf tools, cans and hanging tools",
    )
