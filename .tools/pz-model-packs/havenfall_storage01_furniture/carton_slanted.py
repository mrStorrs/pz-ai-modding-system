"""Refined hollow cardboard gun crate for HavenFall's four crate facings."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_gunbox02_"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
REAR_CAMERA = (-CAMERA[0], -CAMERA[1], CAMERA[2])
CARDBOARD = (151, 123, 87)
W = 0.7066
D = 0.5154
H = 0.5407
WALL = 0.018
FLOOR = 0.024
THICKNESS = 0.012
OPEN_W = 0.36
OPEN_D = 0.20
OPEN_CENTERS = {
    "HavenFall-Storage-01_0": (0.030, 0.140),
    "HavenFall-Storage-01_2": (-0.043, 0.130),
    "HavenFall-Storage-01_4": (-0.030, -0.140),
    "HavenFall-Storage-01_6": (0.043, -0.130),
}
CENTERS = {
    "HavenFall-Storage-01_0": (-0.1229, 0.0176),
    "HavenFall-Storage-01_2": (0.0145, -0.1229),
    "HavenFall-Storage-01_4": (0.1997, 0.0553),
    "HavenFall-Storage-01_6": (0.0855, 0.2134),
}
YAW = {"E": -90, "S": 0, "W": 90, "N": 180}
SOURCE_EXPOSURE = {
    "HavenFall-Storage-01_0": 1.23,
    "HavenFall-Storage-01_2": 1.215,
    "HavenFall-Storage-01_4": 1.23,
    "HavenFall-Storage-01_6": 1.215,
}
OPPOSITE = {
    "HavenFall-Storage-01_0": "HavenFall-Storage-01_4",
    "HavenFall-Storage-01_2": "HavenFall-Storage-01_6",
    "HavenFall-Storage-01_4": "HavenFall-Storage-01_0",
    "HavenFall-Storage-01_6": "HavenFall-Storage-01_2",
}
FLAPS = {
    "HavenFall-Storage-01_0": [
        [
            (0.1382, -0.5493, 0.2277),
            (0.1382, 0.1538, 0.2341),
            (0.1382, 0.3756, 0.5399),
            (0.1382, -0.3333, 0.543),
        ],
        [
            (-0.5799, 0.3732, 0.2601),
            (-0.0799, 0.3732, 0.2601),
            (0.1389, 0.3732, 0.5408),
            (-0.3611, 0.3732, 0.5408),
        ],
        [
            (-0.3664, -0.3351, 0.5429),
            (0.1336, -0.3351, 0.5429),
            (0.3524, -0.3351, 0.6449),
            (-0.1008, -0.3351, 0.6641),
        ],
    ],
    "HavenFall-Storage-01_2": [
        [
            (-0.37334, -0.4046, 0.5117),
            (-0.373167, 0.0956, 0.5118),
            (-0.373081, 0.3457, 0.6267),
            (-0.373253, -0.1545, 0.6266),
        ],
        [
            (0.334887, -0.6182, 0.2415),
            (0.335054, -0.1337, 0.2225),
            (0.335135, 0.1008, 0.5097),
            (0.334957, -0.415, 0.5159),
        ],
        [
            (0.33521, 0.3196, 0.3821),
            (0.335459, 1.0386, 0.9564),
            (0.335378, 0.8041, 1.0776),
            (0.335135, 0.1008, 0.5097),
        ],
    ],
    "HavenFall-Storage-01_4": [
        [
            (0.4608, -0.5127, 0.2277),
            (0.4608, 0.1904, 0.2341),
            (0.4608, 0.4122, 0.5399),
            (0.4608, -0.2967, 0.543),
        ],
        [
            (-0.2608, 0.4167, 0.2601),
            (0.2392, 0.4167, 0.2601),
            (0.458, 0.4167, 0.5408),
            (-0.042, 0.4167, 0.5408),
        ],
        [
            (-0.0278, -0.2985, 0.5429),
            (0.4722, -0.2985, 0.5429),
            (0.691, -0.2985, 0.6449),
            (0.2378, -0.2985, 0.6641),
        ],
    ],
    "HavenFall-Storage-01_6": [
        [
            (-0.30234, -0.0545, 0.5117),
            (-0.302167, 0.4457, 0.5118),
            (-0.302081, 0.6958, 0.6267),
            (-0.302253, 0.1956, 0.6266),
        ],
        [
            (0.408187, -0.2807, 0.2415),
            (0.408354, 0.2038, 0.2225),
            (0.408435, 0.4383, 0.5097),
            (0.408257, -0.0775, 0.5159),
        ],
        [
            (0.40391, 0.6536, 0.3821),
            (0.404159, 1.3726, 0.9564),
            (0.404078, 1.1381, 1.0776),
            (0.403835, 0.4348, 0.5097),
        ],
    ],
}


def flat_color(rgb):
    return Image.new("RGBA", (16, 16), tuple(rgb) + (255,))


def source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return (
        max(0.0, min(1.0, (u - 0.5) / 127)),
        max(0.0, min(1.0, (v - 0.5) / 255)),
    )


def add_face(mesh, points, material):
    mesh.face(points, material)


def hollow_body(open_center):
    mesh = Mesh()
    x0, x1 = -W / 2, W / 2
    y0, y1 = -D / 2, D / 2
    ix0, ix1 = open_center[0] - OPEN_W / 2, open_center[0] + OPEN_W / 2
    iy0, iy1 = open_center[1] - OPEN_D / 2, open_center[1] + OPEN_D / 2
    z0, z1 = 0.0, H
    zb = FLOOR

    add_face(
        mesh, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "cardboard"
    )
    add_face(
        mesh, [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], "cardboard"
    )
    add_face(
        mesh, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], "cardboard"
    )
    add_face(
        mesh, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], "cardboard"
    )
    add_face(
        mesh, [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], "cardboard"
    )

    add_face(
        mesh,
        [(ix0, iy0, zb), (ix0, iy0, z1), (ix1, iy0, z1), (ix1, iy0, zb)],
        "cardboard",
    )
    add_face(
        mesh,
        [(ix1, iy1, zb), (ix1, iy1, z1), (ix0, iy1, z1), (ix0, iy1, zb)],
        "cardboard",
    )
    add_face(
        mesh,
        [(ix0, iy1, zb), (ix0, iy1, z1), (ix0, iy0, z1), (ix0, iy0, zb)],
        "cardboard",
    )
    add_face(
        mesh,
        [(ix1, iy0, zb), (ix1, iy0, z1), (ix1, iy1, z1), (ix1, iy1, zb)],
        "cardboard",
    )
    add_face(
        mesh,
        [(ix0, iy0, zb), (ix1, iy0, zb), (ix1, iy1, zb), (ix0, iy1, zb)],
        "cardboard",
    )

    add_face(
        mesh, [(x0, y0, z1), (x1, y0, z1), (ix1, iy0, z1), (ix0, iy0, z1)], "cardboard"
    )
    add_face(
        mesh, [(x1, y1, z1), (x0, y1, z1), (ix0, iy1, z1), (ix1, iy1, z1)], "cardboard"
    )
    add_face(
        mesh, [(x0, y1, z1), (x0, y0, z1), (ix0, iy0, z1), (ix0, iy1, z1)], "cardboard"
    )
    add_face(
        mesh, [(x1, y0, z1), (x1, y1, z1), (ix1, iy1, z1), (ix1, iy0, z1)], "cardboard"
    )
    return mesh


def flap_prism(mesh, quad):
    a, b, c = quad[:3]
    ab = [b[k] - a[k] for k in range(3)]
    ac = [c[k] - a[k] for k in range(3)]
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(v * v for v in normal))
    normal = tuple(v / length for v in normal)
    front = [tuple(p[k] + normal[k] * THICKNESS / 2 for k in range(3)) for p in quad]
    back = [tuple(p[k] - normal[k] * THICKNESS / 2 for k in range(3)) for p in quad]
    add_face(mesh, front, "cardboard")
    add_face(mesh, list(reversed(back)), "cardboard")
    for i in range(4):
        j = (i + 1) % 4
        add_face(mesh, [front[i], back[i], back[j], front[j]], "cardboard")


def rotate_and_place(mesh, facing, center):
    angle = math.radians(YAW[facing])
    ca, sa = math.cos(angle), math.sin(angle)
    for i, (points, material, uv) in enumerate(mesh.faces):
        points = [
            (center[0] + x * ca - y * sa, center[1] + x * sa + y * ca, z)
            for x, y, z in points
        ]
        mesh.faces[i] = (points, material, uv)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in CENTERS:
        return None
    facing = {
        "HavenFall-Storage-01_0": "E",
        "HavenFall-Storage-01_2": "S",
        "HavenFall-Storage-01_4": "W",
        "HavenFall-Storage-01_6": "N",
    }[name]
    if (
        props.get("Facing") != facing
        or props.get("CustomName") != "Crate"
        or props.get("GroupName") != "ESHF_gunbox02"
    ):
        raise ValueError("HavenFall gunbox02 metadata changed")

    source_name = name
    opposite_name = OPPOSITE[name]
    keys = {}
    for source_id in (source_name, opposite_name):
        source_values, source_image = (
            (values, image) if source_id == name else source_art[source_id]
        )
        key = PREFIX + source_id.lower() + "_source"
        canvas = Image.new(
            "RGBA", (source_values[6], source_values[7]), CARDBOARD + (255,)
        )
        alpha = source_image.getchannel("A")
        adjusted = (
            source_image.convert("RGB")
            .point(
                lambda channel: min(255, round(channel * SOURCE_EXPOSURE[source_id]))
            )
            .convert("RGBA")
        )
        adjusted.putalpha(alpha)
        canvas.alpha_composite(adjusted, (source_values[4], source_values[5]))
        images.setdefault(key, canvas)
        keys[source_id] = key
    images.setdefault(PREFIX + "cardboard", flat_color(CARDBOARD))

    mesh = rotate_and_place(hollow_body(OPEN_CENTERS[name]), facing, CENTERS[name])
    if name in ("HavenFall-Storage-01_2", "HavenFall-Storage-01_6"):
        root_edge = FLAPS[name][0]
        wall_x = CENTERS[name][0] - W / 2
        flap_x = root_edge[0][0]
        mesh.box(
            flap_x - THICKNESS / 2,
            wall_x + 0.003,
            min(root_edge[0][1], root_edge[1][1]) - 0.004,
            max(root_edge[0][1], root_edge[1][1]) + 0.004,
            min(root_edge[0][2], root_edge[1][2]) - 0.007,
            max(root_edge[0][2], root_edge[1][2]) + 0.007,
            "cardboard",
        )
    for flap_index, quad in enumerate(FLAPS[name]):
        if name == "HavenFall-Storage-01_2" and flap_index == 2:
            quad = [(x + 0.0005, y, z) for x, y, z in quad]
        flap_prism(mesh, quad)
    for index, (points, material, uv) in enumerate(mesh.faces):
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(v * v for v in normal))
        source_dot = (
            sum(normal[j] * CAMERA[j] for j in range(3)) / length if length else 0
        )
        rear_dot = (
            sum(normal[j] * REAR_CAMERA[j] for j in range(3)) / length if length else 0
        )
        if source_dot > 0.12:
            mesh.faces[index] = (
                points,
                keys[source_name],
                [source_uv(p) for p in points],
            )
        elif rear_dot > 0.12:
            current_center = CENTERS[name]
            rear_center = CENTERS[opposite_name]
            q = [
                (
                    rear_center[0] - (p[0] - current_center[0]),
                    rear_center[1] - (p[1] - current_center[1]),
                    p[2],
                )
                for p in points
            ]
            mesh.faces[index] = (points, keys[opposite_name], [source_uv(p) for p in q])
        else:
            mesh.faces[index] = (points, PREFIX + "cardboard", uv)
    return (
        mesh,
        "Hollow open-top cardboard crate with three source-described finite closure panels and facing-specific source print",
    )
