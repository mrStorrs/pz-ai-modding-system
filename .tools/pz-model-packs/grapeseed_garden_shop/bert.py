"""Mr Bert's waved hand, pointed cap, belted coat and ochre boots."""

import math
from model_geometry import Mesh
from source_fit import source_canvas
from .bear_paint import paint

# Closed ring profiles in tile units, from the foot to the top of each cast part.
# fmt: off
PARTS = (
    (5, ('boot', 'boot', 'trousers'), (
        (-0.21094, 0.05469, 0.00000, 0.08398, 0.09945),
        (-0.21094, 0.05469, 0.03827, 0.06906, 0.09945),
        (-0.22313, 0.02687, 0.06022, 0.06685, 0.08177),
        (-0.17000, 0.08000, 0.26944, 0.04751, 0.06298),
    )),
    (5, ('boot', 'boot', 'trousers'), (
        (-0.04414, 0.01289, 0.00000, 0.08398, 0.09945),
        (-0.03906, 0.00781, 0.03827, 0.07624, 0.09945),
        (-0.04344, -0.02781, 0.06022, 0.07459, 0.09669),
        (-0.03719, -0.05281, 0.21841, 0.05856, 0.07017),
    )),
    (6, ('coat', 'belt', 'coat', 'coat'), (
        (-0.07669, 0.03269, 0.16065, 0.14917, 0.11602),
        (-0.07669, 0.03269, 0.23719, 0.14365, 0.11050),
        (-0.08450, 0.04050, 0.28376, 0.15635, 0.13260),
        (-0.07187, 0.02187, 0.51541, 0.14365, 0.12155),
        (-0.06506, 0.01306, 0.54011, 0.00000, 0.00000),
    )),
    (7, ('head', 'head', 'head'), (
        (-0.05887, 0.03488, 0.50051, 0.07735, 0.08840),
        (-0.06669, 0.04269, 0.58982, 0.13260, 0.11050),
        (-0.06600, 0.03800, 0.67800, 0.11300, 0.10500),
        (-0.04917, 0.00317, 0.75300, 0.00000, 0.00000),
    )),
    (6, ('hat', 'hat'), (
        (-0.04917, 0.00317, 0.69055, 0.12320, 0.09724),
        (-0.05063, -0.01938, 0.93655, 0.06077, 0.05304),
        (-0.03800, -0.03800, 1.03297, 0.01271, 0.01326),
    )),
    (6, ('beard', 'beard', 'beard'), (
        (-0.03075, 0.15675, 0.38952, 0.00000, 0.00000),
        (-0.02094, 0.15094, 0.47408, 0.08840, 0.05525),
        (-0.00631, 0.13431, 0.57532, 0.11050, 0.06630),
        (0.00250, 0.12750, 0.63993, 0.07182, 0.04420),
    )),
    (4, ('skin', 'skin'), (
        (-0.01141, 0.12141, 0.60625, 0.00000, 0.00000),
        (0.00559, 0.13841, 0.67116, 0.05193, 0.05856),
        (-0.01350, 0.11150, 0.70979, 0.00000, 0.00000),
    )),
    (5, ('coat', 'coat', 'skin'), (
        (-0.13556, 0.06756, 0.43152, 0.00000, 0.00000),
        (-0.19811, 0.07611, 0.45604, 0.04862, 0.05967),
        (-0.21444, 0.08244, 0.59676, 0.04088, 0.04088),
        (-0.21352, 0.09352, 0.69096, 0.02928, 0.02597),
    )),
    (5, ('skin', 'coat', 'coat'), (
        (0.07014, -0.01814, 0.30190, 0.03315, 0.03315),
        (0.08558, -0.04958, 0.36745, 0.06630, 0.06630),
        (0.05369, -0.05569, 0.43295, 0.06630, 0.05525),
        (-0.02500, -0.02500, 0.49373, 0.00000, 0.00000),
    )),
    (4, ('skin', 'skin'), (
        (0.01214, -0.07614, 0.50970, 0.00000, 0.00000),
        (0.03095, -0.07295, 0.58247, 0.06077, 0.05856),
        (0.01214, -0.07614, 0.63791, 0.00000, 0.00000),
    )),
)
# fmt: on

