"""Finite posed hazmat-suit display with a hood, respirator, harness and boots."""

import colorsys
import math
import random

from PIL import Image
from model_geometry import Mesh
from havenfall_storage01_furniture.paint import paint_observed_faces

OWNER = "Cathaya Valley 2.0 B42 version"
SPRITES = ("cathaya_furniture_03_0", "cathaya_furniture_03_1")
PREFIX = "cathaya_plastic_hazmat_"
EXPECTED = {
    "cathaya_furniture_03_0": {
        "CustomName": "model1",
        "Facing": "S",
        "GroupName": "Plastic",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "50",
    },
    "cathaya_furniture_03_1": {
        "CustomName": "model1",
        "Facing": "E",
        "GroupName": "Plastic",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "50",
    },
}


def _texture(images, source_art, label, select, fallback):
    key = PREFIX + label
    if key in images:
        return key
    samples = []
    for name in SPRITES:
        if name not in source_art:
            continue
        values, image = source_art[name]
        for r, g, b, a in image.convert("RGBA").getdata():
            if a < 128:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if select(h, s, v):
                samples.append((r, g, b))
    if samples:
        base = tuple(
            sorted(rgb[i] for rgb in samples)[len(samples) // 2] for i in range(3)
        )
    else:
        base = fallback
    rng = random.Random((PREFIX + label + str(base)))
    image = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            d = rng.randrange(-2, 3)
            image.putpixel(
                (x, y), tuple(max(0, min(255, c + d)) for c in base) + (255,)
            )
    images[key] = image
    return key


def _mesh_texture(images, source_art):
    yellow = lambda h, s, v: 0.08 < h < 0.20 and s > 0.24
    dark = lambda h, s, v: v < 0.18
    gray = lambda h, s, v: s < 0.18 and 0.15 < v < 0.55
    return {
        "suit": _texture(
            images,
            source_art,
            "suit",
            lambda h, s, v: yellow(h, s, v) and 0.75 < v < 0.96,
            (224, 183, 29),
        ),
        "suit_light": _texture(
            images,
            source_art,
            "suit_light",
            lambda h, s, v: yellow(h, s, v) and v >= 0.92,
            (250, 218, 54),
        ),
        "suit_shadow": _texture(
            images,
            source_art,
            "suit_shadow",
            lambda h, s, v: yellow(h, s, v) and 0.35 < v < 0.60,
            (161, 110, 24),
        ),
        "rubber": _texture(images, source_art, "rubber", dark, (28, 27, 24)),
        "webbing": _texture(
            images, source_art, "webbing", lambda h, s, v: v < 0.28, (56, 47, 35)
        ),
        "filter": _texture(images, source_art, "filter", gray, (92, 91, 83)),
        "filter_light": _texture(
            images,
            source_art,
            "filter_light",
            lambda h, s, v: s < 0.22 and 0.52 < v < 0.78,
            (144, 143, 132),
        ),
        "visor": _texture(
            images, source_art, "visor", lambda h, s, v: v < 0.12, (19, 19, 18)
        ),
        "sole": _texture(
            images, source_art, "sole", lambda h, s, v: v < 0.10, (18, 18, 17)
        ),
    }


def _loft(mesh, profile, sides, material):
    """Closed elliptical suit volume; each ring is (z,rx,ry,cx,cy)."""
    rings = []
    for z, rx, ry, cx, cy in profile:
        rings.append(
            [
                (
                    cx + rx * math.cos(i * math.tau / sides),
                    cy + ry * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    bottom = profile[0]
    top = profile[-1]
    bc, tc = (bottom[3], bottom[4], bottom[0]), (top[3], top[4], top[0])
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bc, rings[0][j], rings[0][i]], material)
        mesh.face([tc, rings[-1][i], rings[-1][j]], material)


def _limb(mesh, a, b, radius, material, sides=8, cap=0.0):
    mesh.segment(a, b, radius, material, sides)


def _path(mesh, points, radius, material, sides=8):
    for a, b in zip(points, points[1:]):
        mesh.segment(a, b, radius, material, sides)


def _rotate_group(mesh, start, angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for i in range(start, len(mesh.faces)):
        points, material, uv = mesh.faces[i]
        mesh.faces[i] = (
            [(x * c - y * s, x * s + y * c, z) for x, y, z in points],
            material,
            uv,
        )


def _boot(mesh, ankle, foot, mats):
    x, y, z = ankle
    fx, fy, fz = foot
    _limb(mesh, ankle, (x, y, fz + 0.035), 0.082, mats["rubber"], 8)
    mesh.ellipsoid(fx, fy, fz, 0.085, 0.110, 0.072, mats["rubber"], 10, 6)
    mesh.ellipsoid(fx, fy + 0.006, fz - 0.048, 0.088, 0.113, 0.025, mats["sole"], 10, 4)
    if fz < 0.10:
        mesh.box(fx - 0.059, fx + 0.059, fy - 0.068, fy + 0.080, 0, 0.046, mats["sole"])
    mesh.torus(x, y, fz + 0.105, 0.078, 0.010, mats["sole"], 10, 4)


def _actor(mats, face_yaw, facing):
    m = Mesh()
    # Baggy suit torso with a narrow waist, full chest and raised shoulder line.
    _loft(
        m,
        [
            (0.88, 0.190, 0.145, 0, 0),
            (0.98, 0.220, 0.155, 0, 0),
            (1.10, 0.205, 0.145, 0, 0),
            (1.24, 0.220, 0.155, 0, 0),
            (1.40, 0.255, 0.168, 0, 0),
            (1.53, 0.292, 0.160, 0, 0),
            (1.62, 0.238, 0.135, 0, 0),
            (1.68, 0.162, 0.115, 0, 0),
        ],
        14,
        mats["suit"],
    )
    # Raised hood and sealed faceplate; the oval dark inset follows the face plane.
    m.ellipsoid(0, 0.012, 1.785, 0.155, 0.137, 0.196, mats["suit_light"], 14, 8)
    m.ellipsoid(0, 0.032, 1.970, 0.016, 0.019, 0.006, mats["suit_light"], 8, 5)
    face_start = len(m.faces)
    m.ellipsoid(0, 0.142, 1.790, 0.101, 0.022, 0.122, mats["webbing"], 12, 7)
    m.ellipsoid(0, 0.162, 1.805, 0.084, 0.010, 0.100, mats["visor"], 12, 7)
    m.ellipsoid(-0.034, 0.173, 1.822, 0.021, 0.006, 0.068, mats["filter_light"], 8, 5)
    m.ellipsoid(0, 0.174, 1.738, 0.037, 0.012, 0.032, mats["filter"], 10, 6)
    m.ellipsoid(0, 0.185, 1.739, 0.024, 0.008, 0.022, mats["filter_light"], 10, 6)
    _rotate_group(m, face_start, face_yaw)
    # Neck seal, front filter canister and breathing hose.
    m.torus(0, 0.010, 1.626, 0.118, 0.020, mats["webbing"], 12, 4)
    respirator_start = len(m.faces)
    m.ellipsoid(0, 0.181, 1.535, 0.094, 0.052, 0.077, mats["rubber"], 12, 6)
    m.ellipsoid(0, 0.223, 1.535, 0.072, 0.022, 0.056, mats["filter"], 10, 6)
    m.ellipsoid(0, 0.243, 1.535, 0.052, 0.010, 0.037, mats["filter_light"], 10, 5)
    for x in (-0.035, -0.017, 0.001, 0.019, 0.037):
        m.segment((x, 0.246, 1.514), (x, 0.246, 1.556), 0.003, mats["webbing"], 5)
    _path(
        m,
        [(-0.036, 0.165, 1.726), (-0.056, 0.194, 1.637), (-0.045, 0.221, 1.568)],
        0.012,
        mats["rubber"],
        7,
    )
    _path(
        m,
        [(0.036, 0.165, 1.726), (0.056, 0.194, 1.637), (0.045, 0.221, 1.568)],
        0.012,
        mats["rubber"],
        7,
    )
    _rotate_group(m, respirator_start, face_yaw)
    # Two separate load straps are positioned to remain legible in the source camera.
    _path(
        m,
        [
            (-0.030, 0.095, 1.57),
            (0.010, 0.172, 1.50),
            (0.018, 0.183, 1.32),
            (0.030, 0.164, 1.10),
            (0.070, -0.140, 1.06),
            (-0.180, -0.125, 1.44),
            (-0.030, 0.095, 1.57),
        ],
        0.028,
        mats["webbing"],
        8,
    )
    _path(
        m,
        [
            (0.275, 0.035, 1.57),
            (0.285, 0.135, 1.50),
            (0.270, 0.178, 1.32),
            (0.255, 0.158, 1.10),
            (0.175, -0.140, 1.06),
            (0.205, -0.115, 1.44),
            (0.275, 0.035, 1.57),
        ],
        0.028,
        mats["webbing"],
        8,
    )
    _limb(m, (0.018, 0.185, 1.34), (0.270, 0.180, 1.34), 0.014, mats["webbing"], 8)
    # Waist harness, buckle and lower suit panel.
    m.torus(0, 0, 1.055, 0.205, 0.028, mats["webbing"], 16, 5)
    m.box(-0.040, 0.040, 0.176, 0.209, 1.025, 1.085, mats["filter"])
    _loft(
        m,
        [
            (0.76, 0.175, 0.128, 0, 0),
            (0.82, 0.187, 0.137, 0, 0),
            (0.93, 0.205, 0.146, 0, 0),
            (1.00, 0.204, 0.145, 0, 0),
        ],
        12,
        mats["suit"],
    )
    # Small source-visible thigh pockets and raised seam/fold accents.
    for side in (-1, 1):
        x = side * 0.105
        m.ellipsoid(x, 0.128, 0.835, 0.056, 0.020, 0.070, mats["suit_shadow"], 8, 5)
        m.ellipsoid(x, 0.143, 0.837, 0.048, 0.015, 0.060, mats["suit"], 8, 5)
        m.segment(
            (x - 0.045, 0.155, 0.878),
            (x + 0.045, 0.155, 0.878),
            0.005,
            mats["suit_shadow"],
            6,
        )
    for x, z, width in (
        (-0.155, 1.415, 0.050),
        (0.155, 1.445, 0.045),
        (-0.092, 1.205, 0.070),
        (0.085, 1.185, 0.060),
    ):
        m.segment(
            (x - width, 0.145, z), (x, 0.171, z - 0.018), 0.006, mats["suit_shadow"], 6
        )
        m.segment(
            (x, 0.171, z - 0.018),
            (x + width, 0.145, z - 0.031),
            0.005,
            mats["suit_light"],
            6,
        )
    # Asymmetric relaxed arms: the left sleeve hangs straighter; the right elbow bends outward.
    arms = [
        (
            (-0.245, 0, 1.535),
            (-0.260, 0.035, 1.265),
            (-0.240, 0.070, 1.020),
            (-0.240, 0.095, 0.930),
        ),
        (
            (0.245, 0, 1.535),
            (0.290, -0.010, 1.335),
            (0.320, 0.055, 1.115),
            (0.320, 0.100, 1.020),
        ),
    ]
    for shoulder, elbow, wrist, hand in arms:
        _limb(m, shoulder, elbow, 0.095, mats["suit"], 8)
        _limb(m, elbow, wrist, 0.078, mats["suit"], 8)
        m.ellipsoid(
            elbow[0],
            elbow[1] + 0.035,
            elbow[2] + 0.018,
            0.045,
            0.032,
            0.055,
            mats["suit_light"],
            8,
            5,
        )
        m.segment(
            (elbow[0] - 0.045, elbow[1] + 0.040, elbow[2] - 0.035),
            (elbow[0] + 0.045, elbow[1] + 0.040, elbow[2] - 0.035),
            0.006,
            mats["suit_shadow"],
            6,
        )
        m.torus(wrist[0], wrist[1], wrist[2], 0.069, 0.012, mats["webbing"], 10, 4)
        _limb(m, wrist, hand, 0.042, mats["rubber"], 8)
        m.ellipsoid(*hand, 0.064, 0.052, 0.085, mats["rubber"], 10, 6)
        m.ellipsoid(
            hand[0] + 0.014,
            hand[1] + 0.046,
            hand[2] - 0.018,
            0.028,
            0.037,
            0.048,
            mats["rubber"],
            8,
            5,
        )
        # A wrinkled yellow cuff and one dark sleeve seam remain distinct from the webbing.
        m.torus(elbow[0], elbow[1], elbow[2], 0.073, 0.008, mats["suit_shadow"], 10, 4)
    # One leg bears weight; the other steps forward and outward, matching both source poses.
    if facing == "S":
        legs = [
            (
                (-0.095, 0, 0.875),
                (-0.135, 0.005, 0.535),
                (-0.155, 0.030, 0.300),
                (-0.135, -0.005, 0.075),
            ),
            (
                (0.095, 0, 0.875),
                (0.180, 0.040, 0.565),
                (0.170, 0.050, 0.300),
                (0.170, 0.050, 0.22),
            ),
        ]
    else:
        legs = [
            (
                (-0.095, 0, 0.875),
                (-0.135, 0.005, 0.535),
                (-0.035, -0.085, 0.300),
                (-0.055, -0.145, 0.075),
            ),
            (
                (0.095, 0, 0.875),
                (0.180, 0.040, 0.565),
                (0.170, 0.050, 0.300),
                (0.170, 0.050, 0.22),
            ),
        ]
    for hip, knee, ankle, foot in legs:
        _limb(m, hip, knee, 0.122, mats["suit"], 8)
        m.torus(knee[0], knee[1], knee[2], 0.088, 0.008, mats["suit_shadow"], 10, 4)
        m.segment(
            (knee[0] - 0.070, knee[1] + 0.040, knee[2] + 0.055),
            (knee[0], knee[1] + 0.060, knee[2] + 0.025),
            0.008,
            mats["suit_light"],
            6,
        )
        m.segment(
            (knee[0], knee[1] + 0.060, knee[2] + 0.025),
            (knee[0] + 0.070, knee[1] + 0.040, knee[2] - 0.015),
            0.006,
            mats["suit_shadow"],
            6,
        )
        _limb(m, knee, ankle, 0.090, mats["rubber"], 8)
        _boot(m, ankle, foot, mats)
    m.smooth(
        {
            mats["suit"],
            mats["suit_light"],
            mats["suit_shadow"],
            mats["rubber"],
            mats["filter"],
        }
    )
    return m


def _transform(mesh, angle, tx, ty, tz, scale):
    result = Mesh()
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for points, material, uv in mesh.faces:
        transformed = []
        for x, y, z in points:
            x, y, z = x * scale, y * scale, z * scale
            transformed.append((x * c - y * s + tx, x * s + y * c + ty, z + tz))
        result.face(transformed, material, uv)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    if props != EXPECTED[name]:
        raise ValueError(f"Audited hazmat metadata changed for {name}: {props}")
    if source_art is None:
        raise ValueError("Source artwork is required to derive the suit finish")
    mats = _mesh_texture(images, source_art)
    if props["Facing"] == "S":
        angle, tx, ty, face_yaw = 0, 0.156, 0.219, -45
    else:
        angle, tx, ty, face_yaw = 270, 0.1325, 0.2105, 45
    mesh = _actor(mats, face_yaw, props["Facing"])
    mesh = _transform(mesh, angle, tx, ty, 0, 1.0)
    paint_observed_faces(mesh, name, values, image, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return (
        mesh,
        f"posed sealed hazmat suit display; hood, faceplate, respirator, harness, gloves and boots; {mesh.triangles()} triangles",
    )
