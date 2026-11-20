"""Orthogonal Melos casework, seating, tables and oven parts."""

from math import cos, sin, tau
from statistics import median

from PIL import Image

from estate_tabletop.light_jukebox_m1t1 import project_front, rounded_prism
from havenfall_windows.geometry import store, tilespace
from mesh_clip import partition
from model_geometry import Mesh


OWNER = "melos_tiles_for_miles_pack"
ROTATE = {"S": 0, "E": -90, "N": 180, "W": 90}


def stove(mesh, m):
    rounded_prism(mesh, -0.412, 0.412, -0.408, 0.408, 0.041, 0.817, 0.027, m["green"])
    for x in (-0.315, 0.315):
        for y in (-0.307, 0.307):
            mesh.box(x - 0.043, x + 0.044, y - 0.049, y + 0.047, 0, 0.067, m["dark"])
    mesh.box(-0.430, 0.427, -0.420, 0.423, 0.804, 0.873, m["steel"])
    mesh.box(-0.416, 0.417, -0.416, -0.330, 0.863, 1.024, m["green"])
    for x in (-0.26, -0.087, 0.083, 0.253):
        mesh.segment((x, -0.336, 0.950), (x, -0.309, 0.950), 0.031, m["dial"], 8)
    for x in (-0.205, 0.205):
        for y in (-0.214, 0.181):
            mesh.frustum(x, y, 0.869, 0.125, 0.120, 0.019, m["dark"], 10)
            mesh.frustum(x, y, 0.886, 0.081, 0.076, 0.010, m["steel"], 9)
            for span in (-0.078, 0.068):
                mesh.box(
                    x - 0.108,
                    x + 0.106,
                    y + span,
                    y + span + 0.019,
                    0.883,
                    0.906,
                    m["dark"],
                )
    mesh.box(-0.385, 0.386, 0.397, 0.446, 0.579, 0.801, m["steel"])
    mesh.box(-0.369, 0.373, 0.403, 0.475, 0.116, 0.585, m["dark"])
    mesh.box(-0.293, 0.293, 0.469, 0.482, 0.237, 0.516, m["glass"])
    for x in (-0.267, 0.267):
        mesh.box(x - 0.024, x + 0.025, 0.468, 0.518, 0.530, 0.566, m["steel"])
    mesh.box(-0.283, 0.286, 0.510, 0.539, 0.535, 0.562, m["steel"])
    mesh.box(-0.329, 0.334, 0.400, 0.451, 0.061, 0.122, m["green"])
    return "Dark-green range with four burners, raised knobs, oven door glass and a projecting pull."


def prism(mesh, outline, floor, top, key):
    low = [(x, y, floor) for x, y in outline]
    high = [(x, y, top) for x, y in outline]
    mesh.face([low[0], *reversed(low[1:])], key)
    mesh.face(high, key)
    for i in range(len(low)):
        j = (i + 1) % len(low)
        mesh.face([low[i], low[j], high[j], high[i]], key)


def counter(mesh, group, m):
    if "Hanger" in group:
        mesh.box(-0.428, 0.433, -0.5, 0.171, 1.292, 1.737, m["olive"])
        mesh.box(-0.412, -0.013, 0.164, 0.193, 1.313, 1.720, m["wood"])
        mesh.box(0.005, 0.411, 0.167, 0.195, 1.312, 1.718, m["wood"])
        for x in (-0.071, 0.062):
            mesh.segment((x, 0.190, 1.408), (x, 0.212, 1.408), 0.019, m["dial"], 7)
        return "Wall-seated olive cabinet with two finite door panels."
    if "Corner" in group:
        profile = [
            (-0.454, -0.446),
            (0.451, -0.446),
            (0.451, -0.031),
            (-0.032, -0.031),
            (-0.032, 0.443),
            (-0.454, 0.443),
        ]
        prism(mesh, profile, 0, 0.819, m["olive"])
        top = [
            (-0.471, -0.463),
            (0.469, -0.463),
            (0.469, -0.015),
            (-0.017, -0.015),
            (-0.017, 0.462),
            (-0.471, 0.462),
        ]
        prism(mesh, top, 0.814, 0.897, m["stone"])
        return "Olive corner cabinet with a reentrant L-shaped stone countertop."
    mesh.box(-0.418, 0.414, -0.427, 0.407, 0, 0.853, m["olive"])
    mesh.box(-0.445, 0.445, -0.450, 0.440, 0.840, 0.906, m["stone"])
    for x0, x1 in ((-0.386, -0.012), (0.008, 0.375)):
        mesh.box(x0, x1, 0.399, 0.422, 0.097, 0.808, m["wood"])
    for x in (-0.065, 0.061):
        mesh.segment((x, 0.417, 0.468), (x, 0.444, 0.468), 0.021, m["dial"], 7)
    return "Olive base cabinet with a thick stone worktop and fitted front panel."