SWATCHES = {
    "boot": (42, 217, 48, 221),
    "trousers": (56, 213, 61, 218),
    "coat": (65, 186, 70, 194),
    "belt": (56, 204, 62, 208),
    "skin": (67, 174, 71, 179),
    "beard": (49, 186, 55, 191),
    "hat": (56, 159, 62, 164),
    "eye": (50, 171, 52, 173),
}
SWATCHES["face"] = SWATCHES["skin"]
SWATCHES["head"] = SWATCHES["skin"]


def geometry(stock=False):
    parts = []
    for sides, finish, levels in PARTS:
        if stock and sides >= 6:
            sides -= 1
        mesh = Mesh()
        rows = []
        for x, y, z, rx, ry in levels:
            rows.append(
                [
                    (
                        x + rx * math.cos(i * math.tau / sides),
                        y + ry * math.sin(i * math.tau / sides),
                        z,
                    )
                    for i in range(sides)
                ]
            )
        if levels[0][3]:
            mesh.face(rows[0][::-1], finish[0])
        if levels[-1][3]:
            mesh.face(rows[-1], finish[-1])
        for lower, upper, coating in zip(rows, rows[1:], finish):
            for i in range(sides):
                j = (i + 1) % sides
                material = coating
                if coating == "head":
                    material = (
                        "face"
                        if math.sin((i + 0.5) * math.tau / sides) > 0.1
                        else "skin"
                    )
                if stock and coating == "head" and material == "skin":
                    material = "beard"
                mesh.face(
                    tuple(dict.fromkeys((lower[i], lower[j], upper[j], upper[i]))),
                    material,
                )
        parts.append(mesh)
    for x, y, z in ((-0.06436, 0.13096, 0.68421), (0.03247, 0.07153, 0.66121)):
        eye = Mesh()
        eye.ellipsoid(x, y, z, 0.021, 0.020, 0.021, "eye", 5, 2)
        parts.append(eye)
    return parts


def pigment(k, p):
    r, g, b, _ = p
    if k == "hat":
        return g > b * 1.8 and g > 45 and g >= r * 0.90
    if k == "eye":
        return max(p[:3]) < 80
    if k == "face":
        return True
    if k in ("skin", "head"):
        return r > g * 0.97 and g > b * 1.2
    if k == "coat":
        return g > r * 1.08 and g > b * 0.98
    if k == "beard":
        return min(p[:3]) > 69 and max(p[:3]) - min(p[:3]) < 46
    if k == "belt":
        return max(p[:3]) < 86
    return g > b * 1.19


def cast(name, mirrored, values, canvas, materials, stock=False, pigment_test=pigment):
    mesh = Mesh()
    ranges = []
    for part in geometry(stock):
        if mirrored:
            # The second original is reflected exactly about canvas column 56.5.
            part.faces = [
                (
                    [(y - 15 / 128, x + 15 / 128, z) for x, y, z in ps[::-1]],
                    key,
                    uv[::-1],
                )
                for ps, key, uv in part.faces
            ]
        first = len(mesh.faces)
        mesh.add(part)
        ranges.append(range(first, len(mesh.faces)))
    swatches = SWATCHES
    if mirrored:
        swatches = {
            k: (113 - x1, y0, 113 - x0, y1) for k, (x0, y0, x1, y1) in swatches.items()
        }
    mesh.smooth(set(swatches))
    # At the sleeve's pointed shoulder joint, opposite sides meet at a hard crease.
    for index, (points, material, _) in enumerate(mesh.faces):
        if material == "coat" and len(points) == 3:
            mesh.face_normals.pop(index, None)
    paint(
        mesh,
        ranges,
        values,
        canvas,
        materials,
        swatches,
        pigment_test,
        prefix=name,
    )
    return mesh


def make(name, values, image, materials):
    return (
        cast(name, name.endswith("_9"), values, source_canvas(values, image), materials),
        "Waving Mr Bert garden gnome with weathered green cap, white beard, belted coat and ochre boots",
    )
