"""Hollow, source-finished Cathaya green ammunition crate."""

import math

from PIL import Image, ImageFilter
import numpy as np

from model_geometry import Mesh
from cathaya_radioactive_barrel import expose, median


PREFIX = "cathaya_military_crate1_"
OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {f"cathaya_furniture_01_{i}" for i in (124, 125)}
CAMERA = (0.6123724357, 0.6123724357, 0.5)


def _visible_groups(faces):
    depth = np.full((256, 128), -np.inf)
    groups = np.full((256, 128), -1, dtype=int)
    for ps, normal, group in faces:
        ps = np.array(ps)
        normal = np.array(normal)
        if normal @ np.array(CAMERA) <= 0:
            continue
        x = 64 + 64 * (ps[:, 0] - ps[:, 1])
        y = 224 + 32 * (ps[:, 0] + ps[:, 1]) - 78.383666 * ps[:, 2]
        z = ps @ np.array(CAMERA)
        for j in range(1, len(ps) - 1):
            ids = [0, j, j + 1]
            xx = x[ids]
            yy = y[ids]
            lo = np.maximum(0, np.floor((xx.min(), yy.min())).astype(int))
            hi = np.minimum((128, 256), np.ceil((xx.max(), yy.max())).astype(int))
            if np.any(hi <= lo):
                continue
            gx, gy = np.meshgrid(
                np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5
            )
            den = (yy[1] - yy[2]) * (xx[0] - xx[2]) + (xx[2] - xx[1]) * (yy[0] - yy[2])
            if abs(den) < 1e-9:
                continue
            a = ((yy[1] - yy[2]) * (gx - xx[2]) + (xx[2] - xx[1]) * (gy - yy[2])) / den
            b = ((yy[2] - yy[0]) * (gx - xx[2]) + (xx[0] - xx[2]) * (gy - yy[2])) / den
            c = 1 - a - b
            weights = np.stack((a, b, c), axis=-1)
            zz = weights @ z[ids]
            view = depth[lo[1] : hi[1], lo[0] : hi[0]]
            mask = (np.min(weights, axis=-1) >= -1e-8) & (zz > view)
            view[mask] = zz[mask]
            target = groups[lo[1] : hi[1], lo[0] : hi[0]]
            target[mask] = group
    return groups


def _material(images, key, rgb):
    name = PREFIX + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return name


def _median(image, predicate, fallback):
    channels = [[], [], []]
    for r, g, b, a in image.getdata():
        if a >= 180 and predicate(r, g, b):
            for index, value in enumerate((r, g, b)):
                channels[index].append(value)
    if not channels[0]:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in channels)


def _normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    n = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(value * value for value in n))
    if length < 1e-10:
        raise ValueError("Degenerate ammo-crate surface")
    return tuple(value / length for value in n)


def _source_uv(point, values, size):
    x, y, z = point
    px = 64.0 + 64.0 * (x - y) - values[4]
    py = 224.0 + 32.0 * (x + y) - 78.383666 * z - values[5]
    return (px + 3 - 0.5) / (size[0] + 5), (py + 3 - 0.5) / (size[1] + 5)


