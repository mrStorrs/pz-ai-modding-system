"""Offline model for shisan_rpd7_74, the back-room globe stand."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "back_room_platform_"
SOURCE = "shisan_rpd7_74"


def _sample_patch(image, box, size=12, fallback=(90, 65, 43), boost=1.0):
    crop = image.crop(box).convert("RGBA")
    pixels = [p[:3] for p in crop.getdata() if p[3] > 220]
    rgb = (
        tuple(
            min(255, round(sorted(c[i] for c in pixels)[len(pixels) // 2] * boost))
            for i in range(3)
        )
        if pixels
        else fallback
    )
    return Image.new("RGBA", (size, size), rgb + (255,))


def _project_table_surface(image, half=0.245, z=0.619, size=48):
    fallback = (203, 201, 188)
    out = Image.new("RGBA", (size, size), fallback + (255,))
    src = image.convert("RGBA")
    for py in range(size):
        for px in range(size):
            u, v = (px + 0.5) / size, (py + 0.5) / size
            x, y = -half + 2 * half * u, -half + 2 * half * v
            sx = round(64 + 64 * (x - y) - 23)
            sy = round(224 + 32 * (x + y) - 78.383666 * z - 120)
            if 0 <= sx < src.width and 0 <= sy < src.height:
                r, g, b, a = src.getpixel((sx, sy))
                if a > 180 and min(r, g, b) > 145 and max(r, g, b) - min(r, g, b) < 42:
                    out.putpixel((px, py), (r, g, b, 255))
    return out


def _wood_tile(image):
    crop = image.crop((20, 62, 52, 82)).convert("RGBA")
    valid = [
        p[:3]
        for p in crop.getdata()
        if p[3] > 160 and p[0] > p[1] * 1.22 and p[1] > p[2] * 1.12
    ]
    base = (
        tuple(sorted(p[i] for p in valid)[len(valid) // 2] for i in range(3))
        if valid
        else (92, 47, 29)
    )
    result = Image.new("RGBA", crop.size)
    src, dst = crop.load(), result.load()
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = src[x, y]
            if a <= 160 or r <= g * 1.22 or g <= b * 1.12:
                r, g, b = base
            r, g, b = (round(base[i] * 0.72 + (r, g, b)[i] * 0.28) for i in range(3))
            dst[x, y] = (
                min(255, round(r * 1.38)),
                min(255, round(g * 1.38)),
                min(255, round(b * 1.38)),
                255,
            )
    return result


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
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
    for face in faces:
        mesh.face(face, material, ((0, 0), (1, 0), (1, 1), (0, 1)))


def _beam(mesh, a, b, width, depth, material):
    ax, ay, az = a
    bx, by, bz = b
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    nz = depth / 2
    lo = [
        (ax + nx, ay + ny, az - nz),
        (ax - nx, ay - ny, az - nz),
        (bx - nx, by - ny, bz - nz),
        (bx + nx, by + ny, bz - nz),
    ]
    hi = [(x, y, z + depth) for x, y, z in lo]
    mesh.face(lo[::-1], material)
    mesh.face(hi, material)
    mesh.face([lo[0], hi[0], hi[3], lo[3]], material)
    mesh.face([lo[1], lo[2], hi[2], hi[1]], material)
    mesh.face([lo[0], lo[1], hi[1], hi[0]], material)
    mesh.face([lo[2], lo[3], hi[3], hi[2]], material)


def _vertical_torus(mesh, cx, cy, cz, radius, tube, material, plane="xz"):
    rows = []
    for i in range(24):
        theta = i * math.tau / 24
        row = []
        for j in range(6):
            phi = j * math.tau / 6
            r = radius + tube * math.cos(phi)
            off = (r * math.cos(theta), r * math.sin(theta), tube * math.sin(phi))
            if plane == "xz":
                row.append((cx + off[0], cy + off[2], cz + off[1]))
            else:
                row.append((cx + off[2], cy + off[0], cz + off[1]))
        rows.append(row)
    for i in range(len(rows)):
        ni = (i + 1) % len(rows)
        for j in range(6):
            nj = (j + 1) % 6
            points = (
                [rows[i][j], rows[i][nj], rows[ni][nj], rows[ni][j]]
                if plane == "xz"
                else [rows[i][j], rows[ni][j], rows[ni][nj], rows[i][nj]]
            )
            mesh.face(points, material)


def _make_textures(image, images):
    keys = {
        "wood": PREFIX + "wood",
        "paper": PREFIX + "ivory_surface",
        "globe": PREFIX + "globe",
        "globe_back": PREFIX + "globe_back",
        "brass": PREFIX + "brass",
        "dark": PREFIX + "dark_inset",
    }
    if all(key in images for key in keys.values()):
        return keys
    # These source patches lie on visible timber, the cream inset, the globe,
    # and the bright metal fittings respectively.
    images[keys["wood"]] = _wood_tile(image)
    images[keys["paper"]] = _project_table_surface(image)
    globe = image.crop((29, 12, 54, 36)).convert("RGBA")
    fallback = (55, 52, 37, 255)
    pixels = globe.load()
    for y in range(globe.height):
        for x in range(globe.width):
            r, g, b, alpha = pixels[x, y]
            pixels[x, y] = (r, g, b, 255) if alpha > 96 else fallback
    images[keys["globe"]] = globe
    images[keys["globe_back"]] = _sample_patch(
        image, (33, 29, 45, 34), fallback=(55, 52, 37), boost=1.4
    )
    images[keys["brass"]] = _sample_patch(
        image, (33, 40, 43, 43), fallback=(139, 103, 46), boost=1.5
    )
    images[keys["dark"]] = _sample_patch(
        image, (30, 80, 43, 83), fallback=(32, 40, 38), boost=1.3
    )
    return keys


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != SOURCE:
        return None
    if tuple(values) != (364, 435, 78, 121, 23, 120, 128, 256):
        raise ValueError(f"Unexpected source metadata for {name}: {values}")
    if props.get("CustomName") != "Platform" or props.get("GroupName") != "back room":
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    mat = _make_textures(image, images)
    mesh = Mesh()
    shell_ranges = []

    def shell(label, builder, *args, **kwargs):
        start = len(mesh.faces)
        builder(mesh, *args, **kwargs)
        shell_ranges.append((label, start, len(mesh.faces)))

    # Four splayed, capped wooden feet join the low square stretcher and hub.
    shell("base hub", _box, -0.10, 0.10, -0.10, 0.10, 0.10, 0.24, mat["wood"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            shell(
                f"foot {sx},{sy}",
                _beam,
                (sx * 0.07, sy * 0.07, 0.20),
                (sx * 0.20, sy * 0.20, 0.055),
                0.072,
                0.085,
                mat["wood"],
            )
            shell(
                f"tip {sx},{sy}",
                _beam,
                (sx * 0.18, sy * 0.18, 0.054),
                (sx * 0.225, sy * 0.225, 0.0225),
                0.073,
                0.045,
                mat["brass"],
            )
            x, y = sx * 0.22, sy * 0.22
            shell(
                f"heel {sx},{sy}",
                _box,
                x - 0.030,
                x + 0.030,
                y - 0.031,
                y + 0.031,
                0,
                0.035,
                mat["brass"],
            )
    shell("x stretcher", _box, -0.14, 0.14, -0.027, 0.027, 0.17, 0.235, mat["wood"])
    shell("y stretcher", _box, -0.027, 0.027, -0.14, 0.14, 0.17, 0.235, mat["wood"])

    # Main square column and a small dark inset visible on the front face.
    shell("pedestal", _box, -0.105, 0.105, -0.105, 0.105, 0.22, 0.54, mat["wood"])
    shell("front inset", _box, -0.066, 0.066, -0.111, -0.101, 0.36, 0.46, mat["dark"])

    # Thick timber apron, bordered writing surface and inset cream top.
    shell("table slab", _box, -0.275, 0.275, -0.275, 0.275, 0.535, 0.615, mat["wood"])
    shell("ivory inlay", _box, -0.245, 0.245, -0.245, 0.245, 0.615, 0.619, mat["paper"])
    # The visible dark reddish round mount is a shallow turned plinth on the top.
    shell(
        "wood globe plinth",
        Mesh.frustum,
        0,
        0,
        0.619,
        0.128,
        0.116,
        0.034,
        mat["wood"],
        sides=20,
    )
    shell(
        "brass globe socket",
        Mesh.frustum,
        0,
        0,
        0.653,
        0.095,
        0.073,
        0.026,
        mat["brass"],
        sides=20,
    )
    shell(
        "vertical support",
        Mesh.segment,
        (0, 0, 0.67),
        (0, 0, 0.89),
        0.022,
        mat["brass"],
        sides=12,
    )

    # Round armillary globe with equator, meridian hoop and center crossbar.
    center = 1.035
    sphere_start = len(mesh.faces)
    globe_radius = 0.145
    mesh.ellipsoid(
        0,
        0,
        center,
        globe_radius,
        globe_radius,
        globe_radius,
        mat["globe"],
        sides=24,
        rings=14,
    )
    shell_ranges.append(("globe", sphere_start, len(mesh.faces)))
    for face_index in range(sphere_start, len(mesh.faces)):
        points, material, _ = mesh.faces[face_index]
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        dot = normal[0] * 0.611 + normal[1] * 0.611 + normal[2] * 0.5022
        uv = []
        for x, y, z in points:
            source_u = 64 + 64 * (x - y) - 23
            source_v = 224 + 32 * (x + y) - 78.383666 * z - 120
            u = (source_u - 29) / 24
            v = 1 - (source_v - 12) / 23
            uv.append((min(1, max(0, u)), min(1, max(0, v))))
        mesh.faces[face_index] = (
            points,
            material if dot >= 0 else mat["globe_back"],
            uv,
        )
    shell(
        "meridian ring xz",
        _vertical_torus,
        0,
        0,
        center,
        0.214,
        0.015,
        mat["brass"],
        "xz",
    )
    shell(
        "equatorial ring",
        Mesh.torus,
        0,
        0,
        center,
        0.194,
        0.012,
        mat["brass"],
        sides=20,
        rings=6,
    )
    shell(
        "globe crossbar",
        _beam,
        (-0.227, 0, center),
        (0.227, 0, center),
        0.028,
        0.028,
        mat["brass"],
    )
    mesh.smooth([mat["globe"], mat["globe_back"]])
    mesh.shell_ranges = shell_ranges

    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {mesh.triangles()}")
    return (
        mesh,
        "Back Room Globe Stand; square cream inset writing top, turned wood pedestal, four splayed feet, brass-supported armillary globe",
    )