def chair(mesh, m):
    for x in (-0.214, 0.211):
        for y in (-0.221, 0.225):
            back = y < 0
            mesh.box(
                x - 0.032,
                x + 0.032,
                y - 0.028,
                y + 0.029,
                0,
                1.225 if back else 0.502,
                m["wood"],
            )
    mesh.box(-0.246, 0.248, -0.248, 0.249, 0.409, 0.548, m["wood"])
    rounded_prism(mesh, -0.228, 0.229, -0.235, 0.232, 0.534, 0.606, 0.037, m["cushion"])
    mesh.box(-0.234, 0.236, -0.256, -0.201, 1.172, 1.275, m["wood"])
    mesh.box(-0.221, 0.225, -0.257, -0.202, 0.663, 0.720, m["wood"])
    ring = [
        (0.144 * cos(tau * i / 12), -0.229, 0.940 + 0.192 * sin(tau * i / 12))
        for i in range(12)
    ]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        mesh.segment(a, b, 0.023, m["wood"], 6)
    for x in (-0.143, 0.143):
        mesh.segment((x * 1.45, -0.228, 1.19), (x, -0.229, 1.004), 0.021, m["wood"], 6)
        mesh.segment((x * 1.44, -0.227, 0.697), (x, -0.230, 0.876), 0.020, m["wood"], 6)
    for x in (-0.217, 0.217):
        mesh.box(x - 0.017, x + 0.018, -0.215, 0.223, 0.194, 0.228, m["wood"])
    return "Mahogany chair with a padded green seat and an open ornamental back."


def upholstery(mesh, group, m):
    if "Futon" in group:
        for x in (-0.335, 0.335):
            for y in (-0.311, 0.314):
                mesh.box(
                    x - 0.046, x + 0.048, y - 0.048, y + 0.044, 0, 0.139, m["wood"]
                )
        rounded_prism(
            mesh, -0.422, 0.421, -0.409, 0.419, 0.120, 0.343, 0.050, m["dark"]
        )
        rounded_prism(
            mesh, -0.418, 0.417, -0.399, 0.411, 0.334, 0.482, 0.078, m["leather"]
        )
        rounded_prism(
            mesh, -0.400, 0.397, -0.384, 0.394, 0.472, 0.520, 0.081, m["cushion"]
        )
        return "Folded black leather futon with separate padded layers, wood base and four low feet."
    rounded_prism(mesh, -0.448, 1.447, -0.359, 0.396, 0.038, 0.366, 0.040, m["leather"])
    mesh.box(-0.435, 1.433, -0.347, 0.371, 0, 0.096, m["dark"])
    rounded_prism(
        mesh, -0.429, 1.426, -0.365, -0.174, 0.306, 0.789, 0.052, m["leather"]
    )
    for x in (-0.369, 1.364):
        rounded_prism(
            mesh, x - 0.064, x + 0.063, -0.301, 0.384, 0.307, 0.620, 0.034, m["leather"]
        )
        mesh.segment((x, -0.268, 0.584), (x, 0.345, 0.584), 0.073, m["cushion"], 10)
    for x in (-0.289, 0.245, 0.780):
        rounded_prism(
            mesh, x, x + 0.510, -0.207, 0.371, 0.345, 0.526, 0.031, m["cushion"]
        )
        left = [
            (
                x + 0.003,
                -0.229 + 0.159 * cos(tau * i / 12),
                0.761 + 0.226 * sin(tau * i / 12),
            )
            for i in range(12)
        ]
        right = [(x + 0.503, yy, zz) for _, yy, zz in left]
        mesh.face(left[::-1], m["cushion"])
        mesh.face(right, m["cushion"])
        for i in range(len(left)):
            j = (i + 1) % len(left)
            mesh.face([left[i], left[j], right[j], right[i]], m["cushion"])
    return "Two-cell Bordeaux leather couch with separate padded arms, cushion seams and a continuous base."


