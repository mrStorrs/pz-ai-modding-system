"""Build source-fit, tabletop-supported microscope models from the four audited views."""

import math
import hashlib
from PIL import Image
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = tuple((f"DylansRandomFurniture03_{i}" for i in range(4, 8)))
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
K = 78.383666
# Native IsSurfaceOffset placement subtracts this authored lift on the floor.
SURFACE_LIFT = 34 / 96 * 2.4494896
PREFIX = "community_microscope_"
# Axis heights are adjusted before constructing round tube sections.
HEIGHT_SCALE = 0.84
VALUES = {
    "DylansRandomFurniture03_4": (465, 962, 44, 60, 37, 112, 128, 256),
    "DylansRandomFurniture03_5": (511, 962, 42, 58, 40, 115, 128, 256),
    "DylansRandomFurniture03_6": (965, 74, 44, 74, 41, 98, 128, 256),
    "DylansRandomFurniture03_7": (711, 948, 44, 74, 38, 100, 128, 256),
}
PROPS = {
    "DylansRandomFurniture03_4": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "Microscope",
        "Facing": "S",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "Material": "Pipes",
        "PickUpWeight": "50",
        "Surface": "34",
    },
    "DylansRandomFurniture03_5": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "Microscope",
        "Facing": "E",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "Material": "Pipes",
        "PickUpWeight": "50",
        "Surface": "34",
    },
    "DylansRandomFurniture03_6": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "Microscope",
        "Facing": "N",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "Material": "Pipes",
        "PickUpWeight": "50",
        "Surface": "34",
    },
    "DylansRandomFurniture03_7": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "Microscope",
        "Facing": "W",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "Material": "Pipes",
        "PickUpWeight": "50",
        "Surface": "34",
    },
}


def _material(images, key, color):
    full = PREFIX + key
    if full not in images:
        images[full] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return full


