"""Finite, source-finished ESHF bookcase geometry for four facings."""

import numpy as np
from PIL import Image

from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_storage01_104_"
FACING_BY_SPRITE = {"104": "E", "105": "S", "120": "W", "121": "N"}
SOURCE_BY_FACING = {
    "E": "HavenFall-Storage-01_104",
    "S": "HavenFall-Storage-01_105",
    "W": "HavenFall-Storage-01_120",
    "N": "HavenFall-Storage-01_121",
}
OPPOSITE = {"E": "W", "W": "E", "S": "N", "N": "S"}
SIDE_BOXES = {
    "E": {"width_center": -0.0112, "depth_min": -0.4120, "depth_max": -0.0392},
    "W": {"width_center": -0.0112, "depth_min": 0.1203, "depth_max": 0.4931},
    "S": {"width_center": 0.0112, "depth_min": -0.412173, "depth_max": -0.039027},
    "N": {"width_center": 0.0114, "depth_min": 0.111827, "depth_max": 0.484973},
}
HEIGHT = 1.5826
DEPTH = 0.3728
SIDE_T = 0.035
BACK_T = 0.025
FRONT_RECESS = 0.012
SHELF_BOTTOMS = (0.375, 0.769, 1.151)
SHELF_THICKNESS = 0.035
Z_LEVELS = (
    0.0,
    0.025,
    0.06,
    *(edge for z in SHELF_BOTTOMS for edge in (z, z + SHELF_THICKNESS)),
    1.5476,
    HEIGHT,
)

PATCHES = {
    "HavenFall-Storage-01_104": {
        "side": ((7, 125, 27, 220), (32, 128)),
        "inside": ((58, 110, 64, 115), (32, 64)),
        "top": ((52, 90, 62, 97), (64, 32)),
        "shelf": ((40, 141, 73, 149), (64, 24)),
        "edge": ((32, 151, 78, 158), (64, 8)),
    },
    "HavenFall-Storage-01_105": {
        "side": ((101, 126, 121, 221), (32, 128)),
        "inside": ((70, 110, 76, 116), (32, 64)),
        "top": ((56, 92, 66, 99), (64, 32)),
        "shelf": ((55, 142, 90, 150), (64, 24)),
        "edge": ((50, 152, 96, 159), (64, 8)),
    },
    "HavenFall-Storage-01_120": {
        "side": ((40, 129, 60, 221), (32, 128)),
        "back": ((49, 139, 91, 219), (64, 128)),
        "top": ((54, 91, 64, 98), (64, 32)),
    },
    "HavenFall-Storage-01_121": {
        "side": ((7, 128, 29, 220), (32, 128)),
        "back": ((36, 139, 75, 219), (64, 128)),
        "top": ((35, 91, 45, 98), (64, 32)),
    },
}


def source_full(values, image):
    if list(values[6:8]) != [128, 256]:
        raise ValueError(f"Unexpected original canvas size: {values[6:8]}")
    full = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def source_texture(source_name, source_art, images):
    key = PREFIX + "source_" + source_name
    if key not in images:
        values, source_image = source_art[source_name]
        full = np.asarray(source_full(values, source_image), dtype=np.uint8).copy()
        opaque = full[:, :, 3] >= 128
        if not np.any(opaque):
            raise ValueError(f"Source texture has no opaque wood: {source_name}")
        fill = np.median(full[opaque, :3], axis=0).astype(np.uint8)
        full[~opaque, :3] = fill
        full[:, :, 3] = 255
        images[key] = Image.fromarray(full, "RGBA")
    return key