def dresser(mesh, m):
    for x in (-0.343, 1.334):
        for y in (-0.322, 0.296):
            mesh.box(x - 0.047, x + 0.046, y - 0.045, y + 0.046, 0, 0.179, m["wood"])
    mesh.box(-0.412, 1.407, -0.401, 0.377, 0.146, 0.825, m["wood"])
    mesh.box(-0.437, 1.433, -0.425, 0.410, 0.812, 0.884, m["top"])
    for x in (-0.386, 0.036):
        mesh.box(x, x + 0.400, 0.366, 0.412, 0.182, 0.795, m["red"])
    for x in (-0.041, 0.100):
        mesh.segment((x, 0.406, 0.488), (x, 0.438, 0.488), 0.027, m["dial"], 8)
    for row in range(4):
        z = 0.193 + 0.151 * row
        mesh.box(0.464, 1.371, 0.366, 0.409, z, z + 0.132, m["top"])
        mesh.box(0.714, 1.127, 0.406, 0.419, z + 0.087, z + 0.105, m["wood"])
    return "Two-cell red dresser with a separate timber top, fitted doors and grounded legs."


def shelf(mesh, props, m):
    wall = props.get("MoveType") == "WallObject"
    if wall:
        mesh.box(-0.349, 0.350, -0.5, -0.153, 1.485, 1.550, m["top"])
        for x in (-0.258, 0.256):
            mesh.box(x - 0.032, x + 0.033, -0.499, -0.292, 1.457, 1.520, m["wood"])
        return "Shallow wall-mounted Curry shelf plank with two supporting cleats."
    low, high = 0, 1.566
    rear, front = -0.352, 0.240
    mesh.box(-0.343, 0.342, rear, rear + 0.052, low, high, m["wood"])
    for x in (-0.349, 0.308):
        mesh.box(
            x, x + 0.042, rear + 0.009, front, low + 0.003, high - 0.003, m["wood"]
        )
    for i in range(5):
        z = low + 0.011 + (high - low - 0.047) * i / 4
        mesh.box(-0.315, 0.334, rear + 0.024, front + 0.016, z, z + 0.033, m["top"])
    return "Curry wood bookcase with open shelf bays, fitted back and separate horizontal shelves."


def round_table(mesh, m):
    mesh.frustum(0, 0, 0, 0.293, 0.276, 0.064, m["dark"], 16)
    mesh.frustum(0, 0, 0.054, 0.093, 0.061, 0.601, m["dark"], 12)
    mesh.frustum(0, 0, 0.622, 0.333, 0.433, 0.064, m["wood"], 16)
    mesh.frustum(0, 0, 0.674, 0.475, 0.466, 0.053, m["stone"], 22)
    return "Round diner table with a finite stone top, central steel pedestal and weighted circular base."


