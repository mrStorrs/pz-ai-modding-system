"""Low-poly static ornament approximations; source textures retain their identity."""

import math
from model_geometry import Mesh
from display_props import figure, skull
from authored_models import project_front
from furniture_templates import sampled_material
from grid_layout import canonical_grid
from workshop_furniture import section


def make(owner, name, props, values, image, solid):
    if owner not in ("Willowbrook Bastion!", "RaccoonCityB42"):
        return None
    group = props.get("GroupName", "")
    custom = props.get("CustomName", "")
    label = (group + " " + custom).lower()
    kind = None
    if owner == "Willowbrook Bastion!" and (
        custom == "Toy"
        or custom in ("Lickking", "Ilidan", "Zhongliti", "Yamcha", "King")
    ):
        kind = "figure"
    if owner == "RaccoonCityB42":
        if name.startswith("shisan_resident_") and custom.startswith(
            (
                "Ada Wong",
                "Lady Dimitrescu",
                "Leon Scott",
                "Jill Valentine",
                "Tifa Lockhart",
                "Tyrant",
                "Claire Redfield",
                "Ashley Graham",
            )
        ):
            kind = "figure"
        elif group == "Institute" and custom in ("Doctor", "Nurse"):
            kind = "figure"
        elif group == "Bar" and custom in (
            "Cammy White",
            "Kitagawa Marin",
            "Lazuli",
            "Power",
            "Yor Forger",
        ):
            kind = "seated figure"
        elif (
            group == "Sculpture"
            or group == "Art Room"
            and custom.lower().startswith("sculpture")
            or group == "Bar"
            and custom == "Robot"
            or custom
            in (
                "Garage Kit",
                "Armor",
                "Scarecrow",
                "Humanoid Target",
                "Office Sculpture",
            )
        ):
            kind = "figure"
        elif "skeleton" in label or custom.startswith("Shroud"):
            kind = "skeleton"
        elif group == "Hang" and custom in ("Corpse1", "Meat"):
            kind = "hanging meat" if custom == "Meat" else "hanging figure"
        elif group == "Director's" and custom in ("Tiger", "Wolf", "Deer"):
            kind = "animal"
        elif custom == "Unicorn":
            kind = "animal"
        elif custom == "Owl":
            kind = "owl"
    if "stone lion" in label:
        kind = "lion"
    if group == "Sculpture" and custom in ("Knight", "Knight2"):
        kind = "equestrian"
    if group == "Art Room" and custom == "sculpture3":
        kind = "hand"
    if group == "Art Room" and custom == "sculpture4":
        kind = "torso"
    if owner == "RaccoonCityB42" and name in {
        f"shisan_bar_{i}" for i in range(112, 117)
    }:
        kind = "figure"
    if (
        owner == "RaccoonCityB42"
        and group == "back room"
        and custom.startswith("sculpture")
    ):
        kind = "figure"
    if kind is None:
        return None
    body = sampled_material(image, solid)
    m = Mesh()
    whole = False
    if kind == "hanging meat":
        m.segment((-0.3, -0.3, 1.8), (0.3, -0.3, 1.8), 0.015, "darkmetal", 6)
        for x, z in ((-0.18, 0.9), (0, 0.7), (0.18, 0.95)):
            m.segment((x, -0.3, 1.8), (x, -0.3, z + 0.3), 0.006, "darkmetal", 5)
            m.ellipsoid(x, -0.3, z, 0.08, 0.09, 0.30, body, 10, 4)
    elif kind == "hand":
        m.box(-0.12, 0.12, -0.08, 0.08, 0, 0.25, body)
        m.segment((-0.12, 0, 0.16), (-0.15, 0, 0.48), 0.055, body, 8)
        for z in (0.04, 0.10, 0.16, 0.22):
            m.ellipsoid(0.11, 0.025, z, 0.045, 0.07, 0.035, body, 8, 3)
    elif kind == "torso":
        m.frustum(0, 0, 0, 0.11, 0.16, 0.45, body, 10)
        m.ellipsoid(0, 0, 0.44, 0.18, 0.09, 0.07, body, 10, 3)
    elif kind in ("figure", "seated figure", "hanging figure", "skeleton"):
        m = figure(kind == "skeleton", body, hazmat=False)
        if kind == "skeleton":
            m.faces = [
                ([(x, z * 0.58, y + 0.15) for x, y, z in ps], mat, uv)
                for ps, mat, uv in m.faces
            ]
        elif kind == "seated figure":
            m.faces = [
                (
                    [
                        (
                            x,
                            y + max(0, 0.8 - z) * 0.7,
                            0.45 + z * 0.45 if z < 0.8 else z,
                        )
                        for x, y, z in ps
                    ],
                    mat,
                    uv,
                )
                for ps, mat, uv in m.faces
            ]
            m.frustum(0, 0, 0, 0.20, 0.20, 0.025, "metal", 12)
            m.segment((0, 0, 0.02), (0, 0, 0.72), 0.025, "metal", 8)
            m.frustum(0, 0, 0.72, 0.23, 0.23, 0.04, "black", 12)
        elif kind == "hanging figure":
            m = m.transformed(dz=0.3)
            m.segment((0, 0, 1.9), (0, 0, 2.1), 0.01, "wood", 6)
        elif owner == "Willowbrook Bastion!" and group in ("Goku", "Bjt"):
            for i in range(6):
                a = i * math.tau / 6
                m.segment(
                    (math.cos(a) * 0.07, math.sin(a) * 0.07, 1.63),
                    (math.cos(a) * 0.16, math.sin(a) * 0.16, 1.86),
                    0.035,
                    "yellow",
                    5,
                )
        elif owner == "Willowbrook Bastion!" and group == "Freeza":
            previous = (0, -0.10, 0.9)
            for i in range(8):
                a = i * math.pi / 10
                point = (
                    0.35 * math.sin(a),
                    -0.1 - 0.35 * (1 - math.cos(a)),
                    0.9 - i * 0.06,
                )
                if i:
                    m.segment(previous, point, 0.025, body, 6)
                previous = point
        if custom in ("Armor", "Knight", "Knight2", "Lickking", "King", "Ilidan"):
            for side in (-1, 1):
                m.box(
                    side * 0.19 - 0.08,
                    side * 0.19 + 0.08,
                    -0.08,
                    0.10,
                    1.25,
                    1.39,
                    "metal",
                )
            m.segment((0.30, 0.1, 0.15), (0.30, 0.1, 1.3), 0.012, "metal", 6)
        if kind == "figure":
            _, _, w, h, ox, oy, ow, oh = values
            scale = 1 if (ow, oh) == (64, 128) else 2
            if len(set(props.get("_GridCells", [(0, 0)]))) == 1:
                height = max(
                    0.3, min(2.6, (oh - 16 * scale - oy) / (39.191833 * scale) - 0.12)
                )
                m = m.transformed(scale=height / 1.7)
            else:
                _, cells = canonical_grid(props)
                width = max(x for x, y in cells) - min(x for x, y in cells) + 1
                depth = max(y for x, y in cells) - min(y for x, y in cells) + 1
                m = m.transformed(dx=(width - 1) / 2, dy=(depth - 1) / 2, dz=0.15)
                m.box(-0.42, width - 0.58, -0.42, depth - 0.58, 0, 0.15, body)
                whole = True
    elif kind in ("lion", "animal", "equestrian"):
        _, cells = canonical_grid(props)
        width = max(x for x, y in cells) - min(x for x, y in cells) + 1
        depth = max(y for x, y in cells) - min(y for x, y in cells) + 1
        length = max(width, depth)
        center = (length - 1) / 2
        if kind == "lion":
            m.box(-0.35, 0.35, -0.35, 0.35, 0, 0.15, "stone")
            center = 0
            length = 1
        m.ellipsoid(
            0, center, 0.65, 0.25, max(0.28, (length - 0.3) / 2), 0.28, body, 12, 5
        )
        for x in (-0.19, 0.19):
            for y in (
                center - max(0.16, (length - 0.8) / 2),
                center + max(0.16, (length - 0.8) / 2),
            ):
                m.segment((x, y, 0.07), (x, y, 0.64), 0.055, body, 8)
        front = center + (length - 0.4) / 2
        m.ellipsoid(0, front, 0.88, 0.19, 0.23, 0.23, body, 10, 4)
        for side in (-1, 1):
            m.ellipsoid(side * 0.13, front, 0.1 + 1.0, 0.055, 0.045, 0.07, body, 8, 3)
            m.ellipsoid(
                side * 0.07, front + 0.17, 0.92, 0.015, 0.015, 0.015, "black", 6, 2
            )
        if custom == "Deer" or custom == "Unicorn":
            for side in (-1, 1):
                m.segment(
                    (side * 0.09, front, 1.04),
                    (side * 0.16, front - 0.1, 1.4),
                    0.014,
                    body,
                    6,
                )
                m.segment(
                    (side * 0.16, front - 0.1, 1.3),
                    (side * 0.26, front + 0.02, 1.5),
                    0.01,
                    body,
                    5,
                )
        if kind == "equestrian":
            m.add(
                figure(False, body, hazmat=False).transformed(
                    scale=0.55, dy=center, dz=0.65
                )
            )
        if width > depth:
            m = m.transformed(-90)
        whole = True
    elif kind == "owl":
        m.frustum(0, 0, 0, 0.15, 0.13, 0.25, "wood", 10)
        m.ellipsoid(0, 0, 0.48, 0.15, 0.13, 0.23, body, 10, 4)
        m.ellipsoid(0, 0, 0.70, 0.15, 0.13, 0.13, body, 10, 4)
        for x in (-0.065, 0.065):
            m.ellipsoid(x, 0.11, 0.72, 0.035, 0.02, 0.035, "yellow", 8, 3)
    if whole:
        m = section(m, props)
    else:
        m = m.transformed(
            {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        )
    return (
        project_front(m, name, values, image, solid),
        "static " + kind + " low-poly approximation",
    )
