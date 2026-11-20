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

TIPPED_GREEN_NAMES = tuple(f"trash_containers_tk_01_{i}" for i in range(24, 32))
TIPPED_GREEN_VALUES = {'trash_containers_tk_01_24': [897, 104, 101, 182, 27, 62, 128, 256],
 'trash_containers_tk_01_25': [458, 177, 107, 180, 1, 76, 128, 256],
 'trash_containers_tk_01_26': [460, 0, 108, 175, 19, 76, 128, 256],
 'trash_containers_tk_01_27': [0, 0, 114, 177, 0, 63, 128, 256],
 'trash_containers_tk_01_28': [0, 288, 109, 148, 19, 93, 128, 256],
 'trash_containers_tk_01_29': [674, 337, 101, 146, 0, 106, 128, 256],
 'trash_containers_tk_01_30': [0, 742, 100, 144, 28, 106, 128, 256],
 'trash_containers_tk_01_31': [232, 106, 111, 148, 0, 92, 128, 256]}
TIPPED_GREEN_RGBA = {'trash_containers_tk_01_24': '526f7dce34343c117c85187ad4247b532d30dacb59f3484b55d40447dafeaa94',
 'trash_containers_tk_01_25': 'cb8852d4954cea3f110dc3547a39282ca7f755b168ba5e95a057b65973a05cb9',
 'trash_containers_tk_01_26': '5a6c2f6b72d3a05b42c8f445278b046a47da8c65e05343ab5b3d89f446a20292',
 'trash_containers_tk_01_27': '6e9600e6e7422b6c4ae325d6ba36133085c13d55d8512d2978abe643de6510f4',
 'trash_containers_tk_01_28': '29412cb06b36b1cf920b999f73dc46bc494ccb9b92015f12e681083e5f490fec',
 'trash_containers_tk_01_29': 'eaef32627423a2efde4045d9d10c631ce60c9af1f696f9c5042c8847571d8730',
 'trash_containers_tk_01_30': '981615c855c6d018b5a881ae42345527654c0ecca9a200af5eb8b97f8b2c4a60',
 'trash_containers_tk_01_31': 'eb7b4a0fe028657bc576cedce46627d1412083c964697472780e48cb1950bc71'}
TIPPED_BROWN_NAMES = tuple(f"trash_containers_tk_01_{i}" for i in range(48, 56))
TIPPED_BROWN_VALUES = {'trash_containers_tk_01_48': [780, 228, 101, 182, 27, 62, 128, 256],
 'trash_containers_tk_01_49': [345, 218, 108, 180, 1, 76, 128, 256],
 'trash_containers_tk_01_50': [0, 289, 108, 175, 19, 76, 128, 256],
 'trash_containers_tk_01_51': [0, 0, 113, 177, 0, 63, 128, 256],
 'trash_containers_tk_01_52': [343, 0, 109, 148, 19, 93, 128, 256],
 'trash_containers_tk_01_53': [110, 325, 101, 146, 0, 106, 128, 256],
 'trash_containers_tk_01_54': [213, 365, 100, 144, 28, 106, 128, 256],
 'trash_containers_tk_01_55': [230, 0, 111, 148, 0, 92, 128, 256]}
TIPPED_BROWN_RGBA = {'trash_containers_tk_01_48': 'd840bd26605b5c7f64c12b2cb1140bfc6531fe35e5971ba0f5f4e2ac21d68e00',
 'trash_containers_tk_01_49': '2c71aeedd416c7199f6a5a7da9ed46b0b863795e3a6aa31c8061e30ea782648e',
 'trash_containers_tk_01_50': '71b9090333c4f85bc598c1549bdbb4df4679dba7ba0b9e54427f6263fac86934',
 'trash_containers_tk_01_51': 'd7ad0ed4ca966ac0fd6918837ea284553c9020851b1ec9d8473d0af9f11fb090',
 'trash_containers_tk_01_52': '873f770556912d5e18f5e6afee7a97390cda48da720fe935d9e9118f3d02e70d',
 'trash_containers_tk_01_53': 'b8d959cbcfe326a566feed814334aeff4d7339fc8943a72d89310cb4e23727fc',
 'trash_containers_tk_01_54': '43706db12cf7519a2fd6156f80722d4549f01560ca19e38736f3ae769c6aada6',
 'trash_containers_tk_01_55': '4a7fbcaaf05058ffaac7b2bf8f7689a07e2cd118c66fe47eb1b255130104a210'}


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


def brown_paint(r, g, b):
    return 35 < r < 180 and 1.14 * g < r < 1.72 * g and 1.12 * b < g < 1.91 * b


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


