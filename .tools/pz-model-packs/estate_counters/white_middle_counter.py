"""Joined Ro-Miku base cupboards with two framed, recessed doors."""

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
FACINGS = {
    "robin_cooking01_41": "N",
    "robin_cooking01_43": "E",
    "robin_cooking01_45": "S",
    "robin_cooking01_47": "W",
}
PREFIX = "estate39_white_middle_"
TOP = 35 * 2.4494896 / 96
HALF_WIDTH = 0.4999
FRONT = 0.12
BACK = -HALF_WIDTH


def _sample(canvas, upper_left, across, down, width, height):
    """Sample one feature-free parallelogram of the original S-facing finish."""
    result = Image.new("RGBA", (width, height))
    for j in range(height):
        for i in range(width):
            u, v = (i + 0.5) / width, (j + 0.5) / height
            x = int(upper_left[0] + across[0] * u + down[0] * v)
            y = int(upper_left[1] + across[1] * u + down[1] * v)
            pixel = canvas.getpixel((x, y))
            if pixel[3] < 200:
                raise ValueError(f"Cupboard finish includes background at {(x, y)}")
            result.putpixel((i, j), pixel[:3] + (255,))
    return result


def _finishes(source_art, images):
    values, image = source_art["robin_cooking01_45"]
    canvas = Image.new("RGBA", (values[6], values[7]))
    canvas.paste(image, values[4:6])
    # Sample the lower half of each door so its texture contains no painted pull.
    patches = {
        "stone": ((61, 126), (61, 32), (-36, 17), 64, 40),
        "slab_edge": ((25, 148), (58, 30), (0, 3), 60, 4),
        "case": ((87, 185), (33, -16), (0, 45), 36, 46),
        "plinth": ((88, 239), (29, -14.5), (0, 2), 30, 3),
        "panel_left": ((30, 181), (20, 10), (0, 17), 24, 20),
        "panel_right": ((57, 194), (20, 10), (0, 17), 24, 20),
        "rail": ((25, 163), (1, 0), (0, 32), 2, 32),
        "pull": ((47, 176), (1, 0), (0, 2), 2, 3),
    }
    for material, args in patches.items():
        images[PREFIX + material] = _sample(canvas, *args)


def _box(mesh, bounds, material, top_material=None):
    start = len(mesh.faces)
    mesh.box(*bounds, PREFIX + material)
    for index in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[index]
        normal_axis = next(axis for axis in range(3) if len({p[axis] for p in points}) == 1)
        horizontal, vertical = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[normal_axis]
        u0, u1 = bounds[2 * horizontal : 2 * horizontal + 2]
        v0, v1 = bounds[2 * vertical : 2 * vertical + 2]
        uv = [((p[horizontal] - u0) / (u1 - u0), (v1 - p[vertical]) / (v1 - v0)) for p in points]
        if top_material and normal_axis == 2 and points[0][2] == bounds[5]:
            key = PREFIX + top_material
        mesh.faces[index] = points, key, uv


def _door(mesh, left, right, panel, handle):
    z0, z1, rail = 0.088, TOP - 0.106, 0.036
    frame_front = FRONT + 0.014
    for a, b in ((left, left + rail), (right - rail, right)):
        _box(mesh, (a, b, FRONT, frame_front, z0, z1), "rail")
    for low, high in ((z0, z0 + rail), (z1 - rail, z1)):
        _box(mesh, (left + rail, right - rail, FRONT, frame_front, low, high), "rail")
    panel_front = FRONT + 0.008
    _box(mesh, (left + rail, right - rail, FRONT, panel_front, z0 + rail, z1 - rail), panel)
    _box(mesh, (handle - 0.017, handle + 0.017, panel_front, FRONT + 0.037, z1 - 0.123, z1 - 0.089), "pull")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACINGS:
        return None
    facing = FACINGS[name]
    if props["Facing"] != facing or props["Surface"] != "35":
        raise ValueError(f"Unexpected cupboard facing or surface: {name}")
    if PREFIX + "stone" not in images:
        _finishes(source_art, images)
    mesh = Mesh()
    slab_base = TOP - 0.075
    toe_height = 0.055
    _box(mesh, (-HALF_WIDTH, HALF_WIDTH, BACK, FRONT - 0.009, 0, toe_height), "plinth")
    _box(mesh, (-HALF_WIDTH, HALF_WIDTH, BACK, FRONT, toe_height, slab_base), "case")
    _box(mesh, (-HALF_WIDTH, HALF_WIDTH, BACK, FRONT, slab_base, TOP), "slab_edge", "stone")
    _door(mesh, -0.46, -0.005, "panel_left", -0.065)
    _door(mesh, 0.005, 0.46, "panel_right", 0.065)

    def oriented(point):
        x, y, z = point
        return {"S": (x, y, z), "E": (y, -x, z), "N": (-x, -y, z), "W": (-y, x, z)}[facing]

    mesh.faces = [([oriented(p) for p in points], key, uv) for points, key, uv in mesh.faces]
    return mesh, f"{facing}-facing Ro-Miku base cupboard with a stone worktop, dark carcass and two teal-framed pale doors with individual pulls"
