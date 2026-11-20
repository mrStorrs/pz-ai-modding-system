"""Source-fitted two-facing model for HavenFall's empty wooden bookcase."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_bookcase04_"
WOOD = (82, 55, 34)
WOOD_EDGE = (107, 75, 48)
WOOD_DARK = (45, 29, 18)
CAMERA = (0.6123724357, 0.6123724357, 0.5)
BODY = {
    "width": 0.982,
    "depth": 0.372,
    "height": 0.7556,
    "side": 0.045,
    "top_thickness": 0.052,
    "base_thickness": 0.060,
    "shelf_z": 0.395,
    "shelf_thickness": 0.034,
}


def color_image(rgb):
    return Image.new("RGBA", (16, 16), tuple(rgb) + (255,))


def source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return (
        max(0.0, min(1.0, (u - 0.5) / 127)),
        max(0.0, min(1.0, (v - 0.5) / 255)),
    )


def canonical_bookcase():
    mesh = Mesh()
    w, d, h = BODY["width"], BODY["depth"], BODY["height"]
    side = BODY["side"]
    front, back = d / 2, -d / 2
    inner = w / 2 - side
    top0 = h - BODY["top_thickness"]
    bottom1 = BODY["base_thickness"]
    shelf0 = BODY["shelf_z"]
    shelf1 = shelf0 + BODY["shelf_thickness"]

    # Side boards stand on the floor and carry the top, base, back and shelf.
    mesh.box(-w / 2, -w / 2 + side, back, front, 0, h, "wood_edge")
    mesh.box(w / 2 - side, w / 2, back, front, 0, h, "wood_edge")

    # The top and base meet the side boards with a small physical overlap.
    mesh.box(-inner - 0.006, inner + 0.006, back, front, top0, h, "wood")
    mesh.box(-inner - 0.006, inner + 0.006, back, front, 0.018, bottom1, "wood")

    # A full back closes both empty shelf bays.
    mesh.box(
        -inner - 0.006,
        inner + 0.006,
        back,
        back + 0.036,
        bottom1 - 0.008,
        top0 + 0.008,
        "wood_dark",
    )

    # One central shelf divides the empty bookcase into two openings.
    mesh.box(
        -inner - 0.006,
        inner + 0.006,
        back + 0.032,
        front - 0.018,
        shelf0,
        shelf1,
        "wood_edge",
    )

    return mesh


def orient_and_place(mesh, facing):
    s_origin = (0.0197, 0.3053)
    e_origin = (0.3190, 0.0042)
    origin = s_origin if facing == "S" else e_origin
    for i, (points, material, uv) in enumerate(mesh.faces):
        if facing == "S":
            transformed = [(origin[0] + x, origin[1] + y, z) for x, y, z in points]
        else:
            transformed = [(origin[0] + y, origin[1] - x, z) for x, y, z in points]
        mesh.faces[i] = (transformed, material, uv)
    return mesh


def full_source_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), WOOD + (255,))
    canvas.alpha_composite(image, (values[4], values[5]))
    pixels = canvas.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (
                min(255, round(r * 1.12)),
                min(255, round(g * 1.12)),
                min(255, round(b * 1.12)),
                255,
            )
    return canvas


def make(owner, name, props, values, image, images, source_art=None):
    facing = {"HavenFall-Storage-01_108": "S", "HavenFall-Storage-01_109": "E"}.get(
        name
    )
    if owner != "HavenFall" or facing is None:
        return None
    if (
        props.get("Facing") != facing
        or props.get("CustomName") != "Shelves"
        or props.get("GroupName") != "ESHF_bookcase04"
    ):
        raise ValueError("HavenFall bookcase metadata changed")
    material_source = name.lower() + "_source"
    images.setdefault(PREFIX + material_source, full_source_canvas(values, image))
    for key, color in (
        ("wood", WOOD),
        ("wood_edge", WOOD_EDGE),
        ("wood_dark", WOOD_DARK),
    ):
        images.setdefault(PREFIX + key, color_image(color))

    mesh = orient_and_place(canonical_bookcase(), facing)
    for i, (points, material, uv) in enumerate(mesh.faces):
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(v * v for v in normal))
        if sum(normal[j] * CAMERA[j] for j in range(3)) / length > 0.12:
            mesh.faces[i] = (points, material_source, [source_uv(p) for p in points])

    mesh.faces = [
        (points, PREFIX + material, uv) for points, material, uv in mesh.faces
    ]
    return (
        mesh,
        "Empty two-bay wooden bookcase with one central shelf, a closed back, floor-standing side panels and source-facing wood finish",
    )
