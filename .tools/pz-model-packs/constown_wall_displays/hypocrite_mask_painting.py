"""Finite source-fitted Hypocrite Mask wall paintings for Constown."""

from PIL import Image, ImageDraw

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = {"pineville_artworks_2", "pineville_artworks_3"}
K = 78.383666
WALL = -0.5
FRONT = -0.455
FRAME_LIFT = -0.452
PRINT_RECESS = -0.458

# Pixel-edge corners recovered from the original full 128x256 canvases.
SHAPES = {
    "pineville_artworks_2": {
        "facing": "E",
        "outer": ((10, 55), (61, 29), (61, 117), (10, 143)),
        "outer_uv": ((6, 52), (60, 26), (60, 112), (6, 138)),
        "bevel": ((12, 58), (54, 38), (54, 106), (12, 126)),
        "print": ((15, 64), (51, 46), (51, 100), (15, 118)),
    },
    "pineville_artworks_3": {
        "facing": "S",
        "outer": ((63, 29), (114, 57), (114, 143), (63, 115)),
        "outer_uv": ((63, 27), (119, 55), (119, 143), (63, 115)),
        "bevel": ((69, 35), (112, 57), (112, 135), (69, 113)),
        "print": ((73, 41), (108, 61), (108, 130), (73, 109)),
    },
}


def _full_canvas(values, image):
    if tuple(image.size) == (128, 256):
        return image.copy()
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _finish(full, shape):
    pixels = full.load()
    frame_mask = Image.new("L", full.size)
    draw = ImageDraw.Draw(frame_mask)
    draw.polygon(shape["outer_uv"], fill=255)
    draw.polygon(shape["bevel"], fill=0)
    frame_mask = frame_mask.load()
    dark = []
    for y in range(full.height):
        for x in range(full.width):
            r, g, b, a = pixels[x, y]
            if frame_mask[x, y] and a > 240 and max(r, g, b) < 120:
                dark.append((r, g, b))
    if not dark:
        raise ValueError("Source frame has no opaque dark finish samples")
    frame = tuple(round(sum(p[i] for p in dark) / len(dark)) for i in range(3))
    back = tuple(round(channel * 0.78) for channel in frame)
    matte = Image.new("RGBA", full.size)
    matte_pixels = matte.load()
    for y in range(full.height):
        for x in range(full.width):
            r, g, b, a = pixels[x, y]
            alpha = a / 255
            matte_pixels[x, y] = (
                round(r * alpha + frame[0] * (1 - alpha)),
                round(g * alpha + frame[1] * (1 - alpha)),
                round(b * alpha + frame[2] * (1 - alpha)),
                255,
            )
    side = Image.new("RGBA", (8, 8), frame + (255,))
    rear = Image.new("RGBA", (8, 8), back + (255,))
    return matte, side, rear, frame, back


def _install_materials(images, artwork):
    result = {}
    for name in sorted(NAMES):
        prefix = "hypocrite_" + name.rsplit("_", 1)[1] + "_"
        full = _full_canvas(*artwork[name])
        matte, side, rear, frame, back = _finish(full, SHAPES[name])
        for key, image in (("front", matte), ("side", side), ("back", rear)):
            material = prefix + key
            if material not in images:
                images[material] = image
            elif images[material].tobytes() != image.tobytes():
                raise ValueError("Material cache collision: " + material)
        result[name] = {
            "front": prefix + "front",
            "side": prefix + "side",
            "back": prefix + "back",
            "frame_rgb": frame,
            "back_rgb": back,
        }
    return result


def _world_point(facing, px, py, normal):
    if facing == "S":
        y = normal
        x = (px - 64) / 64 + y
    elif facing == "E":
        x = normal
        y = x - (px - 64) / 64
    else:
        raise ValueError("Unexpected painting facing: " + facing)
    z = (224 + 32 * (x + y) - py) / K
    return (x, y, z)


def _uv(px, py):
    # Mesh.face and Atlas.uv use top-origin coordinates; vertices map pixel
    # centers through Atlas.uv's half-texel offset exactly once.
    return ((px - 0.5) / 127, (py - 0.5) / 255)


def _add_patch(mesh, points, material, source_points=None):
    if source_points is None:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    else:
        uv = [_uv(*p) for p in source_points]
    mesh.face(points, material, uv)


def _front_ring(
    mesh, outer, inner, outer_uv, inner_uv, outer_depth, inner_depth, material, facing
):
    # The loop points are source-order TL,TR,BR,BL. The painting faces into
    # the room from the south/west wall, so this order points outward.
    for i in range(4):
        j = (i + 1) % 4
        src = (outer_uv[i], outer_uv[j], inner_uv[j], inner_uv[i])
        points = (
            _world_point(facing, *outer[i], outer_depth),
            _world_point(facing, *outer[j], outer_depth),
            _world_point(facing, *inner[j], inner_depth),
            _world_point(facing, *inner[i], inner_depth),
        )
        _add_patch(mesh, points, material, src)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both approved Hypocrite Mask source facings are required")
    shape = SHAPES[name]
    if props.get("Facing") != shape["facing"]:
        raise ValueError("Source Facing changed for " + name)
    materials = _install_materials(images, source_art)
    mats = materials[name]
    facing = shape["facing"]
    mesh = Mesh()

    outer, bevel, print_loop = shape["outer"], shape["bevel"], shape["print"]
    outer_uv = shape["outer_uv"]
    front_outer = [_world_point(facing, *p, FRONT) for p in outer]
    rear_outer = []
    for p, front in zip(outer, front_outer):
        if facing == "S":
            rear_outer.append((front[0], WALL, front[2]))
        else:
            rear_outer.append((WALL, front[1], front[2]))

    # A real closed backboard carries the artwork and bears directly against
    # the verified wall plane at -0.5.
    mesh.face(rear_outer[::-1], mats["back"], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [front_outer[j], front_outer[i], rear_outer[i], rear_outer[j]],
            mats["side"],
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    # Original source paint is sampled on the finite frame and print faces.
    # The gently raised bezel and recessed print are separate connected rings.
    _front_ring(
        mesh, outer, bevel, outer_uv, bevel, FRONT, FRAME_LIFT, mats["front"], facing
    )
    _front_ring(
        mesh,
        bevel,
        print_loop,
        bevel,
        print_loop,
        FRAME_LIFT,
        PRINT_RECESS,
        mats["front"],
        facing,
    )
    center = [_world_point(facing, *p, PRINT_RECESS) for p in print_loop]
    _add_patch(
        mesh,
        center,
        mats["front"],
        print_loop,
    )

    return mesh, (
        "Closed wall-mounted frame/backboard with source-fitted dark outer moulding, "
        "raised silver bevel, recessed original Hypocrite mask print, and full-area "
        "rear support at the verified facing wall plane"
    )
