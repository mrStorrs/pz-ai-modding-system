"""Finite source-fitted M lightbox with a real casing and wall contact."""

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAME = "pineville_signs_03_8"
NAMES = {NAME}
K = 78.383666
WALL = -0.5
FRONT = -0.15625

# Corners trace the opaque casing, front diffuser, roof and exposed right wall.
# The rear-left lower point is inferred behind the front panel; the other five
# exposed corners follow the restored original source pixels.
PIXELS = {
    "front": ((30, 137), (91, 157), (91, 219), (30, 199)),
    "back": ((53, 111), (113, 141), (113, 216), (53, 173)),
}


def _canvas(values, image):
    if tuple(image.size) == (128, 256):
        return image.convert("RGBA").copy()
    result = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _opaque_source(values, image):
    full = _canvas(values, image)
    # Shadows lie outside the modeled casing. Opaque compositing keeps alpha
    # from cutting holes in the real panels and preserves antialiased edges.
    backdrop = Image.new("RGBA", full.size, (99, 99, 102, 255))
    backdrop.alpha_composite(full)
    return backdrop


def _world_at_wall(pixel, y):
    px, py = pixel
    x = (px - 64) / 64 + y
    z = (224 + 32 * (x + y) - py) / K
    return (x, y, z)


def _source_uv(pixel):
    px, py = pixel
    return ((px - 0.5) / 127, (py - 0.5) / 255)


def _outward(face, center):
    points, pixels = face
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    normal = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    midpoint = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    if sum(normal[i] * (midpoint[i] - center[i]) for i in range(3)) < 0:
        return list(reversed(points)), list(
            reversed(pixels)
        ) if pixels is not None else None
    return points, pixels


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("Facing") != "S" or props.get("SpriteGridPos") != "0,0":
        raise ValueError("M sign source facing/grid metadata changed")
    artwork = source_art.get(name) if source_art is not None else (values, image)
    if artwork is None:
        raise ValueError("Approved original M sign artwork is required")
    source_values, source_image = artwork
    if tuple(source_values) != tuple(values):
        raise ValueError("Source values changed during family build")

    material = "constown_m_sign_source_surface"
    back_material = "constown_m_sign_rear_metal"
    texture = _opaque_source(values, source_image)
    if material in images and images[material].tobytes() != texture.tobytes():
        raise ValueError("Source material cache collision")
    images.setdefault(material, texture)
    back_samples = [
        texture.getpixel(p)[:3]
        for p in ((110, 170), (116, 183), (120, 190), (113, 205))
    ]
    back_rgb = tuple(
        round(sum(p[i] for p in back_samples) / len(back_samples)) for i in range(3)
    )
    back_texture = Image.new("RGBA", (8, 8), back_rgb + (255,))
    if (
        back_material in images
        and images[back_material].tobytes() != back_texture.tobytes()
    ):
        raise ValueError("Rear finish cache collision")
    images.setdefault(back_material, back_texture)

    front = [_world_at_wall(p, FRONT) for p in PIXELS["front"]]
    back = [_world_at_wall(p, WALL) for p in PIXELS["back"]]
    vertices = front + back
    center = tuple(sum(p[i] for p in vertices) / len(vertices) for i in range(3))
    faces = [
        (front, list(PIXELS["front"])),
        (back[::-1], None),
        (
            [front[0], back[0], back[1], front[1]],
            [
                PIXELS["front"][0],
                PIXELS["back"][0],
                PIXELS["back"][1],
                PIXELS["front"][1],
            ],
        ),
        (
            [front[1], back[1], back[2], front[2]],
            [
                PIXELS["front"][1],
                PIXELS["back"][1],
                PIXELS["back"][2],
                PIXELS["front"][2],
            ],
        ),
        (
            [front[2], back[2], back[3], front[3]],
            [
                PIXELS["front"][2],
                PIXELS["back"][2],
                PIXELS["back"][3],
                PIXELS["front"][3],
            ],
        ),
        (
            [front[3], back[3], back[0], front[0]],
            [
                PIXELS["front"][3],
                PIXELS["back"][3],
                PIXELS["back"][0],
                PIXELS["front"][0],
            ],
        ),
    ]

    mesh = Mesh()
    for index, (points, pixels) in enumerate(faces):
        points, pixels = _outward((points, pixels), center)
        face_material = back_material if index == 1 else material
        uv = None if pixels is None else [_source_uv(p) for p in pixels]
        mesh.face(points, face_material, uv)

    return mesh, (
        "Closed, finite north-wall lightbox fitted to the original front, roof, "
        "and right-side source corners; source-mapped M/glass/casing finishes "
        "and a full rear wall-contact panel. Dark lower pixels belong to the "
        "cast-shadow region and were not extended into detached geometry."
    )
