"""Thin, wall-contacting caution placard with its original printed face."""

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAME = "cathaya_furniture_01_47"
PREFIX = "cathaya_caution_sign_"
PROJECTION_K = 78.383666


def _face_material(images, image):
    key = PREFIX + "printed_face"
    if key not in images:
        images[key] = image.convert("RGBA").copy()
    return key


def _backing_material(images, image):
    key = PREFIX + "backing"
    if key not in images:
        pixels = [
            p[:3]
            for p in image.convert("RGBA").getdata()
            if p[3] >= 128 and max(p[:3]) < 52
        ]
        if not pixels:
            raise ValueError("The source has no opaque dark sign border to sample")
        color = tuple(round(sum(p[i] for p in pixels) / len(pixels)) for i in range(3))
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _corners(values, y_front=-0.49, y_back=-0.50):
    _, _, width, height, ox, oy, _, _ = values
    u_left, u_right = ox, ox + width
    v_top, v_bottom = oy, oy + height
    x_left = y_front + (u_left - 64) / 64
    x_right = y_front + (u_right - 64) / 64
    z_top = (224 + 32 * (x_left + y_front) - v_top) / PROJECTION_K
    z_bottom = (224 + 32 * (x_right + y_front) - v_bottom) / PROJECTION_K

    front = {
        "BL": (x_left, y_front, z_bottom),
        "TL": (x_left, y_front, z_top),
        "TR": (x_right, y_front, z_top),
        "BR": (x_right, y_front, z_bottom),
    }
    back = {label: (x, y_back, z) for label, (x, _, z) in front.items()}
    return front, back


def _uv(values):
    _, _, width, height, _, _, _, _ = values
    # The original top and bottom edges are slanted by the isometric X projection.
    right_v = 32 / (height - 1)
    left_bottom_v = 64 / (height - 1)
    return {
        "BL": (0.0, left_bottom_v),
        "TL": (0.0, 0.0),
        "TR": (1.0, right_v),
        "BR": (1.0, 1.0),
    }


def _plate(values, image, images):
    front, back = _corners(values)
    uv = _uv(values)
    face_material = _face_material(images, image)
    backing = _backing_material(images, image)
    mesh = Mesh()
    loop = ("BL", "TL", "TR", "BR")
    mesh.face([front[k] for k in loop], face_material, [uv[k] for k in loop])
    back_loop = ("BL", "BR", "TR", "TL")
    mesh.face([back[k] for k in back_loop], backing, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i, a in enumerate(loop):
        b = loop[(i + 1) % len(loop)]
        points = [front[b], front[a], back[a], back[b]]
        mesh.face(points, backing)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("The exact source sprite is required")
    if props.get("GroupName") != "Caution" or props.get("MoveType") != "WallObject":
        raise ValueError("Caution sign metadata changed")
    if props.get("Facing") != "S" or props.get("attachedN") != "":
        raise ValueError("Unexpected caution sign wall orientation")
    if values[2:] != [62, 95, 65, 27, 128, 256]:
        raise ValueError(f"Unexpected source packing or canvas scale: {values}")
    mesh = _plate(values, image, images)
    return (
        mesh,
        "Thin finite caution placard; printed source face, dark sampled backing, north-wall contact",
    )
