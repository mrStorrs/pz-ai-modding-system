"""Finite Ro-Miku VAX-MB shelf books, desk objects, planter and storage box."""

import math
from collections import deque

import numpy as np
from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_vaxmb_recordbox"
SURFACE_Z = 35 / 96 * 2.4494896
CAMERA = (0.6123724357, 0.6123724357, 0.5)


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    arr = np.asarray(canvas)
    valid = arr[:, :, 3] >= 128
    nearest = np.full((256, 128), -1, dtype=np.int32)
    queue = deque()
    for y, x in zip(*np.nonzero(valid)):
        nearest[y, x] = y * 128 + x
        queue.append(y * 128 + x)
    while queue:
        index = queue.popleft()
        y, x = divmod(index, 128)
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < 256 and 0 <= nx < 128 and nearest[ny, nx] < 0:
                nearest[ny, nx] = nearest[y, x]
                queue.append(ny * 128 + nx)
    rgb = arr[:, :, :3].reshape((-1, 3))[nearest.reshape(-1)].reshape((256, 128, 3))
    opaque = np.dstack((rgb, np.full((256, 128), 255, dtype=np.uint8)))
    return Image.fromarray(opaque, "RGBA"), arr[:, :, 3].copy()


def _project_uv(point):
    x, y, z = point
    u = (64 + 64 * (x - y)) / 127
    v = (224 + 32 * (x + y) - 78.383666 * z) / 255
    return max(0, min(1, u)), max(0, min(1, v))


def _screen_anchor(px, py, z):
    total = (py - 224 + 78.383666 * z) / 32
    delta = (px - 64) / 64
    return (total + delta) / 2, (total - delta) / 2


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n) if length else (0, 0, 0)


def _loft(mesh, center, rings, material, sides=12, exponent=2):
    cx, cy = center
    rows = []
    for z, rx, ry in rings:
        row = []
        for i in range(sides):
            angle = math.tau * i / sides
            ca, sa = math.cos(angle), math.sin(angle)
            row.append(
                (
                    cx + rx * math.copysign(abs(ca) ** (2 / exponent), ca),
                    cy + ry * math.copysign(abs(sa) ** (2 / exponent), sa),
                    z,
                )
            )
        rows.append(row)
    mesh.face(rows[0][::-1], material)
    mesh.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _stack(mesh, center, z0, width, depth, heights, materials):
    x, y = center
    z = z0
    for i, height in enumerate(heights):
        inset = (i % 2) * 0.006
        thickness = height + (0.003 if i < len(heights) - 1 else 0)
        mesh.box(
            x - width / 2 + inset,
            x + width / 2 - inset,
            y - depth / 2 + inset,
            y + depth / 2 - inset,
            z,
            z + thickness,
            materials[i % len(materials)],
        )
        z += thickness


def _binder_row(mesh, center, z0, count, width, depth, height, color, pages):
    x, y = center
    pitch = width / count
    for index in range(count):
        left = x - width / 2 + index * pitch
        raise_z = height * (0.96 + 0.007 * (index % 3))
        mesh.box(
            left,
            left + pitch - 0.004,
            y - depth / 2,
            y + depth / 2,
            z0,
            z0 + raise_z,
            color,
        )
        mesh.box(
            left + 0.005,
            left + pitch - 0.009,
            y - depth / 2 + 0.009,
            y + depth / 2 - 0.009,
            z0 + raise_z - 0.003,
            z0 + raise_z + 0.003,
            pages,
        )