def _median(rows):
    if not rows:
        raise ValueError("Audited microscope finish samples missing")
    return tuple((sorted(c)[len(c) // 2] for c in zip(*rows)))


def _palette(source_art):
    colors = []
    for name in NAMES:
        img = source_art[name][1]
        colors.extend((px[:3] for px in img.getdata() if px[3] >= 80))
    neutral = lambda c: max(c) - min(c) <= 26
    palette = {
        "porcelain": _median([c for c in colors if neutral(c) and sum(c) // 3 >= 168]),
        "housing": _median(
            [c for c in colors if neutral(c) and 92 <= sum(c) // 3 < 168]
        ),
        "black": _median([c for c in colors if max(c) < 64]),
        "stage": _median([c for c in colors if max(c) < 86]),
        "metal": _median([c for c in colors if neutral(c) and 65 <= sum(c) // 3 < 150]),
        "objective": _median(
            [c for c in colors if neutral(c) and 140 <= min(c) and (max(c) < 235)]
        ),
        "glass": _median(
            [
                c
                for c in colors
                if max(c) < 180
                and min(c[0], c[1]) > c[2] * 1.15
                and (abs(c[0] - c[1]) < 35)
            ]
        ),
    }
    return palette


def _tube(m, a, b, r, key, sides=10):
    m.segment(
        (a[0], a[1], a[2] * HEIGHT_SCALE),
        (b[0], b[1], b[2] * HEIGHT_SCALE),
        r,
        key,
        sides,
    )


def _box(m, x0, x1, y0, y1, z0, z1, key):
    m.box(x0, x1, y0, y1, z0 * HEIGHT_SCALE, z1 * HEIGHT_SCALE, key)


def _head_body(m, key):
    bottom = [
        (-0.065, -0.045, 0.52),
        (0.065, -0.045, 0.52),
        (0.065, 0.045, 0.52),
        (-0.065, 0.045, 0.52),
    ]
    top = [
        (-0.08, -0.085, 0.59),
        (0.08, -0.085, 0.59),
        (0.08, 0.065, 0.59),
        (-0.08, 0.065, 0.59),
    ]
    bottom = [(x, y, z * HEIGHT_SCALE) for x, y, z in bottom]
    top = [(x, y, z * HEIGHT_SCALE) for x, y, z in top]
    m.face(list(reversed(bottom)), key)
    m.face(top, key)
    for i in range(4):
        j = (i + 1) % 4
        m.face([bottom[i], bottom[j], top[j], top[i]], key)


def _octagon(cx, cy, hx, hy, cut, z):
    return [
        (cx - hx + cut, cy - hy, z),
        (cx + hx - cut, cy - hy, z),
        (cx + hx, cy - hy + cut, z),
        (cx + hx, cy + hy - cut, z),
        (cx + hx - cut, cy + hy, z),
        (cx - hx + cut, cy + hy, z),
        (cx - hx, cy + hy - cut, z),
        (cx - hx, cy - hy + cut, z),
    ]


def _base(m, porcelain, edge, stud):
    hx, hy = (0.115, 0.2)
    low = _octagon(0, 0, hx, hy, 0.028, 0)
    high = _octagon(0, 0, hx - 0.008, hy - 0.007, 0.025, 0.034 * HEIGHT_SCALE)
    m.face(list(reversed(low)), edge)
    m.face(high, porcelain)
    for i in range(8):
        j = (i + 1) % 8
        m.face([low[i], low[j], high[j], high[i]], edge)
    for x in (-0.045, 0.045):
        m.segment(
            (x, 0.066, 0.032 * HEIGHT_SCALE),
            (x, 0.066, 0.09 * HEIGHT_SCALE),
            0.014,
            stud,
            sides=8,
        )


def _loft_arm(m, centers, rx, ry, key, sides=12):
    centers = [(y, z * HEIGHT_SCALE) for y, z in centers]
    rings = []
    for i, (cy, cz) in enumerate(centers):
        before = centers[max(0, i - 1)]
        after = centers[min(len(centers) - 1, i + 1)]
        ty, tz = (after[0] - before[0], after[1] - before[1])
        ln = math.hypot(ty, tz)
        ty, tz = (ty / ln, tz / ln)
        py, pz = (-tz, ty)
        rings.append(
            [
                (
                    rx * math.cos(j * math.tau / sides),
                    cy + py * ry * math.sin(j * math.tau / sides),
                    cz + pz * ry * math.sin(j * math.tau / sides),
                )
                for j in range(sides)
            ]
        )
    start = len(m.faces)
    m.face(list(reversed(rings[0])), key)
    m.face(rings[-1], key)
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            m.face([a[j], a[k], b[k], b[j]], key)
    vol = 0
    for ps, _, _ in m.faces[start:]:
        for i in range(1, len(ps) - 1):
            a, b, c = (ps[0], ps[i], ps[i + 1])
            vol += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    if vol < 0:
        for i in range(start, len(m.faces)):
            ps, mat, uv = m.faces[i]
            m.faces[i] = (list(reversed(ps)), mat, list(reversed(uv)))


def _eyepiece(m, x, key_metal, key_dark, key_glass):
    a = (x, 0.035, 0.565)
    b = (x, 0.193, 0.74)
    c = (x, 0.215, 0.77)
    _tube(m, a, b, 0.031, key_metal, 12)
    low = (b[0], b[1], b[2] * HEIGHT_SCALE)
    high = (c[0], c[1], c[2] * HEIGHT_SCALE)
    axis = tuple((high[i] - low[i] for i in range(3)))
    length = math.sqrt(sum((v * v for v in axis)))
    axis = tuple((v / length for v in axis))
    u = (0, axis[2], -axis[1])
    v = (-1, 0, 0)

    def ring(distance, radius):
        center = tuple((low[k] + axis[k] * distance for k in range(3)))
        return [
            tuple(
                (
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / 10)
                        + v[k] * math.sin(i * math.tau / 10)
                    )
                    for k in range(3)
                )
            )
            for i in range(10)
        ]

    ol, oh, il, ih = (
        ring(-0.004, 0.035),
        ring(length, 0.035),
        ring(0.001, 0.025),
        ring(length, 0.025),
    )
    for i in range(10):
        j = (i + 1) % 10
        for points in (
            [ol[i], ol[j], oh[j], oh[i]],
            [il[j], il[i], ih[i], ih[j]],
            [oh[i], oh[j], ih[j], ih[i]],
            [ol[j], ol[i], il[i], il[j]],
        ):
            m.face(points, key_dark)
    lens_a = tuple((low[k] + axis[k] * (length - 0.01) for k in range(3)))
    lens_b = tuple((low[k] + axis[k] * (length - 0.007) for k in range(3)))
    m.segment(lens_a, lens_b, 0.0255, key_glass, sides=10)


def _focus_knob(m, side, metal, dark):
    x0 = side * 0.13
    x1 = side * 0.155
    _tube(m, (side * 0.025, 0.04, 0.28), (side * 0.136, 0.04, 0.28), 0.012, metal, 10)
    _tube(m, (x0, 0.04, 0.28), (x1, 0.04, 0.28), 0.025, dark, 12)
    _tube(m, (side * 0.15, 0.04, 0.28), (side * 0.165, 0.04, 0.28), 0.022, metal, 14)
    _tube(m, (side * 0.16, 0.04, 0.28), (side * 0.175, 0.04, 0.28), 0.019, dark, 14)


def _stage_plate(mesh, key):
    x0, x1, y0, y1 = (-0.165, 0.165, -0.015, 0.18)
    cx, cy = (-0.035, 0.08)
    angles = {i * math.tau / 12 for i in range(12)}
    angles.update(
        (
            math.atan2(y - cy, x - cx) % math.tau
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        )
    )
    outer = []
    inner = []
    for angle in sorted(angles):
        dx, dy = (math.cos(angle), math.sin(angle))
        distances = []
        if abs(dx) > 1e-10:
            distances.append(((x1 if dx > 0 else x0) - cx) / dx)
        if abs(dy) > 1e-10:
            distances.append(((y1 if dy > 0 else y0) - cy) / dy)
        distance = min(distances)
        outer.append((cx + dx * distance, cy + dy * distance))
        inner.append((cx + dx * 0.028, cy + dy * 0.028))
    z0, z1 = (0.29 * HEIGHT_SCALE, 0.33 * HEIGHT_SCALE)
    low = [(x, y, z0) for x, y in outer]
    high = [(x, y, z1) for x, y in outer]
    il = [(x, y, z0) for x, y in inner]
    ih = [(x, y, z1) for x, y in inner]
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        for points in (
            [high[i], high[j], ih[j], ih[i]],
            [low[j], low[i], il[i], il[j]],
            [low[i], low[j], high[j], high[i]],
            [il[j], il[i], ih[i], ih[j]],
        ):
            mesh.face(points, key)


def _microscope(p, images):
    mats = {k: _material(images, k, v) for k, v in p.items()}
    m = Mesh()
    _base(m, mats["porcelain"], mats["housing"], mats["stage"])
    _tube(m, (0, 0, 0.032), (0, 0, 0.295), 0.049, mats["stage"], 12)
    _loft_arm(
        m,
        [
            (-0.105, 0.05 / HEIGHT_SCALE),
            (-0.145, 0.11),
            (-0.145, 0.36),
            (-0.137, 0.4),
            (-0.105, 0.44),
            (-0.055, 0.48),
            (-0.015, 0.49),
            (0.025, 0.48),
        ],
        0.057,
        0.061,
        mats["porcelain"],
        14,
    )
    for side in (-1, 1):
        _focus_knob(m, side, mats["metal"], mats["stage"])
    stage = Mesh()
    _stage_plate(stage, mats["stage"])
    for side in (-1, 1):
        _tube(
            stage,
            (side * 0.143, 0.045, 0.331),
            (side * 0.075, 0.045, 0.331),
            0.008,
            mats["metal"],
            8,
        )
        _tube(
            stage,
            (side * 0.143, 0.095, 0.331),
            (side * 0.095, 0.095, 0.331),
            0.006,
            mats["metal"],
            8,
        )
    m.add(stage.transformed(dx=0.035, dy=-0.035, dz=-0.02 * HEIGHT_SCALE))
    _head_body(m, mats["housing"])
    _box(m, -0.07, 0.07, -0.005, 0.082, 0.49, 0.535, mats["metal"])
    _tube(m, (0, 0.025, 0.53), (0, 0.025, 0.4), 0.038, mats["stage"], 14)
    for x in (-0.04, 0.04):
        _tube(m, (x, -0.005, 0.5), (x, -0.005, 0.4), 0.01, mats["stage"], 8)
        _tube(m, (x, -0.005, 0.412), (x, -0.005, 0.312), 0.012, mats["objective"], 10)
    for x in (-0.067, 0.067):
        _eyepiece(m, x, mats["metal"], mats["stage"], mats["glass"])
    m.smooth({mats["porcelain"], mats["metal"], mats["objective"]})
    return m


def _split_paint_parts(mesh, images):
    edges = {}
    adj = [set() for _ in mesh.faces]
    for fi, (points, material, uv) in enumerate(mesh.faces):
        for j, p in enumerate(points):
            edge = tuple(sorted((p, points[(j + 1) % len(points)])))
            for other in edges.get(edge, []):
                adj[fi].add(other)
                adj[other].add(fi)
            edges.setdefault(edge, []).append(fi)
    todo = set(range(len(mesh.faces)))
    component = 0
    while todo:
        seed = min(todo)
        todo.remove(seed)
        stack = [seed]
        while stack:
            fi = stack.pop()
            ps, material, uv = mesh.faces[fi]
            key = material + "_part_" + str(component)
            images[key] = images[material]
            mesh.faces[fi] = (ps, key, uv)
            for other in adj[fi] & todo:
                todo.remove(other)
                stack.append(other)
        component += 1


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if not source_art or any((n not in source_art for n in NAMES)):
        raise ValueError("All four microscope source views are required")
    if tuple(values) != VALUES[name] or image.size != (values[2], values[3]):
        raise ValueError(
            f"Unexpected audited packing for {name}: {values}/{image.size}"
        )
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != PROPS[name]:
        raise ValueError(
            f"Unexpected audited microscope placement properties for {name}: {props}"
        )
    for other in NAMES:
        v, im = source_art[other]
        if (
            tuple(v) != VALUES[other]
            or hashlib.sha256(im.tobytes()).hexdigest() != SOURCE_SHA256[other]
        ):
            raise ValueError("Microscope source reference changed")
    if hashlib.sha256(image.tobytes()).hexdigest() != SOURCE_SHA256[name]:
        raise ValueError("Microscope source argument changed")
    mesh = _microscope(_palette(source_art), images)
    mesh = mesh.transformed(
        ROTATION[props["Facing"]],
        dx=FOOT_POSE[name]["world_dx"],
        dy=0.08 + FOOT_POSE[name]["world_dy"],
        dz=SURFACE_LIFT,
    )
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    _split_paint_parts(mesh, images)
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        if "housing" in key:
            face_key = key + "_face_" + str(fi)
            images[face_key] = images[key]
            mesh.faces[fi] = (ps, face_key, uv)
    finish_source_surfaces(
        mesh,
        canvas,
        images,
        PREFIX + name.rsplit("_", 1)[1] + "_finish_",
        accept_source_pixel=_own_finish,
        uniform_materials={
            k
            for ps, k, uv in mesh.faces
            if "glass" not in k
            and "housing" not in k
            and not ("porcelain" in k and k.endswith("_part_0"))
        },
    )
    replacements = {}
    for key in {k for ps, k, uv in mesh.faces}:
        image = images[key]
        if all((lo == hi for lo, hi in image.getextrema())):
            color = image.getpixel((0, 0))
            shared = PREFIX + "opaque_" + "".join((f"{v:02x}" for v in color))
            images.setdefault(shared, Image.new("RGBA", (1, 1), color))
            replacements[key] = shared
    mesh.faces = [(ps, replacements.get(key, key), uv) for ps, key, uv in mesh.faces]
    return (
        mesh,
        f"Microscope {props['Facing']}: Surface-compensated beveled foot, curved support arm, solid stage with optical aperture, supported twin objective barrels, hollow eyecups, recessed lenses and focus controls; {mesh.triangles()} triangles",
    )


def _own_finish(key, pixel):
    r, g, b, a = pixel
    if a < 200:
        return False
    if "porcelain" in key:
        return min(r, g, b) > 100
    if "black" in key or "stage" in key:
        return max(r, g, b) < 75
    if "objective" in key:
        return min(r, g, b) > 140 and max(r, g, b) - min(r, g, b) < 45
    if "metal" in key:
        return min(r, g, b) > 80 and max(r, g, b) - min(r, g, b) < 45
    if "housing" in key:
        return min(r, g, b) > 90 and max(r, g, b) - min(r, g, b) < 45
    if "glass" in key:
        return max(r, g, b) < 160 and (g > b * 1.1 or max(r, g, b) < 90)
    return max(r, g, b) - min(r, g, b) < 45


SOURCE_SHA256 = {
    "DylansRandomFurniture03_4": "749fbf7644be45baf7ecbdeca86de295de1a76ab3845a8b5a198a28cab2a860a",
    "DylansRandomFurniture03_5": "d8a650f72bcd623f224ad89be63b6503828f0f943ef32c35c7962dfc3f85bc70",
    "DylansRandomFurniture03_6": "ae1a3200422c63ed7cefa0acc85f2b5d167096ad8171389446c8cbe7f8fefd0e",
    "DylansRandomFurniture03_7": "a70a2c8f2600c52fc5386a24fb81940401cea5d634f7925e3f863749714e6378",
}
FOOT_POSE = {
    "DylansRandomFurniture03_4": {"world_dx": 0.021484375, "world_dy": 0.025390625},
    "DylansRandomFurniture03_5": {"world_dx": 0.06640625, "world_dy": 0.04296875},
    "DylansRandomFurniture03_6": {"world_dx": 0.044921875, "world_dy": -0.029296875},
    "DylansRandomFurniture03_7": {"world_dx": 0.04296875, "world_dy": 0.03515625},
}
