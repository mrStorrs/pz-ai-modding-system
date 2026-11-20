"""Empty green HavenFall produce baskets with open lattice and physical nesting."""

from hashlib import sha256
import math
from statistics import median

from PIL import Image

from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

OWNER = "HavenFall"
PREFIX = "havenfall_green_baskets_"
AUDITED = {
    "HavenFall-Storage-01_34": (
        (311, 597, 95, 63, 23, 175, 128, 256),
        "f3e83991b50472ad4b35b8aba54af93591e051e6d1562edd93c1596f6990625f",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "50",
            "ContainerPosition": "Low",
            "CustomName": "GB01",
            "GroupName": "ESHF_Vegetable basket",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "Surface": "14",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_35": (
        (107, 507, 103, 60, 16, 181, 128, 256),
        "99d106e55c732735cbd214f110990384fe72fe239f4651cc305c5e3d1bcca4b8",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "50",
            "ContainerPosition": "Low",
            "CustomName": "GB02",
            "GroupName": "ESHF_Vegetable basket",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "Surface": "14",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_36": (
        (0, 350, 112, 95, 7, 144, 128, 256),
        "a3bc7e75d841acae1bef1c8caa09718a2eb69f230ff1e14581125b6e5399a047",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "50",
            "ContainerPosition": "Low",
            "CustomName": "GB03",
            "GroupName": "ESHF_Vegetable basket",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "Surface": "24",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_37": (
        (0, 738, 100, 99, 9, 142, 128, 256),
        "0cb260909ea6ef7e9717e12ac874337b80ae777751e5fa873a5f95bc3f903646",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "50",
            "ContainerPosition": "Low",
            "CustomName": "GB04",
            "GroupName": "ESHF_Vegetable basket",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "Surface": "24",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_38": (
        (732, 133, 105, 100, 13, 140, 128, 256),
        "9843963de7687dfe6dfcc937b520d4e99dbaaf26e046bc493c3c49e49f2fb7ee",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "50",
            "ContainerPosition": "Low",
            "CustomName": "GB05",
            "GroupName": "ESHF_Vegetable basket",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "Surface": "24",
            "container": "crate",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-01_39": (
        (704, 239, 105, 100, 14, 143, 128, 256),
        "a586e42dc5eafb3c90b604bbb2e481bbd7f0439c9485f66fecf9582b0a1a606d",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "50",
            "ContainerPosition": "Low",
            "CustomName": "GB06",
            "GroupName": "ESHF_Vegetable basket",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "10",
            "Surface": "24",
            "container": "crate",
            "solidtrans": "",
        },
    ),
}
NAMES = tuple(AUDITED)
# Center X/Y, authored contact height, width, depth, height, yaw, tilt.
ASSEMBLIES = {
    34: (
        (-0.162, 0.085, 0, 0.442, 0.399, 0.365, 0, 0),
        (0.279, -0.171, 0, 0.445, 0.402, 0.365, 0, 0),
    ),
    35: (
        (-0.1825, 0.1445, 0, 0.44, 0.36, 0.38, 0, 0),
        (0.28575, -0.14375, 0, 0.44, 0.36, 0.37, 0, 0),
    ),
    36: (
        (-0.205, 0.205, 0, 0.425, 0.393, 0.375, 0, 0),
        (0.205, -0.205, 0, 0.425, 0.393, 0.375, 0, 0),
        (-0.135, -0.135, 0.336, 0.453, 0.427, 0.370, -8, -32),
    ),
    37: (
        (-0.228, 0.139, 0, 0.459, 0.421, 0.361, 0, 0),
        (0.25, -0.131, 0, 0.445, 0.413, 0.356, 0, 0),
        (-0.081, -0.124, 0.302, 0.446, 0.419, 0.343, 16, -32),
    ),
    38: (
        (-0.23, 0.159, 0, 0.438, 0.422, 0.356, 0, 0),
        (0.234, -0.139, 0, 0.447, 0.428, 0.341, 0, 0),
        (-0.182, 0.022, 0.314, 0.432, 0.403, 0.358, 13, -39),
        (0.038, -0.271, 0.323, 0.447, 0.418, 0.343, 0, 0),
    ),
    39: (
        (-0.182, 0.201, 0, 0.451, 0.417, 0.35, 0, 0),
        (0.214, -0.141, 0, 0.452, 0.432, 0.345, 0, 0),
        (-0.232, 0.078, 0.330, 0.457, 0.429, 0.350, 0, 0),
        (0.154, -0.199, 0.306, 0.444, 0.429, 0.355, 13, -30),
    ),
}

PLACEMENT_FITS = {
    34: ((0.05925, -0.04375), (0.9675, 1, 1.08), (-0.0078125, -0.0234375)),
    35: ((0.051625, 0.000375), (1, 1.14, 1), (0.015625, 0.015625)),
    36: ((0.0, 0.0), (1.1425, 1.1075, 0.93), (0.01953125, 0.05859375)),
    37: ((0.0075, 0.006), (0.8, 1.22, 1.115), (0.05078125, 0.08984375)),
    38: ((0.00425, -0.03890295), (1.0325, 1, 1), (0.015625, 0.0)),
    39: ((0.02587315, 0.01122315), (0.8, 1.1875, 1.125), (0.0546875, 0.0078125)),
}


