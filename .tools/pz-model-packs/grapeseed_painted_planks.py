"""Paint finishes fitted to the second upright of the two ViewpointFences3D fences."""

import numpy as np
from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels

NAMES = ("grapeseed_fences_01_22", "grapeseed_fences_01_23")
FOOT, SHOULDER, CROWN = 0.020, 1.23220, 1.26887
RAIL_EDGES = (0.220, 0.320, 0.980, 1.080)


def plank_texture(image, west):
    rgba = np.asarray(image)
    ys, xs = np.where(rgba[:, :, 3] >= 128)
    # The painted sections stop at the original rails. Unskew their grain
    # before fitting each visible section between the installed host's rails.
    across = -xs if west else xs
    across -= across.min()
    down = np.rint(ys - (across - across.min()) * 0.5).astype(int)
    levels = np.unique(down)
    bands = np.split(levels, np.where(np.diff(levels) > 1)[0] + 1)
    if len(bands) != 3:
        raise ValueError("Expected a plank interrupted by two rails")
    w = across.max() + 1
    strips = []
    for band in bands[::-1]:
        selected = np.isin(down, band)
        rows = band[-1] - down[selected]
        cols = across[selected]
        strip = np.zeros((len(band), w, 3), "uint8")
        strip[rows, cols] = rgba[ys[selected], xs[selected], :3]
        nearest = np.asarray(
            nearest_pixels(list(zip(cols, rows)), w, len(band))
        ).reshape(len(band), w, 2)
        strips.append(strip[nearest[:, :, 1], nearest[:, :, 0]])
    heights = np.linspace(FOOT, CROWN, 100)
    edges = (FOOT, *RAIL_EDGES, CROWN)
    result = np.empty((len(heights), w, 3), "uint8")
    for row, z in enumerate(heights):
        section = min(4, np.searchsorted(edges[1:], z, side="right"))
        t = (z - edges[section]) / (edges[section + 1] - edges[section])
        lower = strips[section // 2]
        if section % 2:
            upper = strips[section // 2 + 1]
            result[row] = np.rint((1 - t) * lower[-1] + t * upper[0])
        else:
            result[row] = lower[round(t * (len(lower) - 1))]
    return Image.fromarray(result).convert("RGBA")


def make(owner, name, props, values, image, materials, source_art):
    west = NAMES.index(name)
    materials[name] = plank_texture(image, west)
    # Both installed host OBJs use the same six-point chamfered picket.
    # The paint is proud of the wood but remains underneath both physical rails.
    mesh = Mesh()
    rings = []

    def ring(z, front, lo=-0.3322, hi=-0.1678):
        section = [(lo, -0.5025), (hi, -0.5025), (hi, front), (lo, front)]
        pts = [
            (fixed, along, z) if west else (along, fixed, z) for along, fixed in section
        ]
        return pts[::-1] if west else pts

    def painted(points):
        uv = [
            ((p[west] + 0.3322) / 0.1644, np.clip((p[2] - FOOT) / (CROWN - FOOT), 0, 1))
            for p in points
        ]
        mesh.face(points, name, uv)

    rings.append(ring(FOOT + 0.001, -0.4755))
    for low, high in zip(RAIL_EDGES[::2], RAIL_EDGES[1::2]):
        # End the surface relief inside the host at each crossrail shoulder.
        rings.extend(
            (
                ring(low - 0.003, -0.4755),
                ring(low, -0.4795),
                ring(high, -0.4795),
                ring(high + 0.003, -0.4755),
            )
        )
    rings.extend(
        (ring(SHOULDER, -0.4755), ring(CROWN + 0.001, -0.4755, -0.29667, -0.20333))
    )
    painted(rings[0][::-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            painted((a[i], a[j], b[j], b[i]))
    painted(rings[-1])
    return mesh, (
        "Mustard" if west else "Sage"
    ) + " painted replacement plank with dirty grain under the host fence's rails"
