"""Source-shaped perforated grocery cages with a continuous structural shell."""

import math
from functools import lru_cache
from PIL import Image
from model_geometry import Mesh
from raccoon_seafood_sign1 import triangulate
from cathaya_radioactive_barrel import expose, median
from cathaya_military_crate1 import _visible_groups
import numpy as np
from PIL import ImageFilter

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {f"cathaya_furniture_01_{i}" for i in (60, 61, 62, 63)}
HALF = 0.40625
HEIGHT = 1.365
SX = 1.0828714915364859
SY = 0.8033455879916782
SZ = 1.0022252801184175


@lru_cache(maxsize=8)
def _triangulated(outer, holes):
    return triangulate(list(outer), [list(h) for h in holes])


def _sheet(mesh, axis, plane, u0, u1, z0, z1, thickness, holes, mat, inner=None):
    outer = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
    rings = [outer] + [list(reversed(h)) for h in holes]
    poly, tri = _triangulated(tuple(rings[0]), tuple(tuple(h) for h in rings[1:]))

    def p(q, d):
        u, z = q
        return (plane + d, u, z) if axis == "x" else (u, plane + d, z)

    def face(ps, want, material=None):
        a, b, c = ps[:3]
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        if sum(n[i] * want[i] for i in range(3)) < 0:
            ps = list(reversed(ps))
        mesh.face(ps, material or mat)

    normal = (1, 0, 0) if axis == "x" else (0, -1, 0)
    frontmat = mat if plane > 0 or inner is None else inner
    backmat = mat if plane < 0 or inner is None else inner
    for t in tri:
        face(
            [p(poly[i], thickness / 2) for i in t],
            normal if axis == "x" else tuple(-n for n in normal),
            frontmat,
        )
        face(
            [p(poly[i], -thickness / 2) for i in t],
            tuple(-n for n in normal) if axis == "x" else normal,
            backmat,
        )
    for ring in rings:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            du, dz = b[0] - a[0], b[1] - a[1]
            want = (0, dz, -du) if axis == "x" else (dz, 0, -du)
            face(
                [
                    p(a, -thickness / 2),
                    p(b, -thickness / 2),
                    p(b, thickness / 2),
                    p(a, thickness / 2),
                ],
                want,
                inner,
            )


HANDLES = [
    (-0.0030525470145305335, 0.5689430085698629),
    (-1.7033614112168898e-05, 1.2444089550693358),
]


def _slot(axis, u, z, extra=0):
    divisor = SY if axis == "x" else SX
    a, b = (0.071 + extra) / divisor, (0.024 + extra) / SZ
    return [
        (u - a * 0.78, z - b),
        (u + a * 0.78, z - b),
        (u + a, z - b * 0.5),
        (u + a, z + b * 0.5),
        (u + a * 0.78, z + b),
        (u - a * 0.78, z + b),
        (u - a, z + b * 0.5),
        (u - a, z - b * 0.5),
    ]


def _holes(axis):
    centers = [
        (0.11109981045879234, 0.12162560793000916),
        (-0.2018651018276071, 0.1290604522077435),
        (-0.00570250361957706, 0.158205678032956),
        (-0.13067158494010572, 0.19659495634476892),
        (0.19755826564512735, 0.20076325834794057),
        (-0.22760057542166987, 0.2373544070591785),
        (0.08317838300484821, 0.241455773825452),
        (-0.30147601889356335, 0.28913994014129485),
        (-0.013811838677272684, 0.29259497957531727),
        (0.29699773534952406, 0.29259497957531727),
        (0.17788057299021032, 0.32209420894441493),
        (-0.1280381244076801, 0.3293319530356146),
        (-0.1969330897574876, 0.36902646062012723),
        (0.08317838300484821, 0.36902646062012684),
        (0.25952424060870466, 0.39431873591507144),
        (-0.2871479179632498, 0.40652114943456213),
        (-0.010160232534970585, 0.4095510232781526),
        (-0.10198476747920078, 0.4417725662686463),
        (0.11109981045879234, 0.796530006589839),
        (-0.20199952567255083, 0.8033343498392087),
        (-0.0050251613973582646, 0.8325625627742242),
        (-0.13067158494010572, 0.8714993550045989),
        (0.19713773438092536, 0.8753770864382879),
        (-0.22382372364186512, 0.9151903543296941),
        (0.08525304015312893, 0.9184018835055363),
        (-0.3013283065128384, 0.9638123509449092),
        (-0.013811838677272684, 0.9667228610111797),
        (0.29699773534952406, 0.9674993782351472),
        (0.1780939475386884, 0.9964074251416007),
        (-0.12649422268825175, 1.006878796266454),
        (-0.1969330897574876, 1.0439308592799574),
        (0.08046536981094281, 1.0443992347483824),
        (0.25952424060870466, 1.0722956847416798),
        (-0.2871479179632498, 1.081425548094392),
        (-0.01077394785300461, 1.087193961758151),
        (-0.10198476747920078, 1.1166769649284758),
    ]
    divisor = SY if axis == "x" else SX
    result = [
        [
            (
                u + 0.029 / divisor * math.cos(math.tau * j / 8),
                z + 0.029 / SZ * math.sin(math.tau * j / 8),
            )
            for j in range(8)
        ]
        for u, z in centers
    ]
    for u, z in [
        (-0.0030525470145305335, 0.5689430085698629),
        (-1.7033614112168898e-05, 1.2444089550693358),
    ]:
        result.append(_slot(axis, u, z))
    return result


