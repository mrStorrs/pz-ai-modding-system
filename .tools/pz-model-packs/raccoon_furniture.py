"""Source-inspected furniture profiles for Raccoon City's otherwise missing meshes."""

import math, re
from model_geometry import Mesh
from authored_models import planar, project_front
from furniture_templates import sampled_material
from grid_layout import canonical_grid
from workshop_furniture import section
from display_props import figure


def make(owner, name, props, values, image, solid):
    if owner != "RaccoonCityB42":
        return None
    group = props.get("GroupName", "")
    custom = props.get("CustomName", "")
    label = (group + " " + custom).lower()
    _, cells = canonical_grid(props)
    width = max(x for x, y in cells) - min(x for x, y in cells) + 1
    depth = max(y for x, y in cells) - min(y for x, y in cells) + 1
    body = sampled_material(image, solid)
    frame = sampled_material(image, solid, 0.55)
    if custom == "Fallen Leaves":
        from authored_models import make as art_model

        return art_model(
            owner, name, dict(props, MoveType="FloorRug"), values, image, solid
        )
    if (
        "curtain" in label
        or "flag" in label
        or group in ("KFC", "Product")
        or custom.startswith("Product Display")
        or group == "Raccoon City"
        and "sign" in label
    ):
        return (
            planar(name, props, values, 0 if "flag" in label else -0.47),
            "cloth flag/curtain or mounted sign",
        )
    kind = None
    if "bedside table" in label:
        kind = "nightstand"
    elif custom == "Desk Lamp Holder":
        kind = "hex side table"
    elif custom == "Fish Tank5":
        kind = "cylinder aquarium"
    elif custom == "Floor Lamp1" and group == "Luxury":
        kind = "candelabra"
    elif group == "Industrial" and custom == "Searchlight":
        kind = "column light"
    elif not group and custom == "Crane":
        kind = "branch sculpture"
    elif group == "Decoration" and custom == "Crane":
        kind = "bird"
    elif group == "Humanoid" and custom == "Target":
        kind = "target"
    elif group == "Prison" and custom == "Torch":
        kind = "torch"
    elif group == "Discard" and custom == "Bench":
        kind = "bench"
    elif custom == "printer":
        from extra_furniture import make as extra

        return extra(
            owner, name, dict(props, CustomName="Photocopier"), values, image, solid
        )
    elif group in ("Bar Corner", "Bar Middle") and "counter" in label:
        kind = "counter"
    elif custom == "Research Platform":
        kind = "medical platform"
    elif "fishing rod" in label:
        kind = "fishing rod"
    elif group == "Fishing Guy" and custom == "Shelf":
        kind = "pegboard"
    elif group == "Model" and custom.startswith("Ship"):
        kind = "model ship"
    elif custom.startswith("Ship"):
        kind = "ship"
    elif "newspaper shelf" in label:
        kind = "wire rack"
    elif "knife shelf" in label:
        kind = "weapon rack"
    elif custom == "Cage" or "bird" in label and "cage" in label:
        kind = "cage"
    elif "steel column" in label:
        kind = "beam"
    elif "solar panels" in label:
        kind = "solar panel"
    elif "oxygen" in label:
        kind = "oxygen"
    elif custom.lower() == "shower":
        kind = "shower"
    elif "urinal" in label:
        kind = "urinal"
    elif "water dispenser" in label:
        kind = "water dispenser"
    elif "coat hanger" in label:
        kind = "coat stand"
    elif "antique clock" in label:
        kind = "clock"
    elif custom.lower() == "camera":
        kind = "camera"
    elif custom.lower() == "speaker" or group == "DJ" and custom.startswith("Audio"):
        kind = "speaker"
    elif group == "DJ" and custom == "Controller":
        kind = "dj deck"
    elif "searchlight" in label:
        kind = "searchlight"
    elif "wallmounted tv" in label or custom == "Monitor":
        kind = "monitor"
    elif custom.lower() == "air-conditioning":
        kind = "air conditioner"
    elif custom.lower() == "cart" or group == "RearKitchen" and custom == "Container":
        kind = "cart"
    elif (
        custom == "Voltageconverter"
        or group == "Boiler room"
        and custom in ("Device3", "Device5", "Device6", "Device9")
    ):
        kind = "utility cabinet"
    elif group == "Boiler room" and custom.startswith("Device"):
        kind = "pipes"
    elif "oil tank" in label:
        kind = "oil drum"
    elif "fuel station" in label or "refueling pump" in label or "door opener" in label:
        kind = "pump"
    elif "gun case" in label or "treasurebox" in label:
        kind = "open chest"
    elif "carton" in label or group == "Art Room" and custom.startswith("Crate"):
        kind = "crates"
    elif custom == "Platform":
        kind = (
            "lectern"
            if group == "Conference Room"
            else "counter" if group == "Reception room" else "table"
        )
    elif group == "Bin":
        kind = "bin"
    elif "medical screen" in label or "partition" in label:
        kind = "screen"
    elif "tire" in label and "machine" not in label:
        kind = "tires"
    elif "tire machine" in label:
        kind = "tire machine"
    elif "balloon" in label:
        kind = "balloons"
    elif group == "BlackKick":
        kind = "kick drum"
    elif group in ("BlackFloorTom", "BlackSnare"):
        kind = "drum"
    elif group in ("BlackRide", "BlackHi"):
        kind = "cymbal"
    elif group == "Industrial" and custom == "Cement":
        kind = "cement bags"
    elif group == "Industrial" and custom == "WoodCore":
        kind = "cable spool"
    elif group == "Industrial" and custom in ("ConcreteCasing", "Casing"):
        kind = "concrete pipe"
    elif (
        group == "Industrial"
        and custom == "Plank"
        or group == "Board"
        and custom == "Pile"
    ):
        kind = "boards"
    elif group == "Decoration":
        kind = "tabletop"
    elif custom == "Tea":
        kind = "tabletop"
    elif "tissue" in label:
        kind = "tissue"
    elif "lamp" in label or "pendant" in label:
        kind = "light"
    elif group == "Wall Decoration":
        kind = "wall trophy"
    elif (
        group == "Road"
        and custom.startswith("Dredging")
        or group == "Obstacle"
        or group == "Police"
        and custom == "Roadblocks"
    ):
        kind = "barrier"
    elif group in ("Fence", "Fence Support") and custom.startswith("Support"):
        kind = "timber barrier"
    elif group == "Sign" or "billboard" in label:
        kind = "standing sign"
    elif custom == "Bucket":
        kind = "bucket"
    elif custom.startswith("Trash bag"):
        kind = "trash bag"
    elif custom.startswith("Rock") or custom == "Stone Column":
        kind = "rocks"
    elif group == "Corpse":
        kind = "body bag"
    elif custom.lower() == "fire":
        kind = "campfire"
    elif group == "Gravel" and custom == "Basin":
        kind = "skip"
    elif group == "Specially" and custom == "Alternator":
        kind = "generator"
    elif group == "ResidentEvil" and custom == "Easel" or "drawing board" in label:
        kind = "easel"
    elif group == "Stars office" and custom.startswith("Decoration"):
        kind = "wall display"
    elif custom.startswith("Sundries"):
        kind = "sundries"
    elif group == "Luxury" and custom == "Tissue1":
        kind = "tabletop"
    elif custom == "The Ring" or group == "The" and custom == "Ring":
        kind = "roofed well"
    elif group == "Director's" and custom == "Decorative bucket":
        kind = "wall trophy"
    elif custom == "musical instrument1":
        from extra_furniture import make as extra

        return extra(
            owner, name, dict(props, CustomName="Guitar"), values, image, solid
        )
    elif group == "Decorative" and custom == "Light":
        return planar(name, props, values, 0), "thin marquee letter light"
    elif "seafood showcase" in label:
        from common_props import make as common

        return common(
            owner, name, dict(props, CustomName="Fish Tank"), values, image, solid
        )
    if kind is None:
        return None
    m = Mesh()
    whole = False
    if kind == "branch sculpture":
        m.segment((0, 0, 0), (0, 0, 1.25), 0.055, body, 8)
        for side in (-1, 1):
            for z in (0.55, 0.85, 1.1):
                m.segment((0, 0, z), (side * 0.33, 0, z + 0.28), 0.025, body, 6)
                m.segment(
                    (side * 0.33, 0, z + 0.28),
                    (side * 0.30, 0.05, z + 0.47),
                    0.012,
                    body,
                    6,
                )
    elif kind == "bird":
        m.frustum(0, 0, 0, 0.14, 0.14, 0.02, frame, 12)
        for x in (-0.06, 0.06):
            m.segment((x, 0, 0.02), (x, 0, 0.70), 0.007, body, 6)
        m.ellipsoid(0, 0, 0.77, 0.12, 0.23, 0.14, body, 10, 4)
        points = [
            (0, 0.12, 0.82),
            (0, 0.25, 1.0),
            (0, 0.20, 1.20),
            (0, 0.08, 1.33),
            (0, 0.1, 1.44),
        ]
        for a, b in zip(points, points[1:]):
            m.segment(a, b, 0.018, body, 6)
        m.ellipsoid(0, 0.12, 1.44, 0.045, 0.06, 0.045, body, 8, 3)
        m.segment((0, 0.16, 1.43), (0, 0.23, 1.38), 0.018, "black", 6)
    elif kind == "target":
        for x in (-0.17, 0.17):
            m.segment((x, 0, 0), (x, 0, 1.0), 0.014, "metal", 6)
        m.box(-0.23, 0.23, -0.015, 0.015, 0.85, 1.38, "black")
        disk = Mesh()
        disk.frustum(0, 0, 0, 0.10, 0.10, 0.025, "black", 16)
        disk.faces = [
            ([(x, -z, y + 1.48) for x, y, z in ps], mat, uv)
            for ps, mat, uv in disk.faces
        ]
        m.add(disk)
        for radius in (0.05, 0.10, 0.15):
            ring = Mesh()
            ring.torus(0, 0, 0, radius, 0.003, "white", 20, 4)
            ring.faces = [
                ([(x, -z + 0.02, y + 1.15) for x, y, z in ps], mat, uv)
                for ps, mat, uv in ring.faces
            ]
            m.add(ring)
    elif kind == "torch":
        m.segment((0, -0.4, 0.6), (0, -0.2, 1.35), 0.025, "wood", 6)
        m.frustum(0, -0.2, 1.2, 0.10, 0.13, 0.18, "darkmetal", 10)
        m.ellipsoid(0, -0.2, 1.45, 0.06, 0.06, 0.17, "orange", 8, 3)
    elif kind == "bench":
        length = max(width, depth)
        for y in (-0.22, -0.07, 0.08, 0.23):
            m.box(-0.45, length - 0.55, y - 0.06, y + 0.06, 0.42, 0.47, body)
        for z in (0.63, 0.82):
            m.box(-0.45, length - 0.55, -0.29, -0.24, z, z + 0.12, body)
        for x in (-0.34, length - 0.66):
            for y in (-0.22, 0.22):
                m.segment((x, y, 0), (x, y, 0.45), 0.023, frame, 6)
            m.segment((x, -0.26, 0.45), (x, -0.26, 0.95), 0.018, frame, 6)
        if depth > width:
            m = m.transformed(90)
        whole = True
    elif kind == "tissue":
        roll = Mesh()
        roll.frustum(0, 0, 0, 0.085, 0.085, 0.15, "white", 12)
        roll.faces = [
            ([(z - 0.075, y - 0.35, -x + 1.1) for x, y, z in ps], mat, uv)
            for ps, mat, uv in roll.faces
        ]
        m.add(roll)
        m.segment((-0.11, -0.47, 1.1), (-0.11, -0.35, 1.1), 0.012, "metal", 6)
        m.segment((-0.11, -0.35, 1.1), (0.11, -0.35, 1.1), 0.012, "metal", 6)
    elif kind in (
        "nightstand",
        "hex side table",
        "cylinder aquarium",
        "candelabra",
        "column light",
    ):
        if kind == "nightstand":
            m.box(-0.32, 0.32, -0.26, 0.26, 0, 0.56, body)
            for z in (0.04, 0.30):
                m.box(-0.29, 0.29, 0.26, 0.28, z, z + 0.22, body)
                m.segment(
                    (-0.06, 0.295, z + 0.17), (0.06, 0.295, z + 0.17), 0.008, "gold", 6
                )
        elif kind == "hex side table":
            m.frustum(0, 0, 0.73, 0.40, 0.40, 0.035, "black", 6)
            for i in range(6):
                a = i * math.tau / 6
                x = 0.38 * math.cos(a)
                y = 0.38 * math.sin(a)
                m.segment((x, y, 0), (x, y, 0.76), 0.012, "metal", 6)
            m.torus(0, 0, 0.22, 0.38, 0.01, "metal", 6, 4)
            m.box(-0.09, 0.09, -0.05, -0.025, 0.77, 1.03, "gold")
        elif kind == "cylinder aquarium":
            from PIL import Image

            solid.setdefault(
                "aquarium_glass", Image.new("RGBA", (4, 4), (150, 175, 160, 150))
            )
            for z in (0, 1.55):
                m.frustum(0, 0, z, 0.19, 0.19, 0.14, "darkmetal", 8)
            m.frustum(0, 0, 0.14, 0.18, 0.18, 1.41, "aquarium_glass", 8)
            for x, y in ((-0.05, 0), (0.04, 0.04)):
                m.segment((x, y, 0.14), (x + 0.04, y, 1.3), 0.015, "green", 6)
        elif kind == "column light":
            m.frustum(0, 0, 0, 0.25, 0.18, 0.10, "gold", 8)
            m.segment((0, 0, 0.1), (0, 0, 1.8), 0.04, "gold", 8)
            for z in (0.3, 1.7):
                m.frustum(0, 0, z, 0.08, 0.08, 0.06, "gold", 8)
            m.frustum(0, 0, 0.4, 0.035, 0.035, 1.25, "white", 8)
        else:
            m.frustum(0, 0, 0, 0.25, 0.18, 0.08, "gold", 12)
            m.segment((0, 0, 0.08), (0, 0, 1.6), 0.025, "gold", 8)
            for i in range(7):
                a = i * math.tau / 7
                x = 0.30 * math.cos(a)
                y = 0.30 * math.sin(a)
                m.segment((0, 0, 1.25), (x, y, 1.45), 0.012, "gold", 6)
                m.segment((x, y, 1.45), (x, y, 1.65), 0.012, "gold", 6)
                m.frustum(x, y, 1.65, 0.028, 0.028, 0.13, "white", 8)
    elif kind in ("utility cabinet", "counter", "table", "lectern"):
        x1 = width - 0.55
        y1 = depth - 0.55
        height = (
            0.95
            if kind == "counter"
            else 0.76 if kind == "table" else 1.12 if kind == "lectern" else 1.55
        )
        if kind == "table":
            m.box(-0.45, x1, -0.4, y1, height - 0.06, height, body)
            for x in (-0.4, x1 - 0.05):
                for y in (-0.35, y1 - 0.05):
                    m.box(x, x + 0.04, y, y + 0.04, 0, height - 0.06, frame)
        else:
            m.box(-0.4, x1 - 0.05, -0.35, y1 - 0.05, 0.03, height - 0.07, body)
            m.box(-0.46, x1 + 0.01, -0.41, y1 + 0.01, height - 0.07, height, body)
            if kind == "utility cabinet":
                for x in (-0.2, 0.15):
                    m.box(x, x + 0.10, y1 - 0.04, y1 - 0.025, 0.9, 1.25, "screen")
        whole = True
    elif kind == "medical platform":
        m.box(-0.47, width - 0.53, -0.47, depth - 0.53, 0, 0.16, "white")
        m.box(-0.23, width - 0.77, -0.28, depth - 0.72, 0.16, 0.45, "darkmetal")
        patient = figure(False, "skin", hazmat=False)
        patient.faces = [
            (
                [
                    (x + (width - 1) / 2, z * 0.95 + 0.1, -y * 0.65 + 0.56)
                    for x, y, z in ps
                ],
                mat,
                uv,
            )
            for ps, mat, uv in patient.faces
        ]
        m.add(patient)
        for x in (-0.35, width - 0.65):
            m.segment((x, 0.05, 0.16), (x, 0.05, 1.9), 0.018, "metal", 6)
            m.box(x - 0.22, x + 0.22, 0.02, 0.08, 1.25, 1.55, "darkmetal")
            m.box(x - 0.19, x + 0.19, 0.08, 0.09, 1.29, 1.51, "screen")
        whole = True
    elif kind == "fishing rod":
        length = max(width, depth)
        m.segment((0, -0.42, 0.045), (0, length - 0.5, 0.13), 0.006, "darkmetal", 6)
        m.segment((0, -0.42, 0.045), (0, -0.18, 0.055), 0.014, "wood", 6)
        m.frustum(0.02, -0.12, 0.01, 0.035, 0.035, 0.06, "metal", 10)
        if width > depth:
            m = m.transformed(-90)
        whole = True
    elif kind in ("pegboard", "wire rack", "weapon rack"):
        m.box(-0.45, 0.45, -0.18, 0.18, 0, 0.1, body)
        if kind == "pegboard":
            m.box(-0.43, 0.43, -0.05, 0, 0.1, 1.55, body)
        for x in (-0.44, 0.44):
            m.segment((x, -0.08, 0.1), (x, -0.02, 1.63), 0.025, frame, 6)
        for z in (0.3, 0.65, 1.0, 1.35, 1.63):
            m.segment((-0.44, 0, z), (0.44, 0, z), 0.012, frame, 6)
        if kind == "wire rack":
            for i in range(10):
                x = -0.40 + i * 0.09
                m.segment((x, 0, 0.12), (x, 0, 1.5), 0.005, frame, 5)
        if kind == "weapon rack":
            for x in (-0.28, 0, 0.28):
                m.segment((x, 0, 0.15), (x, 0, 1.6), 0.012, "metal", 6)
    elif kind == "beam":
        for x in (-0.25, 0.20):
            m.box(x, x + 0.05, -0.2, 0.2, 0, 1.65, body)
        m.box(-0.20, 0.20, -0.025, 0.025, 0, 1.65, body)
    elif kind == "cage":
        m.box(-0.4, width - 0.6, -0.4, depth - 0.6, 0, 0.06, body)
        for z in (0.07, 1.5):
            for x in (-0.4, width - 0.6):
                m.segment((x, -0.4, z), (x, depth - 0.6, z), 0.015, body, 6)
            for y in (-0.4, depth - 0.6):
                m.segment((-0.4, y, z), (width - 0.6, y, z), 0.015, body, 6)
        for i in range(width * 6):
            x = -0.4 + i * (width - 0.2) / (width * 6 - 1)
            for y in (-0.4, depth - 0.6):
                m.segment((x, y, 0.06), (x, y, 1.5), 0.008, body, 5)
        for i in range(depth * 6):
            y = -0.4 + i * (depth - 0.2) / (depth * 6 - 1)
            for x in (-0.4, width - 0.6):
                m.segment((x, y, 0.06), (x, y, 1.5), 0.008, body, 5)
        whole = True
    elif kind == "solar panel":
        ps = [
            (-0.44, -0.33, 0.80),
            (0.44, -0.33, 0.80),
            (0.44, 0.36, 0.30),
            (-0.44, 0.36, 0.30),
        ]
        m.face(ps, body)
        m.face(ps[::-1], frame)
        for x in (-0.42, 0.42):
            m.segment((x, -0.32, 0), (x, -0.32, 0.8), 0.015, frame, 6)
    elif kind == "oxygen":
        count = 2 if custom.endswith("2") or custom.endswith("1") else 1
        for i in range(count):
            x = (i - (count - 1) / 2) * 0.24
            m.frustum(x, 0, 0, 0.1, 0.1, 1.15, "green", 12)
            m.ellipsoid(x, 0, 1.15, 0.1, 0.1, 0.1, "green", 10, 4)
            m.segment((x, 0, 1.22), (x, 0, 1.34), 0.025, "metal", 8)
            m.torus(x, 0, 1.34, 0.04, 0.008, "black", 10, 4)
    elif kind == "shower":
        m.segment((0, -0.40, 0.1), (0, -0.40, 1.95), 0.015, "metal", 8)
        m.segment((0, -0.40, 1.95), (0, 0.10, 1.95), 0.015, "metal", 8)
        m.frustum(0, 0.1, 1.91, 0.14, 0.14, 0.03, "metal", 12)
        m.segment((-0.12, -0.40, 0.85), (0.12, -0.40, 0.85), 0.02, "metal", 8)
    elif kind == "urinal":
        m.box(-0.18, 0.18, -0.30, -0.16, 0.15, 0.95, "white")
        m.ellipsoid(0, -0.08, 0.32, 0.20, 0.19, 0.18, "white", 12, 4)
        m.segment((0, -0.26, 0.95), (0, -0.26, 1.20), 0.014, "metal", 8)
    elif kind == "water dispenser":
        m.box(-0.20, 0.20, -0.18, 0.18, 0, 0.83, "white")
        m.frustum(0, 0, 0.83, 0.15, 0.15, 0.39, "lightblue", 12)
        m.ellipsoid(0, 0, 1.22, 0.15, 0.15, 0.06, "lightblue", 12, 3)
    elif kind == "coat stand":
        m.frustum(0, 0, 0, 0.23, 0.23, 0.04, "wood", 12)
        m.segment((0, 0, 0.04), (0, 0, 1.6), 0.03, "wood", 8)
        for i in range(6):
            a = i * math.tau / 6
            m.segment(
                (0, 0, 1.35),
                (0.24 * math.cos(a), 0.24 * math.sin(a), 1.5),
                0.015,
                "wood",
                6,
            )
    elif kind == "clock":
        m.box(-0.25, 0.25, -0.18, 0.18, 0, 1.72, body)
        m.box(-0.29, 0.29, -0.21, 0.21, 1.72, 1.8, body)
        m.segment((0, 0.18, 1.42), (0, 0.20, 1.42), 0.15, "gold", 16)
        m.segment((0, 0.20, 1.42), (0.07, 0.21, 1.46), 0.005, "black", 5)
    elif kind in ("camera", "speaker", "searchlight"):
        top = 0.9 if kind == "camera" else 1.3
        if kind != "speaker" or group == "DJ":
            for x, y in ((-0.25, -0.2), (0.25, -0.2), (0, 0.28)):
                m.segment((x, y, 0), (0, 0, top), 0.014, "darkmetal", 6)
        if kind == "camera":
            m.box(-0.09, 0.09, -0.15, 0.15, top, top + 0.17, body)
            m.segment((0, 0.15, top + 0.07), (0, 0.25, top + 0.07), 0.05, "black", 10)
        elif kind == "speaker":
            z = top if group == "DJ" else 0
            m.box(-0.20, 0.20, -0.16, 0.16, z, z + 0.50, body)
            for zz in (z + 0.15, z + 0.38):
                m.segment((0, 0.16, zz), (0, 0.18, zz), 0.11, "black", 12)
        else:
            m.segment((0, -0.2, top), (0, 0.16, top), 0.15, body, 12)
            m.segment((0, 0.16, top), (0, 0.18, top), 0.14, "white", 12)
    elif kind == "dj deck":
        m.box(-0.44, 0.44, -0.28, 0.28, 0.8, 0.89, body)
        m.box(-0.1, 0.1, -0.12, 0.12, 0, 0.8, frame)
        for x in (-0.22, 0.22):
            m.frustum(x, 0, 0.89, 0.15, 0.15, 0.018, "darkmetal", 12)
    elif kind in ("monitor", "air conditioner"):
        low, high = (0, 1.0) if kind == "air conditioner" else (0.8, 1.25)
        m.box(-0.35, 0.35, -0.16, 0.10, low, high, body)
        m.box(
            -0.30,
            0.30,
            0.10,
            0.12,
            low + 0.05,
            high - 0.05,
            "black" if kind == "monitor" else frame,
        )
        if kind == "air conditioner":
            m.segment((0.30, -0.1, 0.3), (0.30, -0.1, 1.4), 0.02, "white", 8)
    elif kind == "cart":
        for z in (0.15, 0.75):
            m.box(-0.35, 0.35, -0.28, 0.28, z, z + 0.04, body)
        for x in (-0.35, 0.35):
            for y in (-0.28, 0.28):
                m.segment((x, y, 0.08), (x, y, 0.82), 0.015, frame, 6)
                m.ellipsoid(x, y, 0.05, 0.04, 0.04, 0.05, "black", 6, 3)
        m.box(-0.25, 0.25, -0.2, 0.2, 0.2, 0.50, "tan")
    elif kind == "pipes":
        for x in (-0.35, width - 0.65):
            m.segment((x, 0, 0.05), (x, 0, 1.7), 0.035, body, 8)
            m.segment((x, 0, 1.7), (x, 0.3, 1.7), 0.035, body, 8)
        m.segment((-0.35, 0, 1.4), (width - 0.65, 0, 1.4), 0.035, body, 8)
        m.torus((width - 1) / 2, 0.04, 0.8, 0.15, 0.015, "rust", 12, 4)
        whole = True
    elif kind == "bucket":
        rings = []
        for radius, z in ((0.22, 0), (0.27, 0.38), (0.24, 0.38), (0.19, 0.025)):
            rings.append(
                [
                    (
                        radius * math.cos(i * math.tau / 12),
                        radius * math.sin(i * math.tau / 12),
                        z,
                    )
                    for i in range(12)
                ]
            )
        for a, b in zip(rings, rings[1:]):
            for i in range(12):
                m.face([a[i], a[(i + 1) % 12], b[(i + 1) % 12], b[i]], body)
        m.face(rings[0][::-1], body)
        m.face(rings[-1], frame)
        for i in range(8):
            a = i * math.pi / 8
            b = (i + 1) * math.pi / 8
            m.segment(
                (0.25 * math.cos(a), 0, 0.38 + 0.22 * math.sin(a)),
                (0.25 * math.cos(b), 0, 0.38 + 0.22 * math.sin(b)),
                0.007,
                "metal",
                5,
            )
    elif kind == "bin" and custom != "IndoorBin":
        m.box(-0.28, 0.28, -0.25, 0.25, 0, 0.65, body)
        m.box(-0.30, 0.30, -0.27, 0.27, 0.65, 0.70, frame)
        for x in (-0.26, 0.26):
            m.ellipsoid(x, -0.18, 0.07, 0.06, 0.06, 0.07, "black", 8, 3)
    elif kind in ("oil drum", "bucket", "bin"):
        m.frustum(0, 0, 0, 0.24, 0.27, 0.72 if kind != "bucket" else 0.38, body, 12)
        if kind == "bin":
            m.frustum(0, 0, 0.72, 0.29, 0.29, 0.035, frame, 12)
    elif kind == "pump":
        m.box(-0.25, 0.25, -0.20, 0.20, 0, 1.35, body)
        m.box(-0.31, 0.31, -0.24, 0.24, 1.35, 1.46, body)
        m.box(-0.20, 0.20, 0.20, 0.22, 0.9, 1.2, "black")
        m.segment((0.26, 0, 1.2), (0.36, 0.1, 0.3), 0.012, "black", 6)
        m.segment((0.36, 0.1, 0.3), (0.30, 0.1, 0.85), 0.012, "black", 6)
    elif kind in ("open chest", "crates"):
        m.box(-0.36, 0.36, -0.28, 0.28, 0, 0.04, "wood")
        for x in (-0.36, 0.32):
            m.box(x, x + 0.04, -0.28, 0.28, 0.04, 0.48, body)
        for y in (-0.28, 0.24):
            m.box(-0.36, 0.36, y, y + 0.04, 0.04, 0.48, body)
        if kind == "open chest":
            ps = [
                (-0.36, -0.28, 0.48),
                (0.36, -0.28, 0.48),
                (0.36, -0.48, 0.98),
                (-0.36, -0.48, 0.98),
            ]
            m.face(ps, body)
            m.face(ps[::-1], body)
        elif custom.endswith(("3", "4")):
            m.box(-0.30, 0.30, -0.24, 0.24, 0.48, 0.81, body)
    elif kind in ("screen", "easel", "standing sign", "wall display"):
        if kind == "wall display":
            return planar(name, props, values), "mounted award display"
        fixed = 0
        m = planar(name, props, values, fixed)
        if kind == "standing sign":
            for x in (-0.30, 0.30):
                m.segment((x, 0, 0), (x, 0, 1.45), 0.025, frame, 6)
        else:
            for x in (-0.33, 0.33):
                m.segment((x, 0, 0), (x, 0, 1.65), 0.017, frame, 6)
                m.segment((x, -0.25, 0.03), (x, 0.25, 0.03), 0.017, frame, 6)
    elif kind == "tires":
        count = (
            int(custom[-1])
            if group == "Stack" and custom[-1].isdigit()
            else 2 if custom in ("Tire5", "Tire7", "Tire8") else 1
        )
        for i in range(min(count, 4)):
            m.torus(0, 0, 0.12 + i * 0.22, 0.23, 0.085, "black", 16, 6)
    elif kind in ("tire machine", "generator"):
        if kind == "generator":
            from common_props import make as common

            return common(
                owner, name, dict(props, CustomName="Generator"), values, image, solid
            )
        m.box(-0.34, 0.34, -0.30, 0.30, 0, 0.69, body)
        m.frustum(0, 0, 0.69, 0.26, 0.26, 0.025, "metal", 12)
        if kind == "tire machine":
            m.box(0.20, 0.3, -0.25, -0.15, 0.7, 1.15, frame)
    elif kind in ("drum", "kick drum", "cymbal"):
        if kind == "cymbal":
            for x, y in ((-0.25, -0.16), (0.25, -0.16), (0, 0.25)):
                m.segment((x, y, 0), (0, 0, 0.4), 0.009, "metal", 6)
            m.segment((0, 0, 0.3), (0, 0, 0.9), 0.01, "metal", 6)
            m.frustum(0, 0, 0.9, 0.27, 0.03, 0.045, "gold", 16)
        else:
            m.frustum(0, 0, 0.38, 0.25, 0.25, 0.33, "black", 16)
            m.frustum(0, 0, 0.71, 0.25, 0.25, 0.015, "white", 16)
            if kind == "kick drum":
                m.faces = [
                    ([(x, z - 0.53, -y + 0.30) for x, y, z in ps], mat, uv)
                    for ps, mat, uv in m.faces
                ]
                for x in (-0.15, 0.15):
                    m.frustum(x, 0, 0.59, 0.11, 0.11, 0.16, "black", 12)
                    m.frustum(x, 0, 0.75, 0.11, 0.11, 0.01, "white", 12)
            else:
                for x, y in ((-0.20, -0.15), (0.20, -0.15), (0, 0.22)):
                    m.segment((x, y, 0), (x, y, 0.4), 0.012, "metal", 6)
    elif kind == "balloons":
        for i in range(7):
            a = i * math.tau / 7
            x = 0.28 * math.cos(a)
            y = 0.28 * math.sin(a)
            z = 1.1 + (i % 3) * 0.14
            m.segment((0, 0, 0), (x, y, z), 0.002, "white", 4)
            m.ellipsoid(
                x,
                y,
                z + 0.1,
                0.10,
                0.1,
                0.14,
                ("red", "blue", "yellow", "green")[i % 4],
                10,
                4,
            )
        return (
            m.transformed(
                {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
            ),
            "solid coloured balloons and strings",
        )
    elif kind in ("cement bags", "boards"):
        for layer in range(3):
            for i in range(3):
                y = -0.28 + i * 0.28
                z = 0.04 + layer * 0.1
                if kind == "cement bags":
                    m.ellipsoid(0, y, z + 0.04, 0.32, 0.13, 0.055, body, 8, 3)
                else:
                    m.box(-0.44, 0.44, y - 0.12, y + 0.12, z, z + 0.06, body)
    elif kind == "cable spool":
        for z in (0.04, 0.61):
            m.frustum(0, 0, z, 0.38, 0.38, 0.045, body, 16)
        m.frustum(0, 0, 0.08, 0.16, 0.16, 0.53, body, 12)
    elif kind == "concrete pipe":
        rings = []
        for radius, z in ((0.31, 0), (0.31, 0.7), (0.24, 0.7), (0.24, 0)):
            rings.append(
                [
                    (
                        radius * math.cos(i * math.tau / 16),
                        radius * math.sin(i * math.tau / 16),
                        z,
                    )
                    for i in range(16)
                ]
            )
        for a, b in zip(rings, rings[1:] + rings[:1]):
            for i in range(16):
                m.face([a[i], a[(i + 1) % 16], b[(i + 1) % 16], b[i]], body)
        if custom == "Casing":
            m.faces = [
                ([(x, z - 0.35, -y + 0.32) for x, y, z in ps], mat, uv)
                for ps, mat, uv in m.faces
            ]
    elif kind == "tabletop":
        if "book" in label:
            for i in range(3):
                m.box(-0.17, 0.17, -0.13, 0.13, i * 0.04, (i + 1) * 0.04, body)
        m.frustum(0.17, 0.12, 0, 0.12, 0.12, 0.018, "white", 16)
        m.frustum(0.17, 0.12, 0.018, 0.055, 0.06, 0.10, "white", 10)
        m.torus(0.24, 0.12, 0.07, 0.035, 0.008, "white", 10, 4)
    elif kind == "light":
        if "pendant" in label:
            m.segment((0, 0, 1.1), (0, 0, 2.1), 0.01, "gold", 6)
            for i in range(6):
                a = i * math.tau / 6
                x = 0.30 * math.cos(a)
                y = 0.30 * math.sin(a)
                m.segment((0, 0, 1.3), (x, y, 1.1), 0.012, "gold", 6)
                m.frustum(x, y, 1.1, 0.065, 0.09, 0.1, "white", 10)
        else:
            m.segment((0, -0.47, 1.1), (0, -0.18, 1.1), 0.018, body, 6)
            m.ellipsoid(0, -0.18, 1.25, 0.13, 0.13, 0.15, "white", 10, 4)
    elif kind == "wall trophy":
        m.box(-0.20, 0.20, -0.48, -0.43, 0.95, 1.45, "wood")
        m.ellipsoid(0, -0.25, 1.22, 0.13, 0.25, 0.18, body, 10, 4)
        for sign in (-1, 1):
            m.segment(
                (sign * 0.09, -0.3, 1.35), (sign * 0.25, -0.25, 1.65), 0.025, body, 6
            )
            m.segment(
                (sign * 0.25, -0.25, 1.65), (sign * 0.32, -0.15, 1.72), 0.012, body, 5
            )
    elif kind in ("barrier", "timber barrier"):
        long = max(width, depth)
        for i in range(long + 1):
            x = -0.4 + i * 0.8
            for sign in (-1, 1):
                m.segment(
                    (x, sign * 0.30, 0),
                    (x, -sign * 0.18, 1.0),
                    0.03,
                    "wood" if "wooden" in label or kind == "timber barrier" else body,
                    6,
                )
        for z in (0.35, 0.72):
            m.segment((-0.4, 0, z), (long - 0.5, 0, z), 0.04, body, 6)
        if depth > width:
            m = m.transformed(90)
        whole = True
    elif kind in ("trash bag", "rocks", "sundries"):
        for x, y, r in ((-0.15, -0.12, 0.22), (0.17, 0.12, 0.18), (0, 0.08, 0.24)):
            m.ellipsoid(x, y, r * 0.65, r, r * 0.85, r * 0.65, body, 8, 3)
    elif kind == "body bag":
        long = max(width, depth)
        m.ellipsoid(0, (long - 1) / 2, 0.13, 0.31, long / 2 - 0.04, 0.13, body, 16, 5)
        if width > depth:
            m = m.transformed(-90)
        whole = True
    elif kind in ("ship", "model ship"):
        long = max(width, depth) if kind == "ship" else 0.8
        center = (long - 1) / 2 if kind == "ship" else 0
        a, b = center - long / 2, center + long / 2
        for sign in (-1, 1):
            ps = [
                (sign * 0.12, a, 0.08),
                (sign * 0.30, a + 0.25, 0.42),
                (sign * 0.30, b - 0.25, 0.42),
                (0, b, 0.22),
            ]
            m.face(ps, body)
            m.face(ps[::-1], body)
        m.box(-0.12, 0.12, a, b, 0.03, 0.10, body)
        if kind == "model ship":
            for y in (-0.2, 0.15):
                m.segment((0, y, 0.1), (0, y, 0.85), 0.007, "wood", 6)
                ps = [(0, y, 0.35), (0, y, 0.80), (0.27, y, 0.65), (0.27, y, 0.35)]
                m.face(ps, "white")
                m.face(ps[::-1], "white")
        if width > depth:
            m = m.transformed(-90)
        whole = kind == "ship"
    elif kind == "campfire":
        for i in range(3):
            a = i * math.tau / 3
            m.segment(
                (0.35 * math.cos(a), 0.35 * math.sin(a), 0),
                (0, 0, 1.05),
                0.014,
                "rust",
                6,
            )
        m.frustum(0, 0, 0.25, 0.16, 0.21, 0.18, "darkmetal", 12)
    elif kind == "skip":
        m.box(-0.45, width - 0.55, -0.42, depth - 0.58, 0, 0.07, body)
        for x in (-0.45, width - 0.60):
            m.box(x, x + 0.05, -0.42, depth - 0.58, 0.07, 0.60, body)
        for y in (-0.42, depth - 0.63):
            m.box(-0.45, width - 0.55, y, y + 0.05, 0.07, 0.60, body)
        whole = True
    elif kind == "roofed well":
        m.frustum(0, 0, 0, 0.35, 0.35, 0.5, "stone", 16)
        for x in (-0.35, 0.35):
            m.segment((x, 0, 0), (x, 0, 1.15), 0.035, "wood", 6)
        for sign in (-1, 1):
            ps = [
                (-0.45, 0, 1.3),
                (0.45, 0, 1.3),
                (0.45, sign * 0.4, 1.05),
                (-0.45, sign * 0.4, 1.05),
            ]
            m.face(ps, "wood")
            m.face(ps[::-1], "wood")
    if whole:
        m = section(m, props)
    elif kind not in ("screen", "easel", "standing sign", "wall display"):
        m = m.transformed(
            {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        )
    return (
        project_front(m, name, values, image, solid),
        kind + " low-poly source profile",
    )
