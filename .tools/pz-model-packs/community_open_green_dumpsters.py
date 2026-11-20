"""Source-projected open green dumpster, partitioned across its two source cells."""

from hashlib import sha256
from math import ceil, floor
import random
from collections import Counter
from PIL import Image
from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from mesh_clip import partition


PREFIX = "community_open_green_dumpsters_"
OWNER = "UnofficialMappersCommunityTilePack"
NAMES = tuple(f"trash_containers_tk_01_{i}" for i in range(16, 24))
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
SOURCE_GRID = {
    "trash_containers_tk_01_16": ("E", (0, 1)),
    "trash_containers_tk_01_17": ("E", (0, 0)),
    "trash_containers_tk_01_18": ("S", (0, 0)),
    "trash_containers_tk_01_19": ("S", (1, 0)),
    "trash_containers_tk_01_20": ("W", (0, 1)),
    "trash_containers_tk_01_21": ("W", (0, 0)),
    "trash_containers_tk_01_22": ("N", (0, 0)),
    "trash_containers_tk_01_23": ("N", (1, 0)),
}

SOURCE_VALUES = {'trash_containers_tk_01_16': [883, 399, 101, 107, 27, 137, 128, 256],
 'trash_containers_tk_01_17': [332, 400, 106, 107, 2, 149, 128, 256],
 'trash_containers_tk_01_18': [455, 359, 105, 102, 19, 149, 128, 256],
 'trash_containers_tk_01_19': [116, 107, 114, 104, 0, 136, 128, 256],
 'trash_containers_tk_01_20': [113, 213, 109, 108, 19, 133, 128, 256],
 'trash_containers_tk_01_21': [103, 438, 101, 106, 0, 146, 128, 256],
 'trash_containers_tk_01_22': [206, 552, 100, 104, 28, 146, 128, 256],
 'trash_containers_tk_01_23': [347, 0, 111, 107, 0, 133, 128, 256]}
SOURCE_RGBA = {'trash_containers_tk_01_16': '6c538dbb7bae7b0fe0024184d9dec8c73b0c02c04dfbda4f13477bc668379350',
 'trash_containers_tk_01_17': '6265f90b68013bcae7b6b8eeb3b9954af1b6bc6351e2d96c417a7a2759149d6b',
 'trash_containers_tk_01_18': 'df27cd2029147d891d19e2385de687f7667dc36bf0f7349cceef28eebf01f7ab',
 'trash_containers_tk_01_19': '0ab8bc31690e27ac7c59e4952b428107a115c2562aec22ff05333a53905273b0',
 'trash_containers_tk_01_20': '4bd12eaf3f70f416210b7a087c758c6f6fda95d2d9afa751482534d66c0cf4e7',
 'trash_containers_tk_01_21': 'ed5992185e67faa7897b0b0b2d092c7afe26af71cc5e58849d24a0f46a668752',
 'trash_containers_tk_01_22': '5c2cccfcdd39e6fe10f15013807a0d7c73a80acac7b085c3714b29e1500038db',
 'trash_containers_tk_01_23': 'c3cdc1337e67d3cf6318b1112ce58ee2908504774fbcfe1dab646fd484ac93bf'}
COMMON_PROPERTIES = {'BlocksPlacement': '',
 'CanScrap': '',
 'ContainerCapacity': '30',
 'CustomName': 'Green Dumpster',
 'GroupName': 'Open',
 'IsMoveAble': '',
 'IsTrashCan': '',
 'Material': 'MetalPlates',
 'Material2': 'MetalPlates',
 'Material3': 'MetalScrap',
 'PickUpLevel': '2',
 'PickUpTool': 'Crowbar',
 'PickUpWeight': '300',
 'container': 'bin',
 'solidtrans': ''}
def solid_source_field(images, key, source_art, predicate, fallback, size=(16, 16)):
    if key in images:
        return key
    palette = []
    for name in NAMES:
        _, pixels = source_art[name]
        palette.extend(
            (r, g, b)
            for r, g, b, a in pixels.convert("RGBA").getdata()
            if a >= 200 and predicate(r, g, b)
        )
    dominant = Counter(palette).most_common(1)[0][0] if palette else tuple(fallback)
    rng = random.Random(key)
    field = Image.new("RGBA", size)
    px = field.load()
    for y in range(size[1]):
        for x in range(size[0]):
            delta = rng.randrange(-2, 3)
            px[x, y] = tuple(max(0, min(255, c + delta)) for c in dominant) + (255,)
    images[key] = field
    return key


def rectangle(cx, hx, cy, hy, z):
    return [
        (cx - hx, cy - hy, z),
        (cx + hx, cy - hy, z),
        (cx + hx, cy + hy, z),
        (cx - hx, cy + hy, z),
    ]


