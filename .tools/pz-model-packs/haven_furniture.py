"""Bicycle racks and arcade assemblies verified from complete HavenFall sprites."""

import math
from model_geometry import Mesh
from grid_layout import canonical_grid
from mesh_clip import partition
from authored_models import project_front, planar
from furniture_templates import sampled_material
from workshop_furniture import section
from plants import make as plant_model
from inspected_furniture import make as inspected_model


def bicycle_rack(name, props, values, image, solid):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    points = []
    for py in range(h):
        for px in range(w):
            r, g, b, a = image.getpixel((px, py))
            if a > 150 and r > 120 and g > 80 and b < 85 and r > g * 1.05:
                u = (ox + px - ow / 2) / (32 * scale)
                v = (oy + py - (oh - 16 * scale) + 39.191833 * scale * 0.02) / (
                    16 * scale
                )
                points.append(((u + v) / 2, (v - u) / 2))
    if not points:
        return None
    x0, x1 = min(p[0] for p in points), max(p[0] for p in points)
    y0, y1 = min(p[1] for p in points), max(p[1] for p in points)
    if x1 - x0 < 0.015:
        x1 = x0 + 0.015
    if y1 - y0 < 0.015:
        y1 = y0 + 0.015
    m = Mesh()
    pipes = Mesh()
    long_x = x1 - x0 > y1 - y0
    short = min(x1 - x0, y1 - y0)
    if short < 0.10:
        m.box(x0, x1, y0, y1, 0, 0.035, "yellow")
    else:
        for y in (y0, y1 - 0.025):
            m.box(x0, x1, y, y + 0.025, 0, 0.035, "yellow")
        for x in (x0, x1 - 0.025):
            m.box(x, x + 0.025, y0, y1, 0, 0.035, "yellow")
        long = max(x1 - x0, y1 - y0)
        slots = max(1, min(5, round(long / 0.4)))
        radius = min(0.18, short * 0.38)
        for i in range(slots):
            along = (x0 if long_x else y0) + long * (i + 0.5) / slots
            across = (y0 + y1) / 2 if long_x else (x0 + x1) / 2

            def point(cross, z):
                return (along, cross, z) if long_x else (cross, along, z)

            for sign in (-1, 1):
                pipes.segment(
                    point(across + sign * radius, 0.035),
                    point(across + sign * radius, 0.20),
                    0.012,
                    "darkmetal",
                    6,
                )
            for j in range(8):
                a, b = j * math.pi / 8, (j + 1) * math.pi / 8
                pipes.segment(
                    point(across + radius * math.cos(a), 0.20 + radius * math.sin(a)),
                    point(across + radius * math.cos(b), 0.20 + radius * math.sin(b)),
                    0.012,
                    "darkmetal",
                    6,
                )
    m = project_front(m, name, values, image, solid)
    m.add(pipes)
    return m, "source-aligned bicycle-rack rail/hoop section"


