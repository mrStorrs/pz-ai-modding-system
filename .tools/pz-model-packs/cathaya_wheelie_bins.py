"""Shared reference-shaped wheelie bins with supported running gear and original paint."""

import math
from collections import Counter
from functools import partial
import numpy as np
from PIL import Image, ImageFilter
from model_geometry import Mesh
from cathaya_radioactive_barrel import expose, median
from cathaya_military_crate1 import _visible_groups

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {f"cathaya_furniture_01_{i}" for i in range(16, 32)}
TURN = {"S": 0, "E": 270, "N": 180, "W": 90}
PROFILES = {
    "front": (1.106, 1.028, 0.067, 1.0, 1.0),
    "rear": (1.0090000000000001, 1.02, 0, 0.994, 0.92),
}


def volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return total


def validate_shell(mesh, label):
    directed = Counter()
    for points, _, _ in mesh.faces:
        for a, b in zip(points, points[1:] + points[:1]):
            a = tuple(round(q, 7) for q in a)
            b = tuple(round(q, 7) for q in b)
            directed[a, b] += 1
    undirected = Counter()
    for (a, b), count in directed.items():
        undirected[tuple(sorted((a, b)))] += count
    if any(
        count != 2 or directed[a, b] != directed[b, a]
        for (a, b), count in undirected.items()
    ):
        raise ValueError(f"{label} has an open edge or inconsistent directed pair")
    signed = volume(mesh)
    if signed <= 0:
        raise ValueError(f"{label} has non-positive outward volume {signed}")
    triangles = []
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            triangles.append(
                tuple(
                    sorted(
                        tuple(round(v, 7) for v in p)
                        for p in (points[0], points[i], points[i + 1])
                    )
                )
            )
    if len(triangles) != len(set(triangles)):
        raise ValueError(f"{label} has duplicate triangles")
    return signed


def loop(hx, hy, ch, z, cx=0.0, cy=0.0):
    points = [
        (cx - hx + ch, cy - hy, z),
        (cx + hx - ch, cy - hy, z),
        (cx + hx, cy - hy + ch, z),
        (cx + hx, cy + hy - ch, z),
        (cx + hx - ch, cy + hy, z),
        (cx - hx + ch, cy + hy, z),
        (cx - hx, cy + hy - ch, z),
        (cx - hx, cy - hy + ch, z),
    ]
    return points


def scaled_loop(shape, *args, **kwargs):
    return [(x * shape[0], y * shape[1], z) for x, y, z in loop(*args, **kwargs)]


def connect(mesh, lower, upper, key):
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        mesh.face([lower[i], lower[j], upper[j], upper[i]], key)


def body_shell(body_key, base=0.067, shape=(1, 1)):
    ring = partial(scaled_loop, shape)
    mesh = Mesh()
    outer = [
        ring(0.16, 0.245, 0.035, base),
        ring(0.164, 0.249, 0.025, base + 0.03),
        ring(0.20, 0.30, 0.02, 0.80),
        ring(0.20, 0.30, 0.02, 0.82),
    ]
    for lo, hi in zip(outer, outer[1:]):
        connect(mesh, lo, hi, body_key)
    mesh.face(list(reversed(outer[0])), body_key)
    inner_top = ring(0.165, 0.265, 0.03, 0.82)
    connect(mesh, outer[-1], inner_top, body_key)
    inner_bottom = ring(0.13, 0.23, 0.025, max(base + 0.025, 0.04))
    connect(mesh, inner_top, inner_bottom, body_key)
    mesh.face(inner_bottom, body_key)
    validate_shell(mesh, "hollow bin body")
    return mesh


