"""Offline open metal newspaper display rack from all four source facings."""

from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_furniture_2_{i}" for i in (64, 65, 66, 67)}


def material(images, key, rgb):
    key = "raccoon_newspaper_shelf_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def bar(m, a, b, r, key):
    m.segment(a, b, r, key, 4)


def whole(images):
    frame = material(images, "frame", (69, 64, 51))
    wire = material(images, "wire", (112, 106, 87))
    edge = material(images, "edge", (86, 81, 66))
    m = Mesh()
    width = 0.94
    low = 0.05
    high = 1.77

    def yy(z):
        return 0.34 - 0.43 * (z - low) / (high - low)

    # Two separated rails and their cross-ties retain the uprights' visible perforations.
    for x in (-width / 2, width / 2):
        for dx in (-0.012, 0.012):
            bar(m, (x + dx, yy(low), low), (x + dx, yy(high), high), 0.009, frame)
        for i in range(35):
            z = low + (high - low) * i / 34
            bar(m, (x - 0.02, yy(z), z), (x + 0.02, yy(z), z), 0.0065, edge)
        bar(m, (x, -0.35, 0), (x, -0.35, 1.67), 0.011, frame)
        bar(m, (x, -0.35, 0), (x, yy(low), 0), 0.011, frame)
        bar(m, (x, -0.35, 1.67), (x, yy(1.67), 1.67), 0.011, frame)
    bar(m, (-0.47, -0.35, 0), (0.47, -0.35, 0), 0.011, frame)
    bar(m, (-0.47, yy(0.05), 0.01), (0.47, yy(0.05), 0.01), 0.011, frame)
    bar(m, (-0.47, yy(1.66), 1.66), (0.47, yy(1.66), 1.66), 0.011, frame)
    # A shared grid avoids duplicate co-linear wires where pockets overlap.
    for i in range(16):
        x = -0.435 + 0.87 * i / 15
        bar(m, (x, yy(0.20) + 0.03, 0.20), (x, yy(1.38) + 0.03, 1.38), 0.0065, wire)
    for i in range(18):
        z = 0.20 + 1.18 * i / 17
        bar(m, (-0.435, yy(z) + 0.03, z), (0.435, yy(z) + 0.03, z), 0.0065, wire)
    for x in (-0.444, 0.444):
        bar(m, (x, yy(0.20) + 0.03, 0.20), (x, yy(1.38) + 0.03, 1.38), 0.007, edge)
    for bottom, top in ((0.20, 0.64), (0.57, 1.01), (0.94, 1.38)):
        y0 = yy(bottom) + 0.03
        y1 = yy(top) + 0.03
        for i in range(16):
            x = -0.435 + 0.87 * i / 15
            bar(m, (x, y0, bottom), (x, y0 - 0.105, bottom + 0.018), 0.0065, wire)
        for i in range(3):
            y = y0 - 0.105 * i / 2
            z = bottom + 0.018 * i / 2
            bar(m, (-0.435, y, z), (0.435, y, z), 0.0065, wire)
        for x in (-0.444, 0.444):
            bar(m, (x, y0, bottom), (x, y0 - 0.105, bottom + 0.018), 0.007, edge)
            side = -1 if x < 0 else 1
            for z in (bottom, top):
                bar(m, (x, yy(z) + 0.03, z), (side * width / 2, yy(z), z), 0.007, edge)
        bar(m, (-0.444, y1, top), (0.444, y1, top), 0.007, edge)
        bar(
            m,
            (-0.444, y0 - 0.105, bottom + 0.018),
            (0.444, y0 - 0.105, bottom + 0.018),
            0.007,
            edge,
        )
    return m.transformed(dz=0.011)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    turn = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    return (
        whole(images).transformed(turn),
        "Empty inclined dark-metal three-pocket newspaper rack with perforated uprights and open wire grids",
    )