def _shell(values, image, images, facing):
    green = _median(image, lambda r, g, b: g > r * 1.35 and g > b * 2.0, (42, 83, 2))
    inside = _median(
        image, lambda r, g, b: g > r * 1.4 and g > b * 2 and g < 65, (24, 59, 3)
    )
    deep = _median(
        image, lambda r, g, b: g > r * 1.25 and g > b * 2 and g < 38, (17, 42, 2)
    )
    wood = _material(images, "crate_green", green)
    interior = _material(images, "crate_inside", inside)
    shadow = _material(images, "crate_cavity_floor", deep)
    art = PREFIX + ("124" if facing == "E" else "125") + "_source"

    mesh = Mesh()
    x0, x1 = -0.4870568656325635, 0.4870568656325635
    y0, y1 = -0.2475086828988723, 0.2475086828988723
    thickness = 0.035
    rim_z = 0.41438301003915595
    ix0, ix1 = x0 + thickness, x1 - thickness
    iy0, iy1 = y0 + thickness, y1 - thickness
    inner_floor = 0.24

    rib_profile = (
        (0.00, 0.000),
        (0.13, 0.000),
        (0.135, 0.006),
        (0.15, 0.006),
        (0.155, 0.000),
        (0.225, 0.000),
        (0.230, 0.006),
        (0.245, 0.006),
        (0.250, 0.000),
        (0.315, 0.000),
        (0.320, 0.006),
        (0.335, 0.006),
        (0.340, 0.000),
        (rim_z, 0.000),
    )

    def outline(left, right, front, back, corner, z):
        return [
            (left + corner, front, z),
            (right - corner, front, z),
            (right, front + corner, z),
            (right, back - corner, z),
            (right - corner, back, z),
            (left + corner, back, z),
            (left, back - corner, z),
            (left, front + corner, z),
        ]

    faces = []
    outer_rings = []
    for z, b in rib_profile:
        factor = 0.950302944135065 + (1 - 0.950302944135065) * z / rim_z
        outer_rings.append(
            outline(
                x0 * factor - b,
                x1 * factor + b,
                y0 * factor - b,
                y1 * factor + b,
                0.015,
                z,
            )
        )

    for lower, upper in zip(outer_rings, outer_rings[1:]):
        for index in range(8):
            nxt = (index + 1) % 8
            edge_mid = tuple(
                (lower[index][axis] + lower[nxt][axis]) / 2 for axis in range(2)
            )
            center = ((x0 + x1) / 2, (y0 + y1) / 2)
            expected = (edge_mid[0] - center[0], edge_mid[1] - center[1], 0)
            faces.append(
                ([lower[index], lower[nxt], upper[nxt], upper[index]], expected, wood)
            )

    inner_ring = outline(ix0, ix1, iy0, iy1, 0.018, inner_floor)
    rim_inner = outline(ix0, ix1, iy0, iy1, 0.018, rim_z)
    outer_top = outer_rings[-1]
    for index in range(8):
        nxt = (index + 1) % 8
        edge_mid = tuple(
            (inner_ring[index][axis] + inner_ring[nxt][axis]) / 2 for axis in range(2)
        )
        center = ((ix0 + ix1) / 2, (iy0 + iy1) / 2)
        inward = (center[0] - edge_mid[0], center[1] - edge_mid[1], 0)
        faces.append(
            (
                [inner_ring[index], inner_ring[nxt], rim_inner[nxt], rim_inner[index]],
                inward,
                interior,
            )
        )
        faces.append(
            (
                [outer_top[index], outer_top[nxt], rim_inner[nxt], rim_inner[index]],
                (0, 0, 1),
                wood,
            )
        )
    faces.append((list(reversed(outer_rings[0])), (0, 0, -1), wood))
    faces.append((inner_ring, (0, 0, 1), shadow))

    def rotate(point):
        x, y, z = point
        return (y, -x, z) if facing == "E" else (x, y, z)

    uc, vf = (
        (50.523421672987546, 239.53191742458816)
        if facing == "E"
        else (76.7608806434549, 239.081020543934)
    )
    diff = (uc - 64) / 64
    summed = (vf - 224) / 32 - (
        0.974113731265127 + 0.4950173657977446
    ) * 0.950302944135065 / 2
    dx, dy = (summed + diff) / 2, (summed - diff) / 2

    transformed_faces = []
    group_ids = {}
    for points, expected, base_material in faces:
        transformed = [rotate(point) for point in points]
        transformed = [(x + dx, y + dy, z) for x, y, z in transformed]
        normal = _normal(transformed)
        target_normal = rotate(expected)
        if sum(normal[i] * target_normal[i] for i in range(3)) < 0:
            transformed.reverse()
            normal = _normal(transformed)
        group = (base_material, tuple(round(c, 6) for c in normal))
        if group not in group_ids:
            group_ids[group] = len(group_ids)
        transformed_faces.append((transformed, normal, group_ids[group], base_material))
    owners = _visible_groups([(p, n, g) for p, n, g, b in transformed_faces])
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    for points, normal, group, base_material in transformed_faces:
        if sum(normal[i] * CAMERA[i] for i in range(3)) > 0.02:
            key = art + "_visible_" + str(group)
            if key not in images:
                observed = [
                    canvas.getpixel((x, y))[:3]
                    for y in range(256)
                    for x in range(128)
                    if owners[y, x] == group and canvas.getpixel((x, y))[3] >= 128
                ]
                fallback = (
                    median(observed)
                    if observed
                    else images[base_material].getpixel((0, 0))[:3]
                )
                visible = Image.fromarray(np.uint8(owners == group) * 255).filter(
                    ImageFilter.MaxFilter(3)
                )
                field = Image.new("RGBA", (image.width + 6, image.height + 6))
                field.putdata(
                    [
                        expose(
                            (
                                canvas.getpixel((x, y))[:3]
                                if visible.getpixel((x, y))
                                and canvas.getpixel((x, y))[3] >= 128
                                else fallback
                            ),
                            normal,
                        )
                        for y in range(values[5] - 3, values[5] + image.height + 3)
                        for x in range(values[4] - 3, values[4] + image.width + 3)
                    ]
                )
                images[key] = field
            mesh.face(
                points,
                key,
                [_source_uv(p, values, image.size) for p in points],
                [normal] * len(points),
            )
        else:
            mesh.face(points, base_material, normals=[normal] * len(points))

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in ("E", "S") or props.get("GroupName") != "Military":
        raise ValueError("The audited military-crate facing or group changed")
    if props.get("CustomName") != "crate1" or props.get("container") != "militarycrate":
        raise ValueError("The audited military-crate identity changed")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Ammo crate original packing changed")
    image = image.convert("RGBA")
    mesh = _shell(values, image, images, facing)
    if mesh.triangles() > 5000:
        raise ValueError("Military crate exceeds the 5,000-triangle limit")
    return mesh, (
        f"open-topped molded green ammo crate, {facing} facing; hollow interior with solid floor, "
        f"thick walls, source-projected stencil and rim; {mesh.triangles()} triangles"
    )
