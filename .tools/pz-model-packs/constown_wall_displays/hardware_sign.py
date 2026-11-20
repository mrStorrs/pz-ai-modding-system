"""Source-fitted three-cell wall sign for Constown42 hardware signage."""

from PIL import Image
from model_geometry import Mesh
from community_domed_garbage_bin import orient_components


NAMES = {f"pineville_signs_03_{i}" for i in (33, 34, 35)}
MATERIAL = "constown_hardware_sign_print"
BACK_MATERIAL = "constown_hardware_sign_back"
EDGE_MATERIAL = "constown_hardware_sign_edge"
WALL_BACK = -0.5
FRONT = -0.485
PX_PER_TILE = 64.0
Z_PIXELS_PER_TILE = 78.383666
PANEL = (68.0, 194.0, 242.0, 259.0)
SECTION_LOCAL_U = {0: (68.0, 124.0), 1: (60.0, 123.0), 2: (59.0, 114.0)}


def _source_canvas(source_art):
    composite = Image.new("RGBA", (256, 320), (0, 0, 0, 0))
    for index in (33, 34, 35):
        name = f"pineville_signs_03_{index}"
        values, image = source_art[name]
        gx = index - 33
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
        composite.alpha_composite(canvas, (64 * gx, 32 * gx))
    return composite


def _print_texture(source_art):
    canvas = _source_canvas(source_art)
    # Rectify the single planar print while retaining source pixel centers.
    rectified = canvas.transform(
        canvas.size,
        Image.Transform.AFFINE,
        (1.0, 0.0, 0.0, 0.5, 1.0, -96.0),
        resample=Image.Resampling.BICUBIC,
    )
    rectified = rectified.crop(
        (int(PANEL[0]), int(PANEL[1]), int(PANEL[2]), int(PANEL[3]))
    )
    backgrounds = [
        pixel[:3]
        for pixel in rectified.getdata()
        if pixel[3] >= 200
        and min(pixel[:3]) > 175
        and max(pixel[:3]) - min(pixel[:3]) < 35
    ]
    if not backgrounds:
        raise ValueError("Could not measure the sign's pale face finish")
    base = tuple(
        sorted(color[i] for color in backgrounds)[len(backgrounds) // 2]
        for i in range(3)
    )
    undercoat = Image.new("RGBA", rectified.size, base + (255,))
    undercoat.alpha_composite(rectified)
    result = undercoat.convert("RGBA")
    result.putalpha(Image.new("L", result.size, 255))
    return result


def _flat_material(color):
    return Image.new("RGBA", (8, 8), tuple(color) + (255,))


def _finish_materials(print_image):
    rgb = print_image.convert("RGB")
    border = []
    for x in range(rgb.width):
        border.append(rgb.getpixel((x, 0)))
        border.append(rgb.getpixel((x, rgb.height - 1)))
    for y in range(1, rgb.height - 1):
        border.append(rgb.getpixel((0, y)))
        border.append(rgb.getpixel((rgb.width - 1, y)))
    backgrounds = [
        rgb.getpixel((x, y))
        for y in range(1, rgb.height - 1)
        for x in range(1, rgb.width - 1)
        if min(rgb.getpixel((x, y))) > 175
        and max(rgb.getpixel((x, y))) - min(rgb.getpixel((x, y))) < 35
    ]

    def channel_median(colors):
        return tuple(
            sorted(color[i] for color in colors)[len(colors) // 2] for i in range(3)
        )

    return _flat_material(channel_median(backgrounds)), _flat_material(
        channel_median(border)
    )


def _projected_point(u, vrect, y):
    x = y + (u - 64.0) / PX_PER_TILE
    raw_v = vrect + 0.5 * u - 96.0
    z = (224.0 + 32.0 * (x + y) - raw_v) / Z_PIXELS_PER_TILE
    return x, y, z


def _quad(mesh, points, material, uv):
    mesh.face(points, material, uv)


def _section(gx, gy, print_key, back_key, edge_key):
    mesh = Mesh()
    u0, v0, u1, v1 = PANEL
    local_left, local_right = SECTION_LOCAL_U[gx]
    left = local_left + 64.0 * gx + (0.038 if gx > 0 else 0.0)
    right = local_right + 64.0 * gx - (0.038 if gx < 2 else 0.0)
    if right <= left:
        return mesh

    panel_width = u1 - u0
    v1 - v0
    x0 = _projected_point(left, v0, FRONT)[0] - gx
    x1 = _projected_point(right, v0, FRONT)[0] - gx
    ztop = _projected_point(left, v0, FRONT)[2]
    zbottom = _projected_point(left, v1, FRONT)[2]
    front_y = FRONT - gy
    back_y = WALL_BACK - gy

    # A shallow, solid signboard; only the front carries the photographed print.
    tl = (x0, front_y, ztop)
    tr = (x1, front_y, ztop)
    br = (x1, front_y, zbottom)
    bl = (x0, front_y, zbottom)
    back_tl = (x0, back_y, ztop)
    back_tr = (x1, back_y, ztop)
    back_br = (x1, back_y, zbottom)
    back_bl = (x0, back_y, zbottom)
    uv0 = (left - u0) / panel_width
    uv1 = (right - u0) / panel_width

    _quad(mesh, [tl, tr, br, bl], print_key, [(uv0, 0), (uv1, 0), (uv1, 1), (uv0, 1)])
    _quad(
        mesh,
        [back_tl, back_bl, back_br, back_tr],
        back_key,
        [(0, 0), (0, 1), (1, 1), (1, 0)],
    )
    # Four exposed board edges close each owned cell section. Neighboring caps meet
    # exactly at cell seams; the paired faces are inside the assembled sign.
    edge_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    _quad(mesh, [tl, bl, back_bl, back_tl], edge_key, edge_uv)
    _quad(mesh, [tr, back_tr, back_br, br], edge_key, edge_uv)
    _quad(mesh, [tl, back_tl, back_tr, tr], edge_key, edge_uv)
    _quad(mesh, [bl, br, back_br, back_bl], edge_key, edge_uv)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Complete three-cell source art is required")
    if MATERIAL not in images:
        images[MATERIAL] = _print_texture(source_art)
        images[BACK_MATERIAL], images[EDGE_MATERIAL] = _finish_materials(
            images[MATERIAL]
        )
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    if (gx, gy) not in ((0, 0), (1, 0), (2, 0)):
        raise ValueError(f"Unexpected hardware sign grid position: {(gx, gy)}")
    mesh = _section(gx, gy, MATERIAL, BACK_MATERIAL, EDGE_MATERIAL)
    mesh.face_normals.clear()
    orient_components(mesh)
    return mesh, "Source-fitted solid wall sign section with original rectified print"
