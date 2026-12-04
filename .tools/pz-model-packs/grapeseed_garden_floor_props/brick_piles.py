"""Two-hole clay bricks fitted to the two Grapeseed debris compositions."""

import numpy as np
from PIL import Image

from model_geometry import Mesh

# Hole centers in the original crop locate each brick and its long axis.
PILES = {
    51: (
        ((40, 10), (51, 4), "flat", 0.132),
        ((55, 9), (66, 13), "flat", 0),
        ((28.86, 26.56), (38.86, 21.56), "flat", 0),
        ((7.14, 38.44), (17.14, 32.44), "flat", 0),
        ((43, 38), (48, 31), "flat", 0),
        ((66, 27), (79, 23), "flat", 0),
        ((62, 26), (74, 33), "forward", 0.132),
        ((78, 47), (87, 40), "flat", 0),
        ((24, 50), (32, 48), "half-forward", 0),
        ((45, 57), (59, 60), "forward", 0),
    ),
    52: (
        ((7.07, 32.04), (13.07, 24.04), "away", 0),
        ((27.80, 12.94), (38.80, 9.94), "flat", 0),
        ((40, 4), (51, 10), "flat", 0.132),
        ((34.77, 24.54), (46.77, 21.54), "flat", 0),
        ((59.37, 14.50), (70.37, 10.50), "flat", 0),
        ((72, 7), (82, 12), "flat", 0.132),
        ((80, 25), (91, 31), "flat", 0),
        ((46, 22), (46, 35), "upright", 0),
        ((22, 39), (35, 43), "flat", 0),
        ((64, 40), (77, 37), "half", 0),
    ),
}


def add_brick(mesh, base, along, across, up, half, clay, bore, edge):
    def point(pair, level):
        return tuple(base + pair[0] * along + pair[1] * across + level * up)

    halves = ((-0.5, 0.5),) if half else ((-0.5, 0), (0, 0.5))
    for left, right in halves:
        center = (left + right) / 2
        opening = (right - left) * 0.268
        outer = ((left, -0.5), (right, -0.5), (right, 0.5), (left, 0.5))
        inner = ((center - opening, -0.275), (center + opening, -0.275),
                 (center + opening, 0.275), (center - opening, 0.275))
        rim = [(center + (x - center) * 1.14, y * 1.12) for x, y in inner]
        for j in range(4):
            k = (j + 1) % 4
            cap = (outer[j], outer[k], inner[k], inner[j])
            uv = [(x + 0.5, y + 0.5) for x, y in cap]
            front = (outer[j], outer[k], rim[k], rim[j])
            mesh.face([point(p, 0) for p in front], clay, [(x + 0.5, y + 0.5) for x, y in front])
            mesh.face([point(rim[j], 0), point(rim[k], 0), point(inner[k], -0.08), point(inner[j], -0.08)],
                      clay, [(0, 0), (1, 0), (1, 1), (0, 1)])
            mesh.face([point(p, -1) for p in reversed(cap)], clay, uv[::-1])
            edges = [(inner[k], inner[j], bore, -0.08)]
            if outer[j][0] != 0 or outer[k][0] != 0:
                edges.append((outer[j], outer[k], edge, 0))
            for p, q, material, level in edges:
                mesh.face([point(p, -1), point(q, -1), point(q, level), point(p, level)],
                          material, [(0, 1), (1, 1), (1, 0), (0, 0)])


def brick_pile(name, n, values, image, images, position):
    clay, bore = name + "_clay", name + "_bore"
    # Each patch comes from a solid exposed end of the corresponding pile.
    field = image.crop((70, 50, 80, 57) if n == 51 else (64, 45, 76, 51))
    if field.getchannel("A").getextrema()[0] < 200:
        raise ValueError(f"Brick sample includes background: {name}")
    for key, exposure in ((clay, 1.2), (bore, 0.70)):
        tex = Image.new("RGBA", field.size)
        tex.putdata([(*[min(255, round(c * exposure)) for c in rgb[:3]], 255)
                     for rgb in field.getdata()])
        images[key] = tex

    edge = name + "_worn_edge"
    # Include the pitted lower rim in the wall swatch, keeping the bores separate.
    quad = ((1.5, 42), (1.5, 49), (9, 51.5), (9, 44)) if n == 51 else (
        (15, 44), (15, 51.5), (37, 56), (37, 48))
    wall = image.transform((18, 8), Image.Transform.QUAD, tuple(c for p in quad for c in p))
    if wall.getchannel("A").getextrema()[0] < 200:
        raise ValueError(f"Brick edge sample includes background: {name}")
    images[edge] = wall.convert("RGB").point(lambda c: min(255, round(c * 1.23))).convert("RGBA")
    mesh = Mesh()
    for (u, v), (u2, v2), facing, lift in PILES[n]:
        du, dv = u2 - u, v2 - v
        if facing == "upright":
            along = np.array((0.18, 0.18, -0.967))
            along /= np.linalg.norm(along)
            across = np.array((-1, 1, 0)) / np.sqrt(2)
            up = np.cross(along, across)
        else:
            along = np.array((du / 128 + dv / 64, dv / 64 - du / 128, 0))
            along /= np.linalg.norm(along)
            across = np.array((-along[1], along[0], 0))
            up = np.array((0., 0., 1.))
            if facing in ("forward", "half-forward", "away"):
                if (across[0] + across[1] > 0) != (facing != "away"):
                    across, along = -across, -along
                up, across = across, -up
        half = facing.startswith("half")
        along *= 0.17 if half else 0.34
        across *= 0.166
        up *= 0.132
        height = lift + (abs(along[2]) + abs(across[2])) / 2 + max(0, up[2])
        center = np.array(position(values[4] + (u + u2) / 2, values[5] + (v + v2) / 2, height))
        add_brick(mesh, center, along, across, up, half, clay, bore, edge)
    return mesh