def lid_shell(lid_key, well_key, shape=(1, 1)):
    ring = partial(scaled_loop, shape)
    mesh = Mesh()
    bottom = ring(0.215, 0.315, 0.02, 0.80)
    shoulder = ring(0.215, 0.315, 0.02, 0.84)
    panel = ring(0.185, 0.285, 0.015, 0.86)
    slot = ring(0.055, 0.023, 0.012, 0.86, cy=0.21)
    slot_bottom = ring(0.050, 0.019, 0.01, 0.835, cy=0.21)
    connect(mesh, bottom, shoulder, lid_key)
    mesh.face(list(reversed(bottom)), lid_key)
    connect(mesh, shoulder, panel, lid_key)
    connect(mesh, panel, slot, lid_key)
    connect(mesh, slot, slot_bottom, well_key)
    mesh.face(slot_bottom, well_key)
    validate_shell(mesh, "closed lid with recessed handhold")
    return mesh


def cylinder_x(mesh, cx, cy, cz, radius, half_length, key, sides=12):
    left = [
        (
            cx - half_length,
            cy + radius * math.cos(i * math.tau / sides),
            cz + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    right = [
        (
            cx + half_length,
            cy + radius * math.cos(i * math.tau / sides),
            cz + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    mesh.face(list(reversed(left)), key)
    mesh.face(right, key)
    connect(mesh, left, right, key)


def torus_x(mesh, cx, cy, cz, major, tube, key, sides=16, rings=8):
    rows = []
    for i in range(sides):
        angle = i * math.tau / sides
        rows.append(
            [
                (
                    cx + tube * math.sin(j * math.tau / rings),
                    cy
                    + (major + tube * math.cos(j * math.tau / rings)) * math.cos(angle),
                    cz
                    + (major + tube * math.cos(j * math.tau / rings)) * math.sin(angle),
                )
                for j in range(rings)
            ]
        )
    for i in range(sides):
        k = (i + 1) % sides
        for j in range(rings):
            l = (j + 1) % rings
            mesh.face([rows[i][j], rows[k][j], rows[k][l], rows[i][l]], key)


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
        if "tire" not in mat and "round" not in mat:
            mesh.face_normals[index] = [tuple(normal)] * len(ps)
        if (
            normal @ camera > 0
            and max(abs(normal)) > 0.80
            and "tire" not in mat
            and "round" not in mat
            and group not in empty_groups
        ):
            key = "cathaya_bin_paint_" + name + "_" + str(group)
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
                raise ValueError("Bin finish field does not contain real geometry")
            new.append((ps, key, uv))
        else:
            new.append((ps, mat, mesh.faces[index][2]))
    mesh.faces = new


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "Bin" or props.get("Facing") not in TURN:
        raise ValueError("Wheelie bin identity changed")
    index = int(name.rsplit("_", 1)[1])
    kind = (index - 16) // 4
    if (
        props.get("GroupName")
        != ["Hazardous", "Recyclable", "Kitchenwaste", "Otherwaste"][kind]
    ):
        raise ValueError("Wheelie bin group changed")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Wheelie bin source packing changed")
    pixels = [p[:3] for p in image.getdata() if p[3] >= 128]

    def colored(p):
        r, g, b = p
        return (
            (r > g * 1.35 and r > b * 1.5)
            if kind == 0
            else (
                (g > r * 1.3 and b > r * 1.3)
                if kind == 1
                else (
                    (g > r * 1.5 and g > b * 1.5)
                    if kind == 2
                    else (max(p) - min(p) < 14)
                )
            )
        )

    selected = [p for p in pixels if colored(p) and max(p) > 35 and max(p) < 220]
    body_rgb = median(selected)
    tops = [
        image.getpixel((x, y))[:3]
        for y in range(min(25, image.height))
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 128 and colored(image.getpixel((x, y))[:3])
    ]
    lid_rgb = median(tops)
    low = [
        image.getpixel((x, y))[:3]
        for y in range(image.height - 17, image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 128
    ]
    tire_rgb = tuple(round(c * 0.75) for c in median(low))
    prefix = "cathaya_bin_" + name + "_"
    keys = {}
    for label, rgb in [
        ("body", body_rgb),
        ("lid", lid_rgb),
        ("well", tuple(round(c * 0.5) for c in lid_rgb)),
        ("tire", tire_rgb),
        ("round_hub", tuple(min(255, c + 12) for c in tire_rgb)),
        ("round_handle", body_rgb),
    ]:
        keys[label] = prefix + label
        images.setdefault(
            keys[label],
            Image.new("RGBA", (8, 8), expose(rgb, (0.70710678, 0.70710678, 0))),
        )
    rear_view = props["Facing"] in ("N", "W")
    body_factor, size, base, xshape, yshape = PROFILES["rear" if rear_view else "front"]
    mesh = Mesh()
    for part in [
        body_shell(keys["body"], base, (xshape, yshape)),
        lid_shell(keys["lid"], keys["well"], (xshape, yshape)),
    ]:
        part.faces = [
            ([(x, y, z * body_factor) for x, y, z in ps], m, uv)
            for ps, m, uv in part.faces
        ]
        mesh.add(part)
    tires = Mesh()
    for x in (-0.21, 0.21):
        torus_x(tires, x, -0.25, 0.061, 0.052, 0.018, keys["tire"])
    tires.faces = [
        ([(x, y, max(0, z)) for x, y, z in ps], m, uv) for ps, m, uv in tires.faces
    ]
    tires.smooth({keys["tire"]})
    mesh.add(tires)
    axle = Mesh()
    cylinder_x(axle, 0, -0.25, 0.061, 0.014, 0.23, keys["round_hub"])
    mesh.add(axle)
    for x in (-0.21, 0.21):
        hub = Mesh()
        cylinder_x(hub, x, -0.25, 0.061, 0.041, 0.021, keys["round_hub"])
        mesh.add(hub)
    for x in (-0.16, 0.16):
        mesh.box(x - 0.025, x + 0.025, -0.30, -0.20, 0.03, 0.17, keys["body"])
    if not rear_view:
        mesh.box(-0.17, 0.17, -0.268, -0.22, 0, 0.135, keys["body"])
    handle = Mesh()
    cylinder_x(
        handle, 0, -0.26, 0.86 * body_factor + 0.052, 0.026, 0.17, keys["round_handle"]
    )
    mesh.add(handle)
    for x in (-0.145, 0.145):
        mesh.box(
            x - 0.02,
            x + 0.02,
            -0.29,
            -0.21,
            0.8 * body_factor,
            0.86 * body_factor + 0.044,
            keys["body"],
        )
    canonical = mesh.transformed(scale=size)

    def placed(facing, v, im):
        result = canonical.transformed(TURN[facing])
        points = [p for ps, mat, uv in result.faces for p in ps]
        uu = [64 + 64 * (x - y) for x, y, z in points]
        vv = [224 + 32 * (x + y) - 78.383666 * z for x, y, z in points]
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(im, tuple(v[4:6]))
        left, top, right, bottom = (
            canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
        )
        du = (left + right) / 2 - (min(uu) + max(uu)) / 2
        dv = bottom - 0.5 - max(vv)
        return result.transformed(
            dx=(du / 64 + dv / 32) / 2, dy=(dv / 32 - du / 64) / 2
        )

    facing = props["Facing"]
    mesh = placed(facing, values, image)
    _finish(mesh, name, values, image, images)
    opposite = f"cathaya_furniture_01_{16+4*kind+((index-16)%4+2)%4}"
    if source_art is None or opposite not in source_art:
        raise ValueError(
            "Original opposite bin facing required for observed reverse finish"
        )
    ov, oi = source_art[opposite]
    ref = placed({"S": "N", "E": "W", "N": "S", "W": "E"}[facing], ov, oi)
    _finish(ref, opposite + "_for_" + name, ov, oi, images)
    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    faces = []
    for i, (ps, mat, uv) in enumerate(mesh.faces):
        points = np.array(ps)
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        normal /= np.linalg.norm(normal)
        if normal @ camera <= 0 and ref.faces[i][1].startswith("cathaya_bin_paint_"):
            mat, uv = ref.faces[i][1:]
        faces.append((ps, mat, uv))
    mesh.faces = faces

    return (
        mesh,
        "Shared tapered wheelie bin, real recessed closed lid and connected raised rear handle, paired compressed tire contact patches, continuous axle and body-mounted brackets, original own-facing paint and markings",
    )
