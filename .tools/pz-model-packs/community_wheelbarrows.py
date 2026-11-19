"""Source-shaped empty and lightly loaded green wheelbarrows."""

import math
import hashlib

from PIL import Image

from model_geometry import Mesh


PREFIX = "community_wheelbarrows"
OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {
    "DylansGardenStuff01_2",
    "DylansGardenStuff01_3",
    "DylansGardenStuff01_6",
    "DylansGardenStuff01_7",
}
FACING = {
    "DylansGardenStuff01_2": "S",
    "DylansGardenStuff01_3": "E",
    "DylansGardenStuff01_6": "N",
    "DylansGardenStuff01_7": "W",
}
# Source projections reject the draft's 45-degree rear rotations.
ROTATION = {"N": 270, "E": 0, "S": 90, "W": 180}


def _ring_face(mesh, points, material, reverse=False):
    mesh.face(list(reversed(points)) if reverse else points, material)


def _cut_corners(points, cut):
    result = []
    for i, corner in enumerate(points):
        previous = points[(i - 1) % len(points)]
        following = points[(i + 1) % len(points)]
        for neighbor in (previous, following):
            length = math.hypot(neighbor[0] - corner[0], neighbor[1] - corner[1])
            t = min(0.22, cut / length)
            result.append(
                (
                    corner[0] + (neighbor[0] - corner[0]) * t,
                    corner[1] + (neighbor[1] - corner[1]) * t,
                    corner[2],
                )
            )
    return result


def _tray(mesh, materials):
    green, inside, rim, dark, back = materials
    outer_bottom = _cut_corners(
        [
            (-0.34, -0.205, 0.48),
            (0.30, -0.17, 0.48),
            (0.30, 0.17, 0.48),
            (-0.34, 0.205, 0.48),
        ],
        0.035,
    )
    outer_top = _cut_corners(
        [
            (-0.49, -0.30, 0.79),
            (0.40, -0.235, 0.79),
            (0.40, 0.235, 0.79),
            (-0.49, 0.30, 0.79),
        ],
        0.075,
    )
    inner_top = _cut_corners(
        [
            (-0.435, -0.25, 0.785),
            (0.34, -0.19, 0.785),
            (0.34, 0.19, 0.785),
            (-0.435, 0.25, 0.785),
        ],
        0.055,
    )
    inner_bottom = _cut_corners(
        [
            (-0.30, -0.16, 0.515),
            (0.255, -0.13, 0.515),
            (0.255, 0.13, 0.515),
            (-0.30, 0.16, 0.515),
        ],
        0.030,
    )
    _ring_face(mesh, outer_bottom, dark, reverse=True)
    _ring_face(mesh, inner_bottom, inside)
    for i in range(len(outer_bottom)):
        j = (i + 1) % len(outer_bottom)
        mesh.face([outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]], green)
        mesh.face([outer_top[i], outer_top[j], inner_top[j], inner_top[i]], rim)
        mesh.face(
            [inner_top[i], inner_top[j], inner_bottom[j], inner_bottom[i]],
            (
                back
                if inner_top[i][0] == inner_top[j][0] == min(p[0] for p in inner_top)
                else inside
            ),
        )


