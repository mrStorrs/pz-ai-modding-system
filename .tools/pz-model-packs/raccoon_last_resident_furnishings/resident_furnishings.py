"""Open wooden display frames, painted scarecrow, and a finite rowboat."""

from math import cos, sin
from statistics import median

from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh

NAMES = {f"shisan_resident_{i}" for i in (*range(4, 12), *range(32, 38))}


def _palette(images, role, sources):
    timber = [
        p[:3]
        for source in sources
        for p in source.getdata()
        if p[3] > 195 and 53 < p[0] < 195 and p[0] > p[1] * 1.08 and p[1] > p[2] * 1.06
    ]
    wood = (
        tuple(round(median(channel)) for channel in zip(*timber))
        if timber
        else (99, 70, 40)
    )
    mats = {}
    for label, color in (
        ("plank", wood),
        ("edge", tuple(round(c * 0.74) for c in wood)),
        ("grain", tuple(min(255, round(c * 1.22)) for c in wood)),
        ("worn", tuple(min(255, round(c * 1.11)) for c in wood)),
        ("black", (48, 48, 40)),
        ("steel", (106, 110, 104)),
        ("iron", (68, 73, 65)),
        ("wrap", (83, 75, 59)),
        ("olive", (83, 88, 61)),
        ("shadow", (47, 54, 40)),
        ("mask", (149, 159, 148)),
        ("woodlight", (139, 114, 75)),
    ):
        key = role + "_resident_" + label
        image = Image.new("RGBA", (24, 24))
        image.putdata(
            [
                tuple(
                    max(
                        0,
                        min(
                            255,
                            round(
                                v
                                * (
                                    1
                                    + 0.069 * sin(y * 1.49 + x * 0.11)
                                    + 0.028 * cos(y * 3.1 - x * 0.23)
                                )
                            ),
                        ),
                    )
                    for v in color
                )
                + (255,)
                for y in range(image.height)
                for x in range(image.width)
            ]
        )
        mats[label] = key
        images[key] = image
    return mats


def _rod(mesh, a, b, r, key, sides=8):
    mesh.segment(a, b, r, key, sides=sides)


def _rack(mesh, m):
    mesh.box(-0.422, 1.427, -0.27, 0.26, 0, 0.099, m["edge"])
    mesh.box(-0.419, 1.419, -0.259, 0.253, 0.069, 0.136, m["plank"])
    for x in (-0.412, 0.48, 1.35):
        mesh.box(x, x + 0.074, -0.245, 0.236, 0.093, 1.21, m["plank"])
        mesh.box(x + 0.012, x + 0.064, 0.221, 0.249, 0.113, 1.18, m["grain"])
    mesh.box(-0.409, 1.418, -0.239, -0.171, 0.112, 1.214, m["edge"])
    for z in (0.213, 0.883, 1.114):
        for y in (-0.161, 0.132):
            mesh.box(
                -0.404, 1.415, y - 0.020, y + 0.022, z - 0.026, z + 0.027, m["worn"]
            )
    # Inert antique display forms are supported in individual slots.
    for i, x in enumerate((-0.304, -0.101, 0.107, 0.313, 0.595, 0.796, 1.006, 1.21)):
        y = -0.014 + 0.027 * (i % 2)
        z = 1.31 + 0.18 * (i % 3)
        _rod(
            mesh,
            (x, y, 0.125),
            (x, y, z + 0.265),
            0.019,
            m["iron"] if i % 2 else m["woodlight"],
            8,
        )
        mesh.box(x - 0.027, x + 0.027, y - 0.054, y + 0.083, 0.141, 0.235, m["edge"])
        mesh.box(
            x - 0.034, x + 0.034, y - 0.035, y + 0.035, z - 0.121, z + 0.032, m["wrap"]
        )
        if i in (0, 3, 6):
            for j in (-1, 0, 1):
                start = (x + 0.015 * j, y, z + 0.10)
                endpoint = (x + 0.060 * j, y + 0.014, z + 0.41)
                _rod(mesh, start, endpoint, 0.013, m["steel"], 7)
        else:
            mesh.ellipsoid(
                x, y, z + 0.19, 0.048, 0.018, 0.19, m["steel"], sides=12, rings=6
            )
            mesh.ellipsoid(
                x + 0.012,
                y + 0.012,
                z + 0.22,
                0.051,
                0.025,
                0.131,
                m["iron"],
                sides=10,
                rings=5,
            )
    for x in (-0.36, 1.39):
        for y in (-0.23, 0.20):
            mesh.frustum(x, y, 0, 0.038, 0.031, 0.068, m["edge"], 8)


