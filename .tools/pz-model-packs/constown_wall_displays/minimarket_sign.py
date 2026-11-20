"""Finite, source-printed four-cell Minimarket wall sign."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = tuple(f"pineville_signs_03_{i}" for i in range(60, 64))
PREFIX = "constown_minimarket_sign_"
CAMERA_K = 78.383666
WALL_Y = -0.5
FRONT_Y = -0.49
EDGE_RGB = (187, 182, 186)
BACK_RGB = (31, 15, 1)
SPECS = {
    "pineville_signs_03_60": ([753, 827, 54, 82, 67, 138, 128, 256], 0),
    "pineville_signs_03_61": ([407, 599, 63, 89, 57, 130, 128, 256], 1),
    "pineville_signs_03_62": ([760, 414, 64, 89, 56, 130, 128, 256], 2),
    "pineville_signs_03_63": ([576, 939, 55, 83, 56, 130, 128, 256], 3),
}
EXPECTED_COMMON = {
    "CustomName": "Sign",
    "ForceSingleItem": "",
    "GroupName": "Minimarket",
    "IsMoveAble": "",
    "MoveType": "WallObject",
    "PickUpWeight": "20",
    "attachedN": "",
}


def _source_bounds(values, image):
    alpha = image.getchannel("A")
    coords = []
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x, y)) < 128:
                continue
            u, v = values[4] + x + 0.5, values[5] + y + 0.5
            world_x = (u - 64) / 64 + FRONT_Y
            world_z = (224 + 32 * (world_x + FRONT_Y) - v) / CAMERA_K
            coords.append((world_x, world_z))
    if not coords:
        raise ValueError("Minimarket sign has no opaque source face")
    return (
        min(x for x, _ in coords),
        max(x for x, _ in coords),
        min(z for _, z in coords),
        max(z for _, z in coords),
        len(coords),
    )


def _uv_at_world(x, z, values, image):
    u = 64 + 64 * (x - FRONT_Y)
    v = 224 + 32 * (x + FRONT_Y) - CAMERA_K * z
    px, py = u - values[4] - 0.5, v - values[5] - 0.5
    return (
        max(0.0, min(1.0, px / max(1, image.width - 1))),
        max(0.0, min(1.0, py / max(1, image.height - 1))),
    )


def _normal(points):
    a, b, c = points[:3]
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _orient_face(mesh, points, material, uv, outward):
    normal = _normal(points)
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _flat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _mesh_for(name, values, image, images, source_art):
    face_key = PREFIX + "print_" + name
    if face_key not in images:
        images[face_key] = image.convert("RGBA")
    back_key = _flat(images, PREFIX + "back", BACK_RGB)
    edge_key = _flat(images, PREFIX + "edge", EDGE_RGB)
    bounds = {name: _source_bounds(values, image)}
    complete_family_art = source_art is not None and all(
        section in source_art for section in NAMES
    )
    if complete_family_art:
        for section_name in NAMES:
            section_values, section_image = source_art[section_name]
            bounds[section_name] = _source_bounds(section_values, section_image)
    grid_x = SPECS[name][1]
    x_min, x_max, z_min, z_max, opaque_pixels = bounds[name]
    z_min_left = z_min_right = z_min
    z_max_left = z_max_right = z_max
    if grid_x > 0 and complete_family_art:
        previous = NAMES[grid_x - 1]
        previous_x_max = bounds[previous][1] + grid_x - 1
        x_min = (previous_x_max + x_min + grid_x) / 2 - grid_x
        z_min_left = (bounds[previous][2] + z_min) / 2
        z_max_left = (bounds[previous][3] + z_max) / 2
    if grid_x < len(NAMES) - 1 and complete_family_art:
        following = NAMES[grid_x + 1]
        following_x_min = bounds[following][0] + grid_x + 1
        x_max = (x_max + grid_x + following_x_min) / 2 - grid_x
        z_min_right = (z_min + bounds[following][2]) / 2
        z_max_right = (z_max + bounds[following][3]) / 2
    front_xz = [
        (x_min, z_min_left),
        (x_max, z_min_right),
        (x_max, z_max_right),
        (x_min, z_max_left),
    ]
    front = [(x, FRONT_Y, z) for x, z in front_xz]
    back = [(x, WALL_Y, z) for x, z in front_xz]
    uvs = [_uv_at_world(x, z, values, image) for x, z in front_xz]
    center = tuple(sum(p[i] for p in front) / len(front) for i in range(3))
    mesh = Mesh()
    _orient_face(mesh, front, face_key, uvs, (0, 1, 0))
    _orient_face(
        mesh, list(reversed(back)), back_key, [(0.5, 0.5)] * len(back), (0, -1, 0)
    )
    for i in range(len(front)):
        if complete_family_art and (
            i == 1 and grid_x < len(NAMES) - 1 or i == 3 and grid_x > 0
        ):
            continue
        j = (i + 1) % len(front)
        side = [front[i], front[j], back[j], back[i]]
        side_center = tuple(sum(p[k] for p in side) / 4 for k in range(3))
        outward = (side_center[0] - center[0], 0, side_center[2] - center[2])
        _orient_face(mesh, side, edge_key, [(0.5, 0.5)] * 4, outward)
    if mesh.triangles() > 5000:
        raise ValueError(f"Minimarket sign exceeds the triangle budget: {name}")
    return mesh, opaque_pixels


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    expected_values, grid_x = SPECS[name]
    expected = dict(EXPECTED_COMMON)
    expected.update({"Facing": "S", "SpriteGridPos": f"{grid_x},0"})
    if (
        props != expected
        or list(values) != expected_values
        or image.size != tuple(values[2:4])
    ):
        raise ValueError(
            f"Source identity, properties, or packing changed for {name}: {props}, {values}, {image.size}"
        )
    mesh, opaque_pixels = _mesh_for(name, values, image, images, source_art)
    return mesh, (
        "Constown source-shaped finite Minimarket sign section; "
        f"4-corner planar board, {opaque_pixels} opaque source face pixels, "
        f"tile section {grid_x}/4; source print preserved"
    )
