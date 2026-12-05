"""Source-fitted pottery groups and supported potted plants from Estate 39."""

import hashlib
import math
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh
from .pottery_finish import glaze, glazed_vessel

OWNER = "Estate 39"
NAMES = tuple(f"robin_garden02_{i}" for i in (22, 32, 33))
PREFIX = "estate_garden_pottery2_"
PAD = 64
K = 78.383666
EXPECTED = {
    "robin_garden02_22": (
        "4fd79ea698a4937f2e23b9058f634018a975d9350f12b9ac87752677bb1dc55f",
        (550, 370, 86, 124, 16, 119, 128, 256),
    ),
    "robin_garden02_32": (
        "6d4abce834abcac37703bcd46546836b2d01753d6e6684f6d1316c365fc3d834",
        (372, 111, 113, 138, 6, 108, 128, 256),
    ),
    "robin_garden02_33": (
        "e1e32efba6345af7313cda9f9c1641a0c7f2df40dcfebd95e60839f137485047",
        (231, 900, 68, 103, 30, 143, 128, 256),
    ),
}
PROPERTIES = {
    "BlocksPlacement": "",
    "CustomName": "Ro-Pottery",
    "IsLow": "",
    "IsMoveAble": "",
    "PickUpWeight": "30",
}


def source_texture(name, source_art, images):
    key = PREFIX + "source_" + name.rsplit("_", 1)[1]
    if key in images:
        return key
    values, crop = source_art[name]
    if tuple(values) != EXPECTED[name][1]:
        raise ValueError("Approved Estate39 atlas values changed: " + name)
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (int(values[4]), int(values[5])))
    if hashlib.sha256(canvas.tobytes()).hexdigest() != EXPECTED[name][0]:
        raise ValueError("Approved source canvas changed: " + name)
    opaque = [p[:3] for p in canvas.getdata() if p[3] >= 200]
    fallback = tuple(
        sorted(p[channel] for p in opaque)[len(opaque) // 2] for channel in range(3)
    )
    padded = Image.new("RGBA", (256, 384), fallback + (255,))
    padded.alpha_composite(canvas, (PAD, PAD))
    padded.putalpha(255)
    images[key] = padded if name.endswith(("_32","_33")) else ImageEnhance.Brightness(padded).enhance(1.25)
    return key


def ring(cx, cy, z, radius, sides):
    return [
        (
            cx + radius * math.cos(i * math.tau / sides),
            cy + radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]


def connect(mesh, lower, upper, material):
    for index in range(len(lower)):
        nxt = (index + 1) % len(lower)
        mesh.face([lower[index], lower[nxt], upper[nxt], upper[index]], material)


def fan(mesh, points, top, material):
    center = (
        sum(p[0] for p in points) / len(points),
        sum(p[1] for p in points) / len(points),
        points[0][2],
    )
    for index in range(len(points)):
        nxt = (index + 1) % len(points)
        mesh.face(
            [center, points[index], points[nxt]]
            if top
            else [center, points[nxt], points[index]],
            material,
        )


def tube_between(a, b, radius, material, sides=5):
    return MeshSegment(a, b, radius, material, sides)


def MeshSegment(a, b, radius, material, sides):
    mesh = Mesh()
    direction = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(value * value for value in direction))
    if length < 1e-8:
        raise ValueError("zero-length plant stem")
    axis = tuple(value / length for value in direction)
    reference = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * reference[2] - axis[2] * reference[1],
        axis[2] * reference[0] - axis[0] * reference[2],
        axis[0] * reference[1] - axis[1] * reference[0],
    )
    ulen = math.sqrt(sum(value * value for value in u))
    u = tuple(value / ulen for value in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rows = []
    for point in (a, b):
        rows.append(
            [
                (
                    point[0]
                    + radius
                    * (
                        u[0] * math.cos(i * math.tau / sides)
                        + v[0] * math.sin(i * math.tau / sides)
                    ),
                    point[1]
                    + radius
                    * (
                        u[1] * math.cos(i * math.tau / sides)
                        + v[1] * math.sin(i * math.tau / sides)
                    ),
                    point[2]
                    + radius
                    * (
                        u[2] * math.cos(i * math.tau / sides)
                        + v[2] * math.sin(i * math.tau / sides)
                    ),
                )
                for i in range(sides)
            ]
        )
    fan(mesh, rows[0], False, material)
    connect(mesh, rows[0], rows[1], material)
    fan(mesh, rows[1], True, material)
    return mesh


def map_screen(point, depth_sum):
    u, v = point
    difference = (u - 64) / 64
    return (
        (depth_sum + difference) / 2,
        (depth_sum - difference) / 2,
        (224 + 32 * depth_sum - v) / K,
    )


def leaf_mesh(outline, depth_sum, material, thickness, crown, slope, rear, aquatic=False):
    """Build a closed, slightly cupped leaf with a raised midrib surface."""
    center2 = (
        sum(p[0] for p in outline) / len(outline),
        sum(p[1] for p in outline) / len(outline),
    )
    center = map_screen(center2, depth_sum)
    normal = (0.5, 0.5, (K / 64) / math.sqrt(2 + (K / 64) ** 2))
    if aquatic:
        normal = (0, 0, 1)
    norm = math.sqrt(sum(v * v for v in normal))
    normal = tuple(v / norm for v in normal)

    def tilted(point):
        u, v = point
        lateral = (u - center2[0]) * slope
        rise = (v - center2[1]) * (abs(slope) * 0.65 - 0.013)
        if aquatic:
            rise = (v - center2[1]) * 0.029
        return map_screen(point, depth_sum + lateral + rise)

    edge = [tilted(point) for point in outline]
    dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
    cross = lambda a, b: (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    front = [tuple(p[i] + normal[i] * thickness / 2 for i in range(3)) for p in edge]
    front_center = tuple(
        center[i] + normal[i] * (thickness / 2 + crown) for i in range(3)
    )
    back = [tuple(p[i] - normal[i] * thickness / 2 for i in range(3)) for p in edge]
    back_center = tuple(
        center[i] - normal[i] * (thickness / 2 + crown * 0.6) for i in range(3)
    )
    if (
        dot(
            cross(
                tuple(front[1][i] - front[0][i] for i in range(3)),
                tuple(front[2][i] - front[0][i] for i in range(3)),
            ),
            normal,
        )
        < 0
    ):
        front.reverse()
        back.reverse()
    min_u, max_u = min(p[0] for p in outline), max(p[0] for p in outline)
    min_v, max_v = min(p[1] for p in outline), max(p[1] for p in outline)

    def underside_uv(point):
        x, y, z = point
        u = 64 + 64 * (x - y)
        v = 224 + 32 * (x + y) - K * z
        return (
            max(0, min(1, (u - min_u) / (max_u - min_u))),
            max(0, min(1, (v - min_v) / (max_v - min_v))),
        )

    mesh = Mesh()
    for index in range(len(front)):
        nxt = (index + 1) % len(front)
        mesh.face([front_center, front[index], front[nxt]], material)
        for points in (
            [back_center, back[nxt], back[index]],
            [front[nxt], front[index], back[index], back[nxt]],
        ):
            mesh.face(points, rear, [underside_uv(p) for p in points])
    lowest = max(outline, key=lambda p: p[1])
    return mesh, tilted(lowest)


def finish_uv(point):
    x, y, z = point
    sx = 64 + 64 * (x - y)
    sy = 224 + 32 * (x + y) - K * z
    return ((sx + PAD - 0.5) / 255, (sy + PAD - 0.5) / 383)


def project_material(mesh, material):
    result = Mesh()
    for i, (points, previous, uv) in enumerate(mesh.faces):
        field = [finish_uv(point) for point in points] if previous == material else uv
        result.face(points, previous, field, mesh.face_normals.get(i))
    return result


def add_pottery_group(mesh, images, source):
    cream = (222, 208, 178)
    clay = (153, 113, 81)
    brown = (132, 103, 78)
    shoulder = PREFIX + "brown_shoulder"
    ribbed = PREFIX + "pale_crock"
    fluted = PREFIX + "cream_flutes"
    glaze(images, shoulder, ((0.22, clay), (0.55, cream), (0.94, brown), (1, cream)))
    rings = tuple(
        (height, color)
        for index in range(6)
        for height, color in (
            (0.14 * index + 0.119, cream),
            (0.14 * index + 0.14, clay),
        )
    )
    glaze(images, ribbed, rings + ((1, cream),))
    glaze(images, fluted, ((0.10, brown), (0.92, (153, 123, 91)), (1, cream)), flutes=7)
    # The pale crock's worn rings are visible end to end on its left flank.
    strip = source.crop((10,65,21,110)).convert("RGB").convert("RGBA")
    images[ribbed] = strip
    shoulder_finish = images[shoulder].copy()
    for y in range(shoulder_finish.height):
        v = y / (shoulder_finish.height-1)
        if v < 0.49:
            sy = round(13 + v*63)
            for x in range(shoulder_finish.width):
                sx = 47 + x % 8
                shoulder_finish.putpixel((x,y),source.getpixel((sx,sy))[:3]+(255,))
    images[shoulder] = shoulder_finish
    # Rear brown-shouldered jar; its lower foot is occluded by the two foreground pieces.
    back_jar = [
        (0.00, 0.145),
        (0.035, 0.185),
        (0.16, 0.245),
        (0.31, 0.270),
        (0.44, 0.251),
        (0.55, 0.205),
        (0.62, 0.145),
        (0.67, 0.122),
        (0.73, 0.125),
        (0.75, 0.145),
        (0.75, 0.112),
        (0.72, 0.095),
        (0.65, 0.103),
        (0.58, 0.151),
        (0.48, 0.196),
        (0.34, 0.218),
        (0.20, 0.192),
        (0.10, 0.142),
        (0.07, 0.035),
    ]
    back_jar = [(z * 1.32, r * 1.30) for z, r in back_jar]
    mesh.add(glazed_vessel(-0.285, -0.285, back_jar, shoulder))
    # Ribbed pale storage crock, broad shoulders and a small exposed clay lip.
    front_crock = [
        (0, 0.115),
        (0.025, 0.153),
        (0.10, 0.188),
        (0.22, 0.198),
        (0.38, 0.194),
        (0.51, 0.174),
        (0.57, 0.145),
        (0.59, 0.164),
        (0.615, 0.168),
        (0.625, 0.135),
        (0.60, 0.112),
        (0.55, 0.109),
        (0.48, 0.142),
        (0.36, 0.163),
        (0.23, 0.159),
        (0.12, 0.130),
        (0.08, 0.04),
    ]
    front_crock = [(z, r * 1.20) for z, r in front_crock]
    mesh.add(glazed_vessel(-0.008, 0.434, front_crock, ribbed))
    # Narrow-necked, fluted oval vase with rounded body and open mouth.
    front_vase = [
        (0, 0.090),
        (0.025, 0.124),
        (0.13, 0.160),
        (0.29, 0.179),
        (0.46, 0.164),
        (0.59, 0.126),
        (0.69, 0.085),
        (0.76, 0.068),
        (0.79, 0.074),
        (0.80, 0.093),
        (0.82, 0.101),
        (0.83, 0.071),
        (0.80, 0.052),
        (0.75, 0.051),
        (0.67, 0.071),
        (0.58, 0.100),
        (0.45, 0.131),
        (0.31, 0.143),
        (0.18, 0.126),
        (0.10, 0.081),
        (0.075, 0.026),
    ]
    front_vase = [(z * (0.78 if 0.13 <= z <= 0.69 else 1), r * 1.25)
                  for z,r in front_vase]
    vase = glazed_vessel(0.356, 0.120, front_vase, fluted, 32)
    for index,(points,material,uv) in enumerate(vase.faces):
        if material != fluted:
            continue
        shaped = []
        for x,y,z in points:
            dx,dy = x-0.356,y-0.120
            ripple = 1 + 0.048 * math.cos(16*math.atan2(dy,dx)) if 0.025 <= z <= 0.76 else 1
            shaped.append((0.356+dx*ripple,0.120+dy*ripple,z))
        vase.faces[index] = shaped,material,uv
    mesh.add(vase)


LEAVES_32 = [
    [
        (29, 112),
        (32, 109),
        (37, 108),
        (42, 111),
        (47, 116),
        (47, 120),
        (43, 123),
        (38, 120),
        (33, 117),
    ],
    [
        (29, 130),
        (31, 126),
        (37, 124),
        (43, 127),
        (50, 132),
        (51, 137),
        (47, 142),
        (41, 145),
        (35, 142),
        (30, 137),
    ],
    [
        (46, 129),
        (50, 125),
        (57, 121),
        (64, 119),
        (71, 121),
        (78, 123),
        (83, 127),
        (79, 132),
        (72, 136),
        (64, 138),
        (56, 135),
        (50, 132),
    ],
    [
        (72, 127),
        (77, 122),
        (84, 119),
        (91, 118),
        (97, 120),
        (101, 123),
        (98, 128),
        (93, 132),
        (86, 135),
        (80, 134),
        (75, 131),
    ],
    [
        (83, 138),
        (88, 134),
        (95, 134),
        (106, 138),
        (110, 144),
        (108, 149),
        (104, 153),
        (93, 153),
        (87, 149),
        (83, 144),
    ],
    [
        (14, 153),
        (16, 148),
        (21, 145),
        (28, 145),
        (35, 148),
        (41, 152),
        (44, 158),
        (42, 164),
        (37, 169),
        (31, 172),
        (25, 170),
        (20, 166),
        (16, 161),
    ],
    [
        (43, 168),
        (47, 163),
        (53, 160),
        (59, 160),
        (65, 163),
        (68, 168),
        (67, 174),
        (63, 180),
        (57, 184),
        (51, 183),
        (46, 179),
        (43, 174),
    ],
    [
        (76, 170),
        (81, 166),
        (88, 165),
        (96, 167),
        (102, 171),
        (106, 177),
        (108, 184),
        (106, 190),
        (102, 196),
        (96, 198),
        (90, 195),
        (84, 190),
        (79, 184),
        (77, 177),
    ],
]


LEAVES_33 = [
    [
        (45, 165),
        (48, 160),
        (54, 158),
        (60, 159),
        (65, 163),
        (65, 168),
        (61, 171),
        (55, 171),
        (49, 169),
    ],
    [
        (65, 166),
        (68, 161),
        (73, 159),
        (79, 160),
        (84, 164),
        (84, 168),
        (80, 171),
        (74, 172),
        (69, 170),
    ],
    [
        (84, 169),
        (87, 163),
        (92, 161),
        (98, 163),
        (102, 167),
        (102, 171),
        (98, 174),
        (92, 174),
        (87, 172),
    ],
    [
        (31, 177),
        (33, 172),
        (38, 169),
        (44, 170),
        (49, 174),
        (49, 178),
        (45, 182),
        (39, 183),
        (34, 181),
    ],
    [
        (49, 177),
        (52, 172),
        (58, 171),
        (64, 173),
        (68, 177),
        (67, 181),
        (63, 184),
        (57, 184),
        (52, 182),
    ],
    [
        (68, 178),
        (72, 173),
        (78, 172),
        (84, 174),
        (88, 178),
        (87, 183),
        (82, 185),
        (76, 184),
        (71, 182),
    ],
    [
        (87, 179),
        (90, 174),
        (95, 173),
        (97, 175),
        (97, 179),
        (97, 183),
        (97, 186),
        (94, 185),
        (90, 183),
    ],
    [
        (37, 187),
        (40, 182),
        (45, 181),
        (51, 183),
        (55, 187),
        (54, 191),
        (50, 194),
        (44, 193),
        (39, 191),
    ],
    [
        (55, 188),
        (59, 183),
        (65, 182),
        (71, 184),
        (75, 188),
        (74, 193),
        (69, 196),
        (63, 195),
        (58, 192),
    ],
    [
        (73, 189),
        (77, 184),
        (83, 183),
        (89, 185),
        (93, 189),
        (92, 194),
        (87, 197),
        (81, 196),
        (76, 193),
    ],
]


def add_plant(
    mesh,
    material,
    leaves,
    depth_sum,
    root_pixel,
    soil_z,
    leaf_thickness,
    leaf_bulge,
    stem_radius,
    rear,
    stem,
):
    root = map_screen(root_pixel, depth_sum)
    root = (root[0], root[1], soil_z)
    for index, original_outline in enumerate(leaves):
        outline = [
            (
                point[0]
                + (5 if leaves is LEAVES_32 and index == 7 and point[0] >= 101 else 0),
                point[1],
            )
            for point in original_outline
        ]
        leaf_depth = (
            depth_sum
            + 0.22 * math.sin(index * 2.37)
            + (index - (len(leaves) - 1) / 2) * 0.024
        )
        slope = 0.016 * math.sin(index * 2.39 + 0.5)
        blade, attach = leaf_mesh(
            outline, leaf_depth, material, leaf_thickness, leaf_bulge, slope, rear, leaves is LEAVES_33
        )
        mesh.add(blade)
        # Every stalk begins inside the modeled soil/water fill and overlaps its blade base.
        stalk_base = root
        if leaves is LEAVES_33:
            dx, dy = attach[0]-0.225, attach[1]-0.225
            factor = min(1, 0.184 / max(0.001,math.hypot(dx,dy)))
            stalk_base = (0.225+dx*factor, 0.225+dy*factor, soil_z)
        mesh.add(
            tube_between(
                stalk_base,
                (attach[0], attach[1], attach[2] + 0.012),
                stem_radius,
                stem,
                6,
            )
        )


def _planter_finishes(name, images, floral):
    ceramic = PREFIX + name + "_wrap"
    brown, cream = (128, 86, 51), (224, 207, 169)
    glaze(
        images,
        ceramic,
        (
            (0.17, (117, 133, 91)),
            (0.33, (176, 151, 111)),
            (0.78, cream),
            (0.86, (197, 170, 127)),
            (1, brown),
        ),
    )
    if floral:
        texture = images[ceramic]
        for x in (0, 16, 32):
            for dx in range(-7, 8):
                for dy in range(-18, 19):
                    u, v = dx / 7, dy / 18
                    angle = math.atan2(v, u)
                    distance = math.hypot(u, v)
                    petals = 0.23 + 0.65 * max(0, math.cos(6 * angle)) ** 1.2
                    if distance < petals:
                        texture.putpixel(
                            ((x + dx) % texture.width, 43 + dy), (*brown, 255)
                        )
    rear = PREFIX + name + "_leaf_underside"
    stem = PREFIX + name + "_stem"
    fill = PREFIX + name + "_fill"
    leaf_color = (72, 107, 75) if floral else (99, 112, 62)
    underside = Image.new("RGBA", (20, 24))
    for y in range(underside.height):
        for x in range(underside.width):
            from_center = abs(x - 9.5)
            midvein = 15 * math.exp(-from_center / 1.25)
            branch = 8 * math.exp(-(((y + 0.7 * from_center) % 5 - 2) ** 2))
            shade = round(midvein + branch) - (x * y % 5)
            underside.putpixel((x, y), (*(c + shade for c in leaf_color), 255))
    images[rear] = underside
    images[stem] = Image.new(
        "RGBA", (4, 4), (83, 118, 82, 255) if floral else (105, 130, 70, 255)
    )
    surface = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            ripples = round(9 * math.sin(y * 1.7 + x * 0.23))
            grains = (19 * x + 17 * y + 31 * x * y) % 27 - 13
            base, delta = (
                ((80, 152, 148), ripples) if floral else ((64, 52, 37), grains)
            )
            surface.putpixel((x, y), (*(c + delta for c in base), 255))
    images[fill] = surface
    return ceramic, rear, stem, fill


def add_planter32(mesh, material, finishes):
    ceramic, rear, stem, fill = finishes
    cx = cy = 0.1875
    profile = [
        (0, 0.225),
        (0.025, 0.265),
        (0.10, 0.301),
        (0.22, 0.319),
        (0.34, 0.315),
        (0.42, 0.294),
        (0.45, 0.311),
        (0.472, 0.315),
        (0.48, 0.280),
        (0.46, 0.252),
        (0.42, 0.251),
        (0.35, 0.258),
        (0.24, 0.264),
        (0.14, 0.251),
        (0.08, 0.211),
        (0.075, 0.07),
    ]
    mesh.add(glazed_vessel(cx, cy, profile, ceramic, 16))
    # The dark root mass is recessed below the brown-and-white rolled rim.
    soil = Mesh()
    soil.frustum(cx, cy, 0.405, 0.248, 0.246, 0.028, fill, 14)
    mesh.add(soil)
    add_plant(
        mesh,
        material,
        LEAVES_32,
        0.375,
        (64, 202),
        0.414,
        0.025,
        0.040,
        0.006,
        rear,
        stem,
    )


def add_planter33(mesh, material, finishes):
    ceramic, rear, stem, fill = finishes
    cx = cy = 0.225
    profile = [
        (0, 0.195),
        (0.025, 0.235),
        (0.09, 0.272),
        (0.20, 0.296),
        (0.31, 0.294),
        (0.40, 0.270),
        (0.435, 0.281),
        (0.455, 0.287),
        (0.463, 0.252),
        (0.44, 0.225),
        (0.40, 0.220),
        (0.34, 0.226),
        (0.25, 0.238),
        (0.16, 0.235),
        (0.09, 0.198),
        (0.075, 0.055),
    ]
    mesh.add(glazed_vessel(cx, cy, profile, ceramic, 16))
    water = Mesh()
    water.frustum(cx, cy, 0.382, 0.226, 0.224, 0.018, fill, 14)
    mesh.add(water)
    add_plant(
        mesh,
        material,
        LEAVES_33,
        0.45,
        (64, 191),
        0.383,
        0.023,
        0.027,
        0.006,
        rear,
        stem,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All assigned Estate39 pottery sources are required")
    if props != PROPERTIES:
        raise ValueError("Pottery metadata changed")
    material = source_texture(name, source_art, {} if name.endswith("_22") else images)
    mesh = Mesh()
    if name.endswith("_22"):
        add_pottery_group(mesh, images, image)
        return (
            mesh,
            "Three open vessels with continuous brown glaze, cream rings and vertical fluting",
        )
    elif name.endswith("_32"):
        finishes = _planter_finishes(name, images, False)
        ceramic, rear, stem, fill = finishes
        # Sample the glaze below the soil line, including the rim and stained foot.
        strip = image.crop((49,104,65,133)).convert("RGB").convert("RGBA")
        wrap = Image.new("RGBA", (64,strip.height))
        for i in range(4):
            wrap.paste(strip if i % 2 == 0 else strip.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (16*i,0))
        images[ceramic] = wrap
        soil = [p for p in image.crop((37,90,79,103)).getdata()
                if p[3] == 255 and p[0] > p[1]*1.12 and p[1] > p[2]*1.1 and p[0] < 105]
        surface = Image.new("RGBA",(8,8))
        surface.putdata([soil[i % len(soil)] for i in range(64)])
        images[fill] = surface
        add_planter32(mesh, material, finishes)
        description = "Broad cream planter with brown rim, recessed soil, eight individually supported broad green leaves and stalks"
    else:
        finishes = _planter_finishes(name, images, True)
        ceramic, rear, stem, fill = finishes
        # One full frontal blossom repeats around the circumference without pinching its petals.
        tile = Image.new("RGBA",(22,32))
        for x in range(tile.width):
            px = 15+x
            curve = round(2*((px-32)/17)**2)
            for y in range(tile.height):
                tile.putpixel((x,y),image.getpixel((px,65+y-curve))[:3]+(255,))
        wrap = Image.new("RGBA",(tile.width*6,tile.height))
        for i in range(6):
            wrap.paste(tile,(i*tile.width,0))
        images[ceramic] = wrap
        # Keep the reflected water colors without baking the upright stems into the surface.
        water = Image.new("RGBA",(32,12))
        for row in range(water.height):
            y = 56 + row//2
            reflection = [image.getpixel((x,y)) for x in range(10,58)]
            reflection = [c for c in reflection if c[3]==255 and c[2]>=c[1] and c[2]>c[0]*1.25]
            for x in range(water.width):
                water.putpixel((x,row),reflection[x*(len(reflection)-1)//(water.width-1)])
        images[fill] = water
        add_planter33(mesh, material, finishes)
        description = "Round floral ceramic planter with brown rim, visible blue water, and ten compact individually supported oval leaves"
    output = project_material(mesh, material)
    if output.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {output.triangles()}")
    return output, description