def interior_finish(points, images, source_art, coating, facing, label, prefix, paint, tipped):
    key = prefix + label + "_" + facing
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
        if tipped:
            pixels = list(field.getdata())
            valid = [(j % field.width, j // field.width) for j, (r, g, b, _) in enumerate(pixels)
                     if paint(r, g, b)]
            nearest = nearest_pixels(valid, field.width, field.height) if valid else None
            for j, (r, g, b, _) in enumerate(pixels):
                if not paint(r, g, b):
                    if nearest:
                        x, y = nearest[j]
                        pixels[j] = pixels[y * field.width + x]
                    else:
                        pixels[j] = coating
            field.putdata(pixels)
        images[key] = source_exposure(field, 1.22)
    uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
    return key, uv if first_left else [(1 - u, v) for u, v in uv]


def finish_panel(points, images, source_art, coating, facing, label, prefix, paint, tipped, end=False):
    key = prefix + label + ("_" + facing if tipped else "")
    projected = [canonical_camera(point, facing) for point in points]
    us, vs = zip(*projected)
    left, top = floor(min(us)) - 2, floor(min(vs)) - 2
    width, height = ceil(max(us)) + 3 - left, ceil(max(vs)) + 3 - top
    if key not in images:
        canvas = source_canvas(facing, source_art, (left, top, width, height), coating)
        if end:
            anchor_u, anchor_v = canonical_camera((1.115 if facing in "SW" else -0.115, 0, 0), facing)
            pixels = list(canvas.getdata())
            candidates, replace = [], []
            for y in range(height):
                for x in range(width):
                    r, g, b, _ = pixels[y * width + x]
                    offset = left + x + 0.5 - anchor_u
                    height_z = (anchor_v - top - y - 0.5 + offset * (0.5 if facing in "EW" else -0.5)) / 78.383666
                    hardware = abs(offset) < 43 and 0.25 < height_z < 0.67
                    if paint(r, g, b) and (g >= 50 or not hardware):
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
        images[key] = source_exposure(canvas, 1.27 if tipped else 1.16)
    return key, [((u - left) / width, (v - top) / height) for u, v in projected]


def build_vessel(images, source_art, facing, prefix=PREFIX, brown=False, tipped=False):
    paint = brown_paint if brown else green_paint
    under = solid_source_field(images, prefix + "base", source_art, paint, (99, 69, 51) if brown else (48, 76, 43))
    inner = solid_source_field(images, prefix + "interior", source_art,
                               lambda r, g, b: paint(r, g, b) and g < 70, (72, 49, 36) if brown else (43, 58, 39))
    rim = solid_source_field(images, prefix + "rim", source_art,
                             lambda r, g, b: paint(r, g, b) and g > (80 if brown else 91), (121, 84, 59) if brown else (95, 120, 73))
    metal = solid_source_field(images, prefix + "galvanized", source_art,
                               lambda r, g, b: 100 < min(r, g, b) < 190
                               and max(r, g, b) - min(r, g, b) < 23, (145, 147, 140))
    if prefix + "rim_highlight" not in images:
        images[prefix + "rim_highlight"] = source_exposure(images[rim], 1.26)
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
        if tipped:
            outer_view = opposite[facing] if i in visible[facing] else facing
        else:
            outer_view = "S" if i in (1, 2) else "N"
        key, uv = finish_panel(exterior, images, source_art, coating, outer_view,
                               f"outer_{i}", prefix, paint, tipped, end=i % 2 == 1)
        mesh.face(exterior, key, uv)
        mesh.face([outer[i], outer[j], lip[j], lip[i]], under)
        mesh.face([lip[i], lip[j], tip[j], tip[i]], rim)
        mesh.face([tip[i], tip[j], mouth[j], mouth[i]], prefix + "rim_highlight")
        mesh.face([mouth[i], mouth[j], inner_lip[j], inner_lip[i]], rim)
        interior = [floor_ring[i], inner_lip[i], inner_lip[j], floor_ring[j]]
        inner_view = facing if i in visible[facing] else opposite[facing]
        key, uv = interior_finish(interior, images, source_art, coating, inner_view,
                                  f"inner_{i}", prefix, paint, tipped)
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
    if tipped:
        add_raised_lid(mesh, images, source_art, prefix)
    return mesh


def add_lid_ridge(mesh, x, y, direction, material, crease):
    # Shared trapezoid profile keeps the stamped rib readable in a side view.
    profile = [
        (x - 0.023, y - direction * 0.005),
        (x + 0.023, y - direction * 0.005),
        (x + 0.009, y + direction * 0.015),
        (x - 0.008, y + direction * 0.015),
    ]
    if direction < 0:
        profile.reverse()
    bottom = [(px, py, 0.708) for px, py in profile]
    top = [(px, py, 1.607) for px, py in profile]
    mesh.face(bottom[::-1], material)
    mesh.face(top, material)
    for i in range(4):
        j = (i + 1) % 4
        # The folded slopes carry the darker valley beside the central rib.
        mesh.face([bottom[i], bottom[j], top[j], top[i]], crease if i % 2 else material)


def add_raised_lid(mesh, images, art, prefix):
    dark = solid_source_field(
        images, prefix + "lid", art,
        lambda r, g, b: 44 <= g <= 50 and max(r, g, b) - min(r, g, b) < 15,
        (47, 48, 48),
    )
    crest = solid_source_field(
        images, prefix + "lid_crest", art,
        lambda r, g, b: 47 <= g <= 59 and max(r, g, b) - min(r, g, b) < 17,
        (49, 50, 51),
    )
    crease = solid_source_field(
        images, prefix + "lid_crease", art,
        lambda r, g, b: 33 <= g <= 37 and max(r, g, b) - min(r, g, b) < 15,
        (34, 35, 36),
    )
    steel = prefix + "galvanized"
    mesh.box(-0.112, 1.117, -0.49, -0.464, 0.695, 1.613, dark)
    for i in range(8):
        x = -0.061 + 0.153 * i
        add_lid_ridge(mesh, x, -0.490, -1, crest, crease)
        add_lid_ridge(mesh, x, -0.464, 1, crest, crease)
    mesh.box(-0.118, 1.124, -0.504, -0.450, 1.602, 1.625, crest)
    for x in (0.037, 0.495, 0.962):
        mesh.segment((x - 0.055, -0.474, 0.703), (x + 0.055, -0.474, 0.703),
                     0.022, steel, 8)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER:
        return None
    brown = name in TIPPED_BROWN_NAMES
    tipped = brown or name in TIPPED_GREEN_NAMES
    if not tipped and name not in SOURCE_GRID:
        return None
    names = TIPPED_BROWN_NAMES if brown else TIPPED_GREEN_NAMES if tipped else NAMES
    without_variant = NAMES[names.index(name)]
    facing, (gx, gy) = SOURCE_GRID[without_variant]
    original = {key: value for key, value in props.items()
                if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}}
    expected = dict(COMMON_PROPERTIES, Facing=facing, SpriteGridPos=f"{gx},{gy}")
    if tipped:
        expected.update(GroupName="Tipped Open")
        del expected["solidtrans"]
        expected["solid"] = ""
    if brown:
        expected.update(CustomName="Brown Dumpster")
    if original != expected:
        raise ValueError(f"Open dumpster properties changed: {name}: {original}")
    if not source_art or set(names) - source_art.keys():
        raise ValueError("All eight source sections are required")
    values_by_name = TIPPED_BROWN_VALUES if brown else TIPPED_GREEN_VALUES if tipped else SOURCE_VALUES
    hashes = TIPPED_BROWN_RGBA if brown else TIPPED_GREEN_RGBA if tipped else SOURCE_RGBA
    for sprite, (metadata, crop) in [(n, source_art[n]) for n in names] + [(name, (values, image))]:
        if (list(metadata) != values_by_name[sprite] or crop.mode != "RGBA"
                or crop.size != tuple(metadata[2:4])
                or sha256(crop.tobytes()).hexdigest() != hashes[sprite]):
            raise ValueError(f"Open dumpster original artwork changed: {sprite}")
    canonical_art = dict(zip(NAMES, (source_art[sprite] for sprite in names)))
    tone = "brown" if brown else "green"
    prefix = f"community_tipped_{tone}_dumpsters_" if tipped else PREFIX
    mesh = build_vessel(images, canonical_art, facing, prefix, brown, tipped)
    mesh = mesh.transformed(ROTATION[facing], dx=int(facing == "N"), dy=int(facing == "E"))
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    cells = [(x - gx, y - gy) for direction, (x, y) in SOURCE_GRID.values()
             if direction == facing]
    result = partition(mesh, {"SpriteGridPos": "0,0", "_GridCells": cells})
    if tipped:
        return result, f"Open {tone} steel dumpster with stable end fittings and a raised ribbed lid."
    return result, "Open green steel dumpster with a rolled rim, recessed floor and fixed side artwork."