def _coat_strip(mesh, profile, y, mat):
    bottom, middle, top = profile
    rows = []
    for x, z, width, offset in (bottom, middle, top):
        rows.append(
            [
                (x - width, y + offset - 0.021, z),
                (x + width, y + offset - 0.021, z),
                (x + width, y + offset + 0.021, z),
                (x - width, y + offset + 0.021, z),
            ]
        )
    mesh.face(rows[0][::-1], mat)
    for lo, hi in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([lo[i], lo[j], hi[j], hi[i]], mat)
    mesh.face(rows[-1], mat)


def _scarecrow(mesh, m):
    z = 1.43
    mesh.box(0.461, 0.539, -0.069, 0.069, 0, 0.202, m["edge"])
    _rod(mesh, (0.50, 0, 0.009), (0.50, 0, 1.84), 0.036, m["plank"], 10)
    _rod(mesh, (-0.335, -0.050, 1.317), (1.35, 0.029, 1.41), 0.029, m["edge"], 9)
    for i in range(7):
        x = 0.311 + i * 0.063
        drop = (0.66, 0.81, 0.63, 0.89, 0.73, 0.61, 0.61)[i]
        _coat_strip(
            mesh,
            (
                (x + (0.038 if i % 2 else -0.031), drop, 0.012, 0.074),
                (x, 0.99, 0.033, 0.039),
                (x, 1.47, 0.038, 0.003),
            ),
            0,
            m["olive"] if i % 3 else m["shadow"],
        )
    _rod(mesh, (0.50, -0.054, 1.31), (0.50, 0.005, 1.48), 0.063, m["shadow"], 8)
    mesh.ellipsoid(
        0.51, 0.009, 1.674, 0.125, 0.105, 0.153, m["mask"], sides=16, rings=8
    )
    mesh.ellipsoid(
        0.506, 0.079, 1.631, 0.106, 0.047, 0.087, m["mask"], sides=14, rings=7
    )
    for x in (0.468, 0.551):
        mesh.ellipsoid(
            x, 0.12, 1.674, 0.020, 0.014, 0.024, m["black"], sides=8, rings=4
        )
    _rod(mesh, (0.468, 0.121, 1.604), (0.55, 0.121, 1.601), 0.009, m["iron"], 7)
    for side in (-1, 1):
        x = 0.5 + side * 0.63
        for j in (-1, 1):
            _rod(
                mesh,
                (x, 0, z - 0.068),
                (x + side * 0.24, 0.065 * j, z - 0.032 + j * 0.047),
                0.017,
                m["woodlight"],
                7,
            )
        _coat_strip(
            mesh,
            (
                (x, 0.96, 0.016, 0.05),
                (x - 0.035, 1.17, 0.039, 0.037),
                (x, 1.39, 0.048, 0),
            ),
            0,
            m["shadow"],
        )


