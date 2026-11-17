"""Two original-facing landscape pictures in finite black wall frames."""

from PIL import Image
from model_geometry import Mesh

P = "mural_scenery_"
NAMES = {"shisan_livingroom_48", "shisan_livingroom_49"}
X0 = 0.0414375
X1 = 0.9476875
FRONT = 0.024
TOP = (224 + 32 * (X0 + FRONT) - 43) / 78.383666
BOTTOM = TOP - 38 / 78.383666
RAIL = 0.014


def material(images, name, values, image):
    key = P + name
    if key not in images:
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(image, (values[4], values[5]))
        # Rectify each observed facing independently, retaining its own original scene pixels.
        if name.endswith("48"):
            a, b, c, d, e, f = 56 / 128, 0, 66.5, 28 / 128, 35 / 80, 45
        else:
            a, b, c, d, e, f = -56 / 128, 0, 61.5, 28 / 128, 35 / 80, 44
        scene = canvas.transform(
            (128, 80),
            Image.Transform.AFFINE,
            (a, b, c, d, e, f),
            Image.Resampling.BICUBIC,
        )
        scene.putalpha(255)
        images[key] = scene
    if P + "frame" not in images:
        images[P + "frame"] = Image.new("RGBA", (8, 8), (12, 14, 14, 255))
        images[P + "edge"] = Image.new("RGBA", (8, 8), (19, 20, 18, 255))
        images[P + "back"] = Image.new("RGBA", (8, 8), (35, 31, 25, 255))
    return key


def rectangle(x0, x1, y, z0, z1):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    art = material(images, name, values, image)
    m = Mesh()
    # One closed annular extrusion avoids duplicate caps where frame rails meet.
    outer = rectangle(X0, X1, FRONT, BOTTOM, TOP)
    inner = rectangle(X0 + RAIL, X1 - RAIL, FRONT, BOTTOM + RAIL, TOP - RAIL)
    rear_outer = rectangle(X0, X1, 0.003, BOTTOM, TOP)
    rear_inner = rectangle(X0 + RAIL, X1 - RAIL, 0.003, BOTTOM + RAIL, TOP - RAIL)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i in range(4):
        j = (i + 1) % 4
        m.face([outer[j], outer[i], inner[i], inner[j]], P + "frame", uv)
        m.face(
            [rear_outer[i], rear_outer[j], rear_inner[j], rear_inner[i]], P + "back", uv
        )
        m.face([outer[i], outer[j], rear_outer[j], rear_outer[i]], P + "edge", uv)
        m.face([inner[j], inner[i], rear_inner[i], rear_inner[j]], P + "frame", uv)
    # The board extends beneath the rabbet, so its hidden edge does not coincide with the frame wall.
    x0, x1 = X0 + RAIL - 0.002, X1 - RAIL + 0.002
    z0, z1 = BOTTOM + RAIL - 0.002, TOP - RAIL + 0.002
    board = Mesh()
    board.box(x0, x1, 0.006, 0.021, z0, z1, P + "back")
    for ps, key, uv in board.faces:
        if all(abs(p[1] - 0.021) < 1e-8 for p in ps):
            coords = [((p[0] - x0) / (x1 - x0), (z1 - p[2]) / (z1 - z0)) for p in ps]
            m.face(ps, art, coords)
        else:
            m.face(ps, key, uv)
    # Facing E is observed on the west wall, with the mural's opposite end at the camera.
    if name.endswith("49"):
        m = m.transformed(270, dy=1, dz=1 / 78.383666)
    # Subpixel source fitting preserves wall depth while correcting the original facing bounds.
    fitted = Mesh()
    axis = 0 if name.endswith("48") else 1
    mid = (
        min(p[axis] for ps, k, u in m.faces for p in ps)
        + max(p[axis] for ps, k, u in m.faces for p in ps)
    ) / 2
    top = max(p[2] for ps, k, u in m.faces for p in ps)
    for ps, key, uv in m.faces:
        coords = []
        for p in ps:
            q = list(p)
            q[axis] = (
                mid
                + (q[axis] - mid) * (1 if axis == 0 else 0.99)
                + (0.5 / 64 if axis == 0 else -0.5 / 64)
            )
            q[2] = (
                top + (q[2] - top) * 1.04 + (0.25 if axis == 0 else -0.25) / 78.383666
            )
            coords.append(q)
        fitted.face(coords, key, uv)
    # Centered tile walls require diagonal XY/Z compensation to retain the source projection.
    m = fitted.transformed(dx=-0.5, dy=-0.5, dz=-0.5 * 64 / 78.383666)
    return (
        m,
        "Original-facing landscape scene in closed thin black wall frame with inset picture board and finite rear edge",
    )
