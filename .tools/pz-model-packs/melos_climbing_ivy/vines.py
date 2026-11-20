"""Wall-climbing and fallen ivy following each original mask and branch print."""

from math import cos, sin

from PIL import ImageFilter

from havenfall_paintings.geometry import add_panel, finish
from havenfall_wall_foliage.geometry import connected_edges
from havenfall_windows.geometry import store
from model_geometry import Mesh


OWNER = "melos_tiles_for_miles_pack"
WALL = -0.5
VERTICAL_SCALE = 78.383666 / 64


def source_mesh(name, values, shape, facing, paint, back):
    mesh = Mesh()
    for group in connected_edges(shape):
        span = max(x for x, y in group) - min(x for x, y in group)
        depth = 0.030 + min(0.041, 0.0015 * span)
        add_panel(
            mesh,
            [group],
            name,
            values,
            facing,
            WALL + depth,
            WALL,
            paint,
            back,
            shape.size,
        )
    return mesh


def add_relief(source, facing, floor):
    mesh = Mesh()
    for points, material, uv in source.faces:
        moved = []
        for x, y, z in points:
            depth = x if facing == "E" else y
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            if floor:
                height = (depth - WALL) * (0.66 + 0.24 * cos(v * 0.22) * sin(u * 0.14))
                delta = VERTICAL_SCALE * (height - z)
                moved.append((x + delta, y + delta, height))
            else:
                relief = (depth - WALL) * (0.16 * cos(u * 0.23) * sin(v * 0.16))
                moved.append((x + relief, y + relief, z + relief / VERTICAL_SCALE))
        if len(moved) == 4:
            mesh.face(moved[:3], material, uv[:3])
            mesh.face([moved[0], moved[2], moved[3]], material, [uv[0], uv[2], uv[3]])
        else:
            mesh.face(moved, material, uv)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("melos_tiles_gardencenter_vines_01_"):
        return None
    floor = "attachedFloor" in props
    facing = "E" if "attachedW" in props else "S"
    painted = image if floor else finish(image, facing)
    front = store(images, "melos_ivy", painted)
    lining = painted.copy()
    lining.putdata(
        [
            (round(r * 0.57), round(g * 0.57), round(b * 0.57), a)
            for r, g, b, a in lining.getdata()
        ]
    )
    back = store(images, "melos_ivy_stems", lining)
    mesh = source_mesh(name, values, image, facing, front, back)
    for kernel in (5, 7, 9):
        if mesh.triangles() <= 1500:
            break
        mask = (
            image.getchannel("A")
            .filter(ImageFilter.MaxFilter(kernel))
            .filter(ImageFilter.MinFilter(kernel))
        )
        shape = image.copy()
        shape.putalpha(mask)
        mesh = source_mesh(name, values, shape, facing, front, back)
    if not mesh.faces or mesh.triangles() > 1500:
        raise ValueError(f"Melos ivy exceeds the geometry budget: {name}")
    mesh = add_relief(mesh, facing, floor)
    if floor:
        return (
            mesh,
            "Ground-seated creeping ivy with raised leaves, exact branch colors and a finite underside.",
        )
    return (
        mesh,
        "Wall-seated climbing ivy with uneven leaf relief, original branch colors and cutouts retained where the source exposes the wall.",
    )
