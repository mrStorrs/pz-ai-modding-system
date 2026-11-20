"""Finite RPD flag cloth and staff reconstructed from the two source facings."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh


PREFIX = "rpd_flag_"
SPRITES = {"shisan_rpd_46": "S", "shisan_rpd_47": "E"}
PIXEL_Z = 78.383666
CAMERA = (0.6110, 0.6110, 0.5022)
STAFF = {
    "shisan_rpd_46": ((5.0, 2.0), (44.0, 71.0)),
    "shisan_rpd_47": ((43.0, 2.0), (2.0, 72.0)),
}
PARAMS = {
    "shisan_rpd_46": ("S", 880, 356, 46, 98, 51, 134, 128, 256),
    "shisan_rpd_47": ("E", 765, 887, 48, 98, 34, 132, 128, 256),
}


def _source_point(px, py, values, facing, depth):
    _, _, _, _, ox, oy, _, _ = values
    u = (ox + px - 64) / 64
    v = (oy + py - 224) / 32
    if facing == "S":
        y = depth
        x = u + y
    else:
        x = depth
        y = x - u
    z = (32 * (x + y) - (v * 32)) / PIXEL_Z
    return (x, y, z)


def _source_uv(points, values):
    _, _, width, height, ox, oy, _, _ = values
    result = []
    for x, y, z in points:
        sx = 64 + 64 * (x - y) - ox
        sy = 224 + 32 * (x + y) - PIXEL_Z * z - oy
        result.append(
            (
                min(1, max(0, (sx - 0.5) / max(1, width - 1))),
                min(1, max(0, (sy - 0.5) / max(1, height - 1))),
            )
        )
    return result


def _sampled_material(images, key, image, predicate, fallback):
    if key in images:
        return key
    samples = [
        pixel[:3] for pixel in image.getdata() if pixel[3] > 160 and predicate(pixel)
    ]
    if samples:
        rgb = tuple(
            round(statistics.median(color[i] for color in samples)) for i in range(3)
        )
    else:
        rgb = fallback
    images[key] = Image.new("RGBA", (12, 12), rgb + (255,))
    return key


def _staff_center(name, py):
    (x0, y0), (x1, y1) = STAFF[name]
    t = min(1.0, max(0.0, (py - y0) / (y1 - y0)))
    return x0 + (x1 - x0) * t


def _cloth_rows(name, image):
    height = image.height
    right_side = name == "shisan_rpd_47"
    rows = []
    sample_rows = list(range(10, height - 1, 4))
    if height - 2 > sample_rows[-1]:
        sample_rows.append(height - 2)
    for py in sample_rows:
        staff_x = _staff_center(name, py)
        candidates = [
            px
            for px in range(image.width)
            if image.getpixel((px, py))[3] > 64 and abs(px - staff_x) > 4.0
        ]
        if len(candidates) >= 2:
            low, high = min(candidates), max(candidates)
            if right_side:
                gap = low - staff_x
                if 0 <= gap <= 4.5:
                    low = staff_x + 1.5
            else:
                gap = staff_x - high
                if 0 <= gap <= 4.5:
                    high = staff_x - 1.5
            if high > low:
                rows.append((float(py), float(low), float(high)))
    if len(rows) < 4:
        raise ValueError(f"Could not recover finite cloth outline from {name}")
    return rows


def _interp(rows, py):
    if py <= rows[0][0]:
        return rows[0][1:]
    if py >= rows[-1][0]:
        return rows[-1][1:]
    for a, b in zip(rows, rows[1:]):
        if a[0] <= py <= b[0]:
            t = (py - a[0]) / (b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
    raise AssertionError("row interpolation failed")


def _cloth_surface(mesh, name, facing, values, image, art, cloth_back, shell_ranges):
    rows = _cloth_rows(name, image)
    row_y = [r[0] for r in rows]
    cols = 5
    depth = 0.045
    thickness = 0.008
    front = []
    back = []
    for ri, py in enumerate(row_y):
        left, right = _interp(rows, py)
        front_row, back_row = [], []
        phase = ri * math.pi / 2.4
        for ci in range(cols + 1):
            t = ci / cols
            px = left + (right - left) * t
            wave = 0.012 * math.sin(t * math.tau * 1.8 + phase) * math.sin(math.pi * t)
            # Keep the staff-facing cloth edge at the staff surface for a real joint.
            if facing == "S":
                wave += 0.017 * t
            else:
                wave += 0.017 * (1 - t)
            p = _source_point(px, py, values, facing, depth + wave)
            q = _source_point(px, py, values, facing, depth + wave - thickness)
            front_row.append(p)
            back_row.append(q)
        front.append(front_row)
        back.append(back_row)

    start = len(mesh.faces)
    for ri in range(len(row_y) - 1):
        for ci in range(cols):
            p00, p01 = front[ri][ci], front[ri][ci + 1]
            p10, p11 = front[ri + 1][ci], front[ri + 1][ci + 1]
            b00, b01 = back[ri][ci], back[ri][ci + 1]
            b10, b11 = back[ri + 1][ci], back[ri + 1][ci + 1]
            uvs = _source_uv([p00, p10, p11, p01], values)
            if facing == "S":
                mesh.face([p00, p01, p11], art, [uvs[0], uvs[3], uvs[2]])
                mesh.face([p00, p11, p10], art, [uvs[0], uvs[2], uvs[1]])
                back_uv = [
                    (ci / cols, ri / (len(row_y) - 1)),
                    (ci / cols, (ri + 1) / (len(row_y) - 1)),
                    ((ci + 1) / cols, (ri + 1) / (len(row_y) - 1)),
                    ((ci + 1) / cols, ri / (len(row_y) - 1)),
                ]
                mesh.face(
                    [b00, b10, b11], cloth_back, [back_uv[0], back_uv[1], back_uv[2]]
                )
                mesh.face(
                    [b00, b11, b01], cloth_back, [back_uv[0], back_uv[2], back_uv[3]]
                )
            else:
                source_uv = _source_uv([p00, p01, p11, p10], values)
                mesh.face(
                    [p00, p01, p11], art, [source_uv[0], source_uv[1], source_uv[2]]
                )
                mesh.face(
                    [p00, p11, p10], art, [source_uv[0], source_uv[2], source_uv[3]]
                )
                back_uv = [
                    (ci / cols, ri / (len(row_y) - 1)),
                    ((ci + 1) / cols, ri / (len(row_y) - 1)),
                    ((ci + 1) / cols, (ri + 1) / (len(row_y) - 1)),
                    (ci / cols, (ri + 1) / (len(row_y) - 1)),
                ]
                mesh.face(
                    [b00, b10, b11], cloth_back, [back_uv[0], back_uv[3], back_uv[2]]
                )
                mesh.face(
                    [b00, b11, b01], cloth_back, [back_uv[0], back_uv[2], back_uv[1]]
                )
    # Close the top, hem and the two flag edges around the folded surface.
    for ci in range(cols):
        if facing == "S":
            mesh.face(
                [front[0][ci + 1], front[0][ci], back[0][ci], back[0][ci + 1]],
                cloth_back,
            )
            mesh.face(
                [front[-1][ci], front[-1][ci + 1], back[-1][ci + 1], back[-1][ci]],
                cloth_back,
            )
        else:
            mesh.face(
                [front[0][ci + 1], front[0][ci], back[0][ci], back[0][ci + 1]],
                cloth_back,
            )
            mesh.face(
                [front[-1][ci], front[-1][ci + 1], back[-1][ci + 1], back[-1][ci]],
                cloth_back,
            )
    for ri in range(len(row_y) - 1):
        if facing == "S":
            mesh.face(
                [front[ri][0], front[ri + 1][0], back[ri + 1][0], back[ri][0]],
                cloth_back,
            )
            mesh.face(
                [front[ri + 1][-1], front[ri][-1], back[ri][-1], back[ri + 1][-1]],
                cloth_back,
            )
        else:
            mesh.face(
                [front[ri][0], front[ri + 1][0], back[ri + 1][0], back[ri][0]],
                cloth_back,
            )
            mesh.face(
                [front[ri + 1][-1], front[ri][-1], back[ri][-1], back[ri + 1][-1]],
                cloth_back,
            )
    shell_ranges.append(("folded cloth", start, len(mesh.faces)))
    return front, back


def _map_visible_faces(mesh, start, values, art, camera):
    for index in range(start, len(mesh.faces)):
        points, material, uv = mesh.faces[index]
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        n = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(n[i] * camera[i] for i in range(3)) > 0:
            mesh.faces[index] = (points, art, _source_uv(points, values))


def _build(name, values, image, images):
    facing = SPRITES[name]
    art = PREFIX + "source_art_" + facing.lower()
    cloth_back = PREFIX + "cloth_reverse_" + facing.lower()
    staff_back = PREFIX + "staff_reverse_" + facing.lower()
    if art not in images:
        images[art] = image.convert("RGBA").copy()
    cloth_back = _sampled_material(
        images,
        cloth_back,
        image,
        lambda p: p[3] > 160 and p[2] > p[0] * 1.08 and p[2] >= p[1] * 0.98,
        (38, 38, 119),
    )

    def staff_pixel(pixel):
        r, g, b, a = pixel
        return a > 160 and r > g * 1.14 and g > b * 1.10 and 28 < r < 190

    staff_back = _sampled_material(images, staff_back, image, staff_pixel, (95, 60, 32))
    mesh = Mesh()
    shells = []
    cloth_front, cloth_rear = _cloth_surface(
        mesh, name, facing, values, image, art, cloth_back, shells
    )
    (x0, y0), (x1, y1) = STAFF[name]
    # The staff lies just ahead of the cloth and its lower end disappears into the fabric.
    a = _source_point(x0, y0 + 1.0, values, facing, 0.062)
    b = _source_point(x1, y1, values, facing, 0.062)
    first = len(mesh.faces)
    mesh.segment(a, b, 0.027, staff_back, sides=10)
    _map_visible_faces(mesh, first, values, art, CAMERA)
    shells.append(("diagonal wooden staff", first, len(mesh.faces)))
    # Rounded finial is its own closed shell and intersects the staff end.
    px, py = STAFF[name][0]
    finial_center = _source_point(
        px, py + (0.0 if facing == "E" else 1.0), values, facing, 0.062
    )
    first = len(mesh.faces)
    mesh.ellipsoid(*finial_center, 0.030, 0.030, 0.027, staff_back, sides=10, rings=4)
    _map_visible_faces(mesh, first, values, art, CAMERA)
    shells.append(("rounded staff finial", first, len(mesh.faces)))
    mesh.smooth({staff_back})
    lowest = min(point[2] for points, _, _ in mesh.faces for point in points)
    floor_shift = -lowest * PIXEL_Z / 64
    mesh.faces = [
        (
            [
                (x + floor_shift, y + floor_shift, z + floor_shift * 64 / PIXEL_Z)
                for x, y, z in points
            ],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    a = (a[0] + floor_shift, a[1] + floor_shift, a[2] + floor_shift * 64 / PIXEL_Z)
    b = (b[0] + floor_shift, b[1] + floor_shift, b[2] + floor_shift * 64 / PIXEL_Z)
    edge = [
        (
            point[0] + floor_shift,
            point[1] + floor_shift,
            point[2] + floor_shift * 64 / PIXEL_Z,
        )
        for point in (row[0 if facing == "E" else -1] for row in cloth_front)
    ]
    axis = tuple(b[i] - a[i] for i in range(3))
    axis_sq = sum(v * v for v in axis)
    contact = min(
        math.sqrt(
            sum(
                (
                    point[i]
                    - (
                        a[i]
                        + max(
                            0,
                            min(
                                1,
                                sum((point[j] - a[j]) * axis[j] for j in range(3))
                                / axis_sq,
                            ),
                        )
                        * axis[i]
                    )
                )
                ** 2
                for i in range(3)
            )
        )
        for point in edge
    )
    if contact > 0.0275:
        raise ValueError(
            f"Flag cloth does not join its staff: {name}, gap={contact:.4f}"
        )
    mesh.flag_staff_gap = contact
    mesh.floor_shift = floor_shift
    if abs(min(p[2] for ps, _, _ in mesh.faces for p in ps)) > 1e-7:
        raise ValueError(f"Flag hem misses the floor: {name}")
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}: {mesh.triangles()}")
    mesh.shell_ranges = shells
    axis = 1 if facing == "S" else 0
    depth = -0.415 - b[axis]
    mesh = mesh.transformed(dx=depth, dy=depth, dz=depth * 64 / PIXEL_Z)
    x, y, z = b
    x += depth
    y += depth
    z += depth * 64 / PIXEL_Z
    if axis == 1:
        mesh.box(
            x - 0.038, x + 0.038, -0.5, y + 0.016, z - 0.041, z + 0.040, staff_back
        )
    else:
        mesh.box(
            -0.5, x + 0.016, y - 0.038, y + 0.038, z - 0.041, z + 0.040, staff_back
        )
    return mesh, (
        "RPD flag with source-shaped curved cloth hem with a wall-seated staff, source-projected crest, "
        "diagonal wooden staff and rounded finial; " + facing + " facing"
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in SPRITES:
        return None
    expected = PARAMS[name][1:]
    if tuple(values) != expected:
        raise ValueError(f"Unexpected source values for {name}: {values}")
    if props.get("Facing") != SPRITES[name] or props.get("CustomName") != "RPD Flag":
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    return _build(name, values, image, images)
