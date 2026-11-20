"""Source-fitted freestanding MOTEL L lightbox."""

from PIL import Image
from model_geometry import Mesh


NAME = "pineville_signs_03_12"
FACE = "constown_l_sign_glass"
TOP = "constown_l_sign_top"
SIDE = "constown_l_sign_side"
BOTTOM = "constown_l_sign_bottom"
BACK = "constown_l_sign_back"
FEET = "constown_l_sign_feet"
Y_FRONT = -0.01
DEPTH = 29.0 / 64.0
FACE_QUAD = ((29.0, 126.0), (84.0, 153.0), (84.0, 225.0), (29.0, 198.0))


def _median(colors):
    if not colors:
        raise ValueError("No source pixels available for finish sampling")
    return tuple(
        sorted(color[i] for color in colors)[len(colors) // 2] for i in range(3)
    )


def _sample(source, box, accept):
    colors = []
    for y in range(int(box[1]), int(box[3])):
        for x in range(int(box[0]), int(box[2])):
            pixel = source.getpixel((x, y))
            if pixel[3] >= 200 and accept(pixel[:3]):
                colors.append(pixel[:3])
    return _median(colors)


def _full_canvas(values, image):
    result = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


def _opaque(source, base):
    backing = Image.new("RGBA", source.size, tuple(base) + (255,))
    backing.alpha_composite(source)
    result = backing.convert("RGBA")
    result.putalpha(Image.new("L", result.size, 255))
    return result


def _textures(values, image):
    source = _full_canvas(values, image)
    face_base = _sample(
        source,
        (31, 127, 84, 225),
        lambda c: min(c) > 160 and max(c) - min(c) < 50,
    )
    top_base = _sample(
        source,
        (58, 112, 84, 150),
        lambda c: min(c) > 150 and max(c) - min(c) < 60,
    )
    side_base = _sample(
        source,
        (88, 153, 112, 212),
        lambda c: max(c) < 140,
    )
    bottom_base = _sample(
        source,
        (29, 197, 113, 226),
        lambda c: max(c) < 190,
    )
    foot_base = _sample(source, (90, 228, 94, 235), lambda c: max(c) < 70)
    return {
        FACE: _opaque(source, face_base),
        TOP: _opaque(source, top_base),
        SIDE: _opaque(source, side_base),
        BOTTOM: _opaque(source, bottom_base),
        BACK: Image.new("RGBA", (8, 8), side_base + (255,)),
        FEET: Image.new("RGBA", (8, 8), foot_base + (255,)),
    }


def _world(u, v):
    x = Y_FRONT + (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + Y_FRONT) - v) / 78.383666
    return (x, Y_FRONT, z)


def _uv(point):
    u, v = point
    return ((u - 0.5) / 127.0, (v - 0.5) / 255.0)


def _surface(mesh, source_points, world_points, material):
    mesh.face(world_points, material, [_uv(p) for p in source_points])


def _body(mesh):
    a, b, c, d = [_world(u, v) for u, v in FACE_QUAD]
    a0, b0, c0, d0 = [(p[0], Y_FRONT - DEPTH, p[2]) for p in (a, b, c, d)]
    shifted = [(u + DEPTH * 64.0, v - DEPTH * 32.0) for u, v in FACE_QUAD]
    _surface(mesh, list(FACE_QUAD), [a, b, c, d], FACE)
    mesh.face([a0, d0, c0, b0], BACK, [(0, 0), (0, 1), (1, 1), (1, 0)])
    _surface(
        mesh, [shifted[0], shifted[1], FACE_QUAD[1], FACE_QUAD[0]], [a0, b0, b, a], TOP
    )
    _surface(
        mesh, [shifted[1], shifted[2], FACE_QUAD[2], FACE_QUAD[1]], [b0, c0, c, b], SIDE
    )
    _surface(
        mesh,
        [FACE_QUAD[3], FACE_QUAD[2], shifted[2], shifted[3]],
        [d, c, c0, d0],
        BOTTOM,
    )
    _surface(
        mesh, [FACE_QUAD[0], FACE_QUAD[3], shifted[3], shifted[0]], [a, d, d0, a0], SIDE
    )


def _feet(mesh):
    # One visible right-side standoff and one source-occluded stabilizing foot.
    bottom_z = min(_world(u, v)[2] for u, v in (FACE_QUAD[2], FACE_QUAD[3]))
    mesh.box(0.283, 0.349, -0.097, -0.047, 0.0, bottom_z + 0.017, FEET)
    mesh.box(-0.433, -0.383, -0.317, -0.267, 0.0, bottom_z + 0.017, FEET)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name != NAME:
        return None
    if props.get("Facing") != "S" or props.get("SpriteGridPos", "0,0") != "0,0":
        raise ValueError("Unexpected L sign facing or grid origin")
    if FACE not in images:
        images.update(_textures(values, image))
    mesh = Mesh()
    _body(mesh)
    _feet(mesh)
    return (
        mesh,
        "Freestanding electric MOTEL L lightbox with opaque printed face and grounded metal standoffs",
    )