def _boat(mesh, m):
    # A shaped floor panel and long clinker boards leave the interior genuinely open.
    stations = (
        (-0.36, 0.32),
        (-0.13, 0.414),
        (0.46, 0.443),
        (1.18, 0.393),
        (1.81, 0.285),
        (2.22, 0.140),
        (2.37, 0.034),
    )
    footprint = list(reversed([(-w, y) for y, w in stations])) + [
        (w, y) for y, w in stations
    ]
    low = [(x * 0.78, y, 0.041) for x, y in footprint]
    high = [(x * 0.82, y, 0.090) for x, y in footprint]
    for i in range(len(high)):
        j = (i + 1) % len(high)
        mesh.face([(0.0, 0.88, 0.041), low[j], low[i]], m["edge"])
        mesh.face([(0.0, 0.88, 0.090), high[i], high[j]], m["plank"])
        mesh.face([low[i], low[j], high[j], high[i]], m["edge"])
    for sign in (-1, 1):
        for level in range(4):
            z = 0.057 + 0.073 * level
            r = 0.76 + 0.081 * level
            outer = [
                (sign * w * r, y, z + (0.022 if y > 1.6 else 0)) for y, w in stations
            ]
            inner = [(x - sign * 0.028, y, zz + 0.076) for x, y, zz in outer]
            topout = [(x + sign * 0.020, y, zz + 0.071) for x, y, zz in outer]
            lowin = [(x - sign * 0.030, y, zz + 0.002) for x, y, zz in outer]
            tone = m["grain"] if level == 3 else m["plank" if level % 2 else "worn"]
            frames = [
                [lo, oo, hh, ih] for lo, oo, hh, ih in zip(outer, lowin, inner, topout)
            ]
            if sign < 0:
                frames = [frame[::-1] for frame in frames]
            mesh.face(frames[0][::-1], tone)
            for first, second in zip(frames, frames[1:]):
                for i in range(4):
                    j = (i + 1) % 4
                    mesh.face([first[i], first[j], second[j], second[i]], tone)
            mesh.face(frames[-1], tone)
    mesh.box(-0.323, 0.323, -0.388, -0.318, 0.045, 0.398, m["edge"])
    mesh.box(-0.287, 0.287, -0.225, -0.087, 0.244, 0.295, m["plank"])
    for x in (-0.224, 0.224):
        mesh.box(x - 0.039, x + 0.042, -0.206, -0.112, 0.079, 0.252, m["edge"])
    for y, width in ((0.22, 0.775), (0.76, 0.752), (1.33, 0.602), (1.88, 0.367)):
        mesh.box(
            -width * 0.5, width * 0.5, y - 0.058, y + 0.059, 0.233, 0.287, m["grain"]
        )
        for side in (-1, 1):
            x = side * width * 0.395
            mesh.box(
                x - 0.036, x + 0.038, y - 0.034, y + 0.036, 0.071, 0.249, m["edge"]
            )
    for x in (-0.13, 0.129):
        mesh.box(x - 0.033, x + 0.033, -0.254, 1.65, 0, 0.065, m["edge"])
    mesh.box(-0.044, 0.044, 2.323, 2.392, 0.027, 0.400, m["edge"])
    # The dark stern fixture is a static housing, clamp and handle.
    mesh.box(-0.128, 0.128, -0.464, -0.309, 0.27, 0.430, m["iron"])
    mesh.box(-0.164, 0.164, -0.541, -0.294, 0.407, 0.507, m["black"])
    mesh.ellipsoid(0, -0.404, 0.502, 0.171, 0.137, 0.075, m["black"], sides=16, rings=7)
    _rod(mesh, (0.105, -0.432, 0.455), (0.260, -0.312, 0.483), 0.024, m["iron"], 8)
    _rod(mesh, (0.23, -0.331, 0.473), (0.293, -0.281, 0.493), 0.025, m["wrap"], 8)
    mesh.box(-0.045, 0.045, -0.447, -0.363, 0.119, 0.286, m["iron"])
    mesh.frustum(0, -0.408, 0.067, 0.055, 0.039, 0.089, m["black"], 10)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    if index >= 32:
        role, footprint, description = (
            "rowboat",
            3,
            "Open weathered wooden rowboat with curved hull boards, ribbed floor, supported seats and a static stern housing",
        )
        builder = _boat
    elif index >= 8:
        role, footprint, description = (
            "scarecrow",
            2,
            "Tattered cloth scarecrow on a planted timber stake and branch crossbar",
        )
        builder = _scarecrow
    else:
        role, footprint, description = (
            "display",
            2,
            "Grounded wooden display rack with open bays and generalized inert antiques",
        )
        builder = _rack
    mesh = Mesh()
    builder(mesh, _palette(images, role, [im for _, im in source_art.values()]))
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if role == "rowboat":
        cells = tuple((0, i) for i in range(footprint))
        if facing == "E":
            mesh = mesh.transformed(270)
            cells = tuple((i, 0) for i in range(footprint))
    else:
        cells = ((0, 0), (1, 0))
        if facing == "E":
            mesh = mesh.transformed(270, dy=1)
            cells = ((0, 0), (0, 1))
    return partition(
        mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells)
    ), description
