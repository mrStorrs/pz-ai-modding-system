"""Four individually seated garden castings on Grapeseed's nailed display pallet."""

import numpy as np
from PIL import Image

from model_geometry import Mesh
from source_fit import K, project, source_canvas
from . import bert

# Source positions of the four copies of the standalone casting.
STAMPS = {
    16: ((37, 142), (11, 128), (59, 128), (37, 118)),
    17: ((47, 141), (19, 128), (71, 130), (42, 116)),
    18: ((52, 144), (22, 129), (78, 131), (44, 116)),
    19: ((38, 140), (11, 127), (64, 127), (39, 115)),
}


def red_pigment(key, pixel):
    r, g, b, _ = pixel
    if key in ("hat", "trousers"):
        return r > 1.5 * g and r > 1.35 * b
    if key == "coat":
        return b > 1.25 * r and b > g
    return bert.pigment(key, pixel)


def deck(canvas, name, materials, occupied):
    mesh = Mesh()
    for j in range(4):
        x = -.475 + j * .2375
        key = f"{name}_board{j}"
        mesh.box(x, x + .229, -.475, .475, .082, .190, name + "_edge")
        # Rectify each board independently. A covered texel borrows timber
        # at the same position across the exposed outer board.
        pixels = []
        for y in np.linspace(-.47, .47, 72):
            row = []
            for offset in np.linspace(.004, .225, 20):
                for xx, yy in ((x + offset, y), (.2375 + offset, y),
                               (.2375 + offset, -y), (.31 + offset * .35, y * .65)):
                    u, v = project((xx, yy, .190))
                    rgb = canvas[int(v), int(u), :3]
                    if not occupied[int(v), int(u)] and min(rgb) > 40:
                        break
                else:
                    rgb = canvas[223 + len(row) % 3, 83, :3]
                row.append(rgb)
            pixels.append(row)
        materials[key] = Image.fromarray(np.uint8(pixels)).convert("RGBA")
        top = len(mesh.faces) - 5
        mesh.faces[top] = mesh.faces[top][0], key, [(0, 0), (1, 0), (1, 1), (0, 1)]
    materials[name + "_edge"] = Image.fromarray(np.uint8(canvas[235:239, 70:75, :3])).convert("RGBA")
    for y in (-.402, .402):
        key = name + "_runner"
        mesh.box(-.47, .47, y - .061, y + .061, 0, .083, key)
    materials[key] = Image.fromarray(np.uint8(canvas[244:248, 61:65, :3])).convert("RGBA")
    return mesh


def make(name, values, image, art, materials):
    idx = int(name.rsplit("_", 1)[1])
    mirrored = idx in (16, 19)
    pattern = 9 if mirrored else 8
    reference, original = art[f"location_garden_goods_01_{pattern}"]
    canvas = source_canvas(values, image)
    figure_canvas = source_canvas(reference, original)
    origin = (34, 140) if idx < 18 else ((35 if mirrored else 39), 141)
    if idx >= 18:
        # The foremost red casting is fully visible in both source facings.
        u, v = STAMPS[idx][0]
        dx, dy = u - origin[0], v - origin[1]
        sample = np.roll(canvas, (-dy, -dx), axis=(0, 1))
        figure_canvas[:, :, :3] = sample[:, :, :3]
    figure = bert.cast(name, mirrored, reference, figure_canvas, materials,
                       stock=True, pigment_test=red_pigment if idx >= 18 else bert.pigment)
    silhouette = figure_canvas[:, :, 3] >= 145
    occupied = np.zeros_like(silhouette)
    for u, v in STAMPS[idx]:
        occupied |= np.roll(silhouette, (v - origin[1], u - origin[0]), axis=(0, 1))
    mesh = deck(canvas, name, materials, occupied)
    for u, v in STAMPS[idx]:
        side = (u - origin[0]) / 128
        depth = (v - origin[1] + K * .190) / 64
        mesh.add(figure.transformed(dx=depth + side, dy=depth - side, dz=.190))
    return mesh, "Four weathered garden gnomes on a nailed four-board display pallet"