def beam(mesh, name, props, values, image, m):
    facing = props["Facing"]
    label = props["GroupName"]
    wall = -0.5 if facing in {"S", "E"} else 0.5
    side = facing in {"E", "W"}
    mode = "W" if side else "N"
    opaque = [
        (x + 0.5, y + 0.5)
        for x in range(image.width)
        for y in range(image.height)
        if image.getpixel((x, y))[3] >= 175
    ]
    points = [tilespace(p, mode, wall, values) for p in opaque]
    low, high = sorted((wall, wall + (0.061 if wall < 0 else -0.061)))
    horizontal = "Horizontal" in label
    middle = median(p[2] for p in points)
    start, end = (
        (middle - 0.063, middle + 0.062)
        if horizontal
        else (0, max(p[2] for p in points))
    )
    lateral = min(p[1 if side else 0] for p in points)
    limit = max(p[1 if side else 0] for p in points)
    number = int(name.rsplit("_", 1)[1])
    if horizontal and number == 27:
        midpoint = (lateral + limit) / 2
        lateral, limit = midpoint - 0.073, midpoint + 0.073
    if horizontal and number == 26:
        midpoint = (lateral + limit) / 2
        lateral, limit = midpoint - 0.211, midpoint + 0.391
    if side:
        mesh.box(low, high, lateral, limit, start, end, m["wood"])
        if horizontal and number == 26:
            edge = lateral + 0.04
            mesh.box(
                0.021,
                0.452,
                edge - 0.054,
                edge + 0.058,
                start + 0.004,
                end - 0.002,
                m["wood"],
            )
    else:
        mesh.box(lateral, limit, low, high, start, end, m["wood"])
    return "Measured white wooden beam with an opaque weathered finish and a solid mounting face."


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER:
        return None
    label = props["CustomName"]
    facing = props.get("Facing", "S")
    finish_rgb = tuple(
        round(median(p[c] for p in image.getdata() if p[3] >= 168)) for c in range(3)
    )
    palette = {
        "green": (47, 94, 79),
        "steel": (150, 153, 143),
        "dark": (37, 34, 34),
        "dial": (154, 153, 139),
        "glass": (40, 45, 45),
        "olive": (104, 96, 74),
        "stone": (146, 143, 140),
        "top": (145, 102, 67),
        "wood": tuple(min(255, c + 14) for c in finish_rgb),
        "cushion": (98, 113, 69),
        "leather": (72, 41, 43),
        "red": (155, 64, 53),
    }
    if label == "Couch":
        palette["leather"] = (85, 42, 54)
        palette["cushion"] = (116, 63, 78)
    elif label == "Futon":
        palette["leather"] = (45, 44, 43)
        palette["cushion"] = (54, 52, 51)
    m = {
        k: store(images, "melos_interior_" + k, Image.new("RGBA", (1, 1), (*c, 255)))
        for k, c in palette.items()
    }
    mesh = Mesh()
    if label == "Oven":
        description = stove(mesh, m)
    elif label in {"Counter", "Cabinet"}:
        description = counter(mesh, props["GroupName"], m)
    elif label == "Chair":
        description = chair(mesh, m)
    elif label in {"Couch", "Futon"}:
        description = upholstery(mesh, label, m)
    elif label == "Dresser":
        description = dresser(mesh, m)
    elif label == "Shelve":
        description = shelf(mesh, props, m)
    elif label == "Round Table":
        description = round_table(mesh, m)
    else:
        description = beam(mesh, name, props, values, image, m)
    if "SpriteGridPos" in props:
        e_w = facing in {"E", "W"}
        mesh = mesh.transformed(
            ROTATE[facing], dx=1 if facing == "N" else 0, dy=1 if facing == "E" else 0
        )
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        grid = ((0, 0), (0, 1)) if e_w else ((0, 0), (1, 0))
        mesh = partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=grid))
    elif label != "Beam":
        mesh = mesh.transformed(ROTATE[facing])
    source = Image.new("RGBA", (128, 256), (*finish_rgb, 255))
    source.alpha_composite(image, (values[4], values[5]))
    print_key = store(images, "melos_interior_source", source)
    protected = {m["dark"], m["glass"], m["dial"]}
    if label in {"Counter", "Cabinet", "Shelve", "Dresser", "Couch", "Futon"}:
        protected.update(
            m[k] for k in ("stone", "wood", "top", "leather", "cushion", "red", "olive")
        )
    if label in {"Counter", "Cabinet", "Shelve", "Dresser"}:
        rng = [(r, g, b) for r, g, b, a in image.getdata() if a >= 170]
        if label == "Counter":
            stone = [px for px in rng if max(px) - min(px) < 21 and 54 < px[0] < 174]
            if stone:
                shade = tuple(round(median(px[c] for px in stone)) for c in range(3))
                material = Image.new("RGBA", (24, 24))
                material.putdata(
                    [
                        tuple(
                            max(0, min(255, c + ((i * 29 + (i // 24) * 13) % 13) - 6))
                            for c in shade
                        )
                        + (255,)
                        for i in range(576)
                    ]
                )
                colored = store(images, "melos_counter_stone", material)
                for i, (pts, key, uv) in enumerate(mesh.faces):
                    if key == m["stone"]:
                        mesh.faces[i] = (pts, colored, uv)
                protected.add(colored)
        else:
            grain = [px for px in rng if px[0] > px[2] + 19 and px[1] > px[2] + 8]
            if grain:
                shade = tuple(round(median(px[c] for px in grain)) for c in range(3))
                if label == "Dresser":
                    shade = (145, 96, 66)
                material = Image.new("RGBA", (24, 24))
                material.putdata(
                    [
                        tuple(
                            max(
                                0,
                                min(
                                    255,
                                    c
                                    + round(3 * sin(i % 24 * 0.41 + i // 24 * 0.17))
                                    + ((i * 23) % 7)
                                    - 3,
                                ),
                            )
                            for c in shade
                        )
                        + (255,)
                        for i in range(576)
                    ]
                )
                colored = store(images, "melos_cabinet_grain", material)
                for i, (pts, key, uv) in enumerate(mesh.faces):
                    if key in {m["wood"], m["top"]}:
                        mesh.faces[i] = (pts, colored, uv)
                protected.add(colored)
    mesh = project_front(mesh, print_key, protected)
    return mesh, description
