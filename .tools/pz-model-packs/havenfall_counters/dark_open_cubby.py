"""Source-matched geometry for HavenFall's two messy-counter facings."""

from model_geometry import Mesh
from PIL import Image

PREFIX = "hf_messy_counter"
NAMES = {"HavenFall-conuters-01_52", "HavenFall-conuters-01_54"}
CAMERA = (0.6123724357, 0.6123724357, 0.5)
WOOD = (63, 47, 34, 255)
DARK = (34, 26, 21, 255)
DEBRIS = (111, 91, 68, 255)
K = 78.383666


def _screen(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _box(mesh, bounds, material, projected=None):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]
    for points in faces:
        mat = material
        uv = None
        if projected is not None:
            p, q, r = points[:3]
            u = (q[1] - p[1]) * (r[2] - p[2]) - (q[2] - p[2]) * (r[1] - p[1])
            v = (q[2] - p[2]) * (r[0] - p[0]) - (q[0] - p[0]) * (r[2] - p[2])
            w = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
            n = (u, v, w)
            axis = max(range(3), key=lambda i: abs(n[i]))
            sign = 1 if n[axis] > 0 else -1
            plane = points[0][axis]
            if axis == 2 and sign > 0 and abs(plane - projected["top_z"]) < 1e-7:
                mat = projected["top"]
                uv = [
                    (
                        (point[0] - projected["x0"])
                        / (projected["x1"] - projected["x0"]),
                        (point[1] - projected["y0"])
                        / (projected["y1"] - projected["y0"]),
                    )
                    for point in points
                ]
            elif (
                axis == projected["front_axis"]
                and sign > 0
                and abs(plane - projected["front_pos"]) <= 0.01
            ):
                mat = projected["front"]
                tangential = 1 - projected["front_axis"]
                uv = [
                    (
                        (point[tangential] - projected["lo"])
                        / (projected["hi"] - projected["lo"]),
                        point[2] / projected["top_z"],
                    )
                    for point in points
                ]
            elif (
                axis == projected["side_axis"]
                and sign > 0
                and abs(plane - projected["side_pos"]) <= 0.01
            ):
                mat = projected["side"]
                tangential = 1 - projected["side_axis"]
                uv = [
                    (
                        (point[tangential] - projected["side_lo"])
                        / (projected["side_hi"] - projected["side_lo"]),
                        point[2] / projected["top_z"],
                    )
                    for point in points
                ]
            if uv is not None:
                uv = [(max(0.0, min(1.0, a)), max(0.0, min(1.0, b))) for a, b in uv]
        mesh.face(points, mat, uv)


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), WOOD)
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas.convert("RGB").convert("RGBA")


def _sampled_texture(key, image, box, base, images):
    if key in images:
        return key
    crop = image.crop(box).convert("RGB")
    if crop.width < 2 or crop.height < 2:
        crop = Image.new("RGB", (16, 16), base[:3])
    tile = crop.resize((32, 32), Image.Resampling.BILINEAR).convert("RGBA")
    images[key] = tile
    return key


def _plane_texture(key, source, point_at, images, exposure=1.0, size=(128, 128)):
    if key in images:
        return key
    width, height = size
    tex = Image.new("RGBA", size)
    pixels = tex.load()
    src = source.load()
    for y in range(height):
        ty = y / (height - 1)
        for x in range(width):
            tx = x / (width - 1)
            sx, sy = _screen(point_at(tx, ty))
            rgba = src[
                max(0, min(source.width - 1, int(sx))),
                max(0, min(source.height - 1, int(sy))),
            ]
            pixels[x, y] = tuple(
                min(255, round(channel * exposure)) for channel in rgba[:3]
            ) + (rgba[3],)
    images[key] = tex
    return key


