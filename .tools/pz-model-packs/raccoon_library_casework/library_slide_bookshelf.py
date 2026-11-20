"""Build the source-shaped, open Library slide bookshelf with real books."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = tuple(f"shisan_rpd6_{i}" for i in (12, 13, 14, 15))
PREFIX = "library_slide_bookshelf_"
BOOK_ROWS = ((40, 63), (64, 84), (122, 145), (150, 171))


def _sampled_crop(image, box, size, fallback):
    crop = image.crop(box).convert("RGBA")
    if crop.width < 2 or crop.height < 2:
        crop = Image.new("RGBA", (2, 2), tuple(fallback) + (255,))
    crop = crop.resize(size, Image.Resampling.NEAREST)
    base = Image.new("RGBA", size, tuple(fallback) + (255,))
    base.alpha_composite(crop)
    base.putalpha(255)
    return base


def _pixel_median(image, box, predicate, fallback):
    pixels = [
        p[:3]
        for p in image.crop(box).convert("RGBA").getdata()
        if p[3] > 160 and predicate(p)
    ]
    if not pixels:
        return fallback
    pixels.sort(key=lambda p: (p[0] + p[1] + p[2], p[0], p[1], p[2]))
    return pixels[len(pixels) // 2]


def _textures(images, source_art):
    wood = PREFIX + "wood_grain"
    panel = PREFIX + "side_grain"
    gold = PREFIX + "gold_inlay"
    dark = PREFIX + "interior_shadow"
    paper = PREFIX + "book_page_edges"
    brass = PREFIX + "brass_hardware"
    black = PREFIX + "foot_dark"
    source = source_art["shisan_rpd6_13"][1]
    if wood not in images:
        images[wood] = ImageEnhance.Brightness(
            _sampled_crop(source, (17, 3, 45, 19), (48, 32), (104, 63, 31))
        ).enhance(1.08)
    if panel not in images:
        images[panel] = ImageEnhance.Brightness(
            _sampled_crop(source, (59, 99, 82, 128), (32, 64), (92, 49, 26))
        ).enhance(1.10)
    if gold not in images:
        rgb = _pixel_median(
            source,
            (0, 25, 46, 42),
            lambda p: p[0] > 120 and p[1] > 95 and p[0] > p[2] * 1.3,
            (192, 155, 67),
        )
        images[gold] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    if dark not in images:
        rgb = _pixel_median(
            source,
            (3, 54, 40, 101),
            lambda p: p[0] < 90 and p[1] < 70 and p[2] < 55,
            (45, 25, 15),
        )
        images[dark] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    if paper not in images:
        rgb = _pixel_median(
            source,
            (2, 42, 46, 84),
            lambda p: p[0] < 120 and p[1] < 95 and p[2] < 70,
            (79, 51, 30),
        )
        images[paper] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    if brass not in images:
        rgb = _pixel_median(
            source,
            (50, 130, 83, 160),
            lambda p: p[0] > 100 and p[1] > 65 and p[0] > p[2] * 1.2,
            (148, 112, 54),
        )
        images[brass] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    if black not in images:
        images[black] = Image.new("RGBA", (8, 8), (29, 24, 19, 255))

    rows = {}
    for name in NAMES:
        image = source_art[name][1].convert("RGBA")
        start = 1 if name.endswith("12") or name.endswith("13") else 36
        width = min(47, image.width - start)
        if width < 16:
            raise ValueError(f"Missing source book-face strip for {name}")
        for row, (y0, y1) in enumerate(BOOK_ROWS):
            y0, y1 = max(0, y0), min(image.height, y1)
            key = PREFIX + name + f"_spines_{row}"
            if key not in images:
                crop = image.crop((start, y0, start + width, y1)).resize(
                    (64, 32), Image.Resampling.NEAREST
                )
                base = Image.new("RGBA", crop.size, (48, 28, 17, 255))
                base.alpha_composite(crop)
                images[key] = ImageEnhance.Brightness(base).enhance(1.15)
            rows[name, row] = key
    return {
        "wood": wood,
        "panel": panel,
        "gold": gold,
        "dark": dark,
        "paper": paper,
        "brass": brass,
        "black": black,
        "rows": rows,
    }


def _box(mesh, bounds, material, face_uv=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    square = ((0, 0), (1, 0), (1, 1), (0, 1))
    for i in range(start, len(mesh.faces)):
        points, key, _uv = mesh.faces[i]
        mesh.faces[i] = (points, key, list(square))


def _grain_box(mesh, bounds, material):
    _box(mesh, bounds, material)


def _anchor_projection(
    mesh, scale_xy, center, shift_x, shift_y=0, scale_z=1.0, scale_x=None, scale_y=None
):
    cx, cy = center
    scale_x = scale_xy if scale_x is None else scale_x
    scale_y = scale_xy if scale_y is None else scale_y
    mesh.faces = [
        (
            [
                (
                    cx + (x - cx) * scale_x + shift_x,
                    cy + (y - cy) * scale_y + shift_y,
                    z * scale_z,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    return mesh


def _books(mesh, name, row_index, shelf_top, textures, left, right, count=8):
    span = right - left
    step = span / count
    heights = (0.176, 0.191, 0.164, 0.202, 0.182, 0.194, 0.171, 0.188)
    strip = textures["rows"][name, row_index]
    for i in range(count):
        x0 = left + i * step + 0.002
        x1 = left + (i + 1) * step - 0.002
        base = shelf_top + 0.018
        height = heights[(i * 3 + row_index * 5) % len(heights)]
        start = len(mesh.faces)
        mesh.box(x0, x1, -0.085, 0.172, base, base + height, textures["dark"])
        # The individually closed volume gets a source sampled spine and pale page edge.
        spine_uv = [
            (i / count + 0.002, 1),
            (i / count + 0.002, 0),
            ((i + 1) / count - 0.002, 0),
            ((i + 1) / count - 0.002, 1),
        ]
        points, _, _ = mesh.faces[start + 3]
        mesh.faces[start + 3] = (points, strip, spine_uv)
        points, _, uv = mesh.faces[start + 1]
        mesh.faces[start + 1] = (points, textures["paper"], uv)


def _build(name, tex, xlo=-0.375, xhi=0.375, door_sign=1):
    mesh = Mesh()
    wood, panel, gold = tex["wood"], tex["panel"], tex["gold"]
    dark, brass, black = tex["dark"], tex["brass"], tex["black"]
    inner_lo, inner_hi = xlo + 0.08, xhi - 0.08
    trim_lo = xlo - (0.04 if xlo < -0.1 else 0)
    trim_hi = xhi + (0.04 if xhi > 0.1 else 0)

    # Four low feet hold the full cabinet above the floor with real contact patches.
    for x in (xlo + 0.10, xhi - 0.10):
        for y in (-0.18, 0.18):
            _box(mesh, (x - 0.040, x + 0.040, y - 0.035, y + 0.035, 0.0, 0.105), black)

    # Open shelf carcass: continuous back, two deep gables and five supported decks.
    _grain_box(
        mesh, (inner_lo - 0.003, inner_hi + 0.003, -0.233, -0.203, 0.13, 2.10), panel
    )
    _grain_box(mesh, (xlo, inner_lo, -0.235, 0.215, 0.17, 2.13), wood)
    _grain_box(mesh, (inner_hi, xhi, -0.235, 0.215, 0.17, 2.13), wood)
    levels = (0.34, 0.66, 1.29, 1.61, 1.96)
    for index, z in enumerate(levels):
        _grain_box(
            mesh,
            (inner_lo - 0.004, inner_hi + 0.004, -0.212, 0.208, z, z + 0.040),
            wood,
        )
        _box(mesh, (inner_lo, inner_hi, 0.202, 0.226, z - 0.005, z + 0.037), panel)
        if index < 4:
            _box(
                mesh,
                (inner_lo, inner_lo + 0.018, -0.19, 0.19, z + 0.036, z + 0.070),
                dark,
            )
            _box(
                mesh,
                (inner_hi - 0.018, inner_hi, -0.19, 0.19, z + 0.036, z + 0.070),
                dark,
            )

    # Four distinct rows of books occupy two open bays; each spine is a closed 3D volume.
    for row, shelf in enumerate((0.34, 0.66, 1.29, 1.61)):
        _books(mesh, name, row, shelf, tex, inner_lo + 0.018, inner_hi - 0.018)

    # A stepped waist molding separates the two source-visible shelf bays.
    _grain_box(mesh, (trim_lo, trim_hi, -0.265, 0.255, 1.055, 1.105), dark)
    _grain_box(mesh, (trim_lo, trim_hi, -0.277, 0.267, 1.102, 1.155), wood)
    _box(mesh, (trim_lo, trim_hi, 0.262, 0.286, 1.120, 1.140), gold)
    _grain_box(mesh, (trim_lo, trim_hi, -0.263, 0.255, 1.151, 1.205), panel)

    # Top cap and lower plinth carry the bright bands visible in all source views.
    _grain_box(mesh, (trim_lo, trim_hi, -0.275, 0.255, 0.101, 0.285), dark)
    _grain_box(mesh, (trim_lo, trim_hi, -0.286, 0.270, 0.281, 0.347), wood)
    _box(mesh, (trim_lo, trim_hi, 0.266, 0.286, 0.312, 0.330), gold)
    _box(mesh, (trim_lo, trim_hi, 0.221, 0.287, 0.360, 0.375), gold)
    _grain_box(mesh, (trim_lo, trim_hi, -0.284, 0.270, 2.105, 2.165), dark)
    _grain_box(mesh, (trim_lo, trim_hi, -0.298, 0.285, 2.161, 2.255), wood)
    _box(mesh, (trim_lo, trim_hi, 0.265, 0.300, 2.105, 2.135), gold)
    _box(mesh, (trim_lo, trim_hi, 0.207, 0.300, 1.993, 2.027), gold)

    # The visible end is a paneled cabinet side; only the marked source variant has plaque hardware.
    side_x0, side_x1 = (
        (xhi - 0.006, xhi + 0.022) if door_sign > 0 else (xlo - 0.022, xlo + 0.006)
    )
    if name in {"shisan_rpd6_13", "shisan_rpd6_14"}:
        for z0, z1 in ((0.43, 1.00), (1.30, 1.98)):
            _box(mesh, (side_x0, side_x1, -0.16, 0.16, z0, z1), dark)
            panel_x0, panel_x1 = (
                (side_x1 - 0.004, side_x1 + 0.012)
                if door_sign > 0
                else (side_x0 - 0.012, side_x0 + 0.004)
            )
            _box(
                mesh, (panel_x0, panel_x1, -0.145, 0.145, z0 + 0.024, z1 - 0.024), panel
            )
            for yy in (-0.165, 0.165):
                frame = (
                    (side_x1 - 0.006, side_x1 + 0.022)
                    if door_sign > 0
                    else (side_x0 - 0.022, side_x0 + 0.006)
                )
                _box(mesh, (*frame, yy - 0.018, yy + 0.018, z0, z1), wood)
            for zz in (z0, z1 - 0.025):
                frame = (
                    (side_x1 - 0.006, side_x1 + 0.022)
                    if door_sign > 0
                    else (side_x0 - 0.022, side_x0 + 0.006)
                )
                _box(mesh, (*frame, -0.165, 0.165, zz + 0.001, zz + 0.024), wood)

    if name in {"shisan_rpd6_13", "shisan_rpd6_14"}:
        for z in (0.62, 1.60):
            hardware = (
                (side_x1 + 0.008, side_x1 + 0.045)
                if door_sign > 0
                else (side_x0 - 0.045, side_x0 - 0.008)
            )
            handle = (
                (side_x1 + 0.041, side_x1 + 0.061)
                if door_sign > 0
                else (side_x0 - 0.061, side_x0 - 0.041)
            )
            _box(mesh, (*hardware, -0.034, -0.004, z - 0.022, z + 0.022), brass)
            _box(mesh, (*hardware, 0.004, 0.034, z - 0.022, z + 0.022), brass)
            _box(mesh, (*handle, -0.012, 0.012, z - 0.016, z + 0.016), brass)
        # Cast brass label, attached to the lower side panel.
        plate = (
            (side_x1 + 0.008, side_x1 + 0.038)
            if door_sign > 0
            else (side_x0 - 0.038, side_x0 - 0.008)
        )
        inset = (
            (side_x1 + 0.035, side_x1 + 0.043)
            if door_sign > 0
            else (side_x0 - 0.043, side_x0 - 0.035)
        )
        _box(mesh, (*plate, -0.078, 0.078, 0.76, 0.91), brass)
        _box(mesh, (*inset, -0.058, 0.058, 0.785, 0.885), dark)

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Slide bookshelf requires every source-facing image")
    if (
        props.get("CustomName") != "Slide bookshelf"
        or props.get("GroupName") != "Library"
    ):
        raise ValueError("Unexpected slide bookshelf metadata")
    textures = _textures(images, source_art)
    facing = props.get("Facing", "S")
    if facing == "E":
        grid_x, grid_y = map(int, props["SpriteGridPos"].split(","))
        if grid_x != 0 or grid_y not in (0, 1):
            raise ValueError("Unexpected E bookshelf cell")
        if grid_y == 1:
            mesh = _build(name, textures, -0.75, 0.0, -1)
        else:
            mesh = _build(name, textures, 0.0, 0.75, 1)
        mesh = mesh.transformed(degrees=-90, dy=0.5)
        depth_shift = -0.14 if name.endswith("14") else -0.10
        shift = depth_shift - (0.15 if name.endswith("14") else 0.25)
        mesh = _anchor_projection(mesh, 0.88, (0.0, 0.5), shift, depth_shift, 1.05)
        mesh = mesh.transformed(dy=-grid_y)
    else:
        if props.get("SpriteGridPos") != "0,0":
            raise ValueError("Unexpected S bookshelf cell")
        mesh = _build(name, textures)
        depth_shift = -0.312
        shift = depth_shift + (0.35 if name.endswith("12") else 0.05)
        mesh = _anchor_projection(mesh, 0.88, (0.0, 0.0), shift, depth_shift, 1.05)
    return (
        mesh,
        "Source-finished open walnut slide bookshelf with four stocked rows, cabinet side panels, waist molding and floor feet",
    )
