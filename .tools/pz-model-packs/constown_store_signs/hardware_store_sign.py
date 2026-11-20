"""Source-fitted illuminated blade sign and its three wall brackets."""

from PIL import Image
from model_geometry import Mesh


NAME = "pineville_signs_03_32"
FACE = "constown_hardware_store_sign_glass"
CASE = "constown_hardware_store_sign_case"
BACK = "constown_hardware_store_sign_back"
METAL = "constown_hardware_store_sign_bracket"
FRONT_X = 0.25
BACK_X = 0.03
WALL_Y = -0.5
BOX_QUAD = ((44.0, 34.0), (87.0, 14.0), (87.0, 226.0), (44.0, 246.0))
BRACKET_LEVELS = (0.02, 0.88, 1.75)


def _median(colors):
    if not colors:
        raise ValueError("No source pixels available for finish sampling")
    return tuple(
        sorted(color[i] for color in colors)[len(colors) // 2] for i in range(3)
    )


def _restore(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _sample(canvas, box, accept):
    pixels = []
    for y in range(int(box[1]), int(box[3])):
        for x in range(int(box[0]), int(box[2])):
            pixel = canvas.getpixel((x, y))
            if pixel[3] >= 200 and accept(pixel[:3]):
                pixels.append(pixel[:3])
    return _median(pixels)


def _flatten(canvas, base):
    undercoat = Image.new("RGBA", canvas.size, tuple(base) + (255,))
    undercoat.alpha_composite(canvas)
    result = undercoat.convert("RGBA")
    result.putalpha(Image.new("L", result.size, 255))
    return result


def _textures(values, image):
    source = _restore(values, image)
    face_base = _sample(
        source,
        (48, 20, 88, 242),
        lambda rgb: min(rgb) > 35 and max(rgb) - min(rgb) < 45 and max(rgb) < 160,
    )
    case_base = _sample(
        source,
        (30, 26, 44, 242),
        lambda rgb: min(rgb) > 145 and max(rgb) - min(rgb) < 60,
    )
    metal_base = _sample(
        source,
        (85, 55, 106, 234),
        lambda rgb: max(rgb) < 150,
    )
    edge_base = _sample(
        source,
        (85, 15, 93, 240),
        lambda rgb: max(rgb) < 130,
    )
    return {
        FACE: _flatten(source, face_base),
        CASE: _flatten(source, case_base),
        BACK: Image.new("RGBA", (8, 8), edge_base + (255,)),
        METAL: Image.new("RGBA", (8, 8), metal_base + (255,)),
    }


def _point_from_source(u, v, x):
    y = x - (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / 78.383666
    return (x, y, z)


def _uv(u, v):
    return ((u - 0.5) / 127.0, (v - 0.5) / 255.0)


def _surface(mesh, source_points, world_points, material):
    mesh.face(world_points, material, [_uv(u, v) for u, v in source_points])


def _box_faces(mesh, source_corners):
    a, b, c, d = [_point_from_source(u, v, FRONT_X) for u, v in source_corners]
    a0, b0, c0, d0 = [(BACK_X, point[1], point[2]) for point in (a, b, c, d)]
    # Front glass and original red lettering.
    _surface(
        mesh,
        [source_corners[0], source_corners[1], source_corners[2], source_corners[3]],
        [a, b, c, d],
        FACE,
    )
    # Opaque metal back is inferred because only the lit front is documented.
    mesh.face([a0, d0, c0, b0], BACK, [(0, 0), (0, 1), (1, 1), (1, 0)])
    # The actual white casing, top, and bottom follow their source-projected facets.
    depth_px = 64.0 * (FRONT_X - BACK_X)
    depth_py = 32.0 * (FRONT_X - BACK_X)
    shifted = [(u - depth_px, v - depth_py) for u, v in source_corners]
    _surface(
        mesh,
        [shifted[0], shifted[1], source_corners[1], source_corners[0]],
        [a0, b0, b, a],
        CASE,
    )
    _surface(
        mesh,
        [source_corners[0], source_corners[3], shifted[3], shifted[0]],
        [a, d, d0, a0],
        CASE,
    )
    _surface(
        mesh,
        [shifted[1], shifted[2], source_corners[2], source_corners[1]],
        [b0, c0, c, b],
        CASE,
    )
    _surface(
        mesh,
        [source_corners[3], source_corners[2], shifted[2], shifted[3]],
        [d, c, c0, d0],
        CASE,
    )


def _build(values, image, images):
    if FACE not in images:
        images.update(_textures(values, image))
    mesh = Mesh()
    _box_faces(mesh, BOX_QUAD)
    # Three metal arms bridge the sign's rear edge to the south wall.
    for z in BRACKET_LEVELS:
        mesh.segment(
            (BACK_X, -0.109, z),
            (0.10, WALL_Y + 0.012, z),
            0.012,
            METAL,
            sides=6,
        )
        mesh.box(0.078, 0.122, WALL_Y, WALL_Y + 0.012, z - 0.018, z + 0.018, METAL)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name != NAME:
        return None
    if props.get("Facing") != "S" or props.get("SpriteGridPos", "0,0") != "0,0":
        raise ValueError("Unexpected hardware store sign facing or grid origin")
    mesh = _build(values, image, images)
    return (
        mesh,
        "Three-dimensional electric blade sign with original vertical print and three wall arms",
    )