def _planter(mesh, center, z0, material):
    x, y = center
    hx, hy, height = 0.135, 0.105, 0.25
    base = [
        (x - hx, y - hy, z0),
        (x + hx, y - hy, z0),
        (x + hx, y + hy, z0),
        (x - hx, y + hy, z0),
    ]
    rim = [
        (x - hx, y - hy, z0 + height),
        (x + hx, y - hy, z0 + height),
        (x + hx, y + hy, z0 + height),
        (x - hx, y + hy, z0 + height),
    ]
    inner = [
        (x - hx + 0.022, y - hy + 0.022, z0 + height),
        (x + hx - 0.022, y - hy + 0.022, z0 + height),
        (x + hx - 0.022, y + hy - 0.022, z0 + height),
        (x - hx + 0.022, y + hy - 0.022, z0 + height),
    ]
    floor = [(px, py, z0 + 0.035) for px, py, _ in inner]
    mesh.face(base[::-1], material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([base[i], base[j], rim[j], rim[i]], material)
        mesh.face([rim[i], rim[j], inner[j], inner[i]], material)
        mesh.face([inner[i], inner[j], floor[j], floor[i]], material)
    mesh.face(floor, f"{PREFIX}_soil")


def _cup(mesh, center, z0, material):
    x, y = center
    sides = 12
    outer0 = [
        (
            x + 0.075 * math.cos(math.tau * i / sides),
            y + 0.075 * math.sin(math.tau * i / sides),
            z0,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x + 0.078 * math.cos(math.tau * i / sides),
            y + 0.078 * math.sin(math.tau * i / sides),
            z0 + 0.25,
        )
        for i in range(sides)
    ]
    rim = [
        (
            x + 0.074 * math.cos(math.tau * i / sides),
            y + 0.074 * math.sin(math.tau * i / sides),
            z0 + 0.25,
        )
        for i in range(sides)
    ]
    inner = [
        (
            x + 0.057 * math.cos(math.tau * i / sides),
            y + 0.057 * math.sin(math.tau * i / sides),
            z0 + 0.25,
        )
        for i in range(sides)
    ]
    bottom = [
        (
            x + 0.057 * math.cos(math.tau * i / sides),
            y + 0.057 * math.sin(math.tau * i / sides),
            z0 + 0.035,
        )
        for i in range(sides)
    ]
    mesh.face(outer0[::-1], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], material)
        mesh.face([outer1[i], outer1[j], rim[j], rim[i]], material)
        mesh.face([rim[i], rim[j], inner[j], inner[i]], material)
        mesh.face([inner[i], inner[j], bottom[j], bottom[i]], material)
    mesh.face(bottom, f"{PREFIX}_inside")


def _recessed_case(mesh, center, z0, material):
    x, y = center
    hx, hy, h = 0.15, 0.12, 0.43
    x0, x1 = x - hx, x + hx
    y0, y1 = y - hy, y + hy
    z1 = z0 + h
    # Subdivide the shell around a shallow aperture so each shared edge has one mate.
    oy0, oy1 = y - 0.041, y + 0.041
    oz0, oz1 = z0 + 0.17, z0 + 0.34
    back = x1 - 0.035
    ys = (y0, oy0, oy1, y1)
    zs = (z0, oz0, oz1, z1)
    for ya, yb in zip(ys, ys[1:]):
        for za, zb in zip(zs, zs[1:]):
            if not (ya == oy0 and za == oz0):
                mesh.face(
                    [(x1, ya, za), (x1, yb, za), (x1, yb, zb), (x1, ya, zb)], material
                )
            mesh.face(
                [(x0, ya, za), (x0, ya, zb), (x0, yb, zb), (x0, yb, za)], material
            )
    for za, zb in zip(zs, zs[1:]):
        mesh.face([(x0, y0, za), (x1, y0, za), (x1, y0, zb), (x0, y0, zb)], material)
        mesh.face([(x0, y1, za), (x0, y1, zb), (x1, y1, zb), (x1, y1, za)], material)
    for ya, yb in zip(ys, ys[1:]):
        mesh.face([(x0, ya, z0), (x0, yb, z0), (x1, yb, z0), (x1, ya, z0)], material)
        mesh.face([(x0, ya, z1), (x1, ya, z1), (x1, yb, z1), (x0, yb, z1)], material)
    mesh.face(
        [(back, oy0, oz0), (x1, oy0, oz0), (x1, oy1, oz0), (back, oy1, oz0)], material
    )
    mesh.face(
        [(back, oy0, oz1), (back, oy1, oz1), (x1, oy1, oz1), (x1, oy0, oz1)], material
    )
    mesh.face(
        [(back, oy0, oz0), (back, oy0, oz1), (x1, oy0, oz1), (x1, oy0, oz0)], material
    )
    mesh.face(
        [(back, oy1, oz0), (x1, oy1, oz0), (x1, oy1, oz1), (back, oy1, oz1)], material
    )
    mesh.face(
        [(back, oy0, oz0), (back, oy1, oz0), (back, oy1, oz1), (back, oy0, oz1)],
        f"{PREFIX}_recess",
    )


def _ellipsoid(mesh, center, radii, material, degrees=0):
    part = Mesh()
    part.ellipsoid(0, 0, 0, *radii, material, sides=6, rings=2)
    mesh.add(
        part.transformed(degrees=degrees, dx=center[0], dy=center[1], dz=center[2])
    )


