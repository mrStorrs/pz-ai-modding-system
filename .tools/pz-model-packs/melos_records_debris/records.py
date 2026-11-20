"""Record storage with real shelves, open crates, separate jackets and speakers."""

from math import sin
from statistics import median

from PIL import Image
from estate_tabletop.light_jukebox_m1t1 import project_front
from havenfall_windows.geometry import store
from mesh_clip import partition
from model_geometry import Mesh


ROTATION = {"E": -90, "S": 0, "N": 180, "W": 90}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "melos_tiles_for_miles_pack" or not name.startswith(
        "melos_tiles_random_props_01_"
    ):
        return None
    facing = props["Facing"]
    crate = props["CustomName"] == "Crate"
    tall = "Large" in props["GroupName"]
    mesh = Mesh()
    paint = tuple(
        round(median(p[c] for p in image.getdata() if p[3] >= 170)) for c in range(3)
    )
    material = lambda label, rgb: store(
        images, "melos_vinyl_" + label, Image.new("RGBA", (1, 1), (*rgb, 255))
    )
    if crate:
        tail = image.crop((0, max(0, image.height - 21), image.width, image.height))
        opaque = [p[:3] for p in tail.getdata() if p[3] >= 171]
        body_rgb = tuple(round(median(pixel[c] for pixel in opaque)) for c in range(3))
        wood = material("bin_color", body_rgb)
    else:
        color = (136, 89, 58) if tall else (148, 96, 65)
        grain = Image.new("RGBA", (24, 24))
        grain.putdata(
            [
                tuple(
                    max(0, min(255, c + round(4 * sin(i % 24 * 0.51 + i // 24 * 0.13))))
                    for c in color
                )
                + (255,)
                for i in range(576)
            ]
        )
        wood = store(images, "melos_walnut_grain", grain)
    dark = material("dark", (57, 45, 34))
    trims = [
        material("jacket", rgb)
        for rgb in (
            (153, 108, 76),
            (103, 130, 139),
            (171, 152, 123),
            (126, 88, 69),
            (64, 76, 76),
            (194, 177, 151),
            (124, 128, 91),
        )
    ]
    protected = {dark, wood}
    if crate:
        x0, x1, y0, y1 = -0.356, 0.359, -0.322, 0.322
        top = 0.344
        mesh.box(x0 + 0.006, x1 - 0.005, y0 + 0.006, y1 - 0.005, 0, 0.071, dark)
        for x in (x0, x1 - 0.043):
            mesh.box(x, x + 0.043, y0, y1, 0.012, top, wood)
        for y in (y0, y1 - 0.043):
            mesh.box(x0 + 0.029, x1 - 0.026, y, y + 0.043, 0.016, top + 0.003, wood)
        for i in range(11):
            x = -0.285 + i * 0.053
            height = (0.376, 0.432, 0.414, 0.465)[i % 4]
            mesh.box(
                x,
                x + 0.036,
                -0.256,
                0.240,
                0.064,
                0.064 + height,
                trims[i % len(trims)],
            )
        description = (
            "Open record crate with separate printed jackets seated on its floor."
        )
        mesh = mesh.transformed(ROTATION[facing])
    else:
        top = 2.040 if tall else 1.137
        bottom = 0.058
        x0, x1, y0, y1 = -0.420, 1.420, -0.381, 0.303
        mesh.box(x0 + 0.003, x1 - 0.004, y0, y0 + 0.052, 0, top, wood)
        for x in (x0, x1 - 0.048):
            mesh.box(x, x + 0.048, y0 + 0.018, y1, 0, top - 0.012, wood)
        for z in (
            (bottom, 0.549, 0.971, 1.451, top - 0.048)
            if tall
            else (bottom, 0.553, top - 0.052)
        ):
            mesh.box(x0 + 0.034, x1 - 0.035, y0 + 0.033, y1 + 0.010, z, z + 0.047, wood)
        mesh.box(0.469, 0.527, y0 + 0.039, y1 - 0.009, 0, top - 0.030, wood)
        for low, high in (
            ((0.105, 0.532), (0.600, 0.943))
            if tall
            else ((0.104, 0.541), (0.603, 1.065))
        ):
            for n in range(24):
                x = x0 + 0.063 + n * 0.073
                if 0.407 < x < 0.528:
                    continue
                thick = 0.047 + 0.008 * (n % 3)
                mesh.box(
                    x,
                    x + thick,
                    -0.288,
                    0.263,
                    low - 0.005,
                    high - 0.007 * (n % 4),
                    trims[(n + round(low * 2)) % len(trims)],
                )
        if tall:
            grille = material("grille", (50, 48, 42))
            chassis = material("receiver", (117, 114, 95))
            screen = material("screen", (53, 118, 120))
            protected.update((grille, chassis, screen))
            for z in (1.065, 1.258, 1.472):
                mesh.box(0.012, 0.947, -0.332, 0.247, z, z + 0.136, chassis)
                mesh.box(0.074, 0.881, 0.244, 0.270, z + 0.038, z + 0.109, grille)
                mesh.box(0.112, 0.355, 0.266, 0.280, z + 0.053, z + 0.091, screen)
                for x in (0.585, 0.662, 0.744, 0.826):
                    mesh.segment(
                        (x, 0.267, z + 0.073), (x, 0.283, z + 0.073), 0.022, chassis, 7
                    )
            for x in (-0.235, 0.958):
                mesh.box(x - 0.134, x + 0.137, -0.328, 0.278, 1.493, 1.953, dark)
                for z, r in ((1.719, 0.102), (1.871, 0.062)):
                    mesh.segment((x, 0.271, z), (x, 0.303, z), r, wood, 12)
                    mesh.segment((x, 0.299, z), (x, 0.309, z), r * 0.71, dark, 10)
            for x in (-0.218, 1.141):
                mesh.box(x - 0.097, x + 0.098, -0.279, -0.041, 1.012, 1.384, trims[1])
        description = (
            "Two-cell walnut record cabinet with fitted shelves, stacked jackets and supported stereo components."
            if tall
            else "Two-cell warm wood record shelves with actual shelf openings and individual jackets."
        )
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        if facing == "E":
            mesh = mesh.transformed(-90, dy=1)
        grid = ((0, 0), (0, 1)) if facing == "E" else ((0, 0), (1, 0))
        mesh = partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=grid))
    raw = Image.new("RGBA", (128, 256), (*paint, 255))
    raw.alpha_composite(image, (values[4], values[5]))
    print_key = store(images, "melos_vinyl_cover", raw)
    mesh = project_front(mesh, print_key, protected)
    return mesh, description
