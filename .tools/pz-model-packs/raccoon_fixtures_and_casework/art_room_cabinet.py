"""Source-fitted two-cell dark wood wardrobe for the Art Room."""

from PIL import Image

from begonia_furniture import orient
from mesh_clip import partition
from model_geometry import Mesh

NAMES = {"shisan_rpd7_42": (0, 0), "shisan_rpd7_43": (1, 0)}
PREFIX = "art_room_cabinet_"


def _solid(images, name, source, fallback):
    key = PREFIX + name
    if key not in images:
        pixels = [
            p[:3]
            for p in source.getdata()
            if p[3] >= 220 and p[0] > p[1] * 1.1 and p[1] > p[2] * 1.04 and p[0] < 110
        ]
        if pixels:
            pixels.sort(key=lambda p: sum(p))
            rgb = pixels[len(pixels) // 2]
        else:
            rgb = fallback
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def _projected_uv(points, gx, gy):
    uv = []
    for x, y, z in points:
        sx = 64 + 64 * ((x - gx) - (y - gy))
        sy = 224 + 32 * ((x - gx) + (y - gy)) - 78.383666 * z
        uv.append((min(127.5, max(0.0, sx)) / 128, min(255.5, max(0.0, sy)) / 256))
    return uv


def _wardrobe(images, name, source_art):
    values, source = source_art[name]
    wood = _solid(images, "dark_wood", source_art["shisan_rpd7_42"][1], (56, 34, 19))
    edge = _solid(images, "edge_wood", source_art["shisan_rpd7_42"][1], (39, 23, 14))
    material = PREFIX + name + "_source_finish"
    if material not in images:
        wood_rgb = images[wood].getpixel((0, 0))[:3]
        canvas = Image.new("RGBA", (128, 256), wood_rgb + (255,))
        canvas.alpha_composite(source, (values[4], values[5]))
        images[material] = canvas

    xmin, xmax = 0.165, 1.255
    ymin, ymax = 0.0925, 0.6725
    body_ymin = ymin + 0.025
    ztop = 1.99
    mesh = Mesh()

    # Closed two-door carcass; source grid cell boundaries split it into exclusive sections.
    mesh.box(
        xmin + 0.025, xmax - 0.025, body_ymin, ymax - 0.025, 0.11, ztop - 0.10, wood
    )
    mesh.box(xmin, xmax, body_ymin - 0.025, ymax, 0.0, 0.135, edge)
    mesh.box(
        xmin - 0.025, xmax + 0.025, ymin - 0.025, ymax + 0.025, ztop - 0.105, ztop, edge
    )
    mesh.box(
        xmin - 0.025,
        xmax + 0.025,
        ymin - 0.025,
        ymax + 0.025,
        ztop - 0.15,
        ztop - 0.108,
        wood,
    )

    # Raised inset door leaves and center stile form the visible twin-panel front.
    seam = 0.71
    for x0, x1 in ((xmin + 0.06, seam - 0.018), (seam + 0.018, xmax - 0.06)):
        mesh.box(x0, x1, ymax - 0.032, ymax + 0.018, 0.16, ztop - 0.19, wood)
        mesh.box(
            x0 + 0.025, x1 - 0.025, ymax + 0.015, ymax + 0.024, 0.20, ztop - 0.23, wood
        )
    mesh.box(
        seam - 0.018, seam + 0.018, ymax - 0.03, ymax + 0.026, 0.13, ztop - 0.13, edge
    )
    mesh.box(xmin + 0.02, xmax - 0.02, ymax - 0.029, ymax + 0.025, 0.45, 0.49, edge)
    mesh.box(
        xmin + 0.02,
        xmax - 0.02,
        ymax - 0.029,
        ymax + 0.025,
        ztop - 0.22,
        ztop - 0.18,
        edge,
    )

    # Small base feet and an actual end panel carry the wardrobe weight to the floor.
    for x in (xmin + 0.08, seam, xmax - 0.08):
        mesh.box(x - 0.045, x + 0.045, ymin + 0.05, ymax - 0.05, 0.0, 0.126, edge)

    gx, gy = NAMES[name]
    local = mesh.transformed(dx=-gx, dy=-gy)
    section = partition(
        local, {"SpriteGridPos": f"{gx},{gy}", "_GridCells": ((0, 0), (1, 0))}
    )
    for index, (points, key, uv) in enumerate(section.faces):
        one, two, three = points[:3]
        a = [second - first for first, second in zip(one, two)]
        b = [second - first for first, second in zip(one, three)]
        outward = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if sum(outward) > 1e-8:
            section.faces[index] = (points, material, _projected_uv(points, 0, 0))
    return section


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Art Room wardrobe requires both audited source sections")
    mesh = _wardrobe(images, name, source_art)
    return orient(
        mesh, props
    ), "Dark two-door Art Room wardrobe split across its original two grid sections"
