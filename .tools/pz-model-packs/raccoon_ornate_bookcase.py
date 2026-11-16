"""Source-finished ornate wooden bookcase with open bays and raised crown straps."""

import math
from PIL import Image, ImageEnhance
from begonia_furniture import orient
from model_geometry import Mesh
from rocco_bathroom import connect

PREFIX = "raccoon_ornate_"


def make_atlas_images(images, source_art):
    source = source_art["shisan_furniture_1_108"][1]
    for name, box, gain, base in (
        ("walnut", (75, 72, 88, 94), 1.25, (106, 44, 15)),
        ("walnut_light", (75, 72, 88, 94), 1.55, (157, 75, 26)),
        ("dark", (34, 87, 45, 96), 0.8, (62, 25, 12)),
        ("interior", (34, 87, 45, 96), 0.5, (47, 20, 12)),
    ):
        key = PREFIX + name
        if key not in images:
            sample = source.crop(box).resize((32, 64), Image.Resampling.BICUBIC)
            opaque = Image.new("RGBA", sample.size, base + (255,))
            opaque.alpha_composite(sample)
            images[key] = ImageEnhance.Brightness(opaque).enhance(gain)
    floor_key = PREFIX + "floor"
    if floor_key not in images:
        floor = images[PREFIX + "walnut"].transpose(Image.Transpose.ROTATE_90)
        for y in range(floor.height):
            factor = 0.20 + 0.80 * (y / (floor.height - 1)) ** 2
            for x in range(floor.width):
                r, g, b, a = floor.getpixel((x, y))
                floor.putpixel(
                    (x, y), (round(r * factor), round(g * factor), round(b * factor), a)
                )
        images[floor_key] = floor
    for name, rgb in (
        ("iron", (24, 23, 19)),
        ("black", (13, 13, 12)),
        ("brass", (126, 98, 53)),
    ):
        key = PREFIX + name
        if key not in images:
            images[key] = Image.new("RGBA", (16, 16), rgb + (255,))


def remap_faces(mesh, start, key):
    for i in range(start, len(mesh.faces)):
        points, material, _uv = mesh.faces[i]
        if material != key:
            continue
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        axis = max(range(3), key=lambda j: abs(normal[j]))
        axes = (0, 1) if axis == 2 else ((0, 2) if axis == 1 else (1, 2))
        low = [min(p[j] for p in points) for j in axes]
        span = [
            max(1e-6, max(p[j] for p in points) - low[k]) for k, j in enumerate(axes)
        ]
        uv = [
            ((p[axes[0]] - low[0]) / span[0], (p[axes[1]] - low[1]) / span[1])
            for p in points
        ]
        mesh.faces[i] = (points, material, uv)


def box(mesh, bounds, material):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    remap_faces(mesh, start, material)


def turned_post(mesh, x, y, key):
    start = len(mesh.faces)
    mesh.frustum(x, y, 0.14, 0.037, 0.050, 0.035, key, 8)
    mesh.frustum(x, y, 0.175, 0.050, 0.030, 0.025, key, 8)
    mesh.frustum(x, y, 0.20, 0.029, 0.032, 1.09, key, 8)
    for z in (0.23, 0.39, 0.55, 0.71, 0.87, 1.03, 1.25):
        mesh.frustum(x, y, z, 0.033, 0.040, 0.018, key, 8)
        mesh.frustum(x, y, z + 0.018, 0.040, 0.033, 0.017, key, 8)
    mesh.frustum(x, y, 1.29, 0.033, 0.050, 0.03, key, 8)
    remap_faces(mesh, start, key)


def curved_strap(mesh, axis, fixed, length, rise, width, key):
    rings = []
    for i in range(13):
        t = i / 12
        position = (t - 0.5) * length
        z = 1.455 + rise * math.sin(math.pi * t)
        if axis == 0:
            rings.append(
                [
                    (position, fixed - width / 2, z),
                    (position, fixed + width / 2, z),
                    (position, fixed + width / 2, z + 0.018),
                    (position, fixed - width / 2, z + 0.018),
                ]
            )
        else:
            rings.append(
                [
                    (fixed - width / 2, position, z),
                    (fixed + width / 2, position, z),
                    (fixed + width / 2, position, z + 0.018),
                    (fixed - width / 2, position, z + 0.018),
                ]
            )
    if axis == 1:
        rings = [r[::-1] for r in rings]
    start = len(mesh.faces)
    mesh.face(rings[0][::-1], key)
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, key)
    mesh.face(rings[-1], key)
    for i in range(start, len(mesh.faces)):
        ps, mat, uv = mesh.faces[i]
        mesh.faces[i] = (
            ps,
            mat,
            [
                (
                    (p[axis] + length / 2) / length,
                    max(0, min(1, (p[1 - axis] - fixed) / width + 0.5)),
                )
                for p in ps
            ],
        )


