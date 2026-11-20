"""Original painted resin figures for compatible display-prop bindings."""

from math import cos, sin, tau

from PIL import Image

from model_geometry import Mesh

# Body styles and prop poses vary by display, with original clothing and forms.
STYLES = {
    "shisan_bar_112": (
        "jacket",
        "portrait",
        (57, 97, 134),
        (100, 94, 125),
        (101, 101, 107),
    ),
    "shisan_bar_113": (
        "dress",
        "mandolin",
        (41, 83, 120),
        (177, 120, 119),
        (208, 185, 153),
    ),
    "shisan_bar_114": (
        "apron",
        "mandolin",
        (51, 91, 123),
        (187, 184, 169),
        (209, 205, 178),
    ),
    "shisan_bar_115": ("dress", "stool", (82, 111, 142), (67, 49, 42), (178, 181, 165)),
    "shisan_bar_116": ("apron", "bass", (43, 96, 119), (154, 104, 74), (205, 187, 165)),
    "shisan_furniture_5_32": (
        "jacket",
        "stool",
        (52, 93, 61),
        (140, 101, 53),
        (87, 76, 48),
    ),
    "shisan_furniture_5_40": (
        "apron",
        "stool",
        (197, 163, 109),
        (161, 140, 76),
        (121, 82, 53),
    ),
    "shisan_furniture_5_44": (
        "jacket",
        "stool",
        (185, 78, 123),
        (183, 117, 58),
        (123, 64, 51),
    ),
    "shisan_furniture_5_48": (
        "dress",
        "stool",
        (77, 68, 76),
        (42, 34, 33),
        (63, 58, 64),
    ),
    "shisan_resident_48": (
        "dress",
        "portrait",
        (139, 62, 57),
        (55, 38, 35),
        (92, 66, 53),
    ),
    "shisan_resident_49": ("jacket", "lean", (145, 61, 51), (61, 44, 36), (85, 58, 48)),
    "shisan_resident_50": (
        "long",
        "hatter",
        (161, 151, 113),
        (67, 57, 47),
        (170, 153, 123),
    ),
    "shisan_resident_51": ("dress", "lean", (114, 112, 87), (77, 54, 43), (90, 85, 63)),
    "shisan_resident_52": (
        "jacket",
        "satchel",
        (52, 62, 72),
        (83, 58, 43),
        (64, 58, 47),
    ),
    "shisan_resident_53": (
        "jacket",
        "portrait",
        (60, 80, 124),
        (66, 52, 38),
        (91, 60, 46),
    ),
    "shisan_resident_54": (
        "dress",
        "dance",
        (83, 64, 151),
        (44, 42, 40),
        (69, 55, 126),
    ),
    "shisan_resident_55": (
        "coat",
        "hatter",
        (102, 107, 83),
        (79, 73, 60),
        (83, 79, 58),
    ),
    "shisan_resident_56": (
        "jacket",
        "satchel",
        (56, 62, 68),
        (92, 64, 45),
        (61, 55, 48),
    ),
    "shisan_resident_57": (
        "jacket",
        "portrait",
        (145, 67, 52),
        (76, 56, 43),
        (63, 66, 79),
    ),
    "shisan_resident_58": (
        "apron",
        "satchel",
        (165, 91, 52),
        (118, 89, 66),
        (104, 78, 57),
    ),
    "shisan_resident_59": (
        "dress",
        "barrel",
        (154, 105, 68),
        (115, 85, 62),
        (130, 71, 53),
    ),
}


def _style(name):
    if name in STYLES:
        return name
    if name.startswith("shisan_furniture_5_"):
        index = int(name.rsplit("_", 1)[1])
        candidate = "shisan_furniture_5_" + str(index // 4 * 4)
        if candidate in STYLES:
            return candidate
    return None


def _palette(images, name, coat, hair, bottom):
    materials = {}
    for role, rgb in (
        ("cloth", coat),
        ("hem", bottom),
        ("hair", hair),
        ("skin", (174, 132, 107)),
        ("face", (192, 153, 124)),
        ("seam", tuple(round(c * 0.76) for c in coat)),
        ("sole", (53, 45, 42)),
        ("white", (209, 194, 169)),
        ("metal", (128, 133, 128)),
        ("teal", (63, 111, 105)),
        ("wood", (128, 76, 47)),
        ("brass", (150, 115, 61)),
    ):
        key = name + "_resin_" + role
        images.setdefault(key, Image.new("RGBA", (8, 8), rgb + (255,)))
        materials[role] = key
    return materials


def _profile(mesh, rows, material):
    sides = 12
    rings = [
        [
            (x + rx * cos(i * tau / sides), y + ry * sin(i * tau / sides), z)
            for i in range(sides)
        ]
        for x, y, z, rx, ry in rows
    ]
    mesh.face(rings[0][::-1], material)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lo[i], lo[j], hi[j], hi[i]], material)
    mesh.face(rings[-1], material)


