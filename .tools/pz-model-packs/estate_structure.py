"""Physical roof pieces and stair flights for Estate 39's placed tiles."""

from pathlib import Path
import math
from statistics import median

from PIL import Image
from map_door_models import K, profile_mesh, rectify
from model_geometry import Mesh
from source_assets import tiledefs

OWNER = "Estate 39"
GROUPS = {
    "robin_roof01": (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 19, 22, 23, 26, 27, 28, 29, 33, 43, 44),
    "robin_roof_01a": (
        2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 22,
        24, 25, 26, 27, 30, 31, 32, 33, 34, 35, 38, 40, 41, 42, 43,
        46, 47, 50, 51, 52, 53, 54, 58, 59, 60, 61, 62, 63, 65, 73,
        83, 84, 91, 92,
    ),
    "robin_stair01": (*range(6), *range(8, 14)),
}
NAMES = {f"{sheet}_{i}" for sheet, group in GROUPS.items() for i in group}
SKYLIGHTS = {6: 96, 7: 128, 22: 128, 23: 96}


def catalogue_entries(report, owner):
    if owner != OWNER:
        return {}
    (source,) = (Path(f["path"]) for f in report["tilefiles"] if f["mod"] == OWNER)
    definitions = tiledefs(source)
    return {
        name: {"owner": owner, "properties": definitions[name], "tiledef": str(source)}
        for name in NAMES
    }


