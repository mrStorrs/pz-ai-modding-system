"""Source-matched mobile whiteboard for the Stars office sprite family."""

import hashlib
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "stars_office_blackboard1_"
GROUPS = {
    "S": ("shisan_rpd5_64", "shisan_rpd5_65"),
    "E": ("shisan_rpd5_66", "shisan_rpd5_67"),
}
NAMES = {name for group in GROUPS.values() for name in group}
SOURCE = {
    "shisan_rpd5_64": (
        (663, 423, 69, 167, 31, 67, 128, 256),
        "31b87c03ae283696feb7918104ea5c69a2632ee21fcc6ca9dd9a4f83f168a04d",
        {
            "CustomName": "Blackboard1",
            "Facing": "S",
            "GroupName": "Stars office",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "solidtrans": "",
        },
    ),
    "shisan_rpd5_65": (
        (90, 509, 86, 188, 36, 54, 128, 256),
        "de6373623c9f6d4a4aa9825439029ca3c8e3553f3ec3c3263d003ed6ae28011b",
        {
            "CustomName": "Blackboard1",
            "Facing": "S",
            "GroupName": "Stars office",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "SpriteGridPos": "1,0",
            "solidtrans": "",
        },
    ),
    "shisan_rpd5_66": (
        (178, 643, 83, 185, 7, 56, 128, 256),
        "aebbf6979958f74c0eb820315a50485321244770e932591dcf0bb40fa0237e3e",
        {
            "CustomName": "Blackboard1",
            "Facing": "E",
            "GroupName": "Stars office",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,1",
            "solidtrans": "",
        },
    ),
    "shisan_rpd5_67": (
        (441, 638, 70, 167, 26, 66, 128, 256),
        "47d4bb8145b07411cbdca36787524be391787a3f9059d5fbe3bc12bf510bcf83",
        {
            "CustomName": "Blackboard1",
            "Facing": "E",
            "GroupName": "Stars office",
            "IsMoveAble": "",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "solidtrans": "",
        },
    ),
}

BOARD_CORNERS = {
    # top-left, top-right, bottom-right, bottom-left in the composed 2x source canvas
    "S": ((94, 79), (188, 126), (188, 181), (94, 137)),
    "E": ((134, 124), (226, 79), (226, 134), (134, 180)),
}
CAMERA = (0.6123724357, 0.6123724357, 0.5)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def source_canvas(facing, source_art):
    canvas = Image.new("RGBA", (384, 352))
    xbase = 0 if facing == "S" else 128
    for name in GROUPS[facing]:
        values, image = source_art[name]
        gx, gy = map(int, SOURCE[name][2]["SpriteGridPos"].split(","))
        canvas.alpha_composite(
            image, (xbase + 32 + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy))
        )
    return canvas


def bilinear_quad(image, corners, size=(128, 64)):
    tl, tr, br, bl = corners
    width, height = size
    out = Image.new("RGBA", size)
    pixels = []
    for py in range(height):
        v = (py + 0.5) / height
        for px in range(width):
            u = (px + 0.5) / width
            top = (tl[0] * (1 - u) + tr[0] * u, tl[1] * (1 - u) + tr[1] * u)
            bottom = (bl[0] * (1 - u) + br[0] * u, bl[1] * (1 - u) + br[1] * u)
            sx = top[0] * v + bottom[0] * (1 - v)
            sy = top[1] * v + bottom[1] * (1 - v)
            x, y = int(round(sx)), int(round(sy))
            rgba = image.getpixel((x, y))
            if rgba[3] < 96:
                rgba = (145, 151, 142, 255)
            # The native preview applies this face's Lambert shade after sampling.
            pixels.append(
                tuple(min(255, round(c / 0.79)) for c in rgba[:3]) + (rgba[3],)
            )
    out.putdata(pixels)
    return out