def _make_counter(name, values, image, images):
    e = name.endswith("_52")
    full_source = _source_canvas(values, image)
    wood = _sampled_texture(
        PREFIX + "_wood_" + name.rsplit("_", 1)[1],
        full_source,
        (45, 174, 57, 190),
        WOOD,
        images,
    )
    dark_key = PREFIX + "_interior"
    if dark_key not in images:
        images[dark_key] = Image.new("RGBA", (16, 16), DARK)
    debris_key = PREFIX + "_debris_" + name.rsplit("_", 1)[1]
    if debris_key not in images:
        debris_image = (
            full_source.crop((82, 196, 103, 211))
            .resize((24, 24), Image.Resampling.BILINEAR)
            .convert("RGBA")
            if e
            else full_source.crop((22, 195, 44, 210))
            .resize((24, 24), Image.Resampling.BILINEAR)
            .convert("RGBA")
        )
        pixels = debris_image.load()
        for y in range(debris_image.height):
            for x in range(debris_image.width):
                r, g, b, _ = pixels[x, y]
                pixels[x, y] = (max(r, 48), max(g, 39), max(b, 30), 255)
        images[debris_key] = debris_image

    mesh = Mesh()
    if e:
        x0, x1, y0, y1 = -0.4611774, 0.1325775, -0.5216024, 0.5066024
        front_axis = 0
        front = x1
        cavity_lo, cavity_hi = y0 + 0.035, (y0 + y1) / 2 - 0.025
        door_lo, door_hi = cavity_hi + 0.035, y1 - 0.045
        back_lo = x0 + 0.045
        side_axis, side_pos, side_lo, side_hi = 1, y1, x0, x1
    else:
        x0, x1, y0, y1 = -0.5271025, 0.5011024, -0.4611777, 0.1325776
        front_axis = 1
        front = y1
        cavity_lo, cavity_hi = x0 + 0.035, (x0 + x1) / 2 - 0.025
        door_lo, door_hi = cavity_hi + 0.035, x1 - 0.045
        back_lo = y0 + 0.045
        side_axis, side_pos, side_lo, side_hi = 0, x1, y0, y1
    z0, z_base, z_floor, z_open, z_mid, z_rail, z_top = (
        0.0,
        0.075,
        0.13,
        0.445,
        0.49,
        0.755,
        0.794,
    )
    z_cap = 0.8742
    front_exposure = 1 / (0.65 + 0.35 * (0.3 if e else 0.4))
    side_exposure = 1 / (0.65 + 0.35 * (0.4 if e else 0.3))
    top_exposure = 1 / (0.65 + 0.35 * 0.8660254)

    if e:
        front_key = _plane_texture(
            PREFIX + "_front_" + name.rsplit("_", 1)[1],
            full_source,
            lambda t, z: (front, y0 + t * (y1 - y0), z * z_cap),
            images,
            front_exposure,
        )
        side_key = _plane_texture(
            PREFIX + "_side_" + name.rsplit("_", 1)[1],
            full_source,
            lambda t, z: (x0 + t * (x1 - x0), y1, z * z_cap),
            images,
            side_exposure,
        )
    else:
        front_key = _plane_texture(
            PREFIX + "_front_" + name.rsplit("_", 1)[1],
            full_source,
            lambda t, z: (x0 + t * (x1 - x0), front, z * z_cap),
            images,
            front_exposure,
        )
        side_key = _plane_texture(
            PREFIX + "_side_" + name.rsplit("_", 1)[1],
            full_source,
            lambda t, z: (x1, y0 + t * (y1 - y0), z * z_cap),
            images,
            side_exposure,
        )
    top_key = _plane_texture(
        PREFIX + "_top_" + name.rsplit("_", 1)[1],
        full_source,
        lambda x, y: (x0 + x * (x1 - x0), y0 + y * (y1 - y0), z_cap),
        images,
        top_exposure,
    )
    surfaces = {
        "top": top_key,
        "front": front_key,
        "side": side_key,
        "front_axis": front_axis,
        "front_pos": front,
        "side_axis": side_axis,
        "side_pos": side_pos,
        "side_lo": side_lo,
        "side_hi": side_hi,
        "lo": y0 if e else x0,
        "hi": y1 if e else x1,
        "x0": x0,
        "x1": x1,
        "y0": y0,
        "y1": y1,
        "top_z": z_cap,
    }

    def board(bounds, finish=True):
        _box(mesh, bounds, wood, projected=surfaces if finish else None)

    # Plinth and thick overhanging counter cap retain the installed source corners.
    board((x0, x1, y0, y1, z0, z_base))
    board((x0, x1, y0, y1, z_top, z_cap))

    # Three carcass walls and the lower deck leave the observed front cavity open.
    if e:
        board((x0, x0 + 0.055, y0 + 0.045, y1 - 0.045, z_base, z_top))
        board((x0 + 0.045, x1 - 0.045, y0, y0 + 0.055, z_base, z_top))
        board((x0 + 0.045, x1 - 0.045, y1 - 0.055, y1, z_base, z_top))
        board((x0 + 0.05, x1 - 0.055, y0 + 0.05, y1 - 0.05, z_base, z_base + 0.055))
        # Cubby lining: a deep back, two returns, and a raised floor support the debris.
        _box(
            mesh,
            (back_lo, back_lo + 0.034, cavity_lo, cavity_hi, z_floor, z_open),
            dark_key,
            projected=surfaces,
        )
        _box(
            mesh,
            (
                back_lo + 0.025,
                front - 0.085,
                cavity_lo,
                cavity_lo + 0.032,
                z_floor,
                z_open,
            ),
            dark_key,
        )
        _box(
            mesh,
            (
                back_lo + 0.025,
                front - 0.085,
                cavity_hi - 0.032,
                cavity_hi,
                z_floor,
                z_open,
            ),
            dark_key,
        )
        board(
            (
                back_lo + 0.025,
                front - 0.055,
                cavity_lo,
                cavity_hi,
                z_floor - 0.018,
                z_floor + 0.025,
            )
        )
        board(
            (
                back_lo + 0.025,
                front - 0.055,
                cavity_lo,
                cavity_hi,
                z_open,
                z_open + 0.026,
            ),
            finish=False,
        )
        # Front stile, toe rail and counter rail frame the actual opening.
        board((front - 0.042, front, y0 + 0.025, y0 + 0.065, z_base, z_rail))
        board((front - 0.042, front, y1 - 0.065, y1 - 0.025, z_base, z_rail))
        board(
            (
                front - 0.048,
                front - 0.002,
                y0 + 0.035,
                y1 - 0.035,
                z_base + 0.02,
                z_base + 0.065,
            )
        )
        board(
            (
                front - 0.048,
                front - 0.002,
                y0 + 0.035,
                y1 - 0.035,
                z_rail - 0.035,
                z_rail,
            )
        )
        middle = (cavity_hi, door_lo)
        board((front - 0.045, front, middle[0], middle[1], z_base, z_rail))
        # Main door and the small upper door above the open cubby.
        board(
            (
                front - 0.03,
                front - 0.008,
                door_lo + 0.004,
                door_hi - 0.004,
                z_base + 0.065,
                z_rail - 0.035,
            )
        )
        board(
            (
                front - 0.03,
                front - 0.008,
                cavity_lo + 0.035,
                cavity_hi - 0.035,
                z_mid,
                z_rail - 0.035,
            )
        )
    else:
        board((x0 + 0.045, x1 - 0.045, y0, y0 + 0.055, z_base, z_top))
        board((x0, x0 + 0.055, y0 + 0.045, y1 - 0.045, z_base, z_top))
        board((x1 - 0.055, x1, y0 + 0.045, y1 - 0.045, z_base, z_top))
        board((x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, z_base, z_base + 0.055))
        _box(
            mesh,
            (cavity_lo, cavity_hi, back_lo, back_lo + 0.034, z_floor, z_open),
            dark_key,
            projected=surfaces,
        )
        _box(
            mesh,
            (
                cavity_lo,
                cavity_lo + 0.032,
                back_lo + 0.025,
                front - 0.085,
                z_floor,
                z_open,
            ),
            dark_key,
        )
        _box(
            mesh,
            (
                cavity_hi - 0.032,
                cavity_hi,
                back_lo + 0.025,
                front - 0.085,
                z_floor,
                z_open,
            ),
            dark_key,
        )
        board(
            (
                cavity_lo,
                cavity_hi,
                back_lo + 0.025,
                front - 0.055,
                z_floor - 0.018,
                z_floor + 0.025,
            )
        )
        board(
            (
                cavity_lo,
                cavity_hi,
                back_lo + 0.025,
                front - 0.055,
                z_open,
                z_open + 0.026,
            ),
            finish=False,
        )
        board((x0 + 0.025, x0 + 0.065, front - 0.042, front, z_base, z_rail))
        board((x1 - 0.065, x1 - 0.025, front - 0.042, front, z_base, z_rail))
        board(
            (
                x0 + 0.035,
                x1 - 0.035,
                front - 0.048,
                front - 0.002,
                z_base + 0.02,
                z_base + 0.065,
            )
        )
        board(
            (
                x0 + 0.035,
                x1 - 0.035,
                front - 0.048,
                front - 0.002,
                z_rail - 0.035,
                z_rail,
            )
        )
        middle = (cavity_hi, door_lo)
        board((middle[0], middle[1], front - 0.045, front, z_base, z_rail))
        board(
            (
                door_lo + 0.004,
                door_hi - 0.004,
                front - 0.03,
                front - 0.008,
                z_base + 0.065,
                z_rail - 0.035,
            )
        )
        board(
            (
                cavity_lo + 0.035,
                cavity_hi - 0.035,
                front - 0.03,
                front - 0.008,
                z_mid,
                z_rail - 0.035,
            )
        )

    # Low, finite clutter rests directly on the cavity floor, not as a painted void.
    if e:
        for x, y, z, rx, ry, rz in (
            (-0.08, -0.41, 0.155, 0.085, 0.060, 0.025),
            (0.018, -0.42, 0.155, 0.070, 0.055, 0.024),
            (0.055, -0.32, 0.155, 0.060, 0.050, 0.023),
            (-0.025, -0.27, 0.155, 0.055, 0.047, 0.021),
        ):
            mesh.ellipsoid(x, y, z, rx, ry, rz, debris_key, sides=8, rings=4)
    else:
        for x, y, z, rx, ry, rz in (
            (-0.41, -0.08, 0.155, 0.060, 0.085, 0.025),
            (-0.42, 0.018, 0.155, 0.055, 0.070, 0.024),
            (-0.32, 0.055, 0.155, 0.050, 0.060, 0.023),
            (-0.27, -0.025, 0.155, 0.047, 0.055, 0.021),
        ):
            mesh.ellipsoid(x, y, z, rx, ry, rz, debris_key, sides=8, rings=4)

    return mesh, "Worn wooden counter with a real open lower cubby and stored contents"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "Counter"
        or props.get("GroupName") != "ESHF_messy 05"
    ):
        return None
    return _make_counter(name, values, image, images)
