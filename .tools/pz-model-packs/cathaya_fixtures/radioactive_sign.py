"""Source-fitted radioactive warning plates on grounded steel posts."""

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_01_72", "cathaya_furniture_01_73"}
PREFIX = "cathaya_radioactive_sign_"
# Screen-space sign corners measured from each exact source image, clockwise from top.
CORNERS = {
    "cathaya_furniture_01_72": ((66, 43), (97, 65), (63, 120), (30, 97)),
    "cathaya_furniture_01_73": ((57, 43), (93, 97), (60, 120), (26, 65)),
}
K = 78.383666


def _median(values, fallback):
    if not values:
        return fallback
    return tuple(sorted(p[i] for p in values)[len(values) // 2] for i in range(3))


def _tex(images, name, key, image):
    material = PREFIX + name + "_" + key
    images.setdefault(material, image)
    return material


def _source_canvas(name, values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def _corner_world(name, screen, root):
    u, v = screen
    root_x, root_y = root
    if name.endswith("_72"):
        y = root_x - (u - 64) / 64
        x = root_x
    else:
        x = root_y + (u - 64) / 64
        y = root_y
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(screen):
    return (screen[0] / 127, screen[1] / 255)


def _panel(mesh, corners, thickness, front_material, side_material, face_uv):
    name_top, name_right, name_bottom, name_left = corners
    normal_axis = (
        0
        if abs(name_top[0] - name_right[0]) < 1e-8
        and abs(name_top[0] - name_left[0]) < 1e-8
        else 1
    )
    # The measured panel lies in XZ for S and YZ for E; orient its artwork toward the camera.
    if normal_axis == 1:
        front = [(x, y + thickness / 2, z) for x, y, z in corners]
        back = [(x, y - thickness / 2, z) for x, y, z in corners]
    else:
        front = [(x + thickness / 2, y, z) for x, y, z in corners]
        back = [(x - thickness / 2, y, z) for x, y, z in corners]
    mesh.face(front, front_material, face_uv)
    mesh.face(back[::-1], front_material, face_uv[::-1])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([front[j], front[i], back[i], back[j]], side_material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected_facing = "E" if name.endswith("_72") else "S"
    if (
        props.get("GroupName") != "Radioactive"
        or props.get("Facing") != expected_facing
    ):
        raise ValueError(f"Unexpected radioactive sign metadata for {name}")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both exact radioactive sign source facings are required")

    canvas = _source_canvas(name, values, image)
    source_pixels = list(canvas.getdata())
    metal_pixels = [
        p[:3]
        for p in source_pixels
        if p[3] >= 128 and max(p[:3]) - min(p[:3]) < 38 and 45 < p[0] < 190
    ]
    metal = _median(metal_pixels, (93, 98, 103))
    face_image = canvas.copy()
    face_material = _tex(images, name, "face", face_image)
    edge_image = Image.new("RGBA", (8, 8), metal + (255,))
    edge_material = _tex(images, name, "edge", edge_image)
    pole_image = Image.new("RGBA", (8, 8), metal + (255,))
    pole_material = _tex(images, name, "pole", pole_image)

    root_screen_x = 59.5 if name.endswith("_72") else 63.5
    root_v = 226
    delta_u = root_screen_x - 64
    delta_v = root_v - 224
    dx = delta_u / 128 + delta_v / 64
    dy = delta_v / 64 - delta_u / 128
    root = (dx, dy)
    geometry_corners = list(CORNERS[name])
    geometry_corners[2] = (root_screen_x, geometry_corners[2][1])
    points = [_corner_world(name, point, root) for point in geometry_corners]

    mesh = Mesh()
    face_uv = [_uv(point) for point in CORNERS[name]]
    _panel(mesh, points, 0.012, face_material, edge_material, face_uv)

    # The thin steel post overlaps the lower sign point and ends on the tile floor.
    lower = points[2]
    post_x, post_y = root
    post_top = lower[2] + 0.025
    mesh.segment(
        (post_x, post_y, 0), (post_x, post_y, post_top), 0.027, pole_material, 8
    )
    mesh.smooth({pole_material})
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Finite yellow radioactive warning plate with source artwork, thin steel rim, and a grounded steel support post",
    )