def _build(images, source, alpha, name):
    key = f"{PREFIX}_print_47"
    images[key] = source
    z0 = SURFACE_Z
    mesh = Mesh()
    # Object positions are fitted from source base landmarks on one shared shelf plane.
    teal = _screen_anchor(29, 160, z0)
    mauve = _screen_anchor(49, 154, z0)
    center_books = _screen_anchor(69, 158, z0)
    planter = _screen_anchor(76, 143, z0)
    case = _screen_anchor(100, 165, z0)
    cup = _screen_anchor(47, 169, z0)
    bottle_a = _screen_anchor(66, 167, z0)
    bottle_b = _screen_anchor(81, 173, z0)

    teal_mats = [f"{PREFIX}_teal", f"{PREFIX}_teal_light"]
    mauve_mats = [f"{PREFIX}_mauve", f"{PREFIX}_mauve_light"]
    blue_mats = [f"{PREFIX}_blue", f"{PREFIX}_blue_light"]
    _binder_row(mesh, teal, z0, 5, 0.37, 0.16, 0.226, teal_mats[0], f"{PREFIX}_pages")
    _binder_row(
        mesh, mauve, z0, 3, 0.28, 0.179, 0.240, mauve_mats[0], f"{PREFIX}_pages"
    )
    _stack(mesh, center_books, z0, 0.25, 0.18, [0.042, 0.034, 0.045, 0.038], blue_mats)

    _planter(mesh, planter, z0, f"{PREFIX}_planter")
    # Stems start inside the pot's soil floor; closed leaf volumes form a compact crown.
    foliage = [
        (-0.10, -0.03, 0.29),
        (-0.07, 0.04, 0.36),
        (-0.035, -0.07, 0.33),
        (-0.01, 0.02, 0.42),
        (0.025, -0.035, 0.38),
        (0.06, 0.065, 0.33),
        (0.09, -0.035, 0.41),
        (0.115, 0.02, 0.35),
        (-0.02, 0.09, 0.38),
        (0.07, 0.095, 0.43),
        (-0.11, 0.07, 0.33),
        (0.02, -0.11, 0.39),
    ]
    for i, (dx, dy, dz) in enumerate(foliage):
        fx, fy = planter[0] + dx, planter[1] + dy
        root = (planter[0] + dx * 0.3, planter[1] + dy * 0.3, z0 + 0.04)
        end = (fx, fy, z0 + dz)
        mesh.segment(root, end, 0.006, f"{PREFIX}_stem", sides=6)
        _ellipsoid(
            mesh,
            ((root[0] + fx) / 2, (root[1] + fy) / 2, z0 + 0.25),
            (0.075, 0.040, 0.030),
            f"{PREFIX}_leaf",
            i * 37,
        )
        _ellipsoid(
            mesh,
            (fx, fy, z0 + dz - 0.035),
            (0.070, 0.037, 0.026),
            f"{PREFIX}_leaf_light" if i % 3 == 0 else f"{PREFIX}_leaf",
            i * 53,
        )
        _ellipsoid(
            mesh,
            (fx - 0.018, fy + 0.018, z0 + 0.30),
            (0.065, 0.035, 0.024),
            f"{PREFIX}_leaf",
            i * 29 + 24,
        )

    _cup(mesh, cup, z0, f"{PREFIX}_cup")
    mesh.segment(
        (cup[0] + 0.015, cup[1], z0 + 0.035),
        (cup[0] - 0.045, cup[1] - 0.015, z0 + 0.43),
        0.009,
        f"{PREFIX}_pencil",
        sides=6,
    )

    _loft(
        mesh,
        bottle_a,
        [
            (z0, 0.055, 0.052),
            (z0 + 0.035, 0.073, 0.068),
            (z0 + 0.17, 0.073, 0.068),
            (z0 + 0.23, 0.044, 0.043),
            (z0 + 0.27, 0.027, 0.027),
            (z0 + 0.34, 0.027, 0.027),
        ],
        f"{PREFIX}_glass",
        sides=12,
        exponent=4,
    )
    _loft(
        mesh,
        bottle_b,
        [
            (z0, 0.065, 0.060),
            (z0 + 0.04, 0.092, 0.082),
            (z0 + 0.13, 0.085, 0.078),
            (z0 + 0.20, 0.048, 0.046),
            (z0 + 0.25, 0.030, 0.030),
            (z0 + 0.33, 0.030, 0.030),
        ],
        f"{PREFIX}_porcelain",
        sides=12,
        exponent=4,
    )
    for offset in (-0.078,0.078):
        cx,cy=case[0]+offset,case[1]
        mesh.box(cx-0.069,cx+0.069,cy-0.132,cy+0.132,z0,z0+0.409,f"{PREFIX}_walnut")
        mesh.box(cx-0.051,cx+0.051,cy-0.124,cy+0.117,z0+0.409,z0+0.420,f"{PREFIX}_brown_pages")
        for edge in (-0.061,0.061):
            mesh.box(cx+edge-0.008,cx+edge+0.008,cy-0.135,cy+0.135,z0,z0+0.425,f"{PREFIX}_walnut")
        for dz in (0.043,0.076):
            mesh.box(cx-0.064,cx+0.064,cy+0.131,cy+0.135,z0+dz,z0+dz+0.012,f"{PREFIX}_recess")
    for center, radius, height in ((bottle_a,0.031,0.34),(bottle_b,0.035,0.33)):
        cx,cy=center
        mesh.frustum(cx,cy,z0+height-0.002,radius,radius,0.019,f"{PREFIX}_stopper",10)


    # Fit the whole authored arrangement to the source anchor without moving its supports off the shelf plane.
    fit_dx, fit_dy = -0.109225, -0.078025
    for i, (points, material, uv) in enumerate(mesh.faces):
        fitted = []
        for x, y, z in points:
            x, y = x + fit_dx, y + fit_dy
            u = 64 + 64 * (x - y)
            u = 62 + (u - 62) * 0.991
            total = x + y
            delta = (u - 64) / 64
            fitted.append(((total + delta) / 2, (total - delta) / 2, z))
        mesh.faces[i] = (fitted, material, uv)

    # Preserve solid opaque forms; source alpha controls only which faces receive the print.
    for i, (points, material, uv) in enumerate(mesh.faces):
        if material not in {teal_mats[0], mauve_mats[0], f"{PREFIX}_walnut"}:
            continue
        if any(p[2] < z0 + 0.022 for p in points) and all(
            p[2] < z0 + 0.029 for p in points
        ):
            continue
        if sum(_normal(points)[j] * CAMERA[j] for j in range(3)) <= 0.04:
            continue
        projected = [_project_uv(p) for p in points]
        cx = int(round(sum(p[0] * 127 for p in projected) / len(points)))
        cy = int(round(sum(p[1] * 255 for p in projected) / len(points)))
        if alpha[cy, cx] > 0:
            mesh.faces[i] = (points, key, projected)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_furniture04_47":
        return None
    source, alpha = _source_canvas(values, image)
    palette = {
        "teal": (47, 91, 96),
        "pages": (201, 190, 163),
        "teal_light": (84, 127, 130),
        "mauve": (145, 91, 135),
        "mauve_light": (190, 151, 177),
        "blue": (91, 96, 128),
        "blue_light": (143, 145, 159),
        "planter": (201, 174, 126),
        "soil": (68, 65, 43),
        "stem": (58, 91, 48),
        "leaf": (43, 93, 47),
        "leaf_light": (82, 133, 62),
        "cup": (164, 192, 190),
        "inside": (94, 125, 129),
        "pencil": (191, 151, 68),
        "glass": (190, 205, 203),
        "porcelain": (220, 220, 214),
        "stopper": (187,189,185),
        "brown_pages": (122,103,95),
        "walnut": (86, 59, 48),
        "recess": (40, 39, 36),
    }
    for material, rgb in palette.items():
        k = f"{PREFIX}_{material}"
        if k not in images:
            images[k] = Image.new("RGBA", (16, 16), rgb + (255,))
    for finish, rect in (("leaf",(66,7,71,12)),("leaf_light",(70,6,75,11)),
                         ("planter",(63,25,69,31)),("brown_pages",(84,24,88,27))):
        patch=image.crop(rect).convert("RGBA")
        for y in range(patch.height):
            for x in range(patch.width):
                if patch.getpixel((x,y))[3]<255:
                    patch.putpixel((x,y),(*palette[finish],255))
        images[f"{PREFIX}_{finish}"]=patch
    mesh = _build(images, source, alpha, name)
    mesh = mesh.transformed(dz=-2.4494896 / 96)
    return (
        mesh,
        "stacked medical/reference books, two walnut record volumes, planted square pot, open pencil cup, and two stoppered laboratory bottles",
    )