def add_hood(mesh, profile, material):
    # Rotation from the XZ outline to the X/Y/Z mesh reverses the profile winding.
    front = [(x, -0.167, z) for x, z in profile]
    back = [(x, 0.167, z) for x, z in profile]
    mesh.face(front, material)
    mesh.face(back[::-1], material)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        mesh.face([front[j], front[i], back[i], back[j]], material)


def canonical_camera(point, facing):
    x, y, z = point
    if facing == "N":
        x, y = 1 - x, -y
    elif facing == "E":
        x, y = y, 1 - x
    elif facing == "W":
        x, y = -y, x
    offset = 160 if facing in "EW" else 96
    return offset + 64 * (x - y), 256 + 32 * (x + y) - 78.383666 * z


def green_paint(r, g, b):
    return 17 < g < 175 and g > r * 1.09 and g > b * 1.07


def source_canvas(facing, source_art, box, coating):
    left, top, width, height = box
    canvas = Image.new("RGBA", (width, height), coating)
    names = sorted(
        (name for name, (direction, _) in SOURCE_GRID.items() if direction == facing),
        key=lambda name: SOURCE_GRID[name][1],
    )
    for name in names:
        gx, gy = SOURCE_GRID[name][1]
        values, crop = source_art[name]
        canvas.alpha_composite(
            crop, ((96 if facing in "EW" else 32) + 64 * (gx - gy) + values[4] - left,
                   32 + 32 * (gx + gy) + values[5] - top),
        )
    return canvas


def source_exposure(image, exposure):
    lookup = [min(255, round(channel * exposure)) for channel in range(256)]
    return image.point(lookup * 3 + list(range(256)))


# Each inset quadrilateral stays inside one observed wall and avoids its occluding rim.
INTERIOR_SAMPLES = {
    ("S", True): ((78, 208), (111, 191), (88, 224), (110, 234)),
    ("S", False): ((124, 194), (176, 220), (124, 239), (166, 230)),
    ("N", True): ((81, 206), (115, 187), (93, 221), (113, 228)),
    ("N", False): ((130, 187), (181, 218), (130, 238), (164, 231)),
    ("E", True): ((87, 215), (134, 195), (96, 228), (133, 237)),
    ("E", False): ((148, 197), (174, 211), (147, 232), (165, 224)),
    ("W", True): ((79, 210), (127, 189), (96, 228), (126, 242)),
    ("W", False): ((141, 187), (178, 208), (141, 238), (161, 222)),
}


def interior_finish(points, images, source_art, coating, facing, label):
    key = PREFIX + label + "_" + facing
    first_left = canonical_camera(points[1], facing)[0] < canonical_camera(points[2], facing)[0]
    center = sum(canonical_camera(point, facing)[0] for point in points[1:3]) / 2
    left_wall = center < {"S": 116, "N": 122, "E": 140, "W": 134}[facing]
    if key not in images:
        top_left, top_right, bottom_left, bottom_right = INTERIOR_SAMPLES[facing, left_wall]
        source = source_canvas(facing, source_art, (0, 0, 224, 256), coating)
        field = source.transform(
            (48, 32), Image.Transform.QUAD,
            (*top_left, *bottom_left, *bottom_right, *top_right), Image.Resampling.BILINEAR,
        )
        images[key] = source_exposure(field, 1.22)
    uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
    return key, uv if first_left else [(1 - u, v) for u, v in uv]


def finish_panel(points, images, source_art, coating, facing, label, end=False):
    key = PREFIX + label
    projected = [canonical_camera(point, facing) for point in points]
    us, vs = zip(*projected)
    left, top = floor(min(us)) - 2, floor(min(vs)) - 2
    width, height = ceil(max(us)) + 3 - left, ceil(max(vs)) + 3 - top
    if key not in images:
        canvas = source_canvas(facing, source_art, (left, top, width, height), coating)
        if end:
            anchor_u, anchor_v = canonical_camera((1.115 if facing == "S" else -0.115, 0, 0), facing)
            pixels = list(canvas.getdata())
            candidates, replace = [], []
            for y in range(height):
                for x in range(width):
                    r, g, b, _ = pixels[y * width + x]
                    offset = left + x + 0.5 - anchor_u
                    height_z = (anchor_v - top - y - 0.5 - offset * 0.5) / 78.383666
                    hardware = abs(offset) < 43 and 0.25 < height_z < 0.67
                    if green_paint(r, g, b) and (g >= 50 or not hardware):
                        candidates.append((x, y))
                    elif hardware and (g < 50 or max(r, g, b) - min(r, g, b) < 36):
                        replace.append(y * width + x)
            if candidates:
                nearest = nearest_pixels(candidates, width, height)
                for index in replace:
                    x, y = nearest[index]
                    pixels[index] = pixels[y * width + x]
            else:
                for index in replace:
                    pixels[index] = coating
            canvas.putdata(pixels)
        images[key] = source_exposure(canvas, 1.16)
    return key, [((u - left) / width, (v - top) / height) for u, v in projected]


