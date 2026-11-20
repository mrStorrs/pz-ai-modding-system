"""Source-fitted finite case and illuminated front for Constown's T sign."""

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAME = "pineville_signs_03_10"
PREFIX = "constown_t_sign_"
K = 78.383666
BACK_Y = -0.5
FRONT_Y = 0.0
FACES = {
    NAME: {
        "values": (0, 0, 97, 128, 29, 111, 128, 256),
        "props": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Sign",
            "Facing": "S",
            "ForceSingleItem": "",
            "GroupName": "T",
            "IsLow": "",
            "IsMoveAble": "",
            "LightRadius": "2",
            "Material": "Electric",
            "Material2": "Glass",
            "Material3": "MetalScrap",
            "PickUpLevel": "2",
            "PickUpWeight": "100",
            "SpriteGridPos": "0,0",
            "attachedN": "",
            "lightB": "98",
            "lightG": "128",
            "lightR": "128",
            "lightswitch": "",
            "solidtrans": "",
        },
        # Source-crop pixel-edge corners, ordered front TL, TR, BR, BL then
        # the observed rear/top and side corners. The rear is at attachedN.
        "front": ((0, 15), (59, 44), (59, 112), (0, 84)),
        "back": ((23, 0), (90, 29), (90, 98), (33, 69)),
    }
}
CONTACTS = {}
TEXTURE_BOXES = {}


def pixel_uv(point, crop_box):
    x0, y0, x1, y1 = crop_box
    width, height = x1 - x0, y1 - y0
    # Vertices lie on source pixel boundaries. At an interior raster sample,
    # this maps its center to the corresponding source texel center.
    return (
        max(0.0, min(1.0, (point[0] - x0 - 0.5) / max(1, width - 1))),
        max(0.0, min(1.0, (point[1] - y0 - 0.5) / max(1, height - 1))),
    )


def source_point(values, screen, y):
    u = values[4] + screen[0]
    v = values[5] + screen[1]
    x = y + (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return (x, y, z)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def oriented(mesh, points, material, texcoords, center):
    normal = cross(
        tuple(points[1][i] - points[0][i] for i in range(3)),
        tuple(points[2][i] - points[0][i] for i in range(3)),
    )
    face_center = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    desired = tuple(face_center[i] - center[i] for i in range(3))
    if dot(normal, desired) < 0:
        points, texcoords = list(reversed(points)), list(reversed(texcoords))
    mesh.face(points, material, texcoords)


def polygon_contains(point, polygon):
    x, y = point
    inside = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            inside = not inside
    return inside


def polygon_base(image, polygon, default):
    colors = [
        image.getpixel((x, y))[:3]
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 16
        and polygon_contains((x + 0.5, y + 0.5), polygon)
    ]
    if not colors:
        return default
    return tuple(
        sorted(color[i] for color in colors)[len(colors) // 2] for i in range(3)
    )


def surface_box(image, polygon, padding):
    x0 = max(0, math.floor(min(p[0] for p in polygon)) - padding)
    y0 = max(0, math.floor(min(p[1] for p in polygon)) - padding)
    x1 = min(image.width, math.ceil(max(p[0] for p in polygon)) + padding)
    y1 = min(image.height, math.ceil(max(p[1] for p in polygon)) + padding)
    return x0, y0, x1, y1


def opaque_face_crop(image, polygon, crop_box, default=(120, 120, 120)):
    x0, y0, x1, y1 = crop_box
    base = polygon_base(image, polygon, default)
    texture = Image.new("RGBA", (x1 - x0, y1 - y0), base + (255,))
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = image.getpixel((x, y))
            rgb = tuple(
                (rgb * a + base[i] * (255 - a) + 127) // 255
                for i, rgb in enumerate((r, g, b))
            )
            texture.putpixel((x - x0, y - y0), rgb + (255,))
    return texture, base


def solid_patch(color, factor=1.0):
    rgb = tuple(max(0, min(255, round(channel * factor))) for channel in color)
    return Image.new("RGBA", (4, 4), rgb + (255,))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    spec = FACES[name]
    if (
        props != spec["props"]
        or tuple(values) != spec["values"]
        or image.size != tuple(values[2:4])
    ):
        raise ValueError(
            f"Unexpected source metadata, atlas rectangle or trim for {name}"
        )

    p = spec["front"]
    q = spec["back"]
    polygons = {
        "front": (p[0], p[1], p[2], p[3]),
        "top": (p[0], p[1], q[1], q[0]),
        "side": (p[1], p[2], q[2], q[1]),
        "bottom": (p[3], p[2], q[2], q[3]),
        "left": (p[0], p[3], q[3], q[0]),
    }
    prefix = PREFIX + name + "_"
    materials = {}
    defaults = {"front": (227, 218, 193), "top": (174, 176, 173), "side": (83, 85, 89)}
    for face in ("front", "top", "side"):
        key = prefix + face
        crop_box = TEXTURE_BOXES.get(key)
        if crop_box is None:
            crop_box = surface_box(image, polygons[face], 2)
            TEXTURE_BOXES[key] = crop_box
        if key not in images:
            images[key], _ = opaque_face_crop(
                image, polygons[face], crop_box, defaults[face]
            )
        materials[face + "_box"] = crop_box
    if prefix + "rear" not in images:
        images[prefix + "rear"] = solid_patch((74, 78, 82))
        images[prefix + "underside"] = solid_patch((95, 99, 102), 0.85)
        images[prefix + "left"] = solid_patch((120, 121, 119), 0.9)
    materials.update(
        {
            "rear": prefix + "rear",
            "bottom": prefix + "underside",
            "left": prefix + "left",
        }
    )

    front = [source_point(values, point, FRONT_Y) for point in p]
    back = [source_point(values, point, BACK_Y) for point in q]
    all_points = front + back
    center = tuple(
        sum(point[i] for point in all_points) / len(all_points) for i in range(3)
    )
    mesh = Mesh()

    def add(points2d, points3d, material, crop_box):
        oriented(
            mesh,
            points3d,
            material,
            [pixel_uv(point, crop_box) for point in points2d],
            center,
        )

    # Full source-backed visible facets; the hidden reverse and bottom use
    # restrained metal finishes inferred from the visible casing.
    front_box = materials["front_box"]
    top_box = materials["top_box"]
    side_box = materials["side_box"]
    add(polygons["front"], front, prefix + "front", front_box)
    add(
        polygons["top"], [front[0], front[1], back[1], back[0]], prefix + "top", top_box
    )
    add(
        polygons["side"],
        [front[1], front[2], back[2], back[1]],
        prefix + "side",
        side_box,
    )
    add(
        polygons["bottom"],
        [front[3], front[2], back[2], back[3]],
        prefix + "underside",
        (0, 0, 1, 1),
    )
    add(
        polygons["left"],
        [front[0], front[3], back[3], back[0]],
        prefix + "left",
        (0, 0, 1, 1),
    )
    add(
        (q[0], q[3], q[2], q[1]),
        [back[0], back[3], back[2], back[1]],
        prefix + "rear",
        (0, 0, 1, 1),
    )
    contact = [point for point in back]
    CONTACTS[name] = {
        "back_y": BACK_Y,
        "rear_vertices": [list(point) for point in contact],
        "source_corners": {"front": p, "back": q},
    }
    return mesh, (
        f"Opaque source-printed illuminated T sign in a closed tapered metal case; observed front, top and right casing facets, "
        f"with inferred plain metal rear. The broad rear lies on the attachedN wall plane Y={BACK_Y:.1f}; the dark lower-right source mark is treated as cast shadow and excluded."
    )
