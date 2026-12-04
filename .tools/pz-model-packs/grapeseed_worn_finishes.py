"""Native isometric material samples for the utility fixtures."""

import math

import numpy as np
from PIL import Image


def patch(image, corners, size):
    """Unskew a trimmed tile surface and retain its native pixel clusters."""
    a, b, c = np.array(corners)
    w, h = size
    v, u = np.mgrid[:h, :w]
    xy = a + (b - a) * ((u[..., None] + 0.5) / w) + (c - a) * ((v[..., None] + 0.5) / h)
    coords = np.rint(xy).astype(int)
    x = coords[..., 0].clip(0, image.width - 1)
    y = coords[..., 1].clip(0, image.height - 1)
    pixels = np.asarray(image)[y, x]
    valid = pixels[:, :, 3] >= 200
    if not valid.any():
        raise ValueError(f"Empty material sample at {corners}")
    # Extend the nearest opaque texel where an irregular worn edge meets transparency.
    ys, xs = np.where(valid)
    for j, i in zip(*np.where(~valid)):
        k = np.argmin((ys - j) ** 2 + (xs - i) ** 2)
        pixels[j, i] = pixels[ys[k], xs[k]]
    pixels[:, :, 3] = 255
    return Image.fromarray(pixels)


# Coordinates are top-left, top-right and bottom-left in the trimmed source.
SAMPLES = {
    "pedestal enamel": (38, ((3, 12), (9, 15), (3, 63)), (8, 45)),
    "pedestal rim": (38, ((2, 62), (10, 66), (2, 66)), (10, 6)),
    "pedestal lid": (38, ((2, 5), (10, 1), (10, 9)), (10, 10)),
    "transformer paint": (59, ((12, 28), (51, 47), (12, 66)), (34, 38)),
    "transformer edges": (56, ((12, 40), (20, 44), (12, 49)), (14, 24)),
    "meter lip": (56, ((12, 37), (20, 41), (12, 38)), (12, 3)),
    "transformer lid": (56, ((12, 25), (57, 3), (45, 41)), (46, 33)),
    "cabinet seams": (58, ((77, 48), (111, 31), (77, 77)), (16, 20)),
    "utility concrete": (56, ((12, 76), (46, 93), (12, 82)), (30, 6)),
    "hydrant ochre": (4, ((15, 46), (29, 46), (15, 54)), (16, 16)),
    "hydrant teal": (3, ((14, 12), (29, 12), (14, 29)), (15, 18)),
    "bonnet brass": (4, ((14, 12), (29, 12), (14, 29)), (15, 18)),
    "hydrant bolt": (4, ((19, 4), (24, 4), (19, 8)), (6, 5)),
    "hydrant outlet lip": (4, ((17, 35), (19, 34), (17, 39)), (8, 8)),
    "hydrant flange": (4, ((11, 57), (31, 57), (11, 62)), (18, 6)),
    "air conditioner case": (61, ((1, 17), (3, 18), (1, 47)), (18, 24)),
    "air conditioner lid": (61, ((3, 15), (30, 2), (20, 24)), (30, 20)),
    "AC grille": (61, ((20, 28), (22, 27), (20, 52)), (15, 18)),
    "stair timber": (32, ((22, 43), (82, 13), (22, 55)), (48, 12)),
    "stair nosing": (32, ((5, 34), (69, 2), (20, 41)), (55, 14)),
    "lower tread": (32, ((24, 59), (85, 29), (37, 65)), (55, 14)),
    "restaurant red": (56, ((22, 49), (27, 51), (22, 86)), (7, 32)),
    "arrow gold": (56, ((6, 14), (30, 26), (6, 24)), (28, 12)),
    "reflective arrow border": (56, ((7, 10), (25, 19), (7, 11)), (18, 3)),
    "menu case": (40, ((66, 47), (89, 35), (66, 89)), (24, 35)),
    "menu lid": (40, ((4, 14), (29, 2), (62, 42)), (36, 22)),
    "menu bezel": (40, ((3, 18), (58, 45), (3, 20)), (32, 3)),
}


def surface_uv(points, axis):
    a, b = ((1, 2), (0, 2), (0, 1))[axis]
    p = np.asarray(points)
    lo = p.min(axis=0)
    spans = np.maximum(p.max(axis=0) - lo, 1e-9)
    return [((v[a] - lo[a]) / spans[a], 1 - (v[b] - lo[b]) / spans[b]) for v in p]


def apply(mesh, name, images, source_art):
    prefix, number = name.rsplit("_", 1)
    n = int(number)
    faces = []
    for points, role, uv in mesh.faces:
        if role in ("print", "darkmetal", "metal"):
            faces.append((points, role, uv))
            continue
        p = np.asarray(points)
        normal = np.cross(p[1] - p[0], p[2] - p[0])
        axis = int(np.argmax(abs(normal)))
        z = p[:, 2].mean()
        key = role
        if role.startswith("bollard"):
            lid = axis == 2
            key = role + (" cap" if lid else " shaft")
            sample = (
                n,
                ((7, 4), (16, 4), (7, 7)) if lid else ((6, 9), (17, 9), (6, 82)),
                (12, 6) if lid else (14, 64),
            )
        else:
            if role.startswith("bonnet"):
                key = "hydrant teal" if n == 3 else "bonnet brass"
            elif role == "hydrant ochre" and z < 0.069:
                key = "hydrant flange"
            elif role == "hydrant ochre" and z > 0.52:
                key = "bonnet brass"
            elif role.startswith("pedestal") and axis == 2 and z > 0.79:
                key = "pedestal lid"
            elif role == "transformer edges" and axis == 2 and z > 0.98:
                key = "transformer lid"
            elif role == "transformer edges" and axis == 2:
                key = "meter lip"
            elif role == "air conditioner case" and axis == 2 and z > 0.42:
                key = "air conditioner lid"
            elif role == "stair nosing" and axis == 2 and z < 0.20:
                key = "lower tread"
            elif role == "menu case" and axis == 2:
                key = "menu lid"
            sample = SAMPLES[key]
        donor, corners, size = sample
        if key not in images:
            images[key] = patch(source_art[f"{prefix}_{donor}"][1], corners, size)
        uv = surface_uv(points, axis)
        if key == "air conditioner lid":
            uv = [(u, 1 - v) for u, v in uv]
        elif role.startswith("bollard") and axis != 2:
            # A continuous mirrored wrap carries base grime around the whole post.
            uv = [
                (
                    math.acos(max(-1, min(1, x / math.hypot(x, y)))) / math.pi,
                    1 - z / 0.98,
                )
                for x, y, z in points
            ]
        elif prefix == "misc_street_details_01" and n in (3, 4) and axis != 2:
            if key in ("hydrant teal", "bonnet brass"):
                low, high = 0.522, 0.697
            elif key == "hydrant flange":
                low, high = 0, 0.069
            elif key == "hydrant ochre":
                low, high = 0.065, 0.524
            else:
                low, high = p[:, 2].min(), p[:, 2].max()
            uv = [
                (
                    math.acos(max(-1, min(1, x / max(1e-9, math.hypot(x, y)))))
                    / math.pi,
                    min(1, max(0, (high - z) / max(1e-9, high - low))),
                )
                for x, y, z in points
            ]
        faces.append((points, key, uv))
    mesh.faces = faces
