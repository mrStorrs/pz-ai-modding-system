"""Finite wall-mounted RPD flag reconstructed from its single source facing."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh


PREFIX = "rpd_flag3_"
NAME = "shisan_rpd2_53"
OWNER = "RaccoonCityB42"
VALUES = (688, 130, 87, 172, 29, 28, 128, 256)
PIXEL_Z = 78.383666
CAMERA = (0.6110, 0.6110, 0.5022)
WALL_X = 0.0
PLATE_FRONT_X = 0.080
STAFF_AXIS = ((10.0, 9.0), (65.0, 137.0))
PLATE_CONTOUR = (
    (46, 134),
    (47, 133),
    (51, 130),
    (53, 129),
    (58, 128),
    (64, 128),
    (85.5, 144),
    (85.5, 155),
    (83, 157),
    (80, 159),
    (78, 159),
    (48, 144),
    (47, 141),
    (46, 136),
)


def _point(px, py, values, plane_x):
    _, _, _, _, ox, oy, _, _ = values
    u = (ox + px - 64) / 64
    v = (oy + py - 224) / 32
    x = plane_x
    y = x - u
    z = (32 * (x + y - v)) / PIXEL_Z
    return x, y, z


def _horizontal_point(px, py, values, z):
    _, _, _, _, ox, oy, _, _ = values
    u = (ox + px - 64) / 64
    v = (oy + py - 224) / 32
    total = v + PIXEL_Z * z / 32
    x, y = (total + u) / 2, (total - u) / 2
    return x, y, z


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
    pixels = [p[:3] for p in image.getdata() if p[3] > 160 and predicate(p)]
    rgb = (
        tuple(round(statistics.median(p[i] for p in pixels)) for i in range(3))
        if pixels
        else fallback
    )
    images[key] = Image.new("RGBA", (12, 12), rgb + (255,))
    return key


def _cloth_rows(image):
    ys = list(range(12, image.height - 1, 4))
    if ys[-1] < image.height - 2:
        ys.append(image.height - 2)
    rows = []
    for py in ys:
        xs = []
        for px in range(min(40, image.width)):
            r, g, b, a = image.getpixel((px, py))
            dark = max(r, g, b) < 125
            gold = r > 100 and g > 65 and b < 100 and r > g * 1.15
            if a > 64 and (dark or gold):
                xs.append(px)
        if len(xs) >= 2:
            rows.append((float(py), max(0.0, min(xs) - 0.5), min(40.0, max(xs) + 0.5)))
    if len(rows) < 8:
        raise ValueError("Could not recover a source-shaped flag cloth outline")
    return rows


def _row_span(rows, py):
    if py <= rows[0][0]:
        return rows[0][1:]
    if py >= rows[-1][0]:
        return rows[-1][1:]
    for a, b in zip(rows, rows[1:]):
        if a[0] <= py <= b[0]:
            t = (py - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
    raise AssertionError("row interpolation failed")


def _cloth_shell(mesh, values, image, art, back_material):
    rows = _cloth_rows(image)
    cols = 6
    plane_x = 0.108
    wave_amp = 0.012
    thickness = 0.008
    front, back = [], []
    for ri, (py, _, _) in enumerate(rows):
        left, right = _row_span(rows, py)
        front_row, back_row = [], []
        phase = ri * math.pi / 3.5
        for ci in range(cols + 1):
            t = ci / cols
            px = left + (right - left) * t
            wave = (
                wave_amp * math.sin(t * math.tau * 1.5 + phase) * math.sin(math.pi * t)
            )
            front_row.append(_point(px, py, values, plane_x + wave))
            back_row.append(_point(px, py, values, plane_x + wave - thickness))
        front.append(front_row)
        back.append(back_row)
    start = len(mesh.faces)
    for ri in range(len(rows) - 1):
        for ci in range(cols):
            p00, p01 = front[ri][ci], front[ri][ci + 1]
            p10, p11 = front[ri + 1][ci], front[ri + 1][ci + 1]
            b00, b01 = back[ri][ci], back[ri][ci + 1]
            b10, b11 = back[ri + 1][ci], back[ri + 1][ci + 1]
            uv = _source_uv([p00, p01, p11, p10], values)
            # Positive X faces the source camera; explicit triangles avoid concave quads.
            mesh.face([p00, p01, p11], art, [uv[0], uv[1], uv[2]])
            mesh.face([p00, p11, p10], art, [uv[0], uv[2], uv[3]])
            u0, u1 = ci / cols, (ci + 1) / cols
            v0, v1 = ri / (len(rows) - 1), (ri + 1) / (len(rows) - 1)
            mesh.face([b00, b10, b11], back_material, [(u0, v0), (u0, v1), (u1, v1)])
            mesh.face([b00, b11, b01], back_material, [(u0, v0), (u1, v1), (u1, v0)])
    # The top and hem edges point outward around the closed fabric shell.
    for ci in range(cols):
        mesh.face(
            [front[0][ci + 1], front[0][ci], back[0][ci], back[0][ci + 1]],
            back_material,
        )
        mesh.face(
            [front[-1][ci], front[-1][ci + 1], back[-1][ci + 1], back[-1][ci]],
            back_material,
        )
    for ri in range(len(rows) - 1):
        mesh.face(
            [front[ri][0], front[ri + 1][0], back[ri + 1][0], back[ri][0]],
            back_material,
        )
        mesh.face(
            [front[ri + 1][-1], front[ri][-1], back[ri][-1], back[ri + 1][-1]],
            back_material,
        )
    return ("folded cloth", start, len(mesh.faces)), front


def _plate_shell(mesh, values, art, metal):
    front = [_point(px, py, values, PLATE_FRONT_X) for px, py in PLATE_CONTOUR]
    back = [(WALL_X, y, z) for x, y, z in front]
    start = len(mesh.faces)
    mesh.face(front, art, _source_uv(front, values))
    mesh.face(back[::-1], metal)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[i], back[i], back[j], front[j]], metal)
    return ("wall mounting block", start, len(mesh.faces)), back


def _map_camera_faces(mesh, start, values, art, camera):
    for index in range(start, len(mesh.faces)):
        points, material, uv = mesh.faces[index]
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(normal[i] * camera[i] for i in range(3)) > 0:
            mesh.faces[index] = (points, art, _source_uv(points, values))


def _make(image, values, images):
    art = PREFIX + "source_art"
    cloth_back = PREFIX + "cloth_reverse"
    staff_back = PREFIX + "staff_reverse"
    metal = PREFIX + "wall_plate_reverse"
    if art not in images:
        images[art] = image.convert("RGBA").copy()
    cloth_back = _sampled_material(
        images, cloth_back, image, lambda p: max(p[:3]) < 115, (18, 17, 16)
    )
    metal = _sampled_material(
        images,
        metal,
        image,
        lambda p: (
            72 <= min(p[:3]) and max(p[:3]) < 180 and max(p[:3]) - min(p[:3]) < 55
        ),
        (92, 96, 99),
    )

    def on_staff(pixel):
        r, g, b, a = pixel
        return (
            a > 160
            and min(r, g, b) > 65
            and max(r, g, b) < 190
            and max(r, g, b) - min(r, g, b) < 65
        )

    staff_back = _sampled_material(images, staff_back, image, on_staff, (111, 106, 92))

    mesh = Mesh()
    shells = []
    cloth_shell, cloth_front = _cloth_shell(mesh, values, image, art, cloth_back)
    shells.append(cloth_shell)
    plate_shell, wall_contact = _plate_shell(mesh, values, art, metal)
    shells.append(plate_shell)

    (x0, y0), (x1, y1) = STAFF_AXIS
    staff_start = _point(x0, y0, values, 0.090)
    staff_end = _point(x1, y1, values, 0.090)
    first = len(mesh.faces)
    mesh.segment(staff_start, staff_end, 0.023, staff_back, sides=10)
    _map_camera_faces(mesh, first, values, art, CAMERA)
    shells.append(("diagonal staff", first, len(mesh.faces)))
    finial_center = _point(x0, y0 - 3.0, values, 0.090)
    first = len(mesh.faces)
    mesh.ellipsoid(*finial_center, 0.050, 0.050, 0.060, staff_back, sides=10, rings=4)
    _map_camera_faces(mesh, first, values, art, CAMERA)
    shells.append(("rounded staff finial", first, len(mesh.faces)))
    mesh.smooth({staff_back})
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {mesh.triangles()}")
    mesh.shell_ranges = shells
    mesh.wall_contact_x = max(abs(point[0] - WALL_X) for point in wall_contact)
    mesh.wall_contact_vertices = wall_contact
    if mesh.wall_contact_x > 1e-8:
        raise ValueError("Mounting block misses wall plane x=0")
    plate_join = _point(x1, y1, values, PLATE_FRONT_X)
    mesh.mount_joint_gap = math.dist(staff_end, plate_join)
    if mesh.mount_joint_gap > 0.023:
        raise ValueError(f"Staff misses wall bracket: {mesh.mount_joint_gap:.4f}")
    cloth_edge = [row[-1] for row in cloth_front]
    axis = tuple(staff_end[i] - staff_start[i] for i in range(3))
    axis_sq = sum(v * v for v in axis)
    mesh.cloth_staff_gap = min(
        math.sqrt(
            sum(
                (
                    p[i]
                    - (
                        staff_start[i]
                        + max(
                            0,
                            min(
                                1,
                                sum((p[j] - staff_start[j]) * axis[j] for j in range(3))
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
        for p in cloth_edge
    )
    if mesh.cloth_staff_gap > 0.0275:
        raise ValueError(f"Cloth misses staff: {mesh.cloth_staff_gap:.4f}")
    mesh = mesh.transformed(dx=-0.5, dy=-0.5, dz=-32 / 78.383666)
    return mesh, (
        "Wall-mounted RPD Flag3; folded black cloth and original gold crest, diagonal staff, "
        "finial and source-shaped mounting block contacting the x=-0.5 wall plane"
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES:
        raise ValueError(f"Unexpected source values: {values}")
    if props.get("CustomName") != "RPD Flag3" or props.get("MoveType") != "WallObject":
        raise ValueError(f"Unexpected source properties: {props}")
    return _make(image, values, images)
