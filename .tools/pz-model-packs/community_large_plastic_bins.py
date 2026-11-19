"""Source-fitted hard-plastic bin shells with distinct bag and lid tops."""

import math
from PIL import Image
from statistics import median
from cathaya_radioactive_barrel import sample, field_uv, padded
from nearest_pixels import nearest_pixels
import numpy as np
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = ("trash_containers_tk_01_8", "trash_containers_tk_01_9")
PREFIX = "community_large_plastic_bin_"
VALUES = {
    "trash_containers_tk_01_8": (529, 463, 84, 107, 22, 133, 128, 256),
    "trash_containers_tk_01_9": (89, 899, 84, 105, 22, 135, 128, 256),
}
PROPS = {
    "trash_containers_tk_01_8": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "ContainerCapacity": "20",
        "CustomName": "Large Plastic Bin",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTrashCan": "",
        "Material": "PlasticHard",
        "Material2": "PlasticBag",
        "PickUpWeight": "30",
        "container": "bin",
        "solidtrans": "",
    },
    "trash_containers_tk_01_9": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "ContainerCapacity": "20",
        "CustomName": "Large Plastic Bin",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTrashCan": "",
        "Material": "PlasticHard",
        "Material2": "Wood",
        "Material3": "MetalScrap",
        "PickUpWeight": "30",
        "container": "bin",
        "solidtrans": "",
    },
}

CX = CY = 0.0
BODY_BOTTOM = 0.0
BODY_TOP = 0.715
RIM_INNER = 0.35
SIDES = 24
RIM_PROFILE = [
    (0.342, 0.695),
    (0.405, 0.695),
    (0.44, 0.715),
    (0.455, 0.745),
    (0.455, 0.865),
    (0.44, 0.905),
    (0.365, 0.905),
    (0.35, 0.875),
    (0.322, 0.710),
]
BODY_PROFILE = [
    (0.30, 0.0),
    (0.32, 0.025),
    (0.335, 0.07),
    (0.34, 0.14),
    (0.35, BODY_TOP),
]


def _source_materials(name, source_art, images):
    image = source_art[name][1]
    pixels = [p for p in image.getdata() if p[3] >= 192]
    body = [
        image.getpixel((x, y))
        for y in range(48, min(96, image.height))
        for x in range(12, 72)
        if image.getpixel((x, y))[3] >= 192 and max(image.getpixel((x, y))[:3]) < 85
    ]
    rgb = tuple(median([p[c] for p in body or pixels]) for c in range(3))
    colors = {
        "body": rgb,
        "rim": rgb,
        "handles": rgb,
        "foot": tuple(c * 0.75 for c in rgb),
        "inside": tuple(c * 0.55 for c in rgb),
        "inner_floor": tuple(c * 0.55 for c in rgb),
        "inner_shoulder": rgb,
    }
    for part, color in colors.items():
        images[PREFIX + name + "_" + part] = Image.new(
            "RGBA",
            (1, 1),
            tuple(
                min(255, round(c / (0.65 + 0.35 * 0.7 / math.sqrt(2)))) for c in color
            )
            + (255,),
        )


def _ring(cx, cy, r, z, n=SIDES):
    return [
        (cx + r * math.cos(i * math.tau / n), cy + r * math.sin(i * math.tau / n), z)
        for i in range(n)
    ]


def _uv_cylinder(m, lower, upper, material, uv0=0.0, uv1=1.0, height_in_v=False):
    a = lower
    b = upper
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        if height_in_v:
            uv = [(i / n, uv1), ((i + 1) / n, uv1), ((i + 1) / n, uv0), (i / n, uv0)]
        else:
            uv = [(uv0, i / n), (uv0, (i + 1) / n), (uv1, (i + 1) / n), (uv1, i / n)]
        m.face([a[i], a[j], b[j], b[i]], material, uv)


def _top_disk(m, cx, cy, center_z, r, material, n=SIDES):
    ring = _ring(cx, cy, r, center_z, n)
    m.face(
        ring,
        material,
        [(0.5 + (p[0] - cx) / (2 * r), 0.5 + (p[1] - cy) / (2 * r)) for p in ring],
    )