def make(owner, name, props, values, image, solid, preserve_native=False):
    if owner != "HavenFall":
        return None
    label = (props.get("GroupName", "") + " " + props.get("CustomName", "")).lower()
    if props.get("CustomName", "").lower() == "toilet":
        return inspected_model(owner, name, props, values, image, solid)
    if "bike01" in label:
        return bicycle_rack(name, props, values, image, solid)
    body = sampled_material(image, solid)
    m = Mesh()
    if (
        props.get("GroupName") == "ESHF_green_02"
        and props.get("CustomName") == "Counter"
    ):
        for z in (0.03, 0.36, 0.70):
            m.box(-0.34, 0.34, -0.3, 0.3, z, z + 0.035, body)
        for x in (-0.34, 0.30):
            for y in (-0.3, 0.26):
                m.box(x, x + 0.04, y, y + 0.04, 0, 0.78, body)
        return (
            project_front(
                m.transformed(
                    {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
                ),
                name,
                values,
                image,
                solid,
            ),
            "open two-tier grocer stand",
        )
    if any(f"flower bad0{i}" in label for i in (5, 6, 7)):
        v = list(values)
        scale = 1 if tuple(v[6:]) == (64, 128) else 2
        v[5] = v[7] - 16 * scale - 39.191833 * scale
        foliage, _ = plant_model(name, {"CustomName": "Wild Plant"}, v, image, solid)
        if "bad07" in label:
            pot, _ = plant_model(name, {"CustomName": "Flowerpot"}, v, image, solid)
            m.add(pot.transformed(scale=0.65, dy=-0.12, dz=1.1))
            m.segment((0, -0.47, 1.75), (0, -0.12, 1.75), 0.015, "darkmetal", 6)
            for x in (-0.11, 0.11):
                m.segment((x, -0.12, 1.25), (0, -0.12, 1.75), 0.004, "darkmetal", 5)
        else:
            _, cells = canonical_grid(props)
            width = max(x for x, y in cells) - min(x for x, y in cells) + 1
            depth = max(y for x, y in cells) - min(y for x, y in cells) + 1
            levels = (0.1, 0.58, 1.06) if "bad05" in label else (0.15,)
            for z in levels:
                m.box(-0.44, width - 0.56, -0.35, depth - 0.65, z, z + 0.10, body)
                for i in range(width * 2):
                    m.add(
                        foliage.transformed(
                            scale=0.42,
                            dx=-0.2 + i * 0.48,
                            dy=(depth - 1) / 2,
                            dz=z + 0.1,
                        )
                    )
            for x in (-0.45, width - 0.55):
                m.segment((x, -0.3, 0), (x, -0.3, 1.45), 0.017, "wood", 6)
            if "bad06" in label:
                for z in (0.5, 0.85, 1.2):
                    m.segment(
                        (-0.45, -0.3, z), (width - 0.55, -0.3, z), 0.012, "wood", 6
                    )
            m = section(m, props)
            return project_front(m, name, values, image, solid), (
                "tiered flower stand" if "bad05" in label else "trellis planter"
            )
        return (
            project_front(
                m.transformed(
                    {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
                ),
                name,
                values,
                image,
                solid,
            ),
            "hanging flower basket and wall bracket",
        )
    if "lamp02" in label:
        return planar(name, props, values), "wall-mounted logo light"
    if "wll bell01" in label:
        m.segment((0, -0.47, 1.4), (0, -0.05, 1.4), 0.016, "darkmetal", 6)
        m.segment((0, -0.05, 1.4), (0, -0.05, 1.10), 0.008, "darkmetal", 6)
        m.frustum(0, -0.05, 0.78, 0.16, 0.07, 0.28, "white", 12)
        m.ellipsoid(0, -0.05, 0.78, 0.025, 0.025, 0.04, "darkmetal", 8, 3)
        return (
            project_front(m, name, values, image, solid),
            "hanging bell and wall bracket",
        )
    if "sculpture02" in label:
        m.frustum(0, 0, 0, 0.39, 0.39, 0.10, "gold", 16)
        m.ellipsoid(0, 0, 0.24, 0.30, 0.24, 0.11, "gold", 12, 4)
        m.frustum(0, 0, 0.27, 0.11, 0.16, 0.30, "gold", 10)
        m.ellipsoid(0, 0, 0.68, 0.095, 0.09, 0.12, "gold", 10, 4)
        m.frustum(0, 0, 0.78, 0.08, 0.015, 0.22, "gold", 10)
        for side in (-1, 1):
            for z, offset in ((0.42, 0.08), (0.50, 0.2), (0.58, 0.32)):
                m.segment(
                    (side * 0.13, 0, z), (side * 0.30, 0, z + offset), 0.025, "gold", 6
                )
                m.segment(
                    (side * 0.30, 0, z + offset),
                    (side * 0.22, 0.04, z + offset + 0.1),
                    0.02,
                    "gold",
                    6,
                )
        return (
            project_front(m, name, values, image, solid),
            "multi-arm seated gold statuette",
        )
    if props.get("CustomName") == "ESHF_decoration" and name in (
        "HavenFall-decorate-03_51",
        "HavenFall-decorate-03_52",
    ):
        m.frustum(0, 0, 0, 0.13, 0.13, 0.04, "gold", 12)
        m.segment((0, 0, 0.04), (0, 0, 0.30), 0.025, "gold", 8)
        clock = Mesh()
        clock.torus(0, 0, 0, 0.18, 0.015, "gold", 16, 4)
        clock.frustum(0, 0, 0, 0.14, 0.14, 0.025, "gold", 16)
        for i in range(8):
            a = i * math.tau / 8
            clock.segment(
                (0.18 * math.cos(a), 0.18 * math.sin(a), 0),
                (0.25 * math.cos(a), 0.25 * math.sin(a), 0),
                0.009,
                "gold",
                6,
            )
        clock.faces = [
            ([(x, -z, y + 0.45) for x, y, z in ps], mat, uv)
            for ps, mat, uv in clock.faces
        ]
        m.add(clock)
        m.face(
            [
                (
                    0.13 * math.cos(i * math.tau / 16),
                    0.015,
                    0.45 + 0.13 * math.sin(i * math.tau / 16),
                )
                for i in reversed(range(16))
            ],
            "white",
        )
        m.segment((0, 0.025, 0.45), (0.07, 0.025, 0.49), 0.003, "black", 5)
        return project_front(m, name, values, image, solid), "ship-wheel mantel clock"
    if (
        props.get("CustomName") == "ESHF_decoration"
        and name == "HavenFall-decorate-03_50"
    ):
        m.frustum(0, 0, 0, 0.13, 0.13, 0.025, "gold", 12)
        m.segment((0, 0, 0.025), (0, 0, 0.44), 0.025, "gold", 8)
        m.segment((0, 0, 0.44), (0.12, 0, 0.72), 0.035, "gold", 8)
        m.ellipsoid(0.15, 0, 0.81, 0.06, 0.055, 0.07, "gold", 8, 3)
        m.segment((0, 0, 0.4), (-0.17, 0, 0.19), 0.025, "gold", 6)
        m.segment((0.10, 0, 0.65), (0.30, 0, 0.68), 0.02, "gold", 6)
        m.segment((0.30, 0, 0.68), (0.38, 0, 0.91), 0.008, "gold", 6)
        return (
            project_front(m, name, values, image, solid),
            "small dancing gold statuette",
        )
    if "vegetable basket" in label or "vegetable fall" in label:
        count = int(props.get("CustomName", "GB03")[-2:]) if "basket" in label else 1
        for i, (x, y, z) in enumerate(
            (
                (-0.22, -0.20, 0),
                (0.22, 0.20, 0),
                (-0.22, 0.20, 0.28),
                (0.22, -0.20, 0.28),
                (-0.22, -0.20, 0.56),
                (0.22, 0.20, 0.56),
            )
        ):
            if i >= count:
                break
            m.box(x - 0.19, x + 0.19, y - 0.18, y + 0.18, z, z + 0.025, body)
            for a in (-0.19, 0.16):
                m.box(
                    x + a, x + a + 0.03, y - 0.18, y + 0.18, z + 0.025, z + 0.25, body
                )
            for b in (-0.18, 0.15):
                m.box(
                    x - 0.19, x + 0.19, y + b, y + b + 0.03, z + 0.025, z + 0.25, body
                )
        if "fall" in label:
            m.faces = [
                (
                    [
                        (x, y * 0.75 - z * 0.66, z * 0.75 + y * 0.66 + 0.3)
                        for x, y, z in ps
                    ],
                    mat,
                    uv,
                )
                for ps, mat, uv in m.faces
            ]
        return (
            project_front(m, name, values, image, solid),
            "open vegetable-crate assembly",
        )
    if "furnituredec" in label:
        index = int(name.rsplit("_", 1)[1])
        if preserve_native and index not in (9, 10):
            return None
        if index in (56, 57, 58, 59):
            return planar(name, props, values, 0), "leaning chalkboard"
        if index not in (9, 10):
            if index in (13, 14, 15):
                m.box(-0.45, 0.45, -0.4, 0.4, 0.6, 0.66, body)
                for x in (-0.39, 0.39):
                    for y in (-0.34, 0.34):
                        m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, 0.6, body)
                m.box(-0.32, 0.32, -0.28, 0.28, 0.67, 0.72, body)
                for x in (-0.27, 0.27):
                    for y in (-0.23, 0.23):
                        m.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.72, 1.2, body)
            else:
                colour = "white" if index in (21, 22, 23) else body

                def chair():
                    c = Mesh()
                    c.box(-0.24, 0.24, -0.24, 0.24, 0.4, 0.45, colour)
                    for x in (-0.20, 0.20):
                        for y in (-0.20, 0.20):
                            c.segment((x, y, 0), (x, y, 0.4), 0.018, colour, 6)
                    for x in (-0.22, 0.22):
                        c.segment((x, -0.23, 0.42), (x, -0.23, 0.95), 0.018, colour, 6)
                    for z in (0.57, 0.72, 0.89):
                        c.box(-0.24, 0.24, -0.26, -0.22, z, z + 0.045, colour)
                    return c

                m = chair()
                if index in (21, 22, 52, 53, 54, 55):
                    m.add(chair().transformed(dz=0.12, dy=0.035))
                    m.add(chair().transformed(dz=0.24, dy=0.07))
                elif index in (16, 17, 23, 45, 46, 47):
                    m.faces = [
                        ([(x, -z, y + 0.24) for x, y, z in ps], mat, uv)
                        for ps, mat, uv in m.faces
                    ]
                elif index in (18, 19, 20):
                    m.faces = [
                        ([(z - 0.45, y, -x + 0.24) for x, y, z in ps], mat, uv)
                        for ps, mat, uv in m.faces
                    ]
            return (
                project_front(m, name, values, image, solid),
                "stacked or overturned furniture section",
            )
        m.frustum(0, 0, -0.035, 0.48, 0.48, 0.07, body, 16)
        for x, y in ((-0.3, -0.2), (0.3, -0.2), (-0.3, 0.2), (0.3, 0.2)):
            m.segment((x, y, -0.035), (x, y, -0.65), 0.025, "darkwood", 6)
        m.faces = [
            ([(x, z + 0.03, -y + 0.48) for x, y, z in ps], mat, uv)
            for ps, mat, uv in m.faces
        ]
        return (
            project_front(m, name, values, image, solid),
            "round table resting on its edge",
        )
    if "photography" in label:
        for angle in (0, math.tau / 3, 2 * math.tau / 3):
            m.segment(
                (math.cos(angle) * 0.30, math.sin(angle) * 0.30, 0),
                (0, 0, 0.70),
                0.013,
                "darkmetal",
                6,
            )
        m.segment((0, 0, 0.65), (0, 0, 1.55), 0.016, "darkmetal", 6)
        if "03" in label:
            m.box(-0.08, 0.08, -0.10, 0.10, 1.55, 1.76, "black")
            m.segment((0, 0.1, 1.64), (0, 0.18, 1.64), 0.065, "darkmetal", 10)
        elif "04" in label:
            m.segment((0, -0.18, 1.65), (0, 0.10, 1.65), 0.13, "black", 10)
            m.segment((0, 0.1, 1.65), (0, 0.19, 1.65), 0.16, "white", 10)
        else:
            rings = []
            for radius, z in ((0.04, 1.46), (0.25, 1.55), (0.48, 1.79)):
                rings.append(
                    [
                        (
                            radius * math.cos(i * math.tau / 12),
                            z - 1.6,
                            1.6 - radius * math.sin(i * math.tau / 12),
                        )
                        for i in range(12)
                    ]
                )
            for a, b in zip(rings, rings[1:]):
                for i in range(12):
                    ps = [a[i], b[i], b[(i + 1) % 12], a[(i + 1) % 12]]
                    m.face(ps, "darkmetal")
                    m.face(ps[::-1], "darkmetal")
        return (
            project_front(m, name, values, image, solid),
            "photography equipment on tripod",
        )
    machine = next((i for i in (1, 2, 3) if f"electronic game0{i}" in label), None)
    if machine is None:
        return None
    props = dict(props)
    if name in ("HavenFall-decorate-01_110", "HavenFall-decorate-01_111"):
        # These E-facing halves have mismatched source labels and no source grid metadata.
        machine = 2
        props["_GridCells"] = ((0, 0), (1, 0))
        props["SpriteGridPos"] = "0,0" if name.endswith("_110") else "1,0"
    (cx, cy), cells = canonical_grid(props)
    nx = cx - min(x for x, y in cells)
    ny = cy - min(y for x, y in cells)
    m = Mesh()
    m.box(-0.48, 0.48, -0.48, 1.48, 0, 0.12, "black")
    if machine == 1:
        for x in (-0.48, 0.40):
            m.box(x, x + 0.08, -0.48, 1.48, 0.12, 1.52, "blue")
        m.box(-0.48, 0.48, -0.48, -0.40, 0.12, 1.85, "blue")
        curve = [(-0.48, 1.85), (0.3, 2.03), (1.0, 1.93), (1.48, 1.64)]
        for (a, za), (b, zb) in zip(curve, curve[1:]):
            ps = [(-0.48, a, za), (0.48, a, za), (0.48, b, zb), (-0.48, b, zb)]
            m.face(ps, "black")
            m.face(ps[::-1], "black")
            for x in (-0.47, 0.47):
                m.segment((x, a, za), (x, b, zb), 0.024, "blue", 6)
        m.box(-0.28, 0.28, 0.50, 1.0, 0.20, 0.60, "darkmetal")
        m.box(-0.28, 0.28, 0.94, 1.02, 0.60, 1.12, "black")
        m.box(-0.34, 0.34, -0.39, -0.35, 0.74, 1.38, "screen")
        m.box(-0.32, 0.32, -0.06, 0.18, 0.52, 0.76, "darkmetal")
    elif machine == 2:
        m.box(-0.45, 0.45, -0.45, -0.32, 0.12, 1.60, "red")
        m.box(-0.37, 0.37, -0.31, -0.29, 0.82, 1.47, "screen")
        m.ellipsoid(0, 0.82, 0.48, 0.34, 0.59, 0.32, "red", 12, 4)
        m.box(-0.22, 0.22, 0.35, 0.90, 0.67, 0.75, "black")
        m.box(-0.22, 0.22, 0.84, 0.94, 0.75, 1.28, "black")
        m.box(-0.36, 0.36, 1.0, 1.35, 0.67, 0.96, "red")
        m.segment((-0.18, 1.12, 1.02), (0.18, 1.12, 1.02), 0.018, "black", 8)
    else:
        m.box(-0.44, 0.44, -0.44, 0.35, 0.12, 0.93, "darkmetal")
        m.box(-0.44, 0.44, -0.44, -0.34, 0.93, 1.57, "darkmetal")
        m.box(-0.35, 0.35, -0.33, -0.31, 1.10, 1.48, "screen")
        ps = [
            (-0.36, -0.10, 1.23),
            (0.36, -0.10, 1.23),
            (0.36, 0.43, 0.94),
            (-0.36, 0.43, 0.94),
        ]
        m.face(ps, "green")
        m.face(ps[::-1], "green")
        m.box(-0.31, 0.31, -0.42, -0.32, 1.57, 1.77, "green")
        m.box(-0.12, 0.12, 0.93, 1.17, 0, 0.43, "black")
        m.ellipsoid(0, 1.05, 0.46, 0.26, 0.18, 0.045, "white", 12, 3)
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    m = m.transformed(dx=-nx, dy=-ny).transformed(degrees)
    m = partition(m, props)
    return (
        project_front(m, name, values, image, solid),
        f"arcade machine {machine} section",
    )
