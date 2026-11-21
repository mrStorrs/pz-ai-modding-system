"""Finite Ro-Miku pub counter with a graphic customer face and service shelves."""

import math

from PIL import Image
from model_geometry import Mesh

PREFIX = "estate_pub_middle_counter_"
NAMES = {
    "robin_cooking01_17",
    "robin_cooking01_19",
    "robin_cooking01_21",
    "robin_cooking01_23",
}
FACING = {"S": 0, "E": 270, "N": 180, "W": 90}
SCREEN_ANCHOR_PX = {"S": (7, -3), "E": (-13, -3), "N": (-14, 8), "W": (10, 8)}
K = 78.383666
X0, X1 = -0.50, 0.50
Y0, Y1 = -0.31, 0.31
FLOOR = 0.0
TOP = 47 / 96 * 2.4494896
CAP_BOTTOM = TOP - 0.075


def project(x, y, z):
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def full_source(art, name):
    values, image = art[name]
    result = Image.new("RGBA", (values[6], values[7]))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def solid_texture(color, size=(16, 16)):
    return Image.new("RGBA", size, tuple(color) + (255,))


def source_uv(point, facing):
    degrees = math.radians(FACING[facing])
    du, dv = SCREEN_ANCHOR_PX[facing]
    dx = (du / 64 + dv / 32) / 2
    dy = (dv / 32 - du / 64) / 2
    x, y, z = point
    wx = math.cos(degrees) * x - math.sin(degrees) * y + dx
    wy = math.sin(degrees) * x + math.cos(degrees) * y + dy
    sx, sy = project(wx, wy, z)
    ix = max(0, min(127, math.floor(sx + 0.5)))
    iy = max(0, min(255, math.floor(sy + 0.5)))
    return (ix + 0.5) / 128, (iy + 0.5) / 256