def _body(m, mat):
    outer = [_ring(CX, CY, r, z) for r, z in BODY_PROFILE]
    ob = outer[0]
    ot = outer[-1]
    it = _ring(CX, CY, 0.325, BODY_TOP)
    ib = _ring(CX, CY, 0.265, 0.10)
    for lower, upper in zip(outer, outer[1:]):
        z0 = lower[0][2]
        z1 = upper[0][2]
        t0 = (z0 - BODY_BOTTOM) / (BODY_TOP - BODY_BOTTOM)
        t1 = (z1 - BODY_BOTTOM) / (BODY_TOP - BODY_BOTTOM)
        material = mat["foot"] if z1 <= 0.07 else mat["body"]
        _uv_cylinder(m, lower, upper, material, 1.0 - t1, 1.0 - t0, True)
    # The inner wall and floor form a real open bin cavity behind the top insert.
    _uv_cylinder(m, it, ib, mat["inside"], 1.0, 0.0)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        m.face([ot[i], ot[j], it[j], it[i]], mat["inner_shoulder"])
    m.face(list(reversed(ob)), mat["foot"])
    _top_disk(m, CX, CY, 0.10, 0.265, mat["inner_floor"])


def _rim(m, mat):
    # A closed revolved section: outer wall, top lip, inner wall, and underside.
    rings = [_ring(CX, CY, r, z) for r, z in RIM_PROFILE]
    for i in range(len(RIM_PROFILE)):
        j = (i + 1) % len(RIM_PROFILE)
        _uv_cylinder(
            m,
            rings[i],
            rings[j],
            mat["rim"],
            i / len(RIM_PROFILE),
            (i + 1) / len(RIM_PROFILE),
        )


def _handle_tabs(m, mat):
    for side in (-1, 1):
        # The opposing ears sit on the two screen-horizontal diagonals of the round bin.
        angle = -45 if side > 0 else 135
        radial = (side / math.sqrt(2), -side / math.sqrt(2))
        center = (CX + radial[0] * 0.405, CY + radial[1] * 0.405)
        tab = Mesh()
        tab.box(-0.055, 0.055, -0.083, 0.083, 0.695, 0.79, mat["handles"])
        tab = tab.transformed(angle, center[0], center[1])
        m.add(tab)
        tangent = (side / math.sqrt(2), side / math.sqrt(2))
        pin = (CX + radial[0] * 0.43, CY + radial[1] * 0.43, 0.745)
        pin_a = (pin[0] - tangent[0] * 0.09, pin[1] - tangent[1] * 0.09, pin[2])
        pin_b = (pin[0] + tangent[0] * 0.09, pin[1] + tangent[1] * 0.09, pin[2])
        m.segment(pin_a, pin_b, 0.014, mat["foot"], 12)


def _pixels(triangle, width, height):
    a, b, c = np.array(triangle)
    left = max(0, math.floor(min(a[0], b[0], c[0])))
    right = min(width, math.ceil(max(a[0], b[0], c[0])))
    top = max(0, math.floor(min(a[1], b[1], c[1])))
    bottom = min(height, math.ceil(max(a[1], b[1], c[1])))
    if right <= left or bottom <= top:
        return
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-12:
        return
    for y in range(top, bottom):
        for x in range(left, right):
            wa = (
                (b[1] - c[1]) * (x + 0.5 - c[0]) + (c[0] - b[0]) * (y + 0.5 - c[1])
            ) / den
            wb = (
                (c[1] - a[1]) * (x + 0.5 - c[0]) + (a[0] - c[0]) * (y + 0.5 - c[1])
            ) / den
            if min(wa, wb, 1 - wa - wb) >= -1e-8:
                yield x, y, np.array((wa, wb, 1 - wa - wb))