def _cylinder_y(mesh, x, y0, y1, z, radius, material, sides=12):
    low = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y0,
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    high = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y1,
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    mesh.face(low, material)
    mesh.face(list(reversed(high)), material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([low[i], high[i], high[j], low[j]], material)


def _wheel(mesh, tire, hub, bolt):
    x, z, major, tube, radial, section = 0.475, 0.16, 0.126, 0.034, 16, 8
    rows = []
    for i in range(radial):
        phi = i * math.tau / radial
        row = []
        for j in range(section):
            psi = j * math.tau / section
            r = major + tube * math.cos(psi)
            height = z + r * math.sin(phi)
            row.append(
                (
                    x + r * math.cos(phi),
                    tube * math.sin(psi),
                    0.0 if height < 0.02 else height,
                )
            )
        rows.append(row)
    for i in range(radial):
        ni = (i + 1) % radial
        for j in range(section):
            nj = (j + 1) % section
            points = [rows[i][j], rows[i][nj], rows[ni][nj], rows[ni][j]]
            if sum(p[2] == 0 for p in points) == 3:
                while points[3][2] == 0:
                    points = points[1:] + points[:1]
            mesh.face([points[0], points[1], points[2]], tire)
            mesh.face([points[0], points[2], points[3]], tire)
    _cylinder_y(mesh, x, -0.038, -0.018, z, 0.105, hub, 12)
    _cylinder_y(mesh, x, 0.018, 0.038, z, 0.105, hub, 12)
    _cylinder_y(mesh, x, -0.041, 0.041, z, 0.022, bolt, 10)


def _cargo(mesh, materials):
    light, dark, ochre = materials
    sticks = [
        ((-0.12, -0.09, 0.276), (0.10, 0.08, 0.301), 0.009),
        ((-0.18, 0.06, 0.276), (0.12, -0.025, 0.300), 0.007),
        ((-0.07, 0.02, 0.277), (0.02, -0.11, 0.300), 0.006),
        ((-0.16, -0.025, 0.277), (0.08, 0.12, 0.300), 0.006),
    ]
    for start, end, radius in sticks:
        mesh.segment(start, end, radius, dark, sides=5)
    for x, y, z, rx, ry, rz, color in [
        (-0.07, -0.045, 0.290, 0.085, 0.055, 0.018, light),
        (0.035, 0.04, 0.290, 0.070, 0.048, 0.018, ochre),
        (-0.13, 0.07, 0.289, 0.050, 0.040, 0.018, light),
        (0.11, -0.02, 0.289, 0.045, 0.035, 0.018, ochre),
    ]:
        mesh.ellipsoid(x, y, z, rx, ry, rz, color, sides=8, rings=4)


def _build(images, name, source):
    from statistics import median

    pixels = [p[:3] for p in source.getdata() if p[3] >= 200]
    green = [
        p for p in pixels if p[1] > p[0] * 1.3 and p[1] > p[2] * 1.15 and p[1] > 35
    ]
    dark = [p for p in pixels if max(p) < 75 and max(p) - min(p) < 22]
    if not green or not dark:
        raise ValueError("Missing original wheelbarrow coatings")

    def coating(role, samples):
        rgb = tuple(round(median(p[c] for p in samples)) for c in range(3))
        key = PREFIX + "_" + name + "_" + role
        images[key] = Image.new("RGBA", (1, 1), rgb + (255,))
        return key

    steel = [
        p
        for p in pixels
        if max(p) < 100 and p[1] > p[0] * 1.05 and p[1] <= p[0] * 1.6 and p[1] >= p[2]
    ]
    if not steel:
        steel = dark
    shell = coating("shell", green)
    inside = coating("inside", green)
    back = coating("back", green)
    underside = coating("underside", sorted(green, key=sum)[: max(1, len(green) // 2)])
    handle = coating("handle", dark)
    frame = coating("frame", steel)
    rim = coating("rim", sorted(green, key=sum)[len(green) // 2 :])
    tire = coating("tire", dark)
    hub = coating("hub", dark)
    bolt = coating("bolt", dark)
    axle = coating("axle", steel)
    mesh = Mesh()
    tray = Mesh()
    _tray(tray, (shell, inside, rim, underside, back))
    tray.faces = [
        ([(x, y, z * 0.53) for x, y, z in ps], k, uv) for ps, k, uv in tray.faces
    ]
    mesh.add(tray)
    for side in (-1, 1):
        y = side * 0.235
        start = (-0.44, y, 0.49 * 0.53)
        end = (-1.02, side * 0.27, 0.64 if name.endswith(("_6", "_7")) else 0.51)
        mesh.segment(start, end, 0.018, handle, sides=6)
        mesh.segment(start, (0.31, side * 0.09, 0.28 * 0.53), 0.020, frame, sides=6)
        t = 0.84
        grip = tuple(a + (b - a) * t for a, b in zip(start, end))
        mesh.segment(grip, end, 0.023, bolt, sides=6)
        mesh.segment(
            (-0.30, side * 0.18, 0.255),
            (-0.42, side * 0.27, 0.045),
            0.015,
            frame,
            sides=6,
        )
        mesh.segment(
            (-0.42, side * 0.27, 0.045), (-0.42, side * 0.27, 0), 0.014, bolt, sides=6
        )
        mesh.segment(
            (0.18, side * 0.11, 0.38 * 0.53),
            (0.475, side * 0.055, 0.16),
            0.018,
            frame,
            sides=6,
        )
    for side in (-1, 1):
        guard = [
            (0.18, side * 0.11, 0.38 * 0.53),
            (0.53, side * 0.095, 0.045),
            (0.66, side * 0.055, 0.055),
            (0.69, 0, 0.06),
        ]
        for a, b in zip(guard, guard[1:]):
            mesh.segment(a, b, 0.014, frame, sides=6)
    stand = [
        (-0.42, -0.27, 0.045),
        (-0.44, -0.23, 0.03),
        (-0.44, 0.23, 0.03),
        (-0.42, 0.27, 0.045),
    ]
    for a, b in zip(stand, stand[1:]):
        mesh.segment(a, b, 0.014, frame, sides=6)
    mesh.segment(
        (-0.32, -0.22, 0.42 * 0.53), (-0.32, 0.22, 0.42 * 0.53), 0.015, frame, sides=6
    )
    mesh.segment(
        (0.05, -0.16, 0.36 * 0.53), (0.05, 0.16, 0.36 * 0.53), 0.015, frame, sides=6
    )
    mesh.segment((0.475, -0.055, 0.16), (0.475, 0.055, 0.16), 0.025, bolt, sides=8)
    _wheel(mesh, tire, hub, axle)
    if name.endswith("_2"):
        brown = [
            p for p in pixels if p[0] > p[1] * 1.1 and p[0] > p[2] * 1.4 and p[1] > 30
        ]
        if not brown:
            raise ValueError("Missing original ochre load")
        brown.sort(key=sum)
        cargo = Mesh()
        _cargo(
            cargo,
            (
                coating("load_light", brown[len(brown) // 2 :]),
                coating("load_dark", brown[: max(1, len(brown) // 2)]),
                coating("load_ochre", brown),
            ),
        )
        mesh.add(cargo.transformed(dx=-0.10, dy=0.05))
    return mesh


def _fit_source_camera(mesh, name, values, image):
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    bounds = canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = bounds
    vertices = [p for ps, k, uv in mesh.faces for p in ps]
    us = [64 + 64 * (x - y) for x, y, z in vertices]
    scale = (
        (x1 - x0) / (max(us) - min(us)) * (1.05 if name.endswith(("_6", "_7")) else 1.0)
    )
    scaled = mesh.transformed(scale=scale)
    ps = [p for qs, k, uv in scaled.faces for p in qs]
    uu = [64 + 64 * (x - y) for x, y, z in ps]
    vv = [224 + 32 * (x + y) - 78.383666 * z for x, y, z in ps]
    du = (x0 + x1 - min(uu) - max(uu)) / 128
    dv = (y1 - max(vv)) / 32
    u, v = {
        "DylansGardenStuff01_2": (-3, -1),
        "DylansGardenStuff01_3": (3, -1),
        "DylansGardenStuff01_6": (-1, 3),
        "DylansGardenStuff01_7": (1, 3),
    }[name]
    du += u / 64
    dv += v / 32
    return scaled.transformed(dx=(du + dv) / 2, dy=(dv - du) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original != SOURCE[name]["properties"]
        or list(values) != SOURCE[name]["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != SOURCE[name]["rgba_sha256"]
    ):
        raise ValueError("Original wheelbarrow metadata/pixels changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All original wheelbarrow sources required")
    for n in NAMES:
        v, im = source_art[n]
        if (
            list(v) != SOURCE[n]["values"]
            or im.mode != "RGBA"
            or hashlib.sha256(im.tobytes()).hexdigest() != SOURCE[n]["rgba_sha256"]
        ):
            raise ValueError("Original matching wheelbarrow source changed")
    mesh = _build(images, name, image).transformed(ROTATION[props["Facing"]])
    mesh = _fit_source_camera(mesh, name, values, image)
    triangles = Mesh()
    for ps, key, uv in mesh.faces:
        for j in range(1, len(ps) - 1):
            triangles.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    mesh = triangles
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))

    def own(key, p):
        r, g, b, a = p
        if a < 128:
            return False
        if key.endswith("_back"):
            return (g > r * 1.2 and g > b * 1.1) or (
                max(r, g, b) - min(r, g, b) < 22 and g > 80
            )
        if key.endswith(("_shell", "_inside", "_rim", "_underside")):
            return g > r * 1.2 and g > b * 1.1
        if "_load_" in key:
            return r > g * 1.1 and r > b * 1.3
        if key.endswith(("_hub", "_axle")):
            return False
        if key.endswith("_tire"):
            return max(r, g, b) < 180 and max(r, g, b) - min(r, g, b) < 22
        if key.endswith(("_handle", "_tire", "_bolt")):
            return max(r, g, b) < 100 and max(r, g, b) - min(r, g, b) < 22
        return max(r, g, b) < 100

    finish_source_surfaces(
        mesh,
        canvas,
        images,
        PREFIX + "_" + name + "_finish_",
        uniform_materials={
            k for k in images if not k.endswith(("_shell", "_inside", "_back"))
        },
        accept_source_pixel=own,
    )
    mesh.faces = [
        (ps, k, [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv)
        for ps, k, uv in mesh.faces
    ]
    return (
        mesh,
        "Source-shaped open green wheelbarrow with real cavity, connected frame/handles, supported hubs/tire and finite three-point floor contact; only source2 has the small ochre load",
    )


SOURCE = {
    "DylansGardenStuff01_2": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Wheelbarrow",
            "Facing": "S",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "solidtrans": "",
        },
        "values": [855, 212, 113, 90, 9, 137, 128, 256],
        "rgba_sha256": "82561446778195f06d404a31e44ad3133fd8effe119763c85307a2dc3c115128",
    },
    "DylansGardenStuff01_3": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Wheelbarrow",
            "Facing": "E",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "solidtrans": "",
        },
        "values": [705, 392, 113, 90, 2, 137, 128, 256],
        "rgba_sha256": "4d0e40a1e816f8681dae4e36e56edbe46b31ec7a419ebe8f8bd5969cf0630e3c",
    },
    "DylansGardenStuff01_6": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Wheelbarrow",
            "Facing": "N",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "solidtrans": "",
        },
        "values": [855, 304, 112, 66, 4, 163, 128, 256],
        "rgba_sha256": "f6efea1ea9da217085d0a0c2459273a96b471795a6cf4e9bcb4672729854dcc8",
    },
    "DylansGardenStuff01_7": {
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Wheelbarrow",
            "Facing": "W",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "solidtrans": "",
        },
        "values": [820, 372, 112, 66, 14, 163, 128, 256],
        "rgba_sha256": "9c23b09e18c353b2f9f6c10bdd0cf1b23e147b2920a11c51ea45fc158c65c77b",
    },
}
