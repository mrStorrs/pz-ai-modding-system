"""Bounded profiles for inspected workshop, garden and display furniture."""

import math
from PIL import Image
from model_geometry import Mesh
from authored_models import project_front, planar
from furniture_templates import sampled_material
from workshop_furniture import section


def make(owner, name, props, values, image, solid):
    label = (props.get("GroupName", "") + " " + props.get("CustomName", "")).lower()
    custom = props.get("CustomName", "").lower()
    kind = None
    for word, shape in (
        ("wheelbarrow", "wheelbarrow"),
        ("bicycle", "bicycle"),
        ("garden fencing", "fencing"),
        ("sloped metal", "sloped shelf"),
        ("cardboard crates", "crates"),
        ("wooden containers", "crates"),
        ("stacked wooden cases", "crates"),
        ("jelly test tubes", "test tubes"),
        ("bollard", "chain"),
        ("generator", "generator"),
        ("gas bottle", "gas bottle"),
        ("server rack", "server"),
        ("film camera", "film camera"),
        ("fan cabinet", "fan cabinet"),
        ("punching bag", "punching bag"),
        ("privacy screen", "privacy screen"),
        ("wash basin", "basin"),
        ("black sink", "basin"),
    ):
        if word in label:
            kind = shape
            break
    if owner == "UnofficialMappersCommunityTilePack" and name.startswith(
        "industry_tk_02_"
    ):
        kind = "cardboard drums" if custom == "cartbox" else "generator"
    if owner == "LiuDing_Tiles" and name in {
        f"LiuDing_Tiles_coffee_{i}" for i in range(8)
    }:
        kind = "wood railing"
    if owner == "melos_tiles_for_miles_pack" and "damaged construction fence" in label:
        kind = "fallen fence"
    for word, shape in (
        ("arcade", "arcade"),
        ("juke box", "jukebox"),
        ("pinball", "pinball"),
        ("television", "television"),
        ("air conditioner", "air conditioner"),
        ("photography spotlight", "spotlight"),
        ("menu board", "menu board"),
        ("blackboard", "blackboard"),
        ("jerrycan", "jerrycan"),
        ("fish tank", "aquarium"),
        ("lizard tank", "aquarium"),
        ("exhibition", "exhibition"),
        ("tap cluster", "tap cluster"),
        ("iv stand", "iv stand"),
        ("air hose stand", "air hose stand"),
        ("exercise ball", "exercise ball"),
        ("table lamp", "table lamp"),
        ("traffic cone", "traffic cone"),
        ("wooden pallets", "pallets"),
    ):
        if word in label and kind is None:
            kind = shape
    if "stool" in label:
        kind = "stool"
    if "floor lamp" in label:
        kind = "floor lamp"
    if owner == "RaccoonCityB42" and name == "shisan_otherfurniture_107":
        return None
    if "metal drum" in label or "barmetal bucket" in label:
        kind = "drum"
    if kind is None:
        return None
    m = Mesh()
    body = sampled_material(image, solid)
    frame = sampled_material(image, solid, 0.55)
    whole = False
    if kind == "floor lamp":
        m.frustum(0, 0, 0, 0.22, 0.22, 0.035, frame, 12)
        m.segment((0, 0, 0.03), (0, 0, 1.2), 0.018, frame, 8)
        m.frustum(0, 0, 1.08, 0.29, 0.20, 0.40, body, 12)
    elif kind == "arcade":
        m.box(-0.32, 0.32, -0.28, 0.28, 0, 0.62, body)
        m.box(-0.32, 0.32, -0.28, -0.18, 0.62, 1.52, body)
        for x in (-0.32, 0.28):
            m.box(x, x + 0.04, -0.25, 0.20, 0.62, 1.52, body)
        m.box(-0.31, 0.31, -0.18, 0.32, 0.60, 0.70, frame)
        m.box(-0.31, 0.31, -0.24, 0.17, 1.38, 1.52, body)
        m.box(-0.25, 0.25, -0.175, -0.15, 0.88, 1.30, "screen")
    elif kind in ("jukebox", "pinball"):
        if kind == "jukebox":
            m.box(-0.33, 0.33, -0.25, 0.25, 0, 1.05, body)
            m.ellipsoid(0, 0, 1.05, 0.33, 0.25, 0.28, body, 12, 4)
            m.box(-0.25, 0.25, 0.25, 0.27, 0.52, 1.1, "screen")
        else:
            for x in (-0.31, 0.31):
                for y in (-0.35, 0.35):
                    m.segment((x, y, 0), (x, y, 0.72), 0.02, frame, 6)
            m.box(-0.35, 0.35, -0.4, 0.4, 0.65, 0.79, body)
            m.box(-0.35, 0.35, -0.4, -0.33, 0.79, 1.46, body)
            m.box(-0.3, 0.3, -0.32, -0.30, 0.84, 1.36, "screen")
    elif kind in ("television", "air conditioner"):
        z = 0.80 if props.get("MoveType") == "WallObject" else 0.20
        m.box(-0.40, 0.40, -0.14, 0.08, z, z + 0.45, body)
        if kind == "television":
            m.box(-0.36, 0.36, 0.08, 0.10, z + 0.04, z + 0.41, "black")
        else:
            for i in range(5):
                m.box(
                    -0.35,
                    0.35,
                    0.08,
                    0.095,
                    z + 0.06 + i * 0.05,
                    z + 0.075 + i * 0.05,
                    frame,
                )
    elif kind == "spotlight":
        for x, y in ((-0.30, -0.2), (0.30, -0.2), (0, 0.30)):
            m.segment((x, y, 0), (0, 0, 0.72), 0.015, frame, 6)
        m.segment((0, 0, 0.65), (0, 0, 1.45), 0.018, frame, 6)
        m.box(-0.18, 0.18, -0.20, 0.13, 1.35, 1.60, body)
        m.box(-0.17, 0.17, 0.13, 0.15, 1.37, 1.58, "white")
    elif kind in ("menu board", "blackboard"):
        if kind == "menu board":
            for sign in (-1, 1):
                ps = [
                    (-0.32, sign * 0.25, 0.05),
                    (0.32, sign * 0.25, 0.05),
                    (0.32, 0, 1.03),
                    (-0.32, 0, 1.03),
                ]
                m.face(ps, body)
                m.face(ps[::-1], body)
                for x in (-0.33, 0.33):
                    m.segment((x, sign * 0.27, 0), (x, 0, 1.07), 0.018, frame, 6)
        else:
            m = planar(name, props, values, 0)
            legs = Mesh()
            for x in (-0.4, 0.4):
                legs.segment((x, 0, 0), (x, 0, 1.55), 0.018, frame, 6)
            m.add(
                legs.transformed(
                    {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
                )
            )
            return m, "source-textured blackboard and metal supports"
    elif kind == "jerrycan":
        m.box(-0.19, 0.19, -0.13, 0.13, 0, 0.40, body)
        m.box(-0.19, 0.19, -0.13, 0.13, 0.40, 0.45, body)
        m.box(-0.08, 0.08, -0.025, 0.025, 0.45, 0.50, frame)
        m.frustum(0.11, 0, 0.45, 0.035, 0.035, 0.025, "yellow", 8)
    elif kind in ("aquarium", "exhibition"):
        if owner == "RaccoonCityB42" and props.get("CustomName") == "Fish Tank5":
            return None
        m.box(-0.40, 0.40, -0.30, 0.30, 0, 0.30, frame)
        glass = "display_glass"
        solid.setdefault(glass, Image.new("RGBA", (4, 4), (155, 180, 184, 150)))
        m.box(-0.39, 0.39, -0.29, 0.29, 0.30, 0.88, glass)
        for x in (-0.40, 0.38):
            for y in (-0.30, 0.28):
                m.box(x, x + 0.02, y, y + 0.02, 0.3, 0.90, frame)
        m.box(-0.40, 0.40, -0.30, 0.30, 0.88, 0.91, frame)
        m.box(-0.35, 0.35, -0.25, 0.25, 0.3, 0.32, "stone")
        if kind == "aquarium":
            for x in (-0.18, 0.13):
                m.ellipsoid(x, 0, 0.45, 0.08, 0.12, 0.1, "stone", 8, 3)
            for y in (-0.16, 0.16):
                m.segment((0, y, 0.32), (0.05, y, 0.65), 0.014, "leaf", 6)
    elif kind == "tap cluster":
        m.box(-0.28, 0.28, -0.08, 0.08, 0, 0.035, "darkmetal")
        for x in (-0.20, 0, 0.20):
            m.segment((x, 0, 0.03), (x, 0, 0.30), 0.02, "metal", 8)
            m.segment((x, 0, 0.30), (x, 0.10, 0.30), 0.018, "metal", 8)
            m.segment((x, 0.1, 0.30), (x, 0.1, 0.24), 0.012, "metal", 8)
            m.segment((x, 0, 0.3), (x, -0.03, 0.43), 0.012, "black", 6)
    elif kind in ("iv stand", "air hose stand"):
        for angle in range(4):
            a = angle * math.tau / 4
            m.segment(
                (0, 0, 0.07),
                (0.22 * math.cos(a), 0.22 * math.sin(a), 0.04),
                0.012,
                frame,
                6,
            )
        m.segment((0, 0, 0.07), (0, 0, 1.6), 0.018, body, 6)
        if kind == "iv stand":
            m.segment((-0.18, 0, 1.6), (0.18, 0, 1.6), 0.01, frame, 6)
            for x in (-0.18, 0.18):
                m.segment((x, 0, 1.6), (x, 0, 1.53), 0.01, frame, 6)
        else:
            m.torus(0, 0, 0.55, 0.22, 0.016, "black", 16, 4)
            m.box(-0.07, 0.07, -0.06, 0.06, 1.32, 1.50, "black")
    elif kind == "exercise ball":
        m.ellipsoid(0, 0, 0.38, 0.38, 0.38, 0.38, body, 16, 8)
    elif kind == "table lamp":
        m.frustum(0, 0, 0, 0.13, 0.13, 0.02, frame, 12)
        m.segment((0, 0, 0.02), (0, 0, 0.31), 0.015, frame, 8)
        m.frustum(0, 0, 0.25, 0.21, 0.14, 0.25, body, 12)
    elif kind == "traffic cone":
        m.box(-0.18, 0.18, -0.18, 0.18, 0, 0.035, "orange")
        m.frustum(0, 0, 0.035, 0.145, 0.02, 0.5, "orange", 12)
        m.frustum(0, 0, 0.22, 0.10, 0.075, 0.09, "white", 12)
    elif kind == "pallets":
        for z in (0, 0.14):
            for y in (-0.3, 0, 0.3):
                m.box(-0.4, 0.4, y - 0.045, y + 0.045, z, z + 0.06, "wood")
            for x in (-0.35, -0.175, 0, 0.175, 0.35):
                m.box(x - 0.05, x + 0.05, -0.38, 0.38, z + 0.06, z + 0.09, "wood")
    elif kind == "stool":
        m.frustum(0, 0, 0, 0.22, 0.22, 0.035, frame, 12)
        m.segment((0, 0, 0.03), (0, 0, 0.64), 0.025, frame, 8)
        m.frustum(0, 0, 0.63, 0.24, 0.24, 0.06, body, 12)
        m.torus(0, 0, 0.25, 0.15, 0.01, frame, 12, 4)
    elif kind == "drum":
        m.frustum(0, 0, 0, 0.27, 0.27, 0.76, body, 16)
        for z in (0.02, 0.25, 0.5, 0.74):
            m.torus(0, 0, z, 0.27, 0.012, frame, 16, 4)
    elif kind == "fallen fence":
        for y in (-0.43, 0.43):
            m.segment((-0.48, y, 0.025), (0.48, y, 0.025), 0.014, "metal", 6)
        for i in range(11):
            x = -0.46 + i * 0.092
            m.segment((x, -0.43, 0.025), (x, 0.43, 0.025), 0.009, "metal", 5)
        for x in (-0.48, 0.48):
            m.segment((x, -0.43, 0.025), (x, -0.55, 0.30), 0.014, "metal", 6)
    elif kind == "bicycle":
        for y in (-0.10, 1.10):
            wheel = Mesh()
            wheel.torus(0, 0, 0, 0.29, 0.019, "black", 16, 4)
            wheel.torus(0, 0, 0, 0.26, 0.006, "metal", 16, 4)
            for i in range(8):
                a = i * math.tau / 8
                wheel.segment(
                    (0, 0, 0),
                    (0.26 * math.cos(a), 0.26 * math.sin(a), 0),
                    0.002,
                    "metal",
                    4,
                )
            wheel.faces = [
                ([(z, a + y, b + 0.30) for a, b, z in ps], mat, uv)
                for ps, mat, uv in wheel.faces
            ]
            m.add(wheel)
        for a, b in [
            ((0, -0.1, 0.30), (0, 0.3, 0.72)),
            ((0, 0.3, 0.72), (0, 0.5, 0.3)),
            ((0, 0.5, 0.3), (0, -0.1, 0.3)),
            ((0, 0.3, 0.72), (0, 0.83, 0.73)),
            ((0, 0.83, 0.73), (0, 0.5, 0.3)),
            ((0, 0.83, 0.73), (0, 1.1, 0.3)),
        ]:
            m.segment(a, b, 0.015, body, 6)
        m.box(-0.07, 0.07, 0.21, 0.38, 0.73, 0.77, "black")
        m.segment((0, 0.84, 0.73), (0, 0.90, 0.90), 0.013, frame, 6)
        m.segment((-0.16, 0.90, 0.90), (0.16, 0.90, 0.90), 0.014, "black", 6)
        whole = True
    elif kind == "wheelbarrow":
        m.box(-0.25, 0.25, -0.25, 0.15, 0.43, 0.47, body)
        for x in (-0.27, 0.24):
            m.box(x, x + 0.03, -0.28, 0.22, 0.45, 0.70, body)
        for y in (-0.28, 0.19):
            m.box(-0.27, 0.27, y, y + 0.03, 0.45, 0.70, body)
        for x in (-0.22, 0.22):
            m.segment((x, -0.2, 0.45), (x, -0.55, 0.65), 0.014, frame, 6)
            m.segment((x, -0.2, 0.45), (x, -0.2, 0.03), 0.013, frame, 6)
            m.segment((x, -0.2, 0.45), (0, 0.36, 0.18), 0.014, frame, 6)
        wheel = Mesh()
        wheel.torus(0, 0, 0, 0.14, 0.035, "black", 12, 4)
        wheel.faces = [
            ([(z, a + 0.36, b + 0.18) for a, b, z in ps], mat, uv)
            for ps, mat, uv in wheel.faces
        ]
        m.add(wheel)
    elif kind in ("fencing", "wood railing"):
        wood = "wood" if kind == "wood railing" else body
        if kind == "wood railing":
            index = int(name.rsplit("_", 1)[1])
            length = 0.9
            for z in (0.25, 0.48):
                m.box(-0.5, 0.5, -0.025, 0.025, z, z + 0.045, wood)
            for x in (-0.35, 0, 0.35):
                m.box(x, x + 0.025, -0.02, 0.02, 0.25, 0.50, wood)
            if index in (0, 2, 3, 5, 6, 7):
                m.box(-0.5, -0.44, -0.06, 0.06, 0, 0.72, wood)
            m = m.transformed(90 if index in (0, 1, 2, 6) else 0)
        else:
            for i in range(9):
                x = -0.45 + i * 0.11
                m.segment((x, 0, 0), (x, 0, 1.0), 0.013, wood, 6)
            for z in (0.3, 0.75):
                m.segment((-0.48, 0, z), (0.48, 0, z), 0.016, wood, 6)
    elif kind == "sloped shelf":
        for z in (0.05, 0.48, 0.91, 1.34):
            m.box(-0.38, 0.38, -0.29, 0.29, z, z + 0.035, body)
        for x in (-0.4, 0.4):
            m.segment((x, -0.33, 0), (x, -0.18, 1.55), 0.018, frame, 6)
            m.segment((x, 0.33, 0), (x, 0.18, 1.55), 0.018, frame, 6)
    elif kind == "crates":
        count = (
            3
            if "stack" in label
            else 2 if "wooden" in label or "cardboard" in label else 1
        )
        for i in range(count):
            z = i * 0.33
            if "cardboard" in label:
                m.box(-0.3, 0.3, -0.3, 0.3, z, z + 0.32, body)
            else:
                m.box(-0.31, 0.31, -0.31, 0.31, z, z + 0.035, "wood")
                for x in (-0.31, 0.27):
                    m.box(x, x + 0.04, -0.31, 0.31, z + 0.03, z + 0.33, body)
                for y in (-0.31, 0.27):
                    m.box(-0.31, 0.31, y, y + 0.04, z + 0.03, z + 0.33, body)
    elif kind in ("test tubes", "cardboard drums"):
        for x, y in ((-0.15, -0.13), (0.15, -0.13), (-0.15, 0.14), (0.15, 0.14)):
            radius = 0.045 if kind == "test tubes" else 0.15
            height = 0.25 if kind == "test tubes" else 0.55
            m.frustum(x, y, 0, radius, radius, height, body, 10)
            m.frustum(x, y, height, radius * 1.05, radius * 1.05, 0.02, "metal", 10)
    elif kind == "chain":
        for i in range(16):
            a = -0.48 + i * 0.06
            b = a + 0.06

            def sag(x):
                return 0.55 + 0.32 * (x / 0.5) ** 2

            m.segment((a, 0, sag(a)), (b, 0, sag(b)), 0.006, "metal", 5)
    elif kind == "generator":
        m.box(-0.32, 0.32, -0.22, 0.22, 0.08, 0.52, body)
        for x in (-0.37, 0.37):
            for y in (-0.25, 0.25):
                m.segment((x, y, 0), (x, y, 0.57), 0.016, "darkmetal", 6)
            m.segment((x, -0.25, 0.57), (x, 0.25, 0.57), 0.016, "darkmetal", 6)
        m.box(-0.21, 0.21, 0.22, 0.24, 0.17, 0.44, "darkmetal")
    elif kind == "gas bottle":
        m.frustum(0, 0, 0, 0.17, 0.17, 0.40, body, 12)
        m.ellipsoid(0, 0, 0.40, 0.17, 0.17, 0.10, body, 12, 4)
        m.segment((0, 0, 0.45), (0, 0, 0.54), 0.025, "metal", 8)
        m.torus(0, 0, 0.55, 0.06, 0.01, body, 10, 4)
    elif kind == "server":
        m.box(-0.28, 0.28, -0.24, 0.24, 0, 1.55, body)
        for i in range(8):
            z = 0.30 + i * 0.14
            m.box(-0.24, 0.24, 0.24, 0.25, z, z + 0.08, "darkmetal")
            m.box(0.15, 0.17, 0.25, 0.255, z + 0.03, z + 0.05, "green")
    elif kind in ("film camera", "fan cabinet"):
        if kind == "film camera":
            for x, y in ((-0.30, -0.2), (0.30, -0.2), (0, 0.30)):
                m.segment((x, y, 0), (0, 0, 1.0), 0.015, "darkmetal", 6)
            m.box(-0.12, 0.12, -0.18, 0.18, 1.0, 1.23, body)
            m.segment((0, 0.18, 1.10), (0, 0.34, 1.10), 0.08, "black", 10)
            for y in (-0.12, 0.12):
                m.segment((-0.13, y, 1.34), (0.13, y, 1.34), 0.10, body, 12)
        else:
            m.box(-0.22, 0.22, -0.2, 0.2, 0, 1.0, body)
            m.segment((0, 0, 1.0), (0, 0, 1.27), 0.025, frame, 6)
            for a in (0, math.tau / 3, 2 * math.tau / 3):
                m.segment(
                    (0, 0, 1.27),
                    (math.cos(a) * 0.23, 0, 1.27 + math.sin(a) * 0.23),
                    0.06,
                    frame,
                    6,
                )
    elif kind == "punching bag":
        m.frustum(0, 0, 0.08, 0.16, 0.16, 1.1, "red", 12)
        for x in (-0.12, 0.12):
            m.segment((x, 0, 1.18), (0, 0, 1.4), 0.005, "darkmetal", 5)
    elif kind == "privacy screen":
        for i in range(3):
            p = Mesh()
            p.box(-0.23, 0.23, -0.02, 0.02, 0.1, 1.55, body)
            for x in (-0.24, 0.22):
                p.box(x, x + 0.02, -0.03, 0.03, 0, 1.60, frame)
            m.add(p.transformed(20 if i % 2 else -20, dx=(i - 1) * 0.43))
    elif kind == "basin":
        if owner == "Willowbrook Bastion!":
            m.box(-0.44, 0.44, -0.34, 0.34, 0, 0.035, body)
            for x in (-0.44, 0.32):
                m.box(x, x + 0.12, -0.34, 0.34, 0.035, 0.10, body)
            for y in (-0.34, 0.22):
                m.box(-0.32, 0.32, y, y + 0.12, 0.035, 0.10, body)
            m.segment((0, -0.24, 0.1), (0, -0.24, 0.30), 0.012, "metal", 8)
            m.segment((0, -0.24, 0.30), (0, -0.08, 0.30), 0.012, "metal", 8)
            return (
                project_front(
                    m.transformed(
                        {"S": 0, "E": 270, "N": 180, "W": 90}.get(
                            props.get("Facing"), 0
                        )
                    ),
                    name,
                    values,
                    image,
                    solid,
                ),
                "countertop sink with open bowl",
            )
        m.box(-0.45, 0.45, -0.36, 0.36, 0, 0.65, frame)
        m.box(-0.46, 0.46, -0.37, 0.37, 0.65, 0.69, body)
        for x in (-0.46, 0.33):
            m.box(x, x + 0.13, -0.37, 0.37, 0.69, 0.77, body)
        for y in (-0.37, 0.24):
            m.box(-0.33, 0.33, y, y + 0.13, 0.69, 0.77, body)
        m.segment((0, -0.27, 0.77), (0, -0.27, 0.96), 0.014, "metal", 8)
        m.segment((0, -0.27, 0.96), (0, -0.1, 0.96), 0.014, "metal", 8)
    if whole:
        m = section(m, props)
    elif kind != "wood railing":
        m = m.transformed(
            {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        )
    return project_front(m, name, values, image, solid), kind + " profile"