def _finish(mesh, name, values, image, images):
    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    light = np.array((0.3, 0.4, 0.8660254))
    owners = {}
    depth = {}
    triangles = []
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    for fi, (points, key, uv) in enumerate(mesh.faces):
        ps = np.array(points)
        nn = np.cross(ps[1] - ps[0], ps[2] - ps[0])
        nn /= np.linalg.norm(nn)
        normals = np.array(mesh.face_normals.get(fi, [nn] * len(ps)))
        for j in range(1, len(ps) - 1):
            ids = [0, j, j + 1]
            p = ps[ids]
            n = normals[ids]
            t = np.array(uv)[ids]
            triangles.append((p, n, t, key, nn))
            if nn @ camera <= 0:
                continue
            projected = np.array(
                [
                    (
                        64 + 64 * (x - y) - values[4],
                        224 + 32 * (x + y) - 78.383666 * z - values[5],
                    )
                    for x, y, z in p
                ]
            )
            zz = p @ camera
            for x, y, w in _pixels(projected, image.width, image.height):
                d = w @ zz
                if d > depth.get((x, y), -math.inf):
                    depth[x, y] = d
                    owners[x, y] = key
    sizes = {"body": (96, 96), "rim": (144, 96), "inside": (96, 96)}
    keys = {PREFIX + name + "_" + part: size for part, size in sizes.items()}
    fields = {
        key: Image.new("RGBA", size, images[key].getpixel((0, 0)))
        for key, size in keys.items()
    }
    observed = {key: {} for key in fields}
    targets = {key: {} for key in fields}
    for p, n, uv, key, normal in triangles:
        if key not in fields or normal @ camera <= 0:
            continue
        field = fields[key]
        width, height = field.size
        lighting = 0.65 + 0.35 * np.maximum(0, n @ light)
        for xx, yy, w in _pixels(uv * np.array((width, height)), width, height):
            x, y, z = w @ p
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            shade = w @ lighting
            targets[key][xx, yy] = shade
            owner = (int(math.floor(u - values[4])), int(math.floor(v - values[5])))
            if owners.get(owner) != key:
                continue
            rgb, alpha = sample(canvas, u, v)
            if alpha < 0.5:
                continue
            observed[key][xx, yy] = rgb
            field.putpixel(
                (xx, yy),
                tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
            )
    for key, field in fields.items():
        seeds = list(observed[key])
        if seeds:
            near = nearest_pixels(seeds, field.width, field.height)
            for (x, y), shade in targets[key].items():
                if (x, y) not in observed[key]:
                    rgb = observed[key][near[y * field.width + x]]
                    field.putpixel(
                        (x, y),
                        tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
                    )
        part = key.rsplit("_", 1)[1]
        images[key] = padded(field, part == "body")
        if part in {"rim", "inside"}:
            images[key].paste(
                field.crop((0, field.height - 1, field.width, field.height)), (1, 0)
            )
            images[key].paste(field.crop((0, 0, field.width, 1)), (1, field.height + 1))
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        if key in keys:
            width, height = keys[key]
            mesh.faces[fi] = (ps, key, [field_uv(u, v, width, height) for u, v in uv])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if not source_art or any(n not in source_art for n in NAMES):
        raise ValueError("Both bin originals are required to build the family")
    if tuple(values) != VALUES[name] or image.size != (values[2], values[3]):
        raise ValueError(f"Unexpected source packing for {name}: {values}/{image.size}")
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != PROPS[name]:
        raise ValueError(f"Unexpected audited bin properties for {name}: {props}")
    _source_materials(name, source_art, images)
    keys = {
        part: PREFIX + name + "_" + part
        for part in (
            "body",
            "inside",
            "inner_floor",
            "inner_shoulder",
            "rim",
            "handles",
            "foot",
        )
    }
    m = Mesh()
    _body(m, keys)
    _rim(m, keys)
    _handle_tabs(m, keys)
    if name.endswith("_9"):
        m.faces = [
            (
                [
                    (x, y, BODY_TOP + (z - BODY_TOP) * 0.87 if z > BODY_TOP else z)
                    for x, y, z in ps
                ],
                key,
                uv,
            )
            for ps, key, uv in m.faces
        ]
    m.smooth({keys["body"], keys["rim"], keys["inside"]})
    _finish(m, name, values, image, images)
    top_kind = (
        "source black liner finish following the real open interior"
        if name.endswith("_8")
        else "uncovered open interior"
    )
    return (
        m,
        f"Large Plastic Bin {name[-1]}: hollow tapered plastic body, rolled rim, molded side ears and floor-standing base; {top_kind}; {m.triangles()} triangles",
    )