def _limb(mesh, shoulder, elbow, hand, materials, sleeve):
    skin = materials["skin"]
    forearm = tuple((a + b) * 0.5 for a, b in zip(elbow, hand))
    mesh.segment(shoulder, elbow, 0.045, sleeve, 10)
    mesh.ellipsoid(*elbow, 0.041, 0.041, 0.043, sleeve, 10, 5)
    mesh.segment(elbow, forearm, 0.032, sleeve, 10)
    mesh.segment(forearm, hand, 0.029, skin, 10)
    mesh.ellipsoid(*hand, 0.039, 0.027, 0.045, skin, 10, 5)


def _pedestal(mesh, mode, mats):
    if mode == "barrel":
        _profile(
            mesh,
            [
                (0, 0, z, r, r)
                for z, r in (
                    (0, 0.24),
                    (0.04, 0.27),
                    (0.22, 0.29),
                    (0.45, 0.265),
                    (0.49, 0.235),
                )
            ],
            mats["wood"],
        )
        for z, r in ((0.06, 0.262), (0.24, 0.286), (0.44, 0.266)):
            mesh.frustum(0, 0, z, r + 0.006, r + 0.006, 0.032, mats["metal"], 16)
        return 0.47
    mesh.frustum(0, 0, 0, 0.255, 0.219, 0.038, mats["metal"], 16)
    mesh.frustum(0, 0, 0.032, 0.08, 0.06, 0.335, mats["metal"], 12)
    mesh.frustum(0, 0, 0.343, 0.210, 0.195, 0.064, mats["teal"], 16)
    mesh.torus(0, 0, 0.19, 0.124, 0.014, mats["metal"], sides=20, rings=6)
    for i in range(3):
        m = i * tau / 3
        mesh.segment(
            (0, 0, 0.128),
            (0.126 * cos(m), 0.126 * sin(m), 0.19),
            0.016,
            mats["metal"],
            8,
        )
    return 0.39


def _bottom(mesh, style, mode, seat, mats):
    if mode in ("stool", "barrel"):
        for side in (-1, 1):
            hip = (0.074 * side, 0, seat + 0.06)
            knee = (0.12 + 0.09 * side, 0.24, seat - 0.011 + side * 0.018)
            foot = (0.21 + 0.10 * side, 0.151, seat - 0.215 + side * 0.026)
            mesh.segment(hip, knee, 0.070, mats["hem"], 10)
            mesh.ellipsoid(*knee, 0.061, 0.064, 0.066, mats["hem"], 10, 5)
            mesh.segment(knee, foot, 0.042, mats["hem"], 10)
            mesh.ellipsoid(
                foot[0],
                foot[1] + 0.021,
                foot[2] - 0.012,
                0.054,
                0.074,
                0.038,
                mats["sole"],
                10,
                5,
            )
        return seat + 0.05
    hip_z = 0.83
    for side in (-1, 1):
        raised = mode == "dance" and side > 0
        foot = (
            (0.105 * side, 0.065 * side, 0.055) if not raised else (0.28, -0.20, 0.39)
        )
        knee = (0.105 * side, -0.015, 0.43) if not raised else (0.19, -0.14, 0.56)
        if not raised:
            mesh.box(
                foot[0] - 0.048,
                foot[0] + 0.048,
                foot[1] - 0.057,
                foot[1] + 0.086,
                0,
                0.072,
                mats["sole"],
            )
        else:
            mesh.ellipsoid(*foot, 0.052, 0.076, 0.046, mats["sole"], 10, 5)
        mesh.segment(foot, knee, 0.048, mats["hem"], 10)
        mesh.ellipsoid(*knee, 0.057, 0.052, 0.056, mats["hem"], 10, 5)
        mesh.segment(knee, (0.078 * side, 0.005, hip_z + 0.026), 0.075, mats["hem"], 10)
    if style in ("dress", "long", "coat", "apron"):
        lower = 0.025 if style == "long" else 0.285 if style == "coat" else 0.56
        flared = 0.242 if style in ("dress", "long", "apron") else 0.189
        _profile(
            mesh,
            [
                (0, -0.016, lower, flared, 0.142),
                (0, -0.012, 0.71, 0.179, 0.132),
                (0, 0, 0.855, 0.152, 0.093),
                (0, 0, 0.906, 0.125, 0.078),
            ],
            mats["cloth"],
        )
    return hip_z