def _ring(mesh, w, d, z0, z1, width, key):
    x, y = w * 0.5, d * 0.5
    for ya, yb in ((-y, -y + width), (y - width, y)):
        mesh.box(-x, x, ya, yb, z0, z1, key)
    for xa, xb in ((-x, -x + width), (x - width, x)):
        mesh.box(
            xa, xb, -y + width * 0.78, y - width * 0.78, z0 + 0.0007, z1 - 0.0007, key
        )


def _strip(width, depth, height, rim, base, lattice):
    mesh = Mesh()
    lower_w, lower_d = width * 0.84, depth * 0.84
    _ring(mesh, lower_w, lower_d, 0, 0.034, 0.032, base)
    _ring(mesh, width, depth, height - 0.039, height, 0.034, rim)
    arms = []
    for w, d, z in ((lower_w, lower_d, 0.020), (width, depth, height - 0.028)):
        x, y = w * 0.5 - 0.018, d * 0.5 - 0.018
        arms.append(((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)))
    b, t = arms
    for i in range(4):
        j = (i + 1) % 4
        mesh.segment(b[i], t[i], 0.016, lattice, 6)

        def at(u, v):
            return tuple(
                (b[i][k] * (1 - u) + b[j][k] * u) * (1 - v)
                + (t[i][k] * (1 - u) + t[j][k] * u) * v
                for k in range(3)
            )

        for intercept in (-0.79, -0.52, -0.26, 0, 0.26, 0.52, 0.79):
            us, ue = max(0, -intercept), min(1, 1 - intercept)
            mesh.segment(
                at(us, us + intercept), at(ue, ue + intercept), 0.0130, lattice, 4
            )
            mesh.segment(
                at(1 - us, us + intercept),
                at(1 - ue, ue + intercept),
                0.0086,
                lattice,
                4,
            )
    bx, by = lower_w * 0.5 - 0.021, lower_d * 0.5 - 0.021
    for i in range(7):
        x = bx * (2 * i / 6 - 1)
        mesh.box(x - 0.012, x + 0.012, -by, by, 0.023, 0.043, base)
    for f in (-0.35, 0.35):
        y = by * f
        mesh.box(-bx, bx, y - 0.010, y + 0.010, 0.016, 0.033, lattice)
    return mesh


def _tilt(mesh, degrees):
    if not degrees:
        return mesh
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    # Rotate around the horizontal isometric diagonal, then seat the low rim.
    axis = (math.sqrt(0.5), -math.sqrt(0.5), 0.0)
    points = {}
    for face, _, _ in mesh.faces:
        for p in face:
            x, y, z = p
            d = x * axis[0] + y * axis[1]
            cross = (axis[1] * z, -axis[0] * z, axis[0] * y - axis[1] * x)
            points[p] = tuple(
                p[i] * c + cross[i] * s + axis[i] * d * (1 - c) for i in range(3)
            )
    lift = -min(p[2] for p in points.values())
    out = Mesh()
    for face, material, uv in mesh.faces:
        out.face(
            [(x, y, z + lift) for x, y, z in (points[p] for p in face)], material, uv
        )
    return out


def _finish(image, images, token):
    sample = [
        p[:3] for p in image.getdata() if p[3] >= 190 and p[1] > p[0] and p[1] > p[2]
    ]
    sample.sort(key=sum)
    tones = []
    for label, lower, upper in (
        ("rim", 0.74, 0.94),
        ("floor", 0.15, 0.34),
        ("lattice", 0.44, 0.75),
    ):
        key = token + label
        if key not in images:
            palette = sample[int(len(sample) * lower) : int(len(sample) * upper)]
            median_color = tuple(median(p[c] for p in palette) for c in range(3))
            field = Image.new("RGBA", (12, 12))
            field.putdata(
                [
                    tuple(
                        round(c * (0.91 + 0.014 * ((x * 7 + y * 3 + x * y) % 13)))
                        for c in median_color
                    )
                    + (255,)
                    for y in range(12)
                    for x in range(12)
                ]
            )
            images[key] = field
        tones.append(key)
    return tones


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in AUDITED:
        return None
    record, digest, expected = AUDITED[name]
    clean = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if clean != expected or not source_art or name not in source_art:
        raise ValueError(f"Audited HavenFall basket metadata changed: {name}")
    for packed, crop in ((values, image), source_art[name]):
        if (
            tuple(packed) != record
            or crop.mode != "RGBA"
            or crop.size != record[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall basket artwork changed: {name}")
    number = int(name.rsplit("_", 1)[1])
    token = PREFIX + str(number) + "_"
    rim, floor, lattice = _finish(image, images, token)
    mesh = Mesh()
    for x, y, z, w, d, h, yaw, tilt in ASSEMBLIES[number]:
        basket = _tilt(_strip(w, d, h, rim, floor, lattice), tilt)
        mesh.add(basket.transformed(yaw, dx=x, dy=y, dz=z))
    (px, py), (sx, sy, sz), (tx, ty) = PLACEMENT_FITS[number]
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [
                (px + (x - px) * sx + tx, py + (y - py) * sy + ty, z * sz)
                for x, y, z in points
            ],
            material,
            uv,
        )
    canvas = Image.new("RGBA", record[-2:])
    canvas.alpha_composite(image, record[4:6])
    finish_source_surfaces(
        mesh,
        canvas,
        images,
        token,
        accept_source_pixel=lambda key, p: p[3] > 160 and p[1] > p[0] and p[1] > p[2],
    )
    return (
        mesh,
        "Empty tapered green produce baskets with open mouths, finite floor gratings and real side lattice.",
    )