def build_materials(name, source_art, images):
    facing = FACING_BY_SPRITE[name.rsplit("_", 1)[1]]
    front_name = SOURCE_BY_FACING[facing]
    rear_name = SOURCE_BY_FACING[OPPOSITE[facing]]
    materials = {}
    for source in (front_name, rear_name):
        values, source_image = source_art[source]
        full = source_full(values, source_image)
        for role, (bounds, _) in PATCHES[source].items():
            x0, y0, x1, y1 = bounds
            margin_x = 0 if role in ("side", "top") else max(1, (x1 - x0) // 5)
            margin_y = 0 if role in ("side", "top") else max(1, (y1 - y0) // 5)
            crop = full.crop(
                (x0 + margin_x, y0 + margin_y, x1 - margin_x, y1 - margin_y)
            )
            crop = crop.convert("RGBA")
            alpha = np.asarray(crop)[:, :, 3]
            if np.any(alpha < 255):
                array = np.asarray(crop).copy()
                valid = array[:, :, 3] >= 128
                fill = (
                    np.median(array[valid, :3], axis=0).astype(np.uint8)
                    if np.any(valid)
                    else np.array((92, 63, 42), dtype=np.uint8)
                )
                array[~valid, :3] = fill
                array[:, :, 3] = 255
                crop = Image.fromarray(array, "RGBA")
            array = np.asarray(crop).copy()
            if source.endswith("_104"):
                gain = 1.16 if role == "top" else 1.48
            elif source.endswith("_105"):
                gain = 1.12 if role == "top" else 1.42
            else:
                gain = 1.08 if role == "top" else 1.18
            array[:, :, :3] = np.minimum(255, np.rint(array[:, :, :3] * gain)).astype(
                np.uint8
            )
            array[:, :, 3] = 255
            crop = Image.fromarray(array, "RGBA")
            if role == "top":
                crop = crop.resize((40, 24), Image.Resampling.BILINEAR)
            materials[(source, role)] = (
                PREFIX + "tex_" + source.rsplit("_", 1)[1] + "_" + role
            )
            images[materials[(source, role)]] = crop
    materials["projection"] = source_texture(front_name, source_art, images)
    materials["front_name"] = front_name
    materials["rear_name"] = rear_name
    return materials


def projected_uv(source_facing, point):
    u, v, z = point
    source_point = world_point(source_facing, u, v, z)
    x, y, height = source_point
    px = 64.0 + 64.0 * (x - y)
    py = 224.0 + 32.0 * (x + y) - 78.383666 * height
    return (
        min(1.0, max(0.0, (px - 0.5) / 127.0)),
        min(1.0, max(0.0, (py - 0.5) / 255.0)),
    )


def face_material(facing, axis, sign, bounds, mats):
    u0, u1, v0, v1, z0, z1 = bounds
    if axis == 0:
        role = "side"
    elif axis == 1:
        if abs(v0) < 1e-8 and sign < 0:
            role = "back"
        elif abs(v1 - BACK_T) < 1e-8 and sign > 0:
            role = "inside"
        elif abs(v1 - (DEPTH - FRONT_RECESS)) < 1e-8:
            role = "edge"
        else:
            role = "side"
    elif sign > 0 and z0 >= 1.5476 - 1e-8:
        return mats["projection"], "source_projection"
    elif z0 >= 1.5476 - 1e-8:
        role = "top"
    elif z0 >= 0.55391 - 1e-8 and z0 < 1.1:
        role = "shelf"
    else:
        role = "side"
    toward_front = (
        (sign > 0 if facing in ("E", "S") else sign < 0) if axis == 1 else False
    )
    source = mats["front_name"] if toward_front or axis == 2 else mats["rear_name"]
    alternatives = {
        "inside": ("inside", "back", "side"),
        "back": ("back", "side"),
        "edge": ("edge", "side"),
        "top": ("top", "side"),
        "shelf": ("shelf", "inside", "top", "side"),
        "side": ("side",),
    }[role]
    for candidate_source in (source, mats["rear_name"], mats["front_name"]):
        for candidate_role in alternatives:
            if (candidate_source, candidate_role) in mats:
                return mats[(candidate_source, candidate_role)], candidate_role
    raise ValueError(f"No sampled wood finish for {source}: {role}")


def face_uv(points, axis, facing, role):
    result = []
    for u, v, z in points:
        if role == "source_projection":
            uv = projected_uv(facing, (u, v, z))
        elif axis == 0:
            uv = (v / DEPTH, z / HEIGHT)
        elif axis == 1:
            uv = (u + 0.5, z / HEIGHT)
        else:
            uv = (u + 0.5, v / DEPTH)
        result.append(uv)
    return result


def world_point(facing, u, v, z):
    box = SIDE_BOXES[facing]
    width_offset = u
    depth_min = box["depth_min"]
    depth_max = box["depth_max"]
    if facing == "E":
        return (depth_min + v, box["width_center"] - width_offset, z)
    if facing == "W":
        return (depth_max - v, box["width_center"] + width_offset, z)
    if facing == "S":
        return (box["width_center"] + width_offset, depth_min + v, z)
    return (box["width_center"] - width_offset, depth_max - v, z)


def occupied_cell(i, j, k, u_edges, v_edges, z_edges):
    u0, u1 = u_edges[i : i + 2]
    v0, v1 = v_edges[j : j + 2]
    z0, z1 = z_edges[k : k + 2]
    side = i in (0, len(u_edges) - 2)
    base = z0 >= 0.025 - 1e-8 and z1 <= 0.06 + 1e-8
    top = z0 >= 1.5476 - 1e-8 and z1 <= HEIGHT + 1e-8
    back = (
        v0 >= -1e-8
        and v1 <= BACK_T + 1e-8
        and z0 >= 0.06 - 1e-8
        and z1 <= 1.5476 + 1e-8
    )
    shelf = (
        z0 in SHELF_BOTTOMS
        and u0 >= -0.5 + SIDE_T - 1e-8
        and u1 <= 0.5 - SIDE_T + 1e-8
        and v0 >= BACK_T - 1e-8
        and v1 <= DEPTH - FRONT_RECESS + 1e-8
    )
    return side or base or top or back or shelf


def face_corners(axis, sign, u0, u1, v0, v1, z0, z1):
    if axis == 0:
        plane = u1 if sign > 0 else u0
        pts = [(plane, v0, z0), (plane, v1, z0), (plane, v1, z1), (plane, v0, z1)]
        if sign < 0:
            pts.reverse()
    elif axis == 1:
        plane = v1 if sign > 0 else v0
        pts = [(u0, plane, z0), (u0, plane, z1), (u1, plane, z1), (u1, plane, z0)]
        if sign < 0:
            pts.reverse()
    else:
        plane = z1 if sign > 0 else z0
        pts = [(u0, v0, plane), (u1, v0, plane), (u1, v1, plane), (u0, v1, plane)]
        if sign < 0:
            pts.reverse()
    return pts


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in {
        "HavenFall-Storage-01_104",
        "HavenFall-Storage-01_105",
        "HavenFall-Storage-01_120",
        "HavenFall-Storage-01_121",
    }:
        return None
    source_art = source_art or {name: (values, image)}
    facing = FACING_BY_SPRITE[name.rsplit("_", 1)[1]]
    if props.get("Facing") != facing:
        raise ValueError(f"Facing metadata disagrees with sprite name: {name}")
    if "SpriteGridPos" in props:
        raise ValueError(f"Unexpected grid-owned shelf section: {name}")
    mats = build_materials(name, source_art, images)
    u_edges = (-0.5, -0.5 + SIDE_T, 0.5 - SIDE_T, 0.5)
    v_edges = (0.0, BACK_T, DEPTH - FRONT_RECESS, DEPTH)
    z_edges = Z_LEVELS
    occupied = set()
    for i in range(len(u_edges) - 1):
        for j in range(len(v_edges) - 1):
            for k in range(len(z_edges) - 1):
                if occupied_cell(i, j, k, u_edges, v_edges, z_edges):
                    occupied.add((i, j, k))
    mesh = Mesh()
    for i, j, k in sorted(occupied):
        u0, u1 = u_edges[i : i + 2]
        v0, v1 = v_edges[j : j + 2]
        z0, z1 = z_edges[k : k + 2]
        cell_bounds = (u0, u1, v0, v1, z0, z1)
        for axis, (di, dj, dk) in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            for sign in (-1, 1):
                neighbor = (i + sign * di, j + sign * dj, k + sign * dk)
                if neighbor in occupied:
                    continue
                points = face_corners(axis, sign, u0, u1, v0, v1, z0, z1)
                canonical = np.asarray(points, dtype=float)
                normal = np.cross(
                    canonical[1] - canonical[0], canonical[2] - canonical[0]
                )
                target = np.zeros(3)
                target[axis] = sign
                if normal @ target < 0:
                    points.reverse()
                world = [world_point(facing, *point) for point in points]
                outward = np.asarray(world[1]) - world[0]
                other = np.asarray(world[2]) - world[0]
                world_normal = np.cross(outward, other)
                expected = np.zeros(3)
                if axis == 2:
                    expected[2] = sign
                elif facing == "E":
                    expected[(1, 0, 2)[axis]] = sign * (-1 if axis == 0 else 1)
                elif facing == "W":
                    expected[(1, 0, 2)[axis]] = sign * (-1 if axis == 1 else 1)
                elif facing == "S":
                    expected[(0, 1, 2)[axis]] = sign
                else:
                    expected[(0, 1, 2)[axis]] = -sign
                if world_normal @ expected < 0:
                    world.reverse()
                    points.reverse()
                material, role = face_material(facing, axis, sign, cell_bounds, mats)
                mesh.face(world, material, face_uv(points, axis, facing, role))
    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {triangles}")
    return (
        mesh,
        f"Four-bay bookcase, Facing {facing}, joined side panels/back/boards, three supported shelves, sampled HavenFall wood finishes, and floor-touching side panels ({triangles} triangles)",
    )