def _instrument(mesh, mode, z, mats):
    y = 0.172
    body_x = -0.135
    for xx, zz, rx, rz in (
        (body_x, z + 0.11, 0.126, 0.159),
        (body_x + 0.098, z + 0.161, 0.087, 0.110),
    ):
        mesh.ellipsoid(xx, y, zz, rx, 0.038, rz, mats["wood"], 14, 7)
    length = 0.41 if mode == "bass" else 0.30
    a, b = ((body_x + 0.095, y, z + 0.165), (body_x + length, y, z + 0.295))
    mesh.segment(a, b, 0.027, mats["hem"], 8)
    mesh.ellipsoid(*b, 0.043, 0.025, 0.049, mats["wood"], 10, 5)
    mesh.segment(
        (body_x - 0.055, y + 0.039, z + 0.075),
        (b[0], y + 0.028, b[2]),
        0.006,
        mats["brass"],
        5,
    )
    return (body_x, y + 0.013, z + 0.10), (body_x + length - 0.06, y, z + 0.273)


def _figure(mesh, style, mode, mats):
    seated = mode in ("stool", "barrel")
    seat = _pedestal(mesh, mode, mats) if seated else 0
    z = _bottom(mesh, style, mode, seat, mats)
    lean = 0.088 if mode == "lean" else 0
    posture = 0.092 if mode == "hatter" and style == "coat" else 0
    torso_x = lean
    _profile(
        mesh,
        [
            (0, 0, z - 0.04, 0.152, 0.105),
            (0, 0, z + 0.063, 0.139, 0.091),
            (torso_x * 0.7, 0, z + 0.177, 0.137 + posture, 0.102),
            (torso_x, -0.014, z + 0.349, 0.195 + posture, 0.098),
            (torso_x, 0, z + 0.387, 0.149 + posture, 0.085),
        ],
        mats["cloth"],
    )
    _profile(
        mesh,
        [(torso_x, 0, z + 0.374, 0.066, 0.064), (torso_x, 0, z + 0.455, 0.061, 0.056)],
        mats["seam"],
    )
    mesh.ellipsoid(
        torso_x, -0.005, z + 0.521, 0.080, 0.071, 0.092, mats["face"], 16, 10
    )
    mesh.ellipsoid(torso_x, -0.028, z + 0.554, 0.090, 0.075, 0.083, mats["hair"], 16, 9)
    for side in (-1, 1):
        mesh.ellipsoid(
            torso_x + 0.067 * side,
            -0.015,
            z + 0.506,
            0.024,
            0.044,
            0.060,
            mats["hair"],
            10,
            6,
        )
    if mode == "hatter":
        brim = 0.21 if style == "long" else 0.153
        mesh.frustum(
            torso_x, -0.010, z + 0.569, brim, brim * 0.91, 0.023, mats["hair"], 20
        )
        mesh.frustum(torso_x, -0.010, z + 0.583, 0.093, 0.076, 0.068, mats["hem"], 16)
        mesh.frustum(torso_x, -0.010, z + 0.585, 0.097, 0.095, 0.015, mats["seam"], 16)
    for side in (-1, 1):
        mesh.box(
            torso_x + side * 0.033 - 0.009,
            torso_x + side * 0.033 + 0.009,
            0.049,
            0.065,
            z + 0.529,
            z + 0.536,
            mats["seam"],
        )
    # Raised collar, seams and sculpted buttons read as painted clothing at prop scale.
    if style in ("jacket", "coat", "long"):
        for side in (-1, 1):
            mesh.segment(
                (torso_x + side * 0.049, 0.059, z + 0.380),
                (torso_x + side * 0.113, 0.069, z + 0.309),
                0.016,
                mats["seam"],
                8,
            )
    elif style in ("dress", "apron"):
        for side in (-1, 1):
            mesh.segment(
                (torso_x + side * 0.090, 0.067, z + 0.367),
                (torso_x + side * 0.069, 0.099, z + 0.211),
                0.015,
                mats["hem"],
                8,
            )
    if style != "long":
        for i in range(3):
            mesh.ellipsoid(
                torso_x,
                0.094,
                z + 0.128 + i * 0.056,
                0.012,
                0.014,
                0.013,
                mats["brass"],
                8,
                4,
            )

    if mode in ("mandolin", "bass"):
        hands = _instrument(mesh, mode, z, mats)
        elbows = ((-0.21, 0.09, z + 0.206), (0.21, 0.081, z + 0.242))
    elif mode == "dance":
        hands, elbows = (
            ((-0.21, 0.058, z + 0.041), (0.435, 0.10, z + 0.404)),
            ((-0.19, 0.02, z + 0.159), (0.315, 0.047, z + 0.361)),
        )
    elif mode == "portrait":
        hands, elbows = (
            ((-0.060, 0.160, z + 0.15), (0.098, 0.173, z + 0.267)),
            ((-0.24, 0.086, z + 0.096), (0.24, 0.069, z + 0.147)),
        )
        mesh.box(-0.086, 0.085, 0.135, 0.178, z + 0.136, z + 0.271, mats["white"])
    elif seated:
        hands, elbows = (
            ((-0.13, 0.232, seat + 0.081), (0.088, 0.239, seat + 0.099)),
            ((-0.18, 0.115, z + 0.138), (0.19, 0.128, z + 0.132)),
        )
        if style == "apron":
            hands = ((-0.087, 0.169, z + 0.283), (0.073, 0.167, z + 0.208))
            mesh.box(-0.108, 0.097, 0.146, 0.180, z + 0.177, z + 0.287, mats["wood"])
        if style == "dress" and mode == "stool":
            hands = ((-0.107, 0.21, z + 0.188), (0.058, 0.20, z + 0.168))
            mesh.box(-0.119, 0.087, 0.173, 0.212, z + 0.158, z + 0.216, mats["white"])

    elif mode == "satchel":
        hands, elbows = (
            ((-0.16, 0.117, z + 0.11), (0.191, 0.101, z + 0.026)),
            ((-0.21, 0.029, z + 0.174), (0.218, 0.031, z + 0.151)),
        )
        mesh.box(-0.279, -0.103, 0.075, 0.194, z - 0.062, z + 0.122, mats["wood"])
        mesh.segment(
            (-0.247, 0.141, z + 0.079),
            (-0.174, 0.137, z + 0.151),
            0.020,
            mats["hem"],
            8,
        )
    else:
        hands, elbows = (
            ((-0.121, 0.125, z + 0.094), (0.201, 0.131, z + 0.106)),
            ((-0.207, 0.048, z + 0.170), (0.224, 0.040, z + 0.190)),
        )
    for side, elbow, hand in zip((-1, 1), elbows, hands):
        _limb(
            mesh,
            (torso_x + (0.147 + posture) * side, 0, z + 0.318),
            elbow,
            hand,
            mats,
            mats["cloth"],
        )
    mesh.smooth({mats["skin"], mats["hair"], mats["face"]})