def build_vessel(images, source_art, facing):
    under = solid_source_field(images, PREFIX + "base", source_art, green_paint, (48, 76, 43))
    inner = solid_source_field(images, PREFIX + "interior", source_art,
                               lambda r, g, b: green_paint(r, g, b) and g < 70, (43, 58, 39))
    rim = solid_source_field(images, PREFIX + "rim", source_art,
                             lambda r, g, b: green_paint(r, g, b) and g > 91, (95, 120, 73))
    metal = solid_source_field(images, PREFIX + "galvanized", source_art,
                               lambda r, g, b: 100 < min(r, g, b) < 190
                               and max(r, g, b) - min(r, g, b) < 23, (145, 147, 140))
    if PREFIX + "rim_highlight" not in images:
        images[PREFIX + "rim_highlight"] = source_exposure(images[rim], 1.26)
    coating = images[under].getpixel((7, 7))
    bottom = rectangle(0.5, 0.55, 0, 0.435, 0)
    outer = rectangle(0.5, 0.605, 0, 0.484, 0.665)
    lip = rectangle(0.5, 0.629, 0, 0.507, 0.690)
    tip = rectangle(0.5, 0.616, 0, 0.498, 0.708)
    mouth = rectangle(0.5, 0.565, 0, 0.447, 0.708)
    inner_lip = rectangle(0.5, 0.555, 0, 0.436, 0.685)
    floor_ring = rectangle(0.5, 0.478, 0, 0.349, 0.14)
    mesh = Mesh()
    visible = {"S": (0, 3), "N": (1, 2), "E": (0, 1), "W": (2, 3)}
    opposite = {"S": "N", "N": "S", "E": "W", "W": "E"}
    mesh.face(bottom[::-1], under)
    mesh.face(floor_ring, inner)
    for i in range(4):
        j = (i + 1) % 4
        exterior = [bottom[i], bottom[j], outer[j], outer[i]]
        outer_view = "S" if i in (1, 2) else "N"
        key, uv = finish_panel(exterior, images, source_art, coating, outer_view,
                               f"outer_{i}", end=i % 2 == 1)
        mesh.face(exterior, key, uv)
        mesh.face([outer[i], outer[j], lip[j], lip[i]], under)
        mesh.face([lip[i], lip[j], tip[j], tip[i]], rim)
        mesh.face([tip[i], tip[j], mouth[j], mouth[i]], PREFIX + "rim_highlight")
        mesh.face([mouth[i], mouth[j], inner_lip[j], inner_lip[i]], rim)
        interior = [floor_ring[i], inner_lip[i], inner_lip[j], floor_ring[j]]
        inner_view = facing if i in visible[facing] else opposite[facing]
        key, uv = interior_finish(interior, images, source_art, coating, inner_view,
                                  f"inner_{i}")
        mesh.face(interior, key, uv)
    # Each short end has a sloped galvanized hood seated on a steel backing.
    for sign in (-1, 1):
        mount = (1.063, 1.153) if sign > 0 else (-0.153, -0.063)
        mesh.box(*mount, -0.126, 0.126, 0.349, 0.481, under)
        profile = [(1.088, 0.394), (1.232, 0.403), (1.232, 0.483), (1.088, 0.566)]
        if sign < 0:
            profile = [(1 - x, z) for x, z in reversed(profile)]
        add_hood(mesh, profile, metal)
        ledge = (1.083, 1.196) if sign > 0 else (-0.196, -0.083)
        mesh.box(*ledge, -0.154, 0.154, 0.355, 0.394, metal)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE_GRID:
        return None
    facing, (gx, gy) = SOURCE_GRID[name]
    original = {key: value for key, value in props.items()
                if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}}
    if original != dict(COMMON_PROPERTIES, Facing=facing, SpriteGridPos=f"{gx},{gy}"):
        raise ValueError(f"Open green dumpster properties changed: {name}")
    if not source_art or set(NAMES) - source_art.keys():
        raise ValueError("All eight source sections are required")
    for sprite, (metadata, crop) in [(n, source_art[n]) for n in NAMES] + [(name, (values, image))]:
        if (list(metadata) != SOURCE_VALUES[sprite] or crop.mode != "RGBA"
                or crop.size != tuple(metadata[2:4])
                or sha256(crop.tobytes()).hexdigest() != SOURCE_RGBA[sprite]):
            raise ValueError(f"Open green dumpster original artwork changed: {sprite}")
    mesh = build_vessel(images, source_art, facing)
    mesh = mesh.transformed(ROTATION[facing], dx=int(facing == "N"), dy=int(facing == "E"))
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    cells = [(x - gx, y - gy) for direction, (x, y) in SOURCE_GRID.values()
             if direction == facing]
    result = partition(mesh, {"SpriteGridPos": "0,0", "_GridCells": cells})
    return result, "Open green steel dumpster with a rolled rim, recessed floor and fixed side artwork."
