"""Reference-specific LiuDing cafe and barbecue furniture, without depth proxies."""

import math
import random
from model_geometry import Mesh
from begonia_furniture import material, chamfer, orient, handle
from silhouette_volume import panel
from grid_layout import canonical_grid


def plastic_stool(color, count=1):
    result = Mesh()
    for level in range(count):
        m = Mesh()
        z = level * 0.042
        for x in (-1, 1):
            for y in (-1, 1):
                a = (x * 0.235, y * 0.235, z + 0.015)
                b = (x * 0.18, y * 0.18, z + 0.43)
                m.segment(a, b, 0.024, color, 4)
        chamfer(m, -0.215, 0.215, -0.215, 0.215, z + 0.43, z + 0.48, 0.035, color)
        # Distinct rims retain the nested seat layers instead of one opaque stack.
        for x in (-0.205, 0.205):
            m.box(x - 0.012, x + 0.012, -0.19, 0.19, z + 0.40, z + 0.435, color)
        for y in (-0.205, 0.205):
            m.box(-0.19, 0.19, y - 0.012, y + 0.012, z + 0.40, z + 0.435, color)
        for x in (-0.205, 0.205):
            m.box(x - 0.012, x + 0.012, -0.19, 0.19, z + 0.135, z + 0.16, color)
        for y in (-0.205, 0.205):
            m.box(-0.19, 0.19, y - 0.012, y + 0.012, z + 0.135, z + 0.16, color)
        for y in (-0.065, 0, 0.065):
            m.box(
                -0.075, 0.075, y - 0.008, y + 0.008, z + 0.4805, z + 0.482, "darkmetal"
            )
        result.add(m)
    result.faces = [
        ([(x * 0.84, y * 0.84, z * 1.1666667) for x, y, z in ps], mat, uv)
        for ps, mat, uv in result.faces
    ]
    return result


def beer_crate(body, label, white):
    m = Mesh()
    x0, x1, y0, y1 = -0.24, 0.24, -0.20, 0.20
    m.box(x0, x1, y0, y1, 0.02, 0.045, body)
    for x in (x0, x1):
        for y in (y0, y1):
            m.box(x - 0.014, x + 0.014, y - 0.014, y + 0.014, 0.035, 0.40, body)
    for z in (0.07, 0.25, 0.39):
        m.box(x0, x1, y0 - 0.012, y0 + 0.012, z, z + 0.022, body)
        m.box(x0, x1, y1 - 0.012, y1 + 0.012, z, z + 0.022, body)
        m.box(x0 - 0.012, x0 + 0.012, y0, y1, z, z + 0.022, body)
        m.box(x1 - 0.012, x1 + 0.012, y0, y1, z, z + 0.022, body)
    for x in (-0.16, 0, 0.16):
        for y in (y0, y1):
            m.box(x - 0.012, x + 0.012, y - 0.012, y + 0.012, 0.07, 0.27, body)
    for y in (-0.12, 0.12):
        for x in (x0, x1):
            m.box(x - 0.012, x + 0.012, y - 0.012, y + 0.012, 0.07, 0.27, body)
    for x in (-0.08, 0.08):
        m.box(x - 0.007, x + 0.007, y0, y1, 0.045, 0.18, body)
    for y in (-0.07, 0.07):
        m.box(x0, x1, y - 0.007, y + 0.007, 0.045, 0.18, body)
    for y in (y0, y1):
        m.box(-0.20, 0.20, y - 0.012, y + 0.012, 0.05, 0.25, body)
    for x in (x0, x1):
        m.box(x - 0.012, x + 0.012, -0.15, 0.15, 0.05, 0.25, body)
    for y in (-0.214, 0.214):
        m.box(-0.12, 0.12, y - 0.001, y + 0.001, 0.09, 0.21, white)
        for z in (0.12, 0.15, 0.18):
            m.box(-0.09, 0.09, y - 0.003, y + 0.003, z, z + 0.007, label)
    return m


