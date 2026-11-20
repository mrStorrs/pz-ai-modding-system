"""Original volumetric bones, a skull heap, and a hanging display mannequin."""

from math import cos, sin, tau
from statistics import median

from PIL import Image

from model_geometry import Mesh

NAMES = {f"shisan_resident_{index}" for index in range(14, 21)}


def _colors(images, name, source):
    colors = [p[:3] for p in source.getdata() if p[3] > 180 and p[0] > p[2] * 1.11]
    base = (
        tuple(round(median(channel)) for channel in zip(*colors))
        if colors
        else (145, 124, 87)
    )
    values = {
        "bone": base,
        "edge": tuple(round(x * 0.76) for x in base),
        "shadow": (61, 50, 34),
        "linen": (116, 107, 99),
        "fabric": (91, 58, 48),
        "pants": (67, 59, 49),
        "rope": (67, 54, 39),
        "warm": (151, 107, 65),
    }
    result = {}
    for label, color in values.items():
        key = name + "_" + label
        images[key] = Image.new("RGBA", (12, 12), color + (255,))
        result[label] = key
    return result


def _stem(mesh, start, end, radius, material):
    mesh.segment(start, end, radius, material, sides=8)


def _bone(mesh, start, end, radius, mats):
    _stem(mesh, start, end, radius, mats["bone"])
    for point in (start, end):
        mesh.ellipsoid(
            *point,
            radius * 1.29,
            radius * 1.22,
            radius * 1.21,
            mats["bone"],
            sides=8,
            rings=4,
        )


def _skull(mesh, point, scale, mats):
    x, y, z = point

    def ball(dx, dy, dz, rx, ry, rz, key):
        mesh.ellipsoid(
            x + dx * scale,
            y + dy * scale,
            z + dz * scale,
            rx * scale,
            ry * scale,
            rz * scale,
            mats[key],
            sides=12 if rx > 0.08 else 8,
            rings=6 if rx > 0.08 else 4,
        )

    ball(0, 0, 0, 0.091, 0.083, 0.093, "bone")
    ball(0.009, 0.054, -0.042, 0.067, 0.057, 0.053, "bone")
    ball(0.01, 0.066, -0.066, 0.057, 0.050, 0.030, "edge")
    for offset in (-0.035, 0.041):
        ball(offset, 0.093, -0.006, 0.024, 0.013, 0.023, "shadow")
    ball(0.005, 0.103, -0.042, 0.009, 0.011, 0.013, "shadow")


def _bones(mesh, draped, mats):
    hip = (0.075, 0.01, 0.142)
    neck = (-0.275, -0.045, 0.185)
    _bone(mesh, hip, neck, 0.033, mats)
    _bone(mesh, (-0.012, -0.08, 0.116), (0.01, 0.094, 0.116), 0.048, mats)
    _skull(mesh, (-0.332, -0.043, 0.171), 1, mats)
    # Separate floor supports seat the sculpture at its pelvis and beneath the cranium.
    mesh.frustum(hip[0], hip[1], 0, 0.071, 0.064, 0.124, mats["edge"], 12)
    mesh.frustum(-0.332, -0.043, 0, 0.067, 0.055, 0.105, mats["edge"], 12)
    for axis in (-1, 1):
        elbow = (-0.12, 0.14 * axis, 0.117)
        hand = (0.025, 0.20 * axis, 0.088)
        _bone(mesh, (-0.197, 0.076 * axis, 0.175), elbow, 0.021, mats)
        _bone(mesh, elbow, hand, 0.016, mats)
        for index in range(3):
            xx = 0.015 + index * 0.018
            _stem(
                mesh,
                (xx, 0.196 * axis, 0.089),
                (xx + 0.017, 0.241 * axis, 0.075),
                0.008,
                mats["bone"],
            )
        knee = (0.31, 0.11 * axis, 0.19 if axis == 1 else 0.095)
        ankle = (0.42, 0.224 * axis, 0.065)
        _bone(mesh, (0.065, 0.055 * axis, 0.139), knee, 0.036, mats)
        _bone(mesh, knee, ankle, 0.023, mats)
    for i in range(5):
        x = -0.221 + i * 0.042
        spread = 0.079 - 0.004 * abs(2 - i)
        for side in (-1, 1):
            points = [
                (x, 0, 0.18),
                (x + 0.009, spread * 0.88 * side, 0.19),
                (x + 0.036, spread * side, 0.13),
                (x + 0.062, spread * 0.38 * side, 0.10),
            ]
            for a, b in zip(points, points[1:]):
                _stem(mesh, a, b, 0.012, mats["bone"])
    if draped:
        mesh.ellipsoid(
            0.22, 0.065, 0.136, 0.19, 0.145, 0.103, mats["linen"], sides=18, rings=8
        )
        mesh.ellipsoid(
            0.325, -0.097, 0.126, 0.124, 0.072, 0.081, mats["fabric"], sides=14, rings=7
        )