def mesh_for(props, art, images):
    facing = props.get("Facing")
    if facing not in FACING:
        raise ValueError(f"Unknown facing: {facing!r}")
    graphic_source = full_source(art, "robin_cooking01_17")
    graphic_source = Image.alpha_composite(
        Image.new("RGBA", graphic_source.size, (29, 29, 29, 255)), graphic_source
    )
    graphic_source.putalpha(255)
    graphic = PREFIX + "graphic"
    if graphic not in images:
        images[graphic] = graphic_source

    m = Mesh()
    dark, cyan, magenta = PREFIX + "dark", PREFIX + "cyan", PREFIX + "magenta"
    cap_top, cap_edge = PREFIX + "cap_top", PREFIX + "cap_edge"
    inner, shelf_mat = PREFIX + "interior", PREFIX + "shelf"
    for name, color in {
        dark: (29, 29, 29),
        cyan: (31, 129, 124),
        magenta: (160, 37, 128),
        cap_top: (160, 160, 160),
        cap_edge: (140, 140, 140),
        inner: (72, 70, 67),
        shelf_mat: (31, 130, 125),
    }.items():
        images.setdefault(name, solid_texture(color))

    def band_material(z):
        if 0.14 <= z <= 0.17 or 0.84 <= z <= 0.875:
            return cyan
        if 0.18 <= z <= 0.215:
            return magenta
        return dark

    bx0, bx1 = X0 + 0.045, X1 - 0.045
    by0, by1 = Y0 + 0.045, Y1 - 0.045
    z0, z1 = FLOOR, CAP_BOTTOM
    hx0, hx1 = bx0 + 0.045, bx1 - 0.045
    hz0, hz1 = 0.26, 0.78
    yback = by0 + 0.045

    def grid_face(points, material, projected=False):
        uv = [source_uv(p, "N") for p in points] if projected else None
        m.face(points, material, uv)

    xs = (bx0, hx0, hx1, bx1)
    ys = (by0, yback, by1)
    zs = (z0, 0.14, 0.17, 0.18, 0.215, hz0, hz1, 0.84, 0.875, z1)

    # Outer X walls are split at the service opening edges so every seam pairs.
    for x, normal in ((bx0, -1), (bx1, 1)):
        for yi in range(len(ys) - 1):
            for zi in range(len(zs) - 1):
                y0, y1 = ys[yi : yi + 2]
                z0i, z1i = zs[zi : zi + 2]
                p = (
                    [(x, y0, z0i), (x, y0, z1i), (x, y1, z1i), (x, y1, z0i)]
                    if normal < 0
                    else [(x, y0, z0i), (x, y1, z0i), (x, y1, z1i), (x, y0, z1i)]
                )
                grid_face(p, band_material((z0i + z1i) / 2))

    # Customer face remains a solid graphic wall; the service face omits its bay.
    for xi in range(len(xs) - 1):
        for zi in range(len(zs) - 1):
            x0i, x1i = xs[xi : xi + 2]
            z0i, z1i = zs[zi : zi + 2]
            grid_face(
                [(x0i, by0, z0i), (x1i, by0, z0i), (x1i, by0, z1i), (x0i, by0, z1i)],
                graphic,
                True,
            )
    for xi in range(len(xs) - 1):
        for zi in range(len(zs) - 1):
            x0i, x1i = xs[xi : xi + 2]
            z0i, z1i = zs[zi : zi + 2]
            if xi == 1 and z0i >= hz0 and z1i <= hz1:
                continue
            grid_face(
                [(x0i, by1, z0i), (x0i, by1, z1i), (x1i, by1, z1i), (x1i, by1, z0i)],
                band_material((z0i + z1i) / 2),
            )

    # Floor and inner carcass roof close the volume beneath the cap.
    for xi in range(len(xs) - 1):
        for yi in range(len(ys) - 1):
            x0i, x1i = xs[xi : xi + 2]
            y0i, y1i = ys[yi : yi + 2]
            grid_face(
                [(x0i, y0i, z0), (x0i, y1i, z0), (x1i, y1i, z0), (x1i, y0i, z0)], dark
            )
            grid_face(
                [(x0i, y0i, z1), (x1i, y0i, z1), (x1i, y1i, z1), (x0i, y1i, z1)],
                cap_edge,
            )

    # The service pocket has inward-facing walls and a real backing panel.
    grid_face(
        [(hx0, yback, hz0), (hx0, by1, hz0), (hx0, by1, hz1), (hx0, yback, hz1)], inner
    )
    grid_face(
        [(hx1, yback, hz0), (hx1, yback, hz1), (hx1, by1, hz1), (hx1, by1, hz0)], inner
    )
    grid_face(
        [(hx0, yback, hz0), (hx1, yback, hz0), (hx1, by1, hz0), (hx0, by1, hz0)], inner
    )
    grid_face(
        [(hx0, yback, hz1), (hx0, by1, hz1), (hx1, by1, hz1), (hx1, yback, hz1)], inner
    )
    grid_face(
        [(hx0, yback, hz0), (hx0, yback, hz1), (hx1, yback, hz1), (hx1, yback, hz0)],
        inner,
    )

    # The cap overlaps the carcass by 0.002 to make a real supported joint.
    cap = Mesh()
    cap.box(X0, X1, Y0, Y1, z1 - 0.002, TOP, cap_edge)
    points, _, uv = cap.faces[1]
    cap.faces[1] = (points, cap_top, uv)
    m.add(cap)

    # The lower tray and middle shelf divide the service bay as in the source.
    m.box(hx0 - 0.003, hx1 + 0.003, yback - 0.003, by1 + 0.003, 0.273, 0.297, shelf_mat)
    m.box(hx0 - 0.003, hx1 + 0.003, yback - 0.003, by1 - 0.035, 0.488, 0.512, shelf_mat)
    du, dv = SCREEN_ANCHOR_PX[facing]
    dx = (du / 64 + dv / 32) / 2
    dy = (dv / 32 - du / 64) / 2
    return m.transformed(degrees=FACING[facing], dx=dx, dy=dy)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("All original facings are required")
    mesh = mesh_for(props, source_art, images)
    description = f"Estate 39 Ro-Miku Pub-BM counter, graphic customer face and open service shelving, facing {props['Facing']}"
    return mesh, description