def _finish(mesh, name, values, image, images):
    entries = []
    groups = {}
    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    for i, (ps, mat, uv) in enumerate(mesh.faces):
        points = np.array(ps)
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        normal /= np.linalg.norm(normal)
        group = (mat, tuple(np.round(normal, 5)))
        groups.setdefault(group, len(groups))
        entries.append((ps, normal, groups[group], mat))
    bounds = {}
    for ps, normal, group, mat in entries:
        for x, y, z in ps:
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            if group not in bounds:
                bounds[group] = [u, v, u, v]
            else:
                b = bounds[group]
                b[0] = min(b[0], u)
                b[1] = min(b[1], v)
                b[2] = max(b[2], u)
                b[3] = max(b[3], v)
    bounds = {
        g: (math.floor(a) - 2, math.floor(b) - 2, math.ceil(c) + 2, math.ceil(d) + 2)
        for g, (a, b, c, d) in bounds.items()
    }
    owners = _visible_groups([(p, n, g) for p, n, g, m in entries])
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    new = []
    empty_groups = set()
    for index, (ps, normal, group, mat) in enumerate(entries):
        mesh.face_normals[index] = [tuple(normal)] * len(ps)
        if (
            normal @ camera > 0
            and max(abs(normal)) > 0.99999
            and group not in empty_groups
        ):
            key = "cathaya_grocery_paint_" + name + "_" + str(group)
            left, top, right, bottom = bounds[group]
            width, height = right - left, bottom - top
            if key not in images:
                pixels = [
                    canvas.getpixel((x, y))[:3]
                    for y in range(256)
                    for x in range(128)
                    if owners[y, x] == group and canvas.getpixel((x, y))[3] >= 128
                ]
                if not pixels:
                    empty_groups.add(group)
                    new.append((ps, mat, mesh.faces[index][2]))
                    continue
                fallback = median(pixels)
                visible = Image.fromarray(np.uint8(owners == group) * 255).filter(
                    ImageFilter.MaxFilter(3)
                )
                field = Image.new("RGBA", (width, height))
                field.putdata(
                    [
                        expose(
                            (
                                canvas.getpixel((x, y))[:3]
                                if 0 <= x < 128
                                and 0 <= y < 256
                                and visible.getpixel((x, y))
                                and canvas.getpixel((x, y))[3] >= 128
                                else fallback
                            ),
                            normal,
                        )
                        for y in range(top, bottom)
                        for x in range(left, right)
                    ]
                )
                images[key] = field
            uv = [
                (
                    (64 + 64 * (x - y) - left - 0.5) / (width - 1),
                    (224 + 32 * (x + y) - 78.383666 * z - top - 0.5) / (height - 1),
                )
                for x, y, z in ps
            ]
            if not all(0 <= u <= 1 and 0 <= v <= 1 for u, v in uv):
                raise ValueError("Grocery finish field does not contain real geometry")
            new.append((ps, key, uv))
        else:
            new.append((ps, mat, mesh.faces[index][2]))
    mesh.faces = new


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = "box1" if int(name.rsplit("_", 1)[1]) < 62 else "box2"
    if (
        props.get("GroupName") != "Groceries"
        or props.get("CustomName") != expected
        or props.get("Facing") not in ("S", "E")
    ):
        raise ValueError("Grocery cage identity changed")
    if image.size != (104, 159) or tuple(values[-2:]) != (128, 256):
        raise ValueError("Grocery cage source packing changed")
    pixels = [p[:3] for p in image.getdata() if p[3] >= 128]
    gray = expected == "box2"
    metal = median(
        [
            p
            for p in pixels
            if (max(p) - min(p) < 12 if gray else p[1] > p[0] * 1.08)
            and 40 < p[1] < 125
        ]
    )
    red = median(
        [p for p in pixels if p[0] > p[1] * 1.4 and p[0] > p[2] * 1.3 and p[0] > 65]
    )
    wood = median(
        [
            p
            for p in pixels
            if p[0] > p[1] * 1.08
            and p[0] < p[1] * 1.8
            and p[1] > p[2] * 1.6
            and 35 < p[0] < 110
        ]
    )
    prefix = "cathaya_grocery_cage_" + expected + "_"
    for label, rgb in [
        ("metal", metal),
        ("red", red),
        ("wood", wood),
        ("inner", tuple(round(c * 0.48) for c in metal)),
    ]:
        images.setdefault(
            prefix + label,
            Image.new("RGBA", (8, 8), expose(rgb, (0.70710678, 0.70710678, 0))),
        )
    mesh = Mesh()
    m = prefix + "metal"
    for axis, plane in [
        ("x", -HALF + 0.006),
        ("x", HALF - 0.006),
        ("y", -HALF + 0.006),
    ]:
        _sheet(
            mesh,
            axis,
            plane,
            -HALF + 0.018,
            HALF - 0.018,
            0.035,
            HEIGHT,
            0.012,
            _holes(axis),
            m,
            prefix + "inner",
        )
        for (lo, hi), (u, z) in zip([(0.47, 0.675), (1.145, HEIGHT)], HANDLES):
            _sheet(
                mesh,
                axis,
                plane + math.copysign(0.017, plane),
                -HALF + 0.012,
                HALF - 0.012,
                lo,
                hi,
                0.055,
                [_slot(axis, u, z, 0.004)],
                m,
            )
    for x in (-HALF + 0.025, HALF - 0.025):
        for y in (-HALF + 0.025, HALF - 0.025):
            mesh.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, HEIGHT, m)
    mesh.box(-HALF + 0.02, HALF - 0.02, -HALF + 0.02, HALF - 0.02, 0, 0.075, m)
    redholes = [[(-0.29, 0.22), (0.29, 0.22), (0.29, 1.18), (-0.29, 1.18)]]
    _sheet(
        mesh,
        "y",
        HALF - 0.005,
        -HALF + 0.025,
        HALF - 0.025,
        0.12,
        1.29,
        0.04,
        redholes,
        prefix + "red",
    )
    for i in range(7):
        lo = -0.29 + i * 0.58 / 7
        hi = lo + 0.58 / 7 - 0.006
        mesh.box(lo, hi, HALF - 0.02, HALF + 0.01, 0.215, 1.185, prefix + "wood")
    mesh.faces = [
        ([(x * SX, y * SY, z * SZ) for x, y, z in ps], mat, uv)
        for ps, mat, uv in mesh.faces
    ]
    if props["Facing"] == "E":
        mesh = mesh.transformed(270)
    uc = values[4] + (
        51.26271984957248 if props["Facing"] == "E" else 52.64855105492455
    )
    vf = 252.74678209779623 if props["Facing"] == "E" else 252.7767483366628
    su = (vf - 224) / 32 - HALF * (SX + SY)
    diff = (uc - 64) / 64
    dx, dy = (su + diff) / 2, (su - diff) / 2
    mesh = mesh.transformed(dx=dx, dy=dy)
    _finish(mesh, name, values, image, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"Grocery cage overbudget {mesh.triangles()}")
    return (
        mesh,
        "Real open grocery cage, source-positioned round through-holes and two open handle slots on each of three finite metal sides, solid supported floor and posts, red framed seven-slat access panel",
    )
