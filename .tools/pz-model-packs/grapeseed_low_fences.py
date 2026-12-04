"""Grapeseed low weathered board fences with raised rails and square posts."""

import numpy as np
from PIL import Image
from grapeseed_privacy_fences import board, oriented
from grapeseed_picket_fences import finish
from model_geometry import Mesh
from source_fit import source_canvas, project

PREFIX = "grapeseed_fences_01_"
NAMES = tuple(PREFIX + str(i) for i in range(16, 22))
FIT = {
    True: (-0.480, -0.003, 0.041, 1.190, 0.014),
    False: (-0.456, -0.024, 0.023, 1.196, 0.0),
}
RAILS = ((0.175, 0.316, 0.036), (0.732, 0.865, 0.030))


def panel(mesh, west, source, plain, name, has_post, materials):
    fit = FIT[west]
    front, _, _, height, lean = fit
    cross, _, depth, cross_height, cross_lean = FIT[not west]
    seam = cross - depth / 2
    along_lean = cross_lean * height / cross_height
    size = 65
    rows = 95

    def projected(cols, levels):
        along = seam + cols / (size - 1) + along_lean * levels / (rows - 1)
        z = levels * height / (rows - 1)
        return project(oriented(front + lean * z / height, along, z, west))

    col, row = np.meshgrid(np.arange(size), np.arange(rows))
    u, v = projected(col, row)
    canv = source_canvas(*source)
    fallback = source_canvas(*plain)
    u = np.rint(u - 0.5).astype(int).clip(0, 127)
    v = np.rint(v - 0.5).astype(int).clip(0, 255)
    field = canv[v, u].copy()
    hidden = (col < 9) if has_post else np.zeros_like(col, dtype=bool)
    use = hidden | (field[:, :, 3] < 160)
    field[use] = fallback[v[use], u[use]]
    for j in range(size):
        found = np.where(field[:, j, 3] >= 150)[0]
        if not len(found):
            other = np.clip(j, 2, size - 3)
            field[:, j] = field[:, other]
            found = np.where(field[:, j, 3] >= 150)[0]
        field[:, j] = field[found[np.abs(np.arange(rows)[:, None] - found).argmin(axis=1)], j]
    # The original rails cast shadows beyond the rails' silhouettes. Fill their
    # entire footprint from clean grain immediately above and below each rail.
    for a, b in ((10, 30), (52, 75)):
        for k in range(a, b + 1):
            weight = (k - a + 1) / (b - a + 2)
            lower = a - 1 - min((k - a) % 12, 11 - (k - a) % 12)
            upper = b + 1 + min((b - k) % 12, 11 - (b - k) % 12)
            field[k, :, :3] = np.rint(
                field[lower, :, :3] * (1 - weight) + field[upper, :, :3] * weight
            )
    key = name + ("-west" if west else "-north")
    materials[key] = Image.fromarray(
        np.clip(field[:, :, :3] * 1.09, 0, 255).astype("uint8")
    ).convert("RGBA")

    def uv(p):
        return (
            np.clip(p[1 if west else 0] - seam - along_lean * p[2] / height, 0, 1),
            np.clip(p[2] / height, 0, 1),
        )

    edges = seam + np.array([0, 0.12, 0.37, 0.62, 0.87, 1.0])
    minimum = seam + (0.050 if has_post else 0)
    for start, end in zip(edges, edges[1:]):
        if end > minimum:
            board(mesh, max(start, minimum), end, west, key, uv, fit, along_lean)
    rails = Mesh()
    for low, high, depth in RAILS:
        rail_front = front + lean * (low + high) / (2 * height)
        bounds = (rail_front - 0.004, rail_front + depth, seam + 0.007, seam + 1.007)
        if not west:
            bounds = (*bounds[2:], *bounds[:2])
        rails.box(*bounds, low, high, "rail")
    finish(rails, key + "-rails", *plain, materials)
    mesh.add(rails)


def make(owner, name, props, values, image, materials, source_art):
    idx = NAMES.index(name)
    mesh = Mesh()
    if idx in (0, 3, 4, 5):
        # The two straight runs have narrow inset posts. Only the corner and terminal are square.
        x0, y0, x1, y1, height = {
            0: (-0.504, -0.490, -0.328, -0.417, 1.259),
            3: (-0.504, -0.470, -0.439, -0.306, 1.271),
            4: (-0.512, -0.496, -0.371, -0.343, 1.265),
            5: (-0.506, -0.490, -0.362, -0.349, 1.271),
        }[idx]
        mesh.box(x0, x1, y0, y1, 0, height, "post")
        finish(mesh, name + "-post", values, image, materials)
    for west, indices, plain in ((True, (2, 3, 4), 2), (False, (0, 1, 4), 1)):
        if idx in indices:
            panel(
                mesh,
                west,
                (values, image),
                source_art[NAMES[plain]],
                name,
                idx in (0, 3, 4),
                materials,
            )
    section = (
        "north run with inset post",
        "north panel",
        "west panel",
        "west run with inset post",
        "joined corner",
        "terminal post",
    )[idx]
    return (
        mesh,
        "Weathered low timber fence "
        + section
        + " with ground staining and vertical wood grain",
    )