def palette_tile(canvas, key, region, predicate, fallback):
    x0, y0, x1, y1 = region
    samples = [
        canvas.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if canvas.getpixel((x, y))[3] > 96 and predicate(canvas.getpixel((x, y))[:3])
    ]
    if len(samples) < 8:
        rgb = fallback
    else:
        samples.sort(key=lambda c: sum(c))
        mid = samples[len(samples) // 2]
        rgb = tuple(min(255, round(int(c) / 0.79)) for c in mid)
    return Image.new("RGBA", (8, 8), rgb + (255,))


def materials(facing, source_art, images):
    board_key = PREFIX + facing + "_board"
    if board_key in images:
        return
    canvas = source_canvas(facing, source_art)
    images[board_key] = bilinear_quad(canvas, BOARD_CORNERS[facing])
    images[PREFIX + facing + "_metal"] = palette_tile(
        canvas,
        "metal",
        (68, 165, 220, 286),
        lambda c: 75 < min(c) and max(c) - min(c) < 34 and max(c) < 175,
        (111, 117, 107),
    )
    images[PREFIX + facing + "_dark"] = palette_tile(
        canvas, "dark", (60, 210, 225, 292), lambda c: max(c) < 78, (30, 32, 30)
    )
    images[PREFIX + facing + "_back"] = Image.new("RGBA", (8, 8), (143, 148, 137, 255))


def box_uv(m, x0, x1, y0, y1, z0, z1, material):
    # Mesh.box has finite outward faces; uniform sampled material makes its default UVs harmless.
    m.box(x0, x1, y0, y1, z0, z1, material)


def cylinder(m, a, b, radius, material, sides=10):
    m.segment(a, b, radius, material, sides)


def whole_geometry(facing):
    m = Mesh()
    prefix = PREFIX + facing + "_"
    metal, dark, back, board = (
        prefix + "metal",
        prefix + "dark",
        prefix + "back",
        prefix + "board",
    )

    # The two writing faces are part of a closed board shell.
    shell = Mesh()
    shell.box(0.035, 1.565, 0.163, 0.247, 1.255, 2.065, back)
    for points, material, uv in shell.faces:
        if all(abs(y - 0.163) < 1e-6 for x, y, z in points) or all(
            abs(y - 0.247) < 1e-6 for x, y, z in points
        ):
            uv = [((x - 0.035) / 1.53, (z - 1.255) / 0.81) for x, y, z in points]
            material = board
        m.face(points, material, uv)
    box_uv(m, 0.000, 1.600, 0.215, 0.285, 1.225, 1.273, metal)
    box_uv(m, 0.000, 1.600, 0.215, 0.285, 2.045, 2.090, metal)
    box_uv(m, 0.000, 0.050, 0.217, 0.283, 1.245, 2.074, metal)
    box_uv(m, 1.550, 1.600, 0.217, 0.283, 1.245, 2.074, metal)

    # Uprights pass through the frame and join the lower brace and floor feet.
    for x in (0.025, 1.575):
        box_uv(m, x - 0.027, x + 0.027, 0.165, 0.225, 0.067, 2.104, metal)
        cylinder(m, (x, -0.255, 0.067), (x, 0.255, 0.067), 0.034, metal, 10)
        # Dark wheel discs at both ends touch the floor and intersect the foot tube.
        for y in (-0.255, 0.255):
            box_uv(m, x - 0.019, x + 0.019, y - 0.019, y + 0.019, 0, 0.026, dark)
            cylinder(m, (x - 0.022, y, 0.040), (x + 0.022, y, 0.040), 0.040, dark, 10)
        # Small bracket caps visible just above the whiteboard's upper corners.
        box_uv(m, x - 0.040, x + 0.040, 0.188, 0.236, 2.079, 2.115, dark)

    # A lower crossbar braces the two rolling uprights below the board.
    cylinder(m, (0.050, 0.195, 0.570), (1.550, 0.195, 0.570), 0.026, metal, 10)

    # One central black retaining clip is attached to the board's lower rail.
    box_uv(m, 0.765, 0.835, 0.282, 0.315, 1.230, 1.268, dark)

    if facing == "E":
        return m.transformed(90, dx=0.366, dy=0.105)
    return m.transformed(dx=0.16)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    expected_values, digest, expected_props = SOURCE[name]
    assert tuple(values) == expected_values, f"Source trim/size drift: {name}"
    assert hashlib.sha256(image.tobytes()).hexdigest() == digest, (
        f"Source image drift: {name}"
    )
    assert props == expected_props, f"Source properties drift: {name}"
    facing = props["Facing"]
    assert name in GROUPS[facing]
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Both source-facing assemblies are required")
    for source_name in NAMES:
        source_values, source_image = source_art[source_name]
        assert tuple(source_values) == SOURCE[source_name][0]
        assert (
            hashlib.sha256(source_image.tobytes()).hexdigest() == SOURCE[source_name][1]
        )
    materials(facing, source_art, images)
    whole = whole_geometry(facing)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    local = whole.transformed(dx=-gx, dy=-gy)
    cells = [(0, 0), (1, 0)] if facing == "S" else [(0, 0), (0, 1)]
    section = partition(local, dict(props, _GridCells=cells))
    if section.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name}")
    return (
        section,
        "Two-cell mobile whiteboard with sampled writing face, metal perimeter frame, two braced uprights, perpendicular caster feet and four grounded wheels",
    )