def build_bookshelf():
    m = Mesh()
    walnut, light, dark, interior, iron, black, brass = (
        *(
            PREFIX + k
            for k in (
                "walnut",
                "walnut_light",
                "dark",
                "interior",
                "iron",
                "black",
                "brass",
            )
        ),
    )
    box(m, (-0.465, -0.365, -0.285, 0.285, 0.17, 1.31), walnut)
    box(m, (0.365, 0.465, -0.285, 0.285, 0.17, 1.31), walnut)
    box(m, (-0.365, 0.365, -0.285, -0.255, 0.16, 1.31), dark)
    box(m, (-0.365, 0.365, -0.254, -0.245, 0.18, 1.28), interior)
    for x0, x1 in ((-0.365, -0.345), (0.345, 0.365)):
        box(m, (x0, x1, -0.245, 0.225, 0.19, 1.27), interior)
    for z in (0.20, 0.445, 0.69, 0.935, 1.18):
        start = len(m.faces)
        box(m, (-0.365, 0.365, -0.245, 0.235, z, z + 0.045), walnut)
        for j in range(start, len(m.faces)):
            ps, key, uv = m.faces[j]
            if all(abs(p[2] - z - 0.045) < 1e-7 for p in ps):
                m.faces[j] = (
                    ps,
                    PREFIX + "floor",
                    [((x + 0.365) / 0.73, (y + 0.245) / 0.48) for x, y, zz in ps],
                )
        box(m, (-0.365, 0.365, 0.236, 0.257, z + 0.006, z + 0.038), light)
        box(m, (-0.34, 0.34, 0.22, 0.232, z - 0.004, z + 0.004), dark)
    box(m, (-0.365, 0.365, 0.22, 0.27, 1.225, 1.31), walnut)
    for sign in (-1, 1):
        x0, x1 = (-0.477, -0.463) if sign < 0 else (0.463, 0.477)
        for y in (-0.20, 0.20):
            box(m, (x0, x1, y - 0.018, y + 0.018, 0.328, 1.102), light)
        for z in (0.31, 1.12):
            box(m, (x0, x1, -0.20, 0.20, z - 0.018, z + 0.018), light)
        # Inset panels sit on distinct planes so their visible faces cannot fight.
        a, b = (-0.470, -0.466) if sign < 0 else (0.466, 0.470)
        box(m, (a, b, -0.18, 0.18, 0.34, 1.09), dark)
        a, b = (-0.474, -0.469) if sign < 0 else (0.469, 0.474)
        box(m, (a, b, -0.155, 0.155, 0.37, 1.06), walnut)
    box(m, (-0.50, 0.50, -0.32, 0.32, 0.0, 0.075), dark)
    box(m, (-0.49, 0.49, -0.315, 0.315, 0.075, 0.105), light)
    box(m, (-0.465, 0.465, -0.30, 0.30, 0.105, 0.17), walnut)
    box(m, (-0.46, 0.46, -0.30, 0.30, 1.29, 1.34), dark)
    box(m, (-0.49, 0.49, -0.32, 0.32, 1.34, 1.385), light)
    box(m, (-0.505, 0.505, -0.33, 0.33, 1.385, 1.43), walnut)
    box(m, (-0.48, 0.48, -0.31, 0.31, 1.43, 1.455), dark)
    for z in (0.115, 0.132, 0.148, 1.345, 1.365, 1.405):
        box(
            m, (-0.485, 0.485, 0.295, 0.336 if z > 1.39 else 0.326, z, z + 0.007), light
        )
    for x in (-0.414, 0.414):
        turned_post(m, x, 0.272, iron)
        for z in (0.19, 1.26, 1.34):
            m.frustum(x, 0.272, z, 0.051, 0.054, 0.022, brass, 10)
        box(m, (x - 0.052, x + 0.052, 0.245, 0.30, 0.48, 0.55), dark)
        box(m, (x - 0.052, x + 0.052, 0.245, 0.30, 0.92, 0.99), dark)
    curved_strap(m, 0, 0.13, 0.62, 0.14, 0.080, light)
    curved_strap(m, 0, -0.18, 0.62, 0.14, 0.080, light)
    curved_strap(m, 1, -0.08, 0.44, 0.10, 0.085, walnut)
    for x in (-0.31, 0.31):
        for y in (-0.18, 0.13):
            box(m, (x - 0.045, x + 0.045, y - 0.065, y + 0.065, 1.443, 1.462), light)
            m.frustum(x, y, 1.462, 0.012, 0.010, 0.012, brass, 8)
    for x in (-0.43, 0.43):
        for y in (-0.26, 0.26):
            m.frustum(x, y, 1.425, 0.045, 0.032, 0.035, black, 8)
            m.frustum(x, y, 1.46, 0.032, 0.004, 0.075, black, 8)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in (
        "shisan_furniture_1_108",
        "shisan_furniture_1_110",
    ):
        return None
    if props.get("CustomName") != "Bookshelf2" or props.get("GroupName") != "Woodiness":
        return None
    if source_art is None:
        raise ValueError("Ornate bookcase requires source wood finishes")
    make_atlas_images(images, source_art)
    mesh = orient(build_bookshelf(), props)
    return (
        mesh,
        "Raccoon reference ornate walnut bookshelf with four open bays, framed sides, turned posts and raised crown",
    )