def _fit(mesh, image, values):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 181 else 0).getbbox()
    x0, y0, x1, y1 = bounds
    points = [point for ps, _, _ in mesh.faces for point in ps]
    spread = [64 * (x - y) for x, y, z in points]
    xy = (x1 - x0) / (max(spread) - min(spread))
    y_points = [32 * xy * (x + y) for x, y, z in points]
    target_h = y1 - y0
    low, high = 0.25, 4.0
    for _ in range(26):
        sz = (low + high) / 2
        vertical = [v - 78.383666 * p[2] * sz for v, p in zip(y_points, points)]
        if max(vertical) - min(vertical) < target_h:
            low = sz
        else:
            high = sz
    x_shift = (
        values[4] + (x0 + x1) / 2 - 64 - (max(spread) + min(spread)) * xy / 2
    ) / 64
    y_shift = (
        values[5] + (y0 + y1) / 2 - 224 - (max(vertical) + min(vertical)) / 2
    ) / 32
    dx, dy = (y_shift + x_shift) / 2, (y_shift - x_shift) / 2
    out = Mesh()
    for points, key, uv in mesh.faces:
        out.face([(x * xy + dx, y * xy + dy, z * sz) for x, y, z in points], key, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    source_key = _style(name)
    if owner != "RaccoonCityB42" or source_key is None:
        return None
    style, mode, coat, hair, bottom = STYLES[source_key]
    mats = _palette(images, source_key, coat, hair, bottom)
    mesh = Mesh()
    _figure(mesh, style, mode, mats)
    direction = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    mesh = _fit(mesh.transformed(direction), image, values)
    descriptions = {
        "portrait": "painted standing figurine carrying a small album",
        "lean": "painted standing figurine in a leaning pose",
        "dance": "painted standing dancer figurine with extended arm",
        "stool": "painted clothed figurine on a round teal pedestal stool",
        "barrel": "painted clothed figurine on a banded wooden barrel",
        "hatter": "painted hat-wearing figurine in a flared coat",
        "satchel": "painted traveller figurine with a small shoulder bag",
        "mandolin": "painted musician figurine with a small wooden string instrument",
        "bass": "painted musician figurine with a long-necked wooden instrument",
    }
    return mesh, descriptions[mode]
