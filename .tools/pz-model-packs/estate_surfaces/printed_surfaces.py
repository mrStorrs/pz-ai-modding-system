"""Finite floor rugs and wall prints using the original Estate 39 imagery."""

from statistics import median

from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_windows.geometry import store
from model_geometry import Mesh
from raccoon_library_wall_painting import hull

WALL = -0.5
FRONT_DEPTH = -0.467
RUG_TOP = 0.012
CAMERA_HEIGHT = 78.383666


def backing(image, images):
    ink = [p for p in image.getdata() if p[3] >= 128]
    colors = tuple(max(12, round(median(p[c] for p in ink) * 0.55)) for c in range(3))
    return store(images, "estate_backing", Image.new("RGBA", (1, 1), (*colors, 255)))


def rug_pose(point, values, z):
    u, v = point[0] + values[4], point[1] + values[5]
    across = (u - 64) / 64
    along = (v - 224 + CAMERA_HEIGHT * RUG_TOP) / 32
    return ((along + across) / 2, (along - across) / 2, z)


def rug(mesh, values, image, display, base):
    corners = hull(
        (x + 0.5, y + 0.5)
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 128
    )
    top = [rug_pose(point, values, RUG_TOP) for point in corners]
    bottom = [rug_pose(point, values, 0.0) for point in corners]
    texels = [
        ((u - 0.5) / (image.width - 1), (v - 0.5) / (image.height - 1))
        for u, v in corners
    ]
    mesh.face(top, display, texels)
    mesh.face(bottom[::-1], base)
    for i in range(len(corners)):
        j = (i + 1) % len(corners)
        mesh.face([bottom[i], bottom[j], top[j], top[i]], base)


def make(owner, name, props, values, image, images, source_art=None):
    mesh = Mesh()
    base = backing(image, images)
    if props.get("MoveType") == "FloorRug":
        display = store(images, "estate_weave", image)
        rug(mesh, values, image, display, base)
        return (
            mesh,
            "Source-contoured floor rug with original weave, closed backing, and full-area floor contact",
        )
    facing = props["Facing"]
    if props.get("CustomName") != "Painting" or facing not in {"E", "S"}:
        raise ValueError(f"Unexpected Estate 39 print properties: {name}")
    display = store(images, "estate_print", finish(image, facing))
    groups = _components(image)
    add_panel(
        mesh, groups, name, values, facing, FRONT_DEPTH, WALL, display, base, image.size
    )
    return (
        mesh,
        "Finite wall-mounted print with original artwork, source-shaped edge, and closed rear backing",
    )