def _heap(mesh, mats):
    mesh.frustum(0, 0, 0, 0.214, 0.211, 0.058, mats["edge"], 16)
    for x, y, z, scale in (
        (-0.13, 0.04, 0.113, 1),
        (0.056, 0.115, 0.118, 0.83),
        (0.15, -0.045, 0.10, 0.70),
        (-0.06, -0.10, 0.136, 0.91),
        (0.04, 0.034, 0.24, 0.92),
        (-0.11, 0.047, 0.221, 0.75),
    ):
        _skull(mesh, (x, y, z), scale, mats)
    for i in range(13):
        angle = i * tau / 13
        x, y = 0.16 * cos(angle), 0.16 * sin(angle)
        _bone(
            mesh,
            (x, y, 0.065),
            (x + 0.079 * cos(angle + 0.67), y + 0.072 * sin(angle + 0.67), 0.082),
            0.016,
            mats,
        )


def _hanging(mesh, mats):
    # An original clothed mannequin hangs from a cylindrical display cord.
    _stem(mesh, (0, 0, 1.807), (0, 0, 3), 0.011, mats["rope"])
    _stem(mesh, (0, 0, 1.855), (0.029, 0.021, 1.632), 0.038, mats["rope"])
    mesh.ellipsoid(
        0.056, 0.031, 1.779, 0.12, 0.102, 0.155, mats["warm"], sides=16, rings=8
    )
    mesh.ellipsoid(
        0.068, 0.052, 1.601, 0.070, 0.066, 0.099, mats["linen"], sides=14, rings=7
    )
    mesh.ellipsoid(
        0.073, 0.030, 1.366, 0.195, 0.115, 0.277, mats["linen"], sides=16, rings=8
    )
    mesh.ellipsoid(
        0.090, 0.044, 1.173, 0.158, 0.101, 0.166, mats["fabric"], sides=16, rings=8
    )
    for side in (-1, 1):
        start = (0.081 + side * 0.115, 0.023, 1.501)
        elbow = (0.084 + side * 0.194, 0.002, 1.282)
        hand = (0.066 + side * 0.121, -0.019, 1.141)
        _stem(mesh, start, elbow, 0.061, mats["linen"])
        _stem(mesh, elbow, hand, 0.051, mats["fabric"])
        mesh.ellipsoid(*hand, 0.041, 0.045, 0.056, mats["warm"], sides=10, rings=5)
        knee = (0.091 + side * 0.091, 0.012, 1.006)
        shin = (0.097 + side * 0.102, -0.005, 0.702 + 0.028 * side)
        _stem(mesh, (0.092 + side * 0.09, 0.045, 1.19), knee, 0.071, mats["pants"])
        _stem(mesh, knee, shin, 0.054, mats["pants"])
        mesh.ellipsoid(
            shin[0],
            shin[1] + 0.047,
            shin[2] - 0.025,
            0.061,
            0.088,
            0.053,
            mats["fabric"],
            sides=10,
            rings=5,
        )


def _fit_ground(mesh, image, values):
    x0, y0, x1, y1 = (
        image.getchannel("A").point(lambda a: 255 if a > 197 else 0).getbbox()
    )
    points = [p for ps, _, _ in mesh.faces for p in ps]
    horizontal = [64 * (x - y) for x, y, z in points]
    scale = (x1 - x0) / (max(horizontal) - min(horizontal))
    vertical = [32 * scale * (x + y) - 78.383666 * z for x, y, z in points]
    u = (
        values[4] + (x0 + x1) / 2 - 64 - (max(horizontal) + min(horizontal)) * scale / 2
    ) / 64
    v = (values[5] + (y0 + y1) / 2 - 224 - (max(vertical) + min(vertical)) / 2) / 32
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [
                (x * scale + (v + u) / 2, y * scale + (v - u) / 2, z)
                for x, y, z in points
            ],
            material,
            uv,
        )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    source_key = f"shisan_resident_{index if index == 20 else index - index % 2}"
    material_source = source_art[source_key][1]
    mats = _colors(images, source_key, material_source)
    mesh = Mesh()
    if index < 16:
        _hanging(mesh, mats)
        mesh = mesh.transformed(270 if index == 15 else 0, dx=0.087, dy=0.102)
        return (
            mesh,
            "Clothed hanging mannequin display with a supported cord and separate folded clothing",
        )
    if index == 20:
        _heap(mesh, mats)
        return _fit_ground(
            mesh, image, values
        ), "Grouped decorative skulls and scattered bones on a grounded debris footing"
    _bones(mesh, index >= 18, mats)
    mesh = mesh.transformed(270 if index % 2 else 0)
    return (
        _fit_ground(mesh, image, values),
        "Floor-supported skeletal display with curved ribs, separate limbs and a carved skull",
    )