def make(owner, name, props, values, image, solid):
    if owner != "LiuDing_Tiles":
        return None
    index = int(name.rsplit("_", 1)[1])
    group = props.get("GroupName", "").lower()
    m = Mesh()
    kind = None
    ivory = material(solid, "plastic_ivory", (191, 190, 182))
    red = material(solid, "plastic_red", (173, 51, 43))
    dark = material(solid, "grill_black", (44, 45, 40))
    metal = material(solid, "grill_steel", (151, 145, 125))
    wood = material(solid, "barrier_wood", (112, 83, 49))
    if (
        name.startswith("LiuDing_Tiles_coffee_")
        and name.rsplit("_", 1)[0] == "LiuDing_Tiles_coffee"
        and index < 8
    ):
        direction = (1, 0) if index < 3 else (0, 1) if index < 6 else (1, -1)
        mesh, point, axis, normal = panel(
            name, values, image, wood, 0.018, direction, fixed=-0.47
        )
        return mesh, "LiuDing reference carved wood valance"
    if name.startswith("LiuDing_Tiles_windows_"):
        direction = (0, 1) if props.get("Facing") in ("W", "E") else (1, 0)
        hatchsteel = material(solid, "hatch_steel", (109, 112, 111))
        mesh, point, axis, normal = panel(
            name, values, image, hatchsteel, 0.035, direction, fixed=-0.47
        )
        if index < 4:
            x, y, z = point(
                image.width * 0.50, image.height * (0.64 if index < 2 else 0.34), 0.025
            )
            part = Mesh()
            handle(part, -0.075, 0.075, 0, 0, hatchsteel)
            part.faces = [
                (
                    [
                        (
                            x + axis[0] * a + normal[0] * b,
                            y + axis[1] * a + normal[1] * b,
                            z + c,
                        )
                        for a, b, c in ps
                    ],
                    mat,
                    uv,
                )
                for ps, mat, uv in part.faces
            ]
            # The local basis can reverse handedness for a west-facing wall.
            if axis[0] * normal[1] - axis[1] * normal[0] < 0:
                part.faces = [(ps[::-1], mat, uv[::-1]) for ps, mat, uv in part.faces]
            mesh.add(part)
        return mesh, "LiuDing reference mortuary hatch state " + str(index // 2)
    if name.startswith("LiuDing_Tiles_coffee_02_") and "bamboo" in group:
        species = int(group.rsplit("_", 1)[1])
        stem = material(solid, "bamboo_culm", (91, 111, 46))
        joint = material(solid, "bamboo_node", (125, 133, 69))
        leaf = material(solid, "bamboo_leaf", (72, 114, 39))
        light = material(solid, "bamboo_leaf_light", (98, 136, 53))
        position, cells = canonical_grid(props)
        variant = (
            position[0]
            - min(x for x, y in cells)
            + position[1]
            - min(y for x, y in cells)
        )
        rng = random.Random(731 + species + variant * 11)
        height = max(0.8, min(2.8, (values[-1] - 32 - values[5]) / 78.383666))
        for i in range({1: 6, 2: 8, 3: 14}.get(species, 8)):
            x = rng.uniform(-0.24, 0.24)
            y = rng.uniform(-0.22, 0.22)
            h = height * rng.uniform(0.78, 1)
            lean = rng.uniform(-0.12, 0.12)
            m.segment((x, y, 0.01), (x + lean, y, h), 0.008, stem, 7)
            for j in range(1, 6):
                z = h * j / 6
                cx = x + lean * j / 6
                m.frustum(cx, y, z, 0.011, 0.011, 0.012, joint, 7)
                if j < 2:
                    continue
                angle = rng.uniform(0, math.tau)
                dx, dy = math.cos(angle), math.sin(angle)
                length = rng.uniform(0.20, 0.38)
                tip = (cx + dx * length, y + dy * length, z + 0.08)
                m.segment((cx, y, z), tip, 0.0025, stem, 4)
                for k in range(5):
                    t = (k + 1) / 6
                    ax = cx + dx * length * t
                    ay = y + dy * length * t
                    az = z + 0.08 * t
                    side = -1 if k % 2 else 1
                    lx = dx * 0.04 - dy * side * 0.23
                    ly = dy * 0.04 + dx * side * 0.23
                    leaf_length = math.hypot(lx, ly)
                    wx, wy = -ly / leaf_length * 0.022, lx / leaf_length * 0.022
                    points = [
                        (ax, ay, az),
                        (
                            ax + lx * 0.45 + wx,
                            ay + ly * 0.45 + wy,
                            az + 0.014,
                        ),
                        (ax + lx, ay + ly, az - 0.018),
                        (
                            ax + lx * 0.45 - wx,
                            ay + ly * 0.45 - wy,
                            az + 0.008,
                        ),
                    ]
                    color = leaf if k % 2 else light
                    for tri in (
                        (points[0], points[1], points[2]),
                        (points[0], points[2], points[3]),
                    ):
                        m.face(tri, color)
                        m.face(tri[::-1], color)
        # The three-square bamboo row contains a distinct clump in each source sprite.
        rotation = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        return m.transformed(rotation), "LiuDing reference bamboo " + str(species)
    if name.startswith("LiuDing_Tiles_veteran BBQ_"):
        color = red if "red" in group else ivory
        if "plastic stool" in group:
            kind = "nested plastic stools"
            style = int(group.rsplit("_", 1)[1]) if "_" in group else 0
            if style <= 3:
                count = {0: 1, 1: 3, 2: 5, 3: 6}[style]
                m = plastic_stool(color, count)
            else:
                layouts = (
                    [(-0.21, 0.12, 3), (0.24, -0.12, 6)]
                    if style == 4
                    else [
                        (-0.25, 0.06, 4),
                        (0.25, 0.06, 3),
                        (0, 0.30, 1),
                        (0, -0.24, 14),
                    ]
                )
                for x, y, count in layouts:
                    m.add(plastic_stool(color, count).transformed(dx=x, dy=y))
        elif "plastic table" in group:
            kind = "molded plastic cafe table"
            chamfer(m, -0.42, 0.42, -0.42, 0.42, 0.64, 0.69, 0.075, color)
            for x in (-1, 1):
                for y in (-1, 1):
                    m.segment(
                        (x * 0.32, y * 0.32, 0.015),
                        (x * 0.25, y * 0.25, 0.64),
                        0.033,
                        color,
                        6,
                    )
            for x in (-0.29, 0.29):
                m.segment((x, -0.29, 0.23), (x, 0.29, 0.23), 0.018, color, 6)
            for y in (-0.29, 0.29):
                m.segment((-0.29, y, 0.23), (0.29, y, 0.23), 0.018, color, 6)
            m.frustum(0, 0, 0.69, 0.018, 0.018, 0.003, dark, 10)
        elif group == "beer" and props.get("CustomName", "").startswith("case"):
            case = props["CustomName"].lower()
            kind = "open lattice beer crates"
            body = material(solid, "beer_crate_orange", (154, 66, 27))
            label = material(solid, "crate_print", (138, 112, 69))
            count = 4 if "case4" in case else 2 if "case2" in case else 1
            positions = (
                [(0, 0)]
                if count == 1
                else (
                    [(-0.25, 0), (0.25, 0)]
                    if count == 2
                    else [(-0.25, -0.22), (0.25, -0.22), (-0.25, 0.22), (0.25, 0.22)]
                )
            )
            for x, y in positions:
                m.add(beer_crate(body, label, ivory).transformed(dx=x, dy=y))
        elif group.startswith("charcoal grill"):
            kind = "charcoal grill " + group.rsplit("_", 1)[-1]
            style = int(group.rsplit("_", 1)[1])
            z = 0.64 if style == 1 else 0.10 if style == 2 else 0.40
            m.box(-0.39, 0.39, -0.22, 0.22, z, z + 0.10, dark)
            for x in (-0.39, 0.39):
                m.box(x - 0.012, x + 0.012, -0.24, 0.24, z + 0.09, z + 0.13, metal)
            for y in (-0.23, 0.23):
                m.box(-0.40, 0.40, y - 0.012, y + 0.012, z + 0.09, z + 0.13, metal)
            for i in range(14):
                x = -0.35 + i * 0.054
                m.segment((x, -0.20, z + 0.14), (x, 0.20, z + 0.14), 0.006, metal, 5)
            for x in (-0.46, 0.46):
                for y in (-0.12, 0.12):
                    m.segment(
                        (x * 0.84, y, z + 0.09), (x, y, z + 0.09), 0.012, metal, 6
                    )
                m.segment((x, -0.12, z + 0.09), (x, 0.12, z + 0.09), 0.012, metal, 6)
            if style != 2:
                for x in (-1, 1):
                    for y in (-1, 1):
                        m.segment(
                            (x * 0.35, y * 0.24, 0.015),
                            (x * 0.31, y * 0.18, z),
                            0.018,
                            metal,
                            6,
                        )
                if style == 1:
                    for x in (-0.34, 0.34):
                        m.segment((x, -0.23, 0.20), (x, 0.23, 0.20), 0.012, metal, 6)
        elif group == "grill":
            kind = "round charcoal grill"
            m.ellipsoid(0, 0, 0.64, 0.29, 0.29, 0.13, dark, 20, 8)
            m.torus(0, 0, 0.64, 0.289, 0.008, metal, 20, 4)
            feet = ((-0.20, -0.20), (0.20, -0.20), (0, 0.25))
            for x, y in feet:
                m.segment((x * 1.3, y * 1.3, 0.015), (x, y, 0.57), 0.016, metal, 8)
            for i, (x, y) in enumerate(feet):
                a, b = feet[(i + 1) % 3]
                m.segment(
                    (x * 1.18, y * 1.18, 0.22),
                    (a * 1.18, b * 1.18, 0.22),
                    0.009,
                    metal,
                    6,
                )
            for x in (-0.065, 0.065):
                m.box(x - 0.01, x + 0.01, -0.025, 0.025, 0.762, 0.805, metal)
            m.box(-0.09, 0.09, -0.027, 0.027, 0.801, 0.838, wood)
    elif name.startswith("LiuDing_Tiles_fencing_"):
        kind = "coiled barbed wire barrier"
        for x in (-0.34, 1.34):
            m.segment((x, -0.28, 0.02), (x, 0.28, 0.88), 0.033, wood, 8)
            m.segment((x, 0.28, 0.02), (x, -0.28, 0.88), 0.033, wood, 8)
        m.segment((-0.4, 0, 0.54), (1.4, 0, 0.54), 0.033, wood, 8)
        points = []
        for i in range(81):
            t = i / 80
            angle = t * math.tau * 10
            points.append(
                (
                    -0.42 + t * 1.84,
                    0.21 * math.cos(angle),
                    0.55 + 0.25 * math.sin(angle),
                )
            )
        for a, b in zip(points, points[1:]):
            m.segment(a, b, 0.0045, metal, 4)
        for i in range(0, len(points), 3):
            x, y, z = points[i]
            m.segment(
                (x - 0.025, y - 0.025, z - 0.025),
                (x + 0.025, y + 0.025, z + 0.025),
                0.003,
                metal,
                4,
            )
    if kind is None:
        return None
    return orient(m, props), "LiuDing reference " + kind