def projection(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def source_uv(point, values, size):
    u, v = projection(point)
    return tuple(
        min(1, max(0, (coordinate - offset - 0.5) / (extent - 1)))
        for coordinate, offset, extent in zip((u, v), values[4:6], size)
    )


def slab(mesh, corners, material, uv):
    mesh.face(corners, material, uv)
    bottom = [(x, y, z - 0.035) for x, y, z in corners]
    mesh.face(bottom[::-1], material, uv[::-1])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face((corners[j], corners[i], bottom[i], bottom[j]),
                  material, (uv[j], uv[i], uv[i], uv[j]))


def roof_panel(index, values, image, key, images):
    top = SKYLIGHTS.get(index, values[5])
    base = (192 - top) / K

    def height(x, y):
        if index < 8:
            return base - (x + 0.5) * 32 / K
        if index < 16:
            return base + (x + 0.5) * 32 / K
        if index < 24:
            return base - (y + 0.5) * 32 / K
        if index < 32:
            return base + (y + 0.5) * 32 / K
        return base + (0.5 - abs(x if index < 40 else y)) * 32 / K

    def surface(x0, x1, y0, y1):
        points = [(x, y, height(x, y)) for x, y in
                  ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        slab(mesh, points, key, [source_uv(p, values, image.size) for p in points])

    mesh = Mesh()
    images[key] = image
    if index in SKYLIGHTS:
        # The source roof panes sit on the lower or upper half of the pitched tile.
        axis = 0 if index < 8 else 1
        offset = 0.19 if index in (6, 23) else -0.19
        x0, x1 = ((offset - 0.28, offset + 0.28) if axis == 0 else (-0.36, 0.36))
        y0, y1 = ((offset - 0.28, offset + 0.28) if axis == 1 else (-0.36, 0.36))
        finish = key + "_clean"
        clean = image.copy()
        ref = clean.load()
        for v in range(clean.height):
            for u in range(clean.width):
                r, g, b, a = ref[u, v]
                if a and (a < 150 or max(r, g, b) - min(r, g, b) < 34 and r > 42):
                    ref[u, v] = (24, 62, 65, 255)
        images[key] = clean
        for box in ((-0.5, x0, -0.5, 0.5), (x1, 0.5, -0.5, 0.5),
                    (x0, x1, -0.5, y0), (x0, x1, y1, 0.5)):
            surface(*box)
        images[finish] = Image.new("RGBA", (2, 2), (91, 104, 109, 255))
        for box in ((x0 - 0.032, x0 + 0.037, y0 - 0.032, y1 + 0.032),
                    (x1 - 0.037, x1 + 0.032, y0 - 0.032, y1 + 0.032),
                    (x0 + 0.037, x1 - 0.037, y0 - 0.032, y0 + 0.037),
                    (x0 + 0.037, x1 - 0.037, y1 - 0.037, y1 + 0.032)):
            a, b, c, d = box
            corners = [(x, y, height(x, y) + 0.035) for x, y in
                       ((a, c), (b, c), (b, d), (a, d))]
            slab(mesh, corners, finish, [(0.5, 0.5)] * 4)
    elif index < 32:
        surface(-0.5, 0.5, -0.5, 0.5)
    elif index < 40:
        surface(-0.5, 0, -0.5, 0.5)
        surface(0, 0.5, -0.5, 0.5)
    else:
        surface(-0.5, 0.5, -0.5, 0)
        surface(-0.5, 0.5, 0, 0.5)
    return mesh, "Source-painted pitched roof panel with finite thickness and matching tile seams"


def trim_plane(index, props):
    if "attachedW" in props:
        return -1, -0.5, -0.5
    if "attachedN" in props:
        return 1, -0.5, 0.5
    if "attachedE" in props:
        return -1, 0.5, 0
    if "attachedS" in props:
        return 1, 0.5, 0
    sign = 1 if index < 32 or 64 <= index < 80 else -1
    edge = 0.5 if index // 8 % 2 else -0.5
    if 64 <= index:
        slope = sign * 0.5
    elif index < 16 or 32 <= index < 48:
        slope = sign
    else:
        slope = 0
    return sign, edge, slope


def roof_trim(index, props, values, image, key, images):
    sign, edge, slope = trim_plane(index, props)
    u0, v0 = values[4:6]
    texture, occupied, row0 = rectify(image, u0, v0, slope, 150)
    images[key] = texture
    intercept = (192 if sign > 0 else 256) + 64 * edge

    def point(x, y, depth):
        screen_x = u0 + x
        across = (screen_x - 64) / 64
        z = (intercept + (sign * 0.5 - slope) * screen_x - row0 - y) / K
        if sign > 0:
            return across + edge, edge + depth, z
        return edge + depth, edge - across, z

    return (
        profile_mesh(texture, occupied, key, point, 0.12),
        "Source-painted roof fascia and trim with depth at the roof edge",
    )


def stair(props, image, key, images):
    (role,) = (flag for flag in props if flag.startswith("stairs"))
    section = "BMT".index(role[-2])
    if key not in images:
        columns = [
            [y for y in range(image.height) if image.getpixel((x, y))[3] == 255]
            for x in range(image.width * 3 // 8, image.width * 5 // 8)
        ]
        sample_row = round(median(min(column) for column in columns if column)) + 8
        middle = image.width // 2
        patch = image.crop((middle - 12, sample_row, middle + 12, sample_row + 5))
        colors = [p[:3] for p in patch.getdata() if p[3] == 255]
        wood = tuple(round(median(c)) for c in zip(*colors))
        texture = Image.new("RGBA", patch.size)
        texture.putdata([(*rgb[:3], 255) if rgb[3] == 255 else (*wood, 255) for rgb in patch.getdata()])
        images[key] = texture

    mesh = Mesh()
    storey = math.sqrt(6)
    for i in range(5):
        y0 = 0.3 - i * 0.2
        z = (section + (i + 1) / 5) * storey / 3
        mesh.box(-0.47, 0.47, y0, y0 + 0.2, z - 0.072, z, key)
        points, _, _ = mesh.faces[-5]
        mesh.faces[-5] = (points, key, ((0, 0), (1, 0), (1, 1), (0, 1)))
    if role.endswith("W"):
        mesh = mesh.transformed(degrees=-90)
    return mesh, "Five solid source-finished treads aligned to the native stair rise"


def make(owner, name, props, values, image, images, source_art):
    if owner != OWNER or name not in NAMES:
        return None
    sheet, raw_index = name.rsplit("_", 1)
    index = int(raw_index)
    if sheet == "robin_roof01":
        return roof_panel(index, values, image, name, images)
    if sheet == "robin_roof_01a":
        return roof_trim(index, props, values, image, name, images)
    metal = index in (0, 1, 2, 8, 9, 10)
    finish = "estate_stair_metal" if metal else "estate_stair_wood"
    sample = source_art["robin_stair01_2" if metal else "robin_stair01_5"][1]
    return stair(props, sample, finish, images)
