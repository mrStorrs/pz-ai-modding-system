"""Ro-MG AC-01 stack sections with source-mapped steel frames and recessed panels."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = tuple(f"robin_furniture04_{i}" for i in range(3))
K = 78.383666
HEIGHT = 64 / K
SIZE = 64
QUADS = {
    "skull": (8.5, 157, 8.5, 221, 62.5, 248.5, 62.5, 184.5),
    "emblem": (63.5, 184.5, 63.5, 248.5, 117.5, 221, 117.5, 157),
    "lid": (8.5, 156, 63, 183.5, 117.5, 156, 63, 129.5),
}


def _materials(name, image, images):
    keys = {
        label: f"estate_ac01_{name}_{label}" for label in (*QUADS, "reverse", "bottom")
    }
    for label, quad in QUADS.items():
        # Each level retains its own weathering within the same packed crop.
        coords = tuple(v - (8 if i % 2 == 0 else 129) for i, v in enumerate(quad))
        raster = image.transform(
            (SIZE, SIZE), Image.Transform.QUAD, coords, Image.Resampling.NEAREST
        )
        images[keys[label]] = raster.convert("RGB").convert("RGBA")
    reverse = images[keys["emblem"]].copy()
    for y in range(7, 56):
        candidates = [
            x
            for x in range(10, 56)
            if max(reverse.getpixel((x, y))[:3]) - min(reverse.getpixel((x, y))[:3])
            < 12
            and max(reverse.getpixel((x, y))[:3]) < 68
        ]
        if not candidates:
            continue
        for x in range(9, 57):
            rgb = reverse.getpixel((x, y))[:3]
            if max(rgb) - min(rgb) < 12 and max(rgb) < 68:
                continue
            # The diagonal stamping repeats across the panel in ten-pixel intervals.
            donor = min(
                candidates,
                key=lambda other: (
                    min((other - x) % 10, (x - other) % 10),
                    abs(other - x),
                ),
            )
            reverse.putpixel((x, y), reverse.getpixel((donor, y)))
    images[keys["reverse"]] = reverse
    images[keys["bottom"]] = reverse.crop((10, 8, 56, 55))
    return keys


def _panel(mesh, corners, normal, material, recess):
    a, b, c, d = corners

    def vertex(u, v, depth):
        return tuple(
            a[i] + u * (b[i] - a[i]) + v * (d[i] - a[i]) - depth * normal[i]
            for i in range(3)
        )

    rings = []
    for inset, depth in ((0, 0), (0.055, 0), (0.063, recess)):
        uv = [
            (inset, inset),
            (1 - inset, inset),
            (1 - inset, 1 - inset),
            (inset, 1 - inset),
        ]
        rings.append(([vertex(u, v, depth) for u, v in uv], uv))
    for (outer, ou), (inner, iu) in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face(
                [outer[i], outer[j], inner[j], inner[i]],
                material,
                [ou[i], ou[j], iu[j], iu[i]],
            )
    mesh.face(rings[-1][0], material, rings[-1][1])


def _lid_ribs(mesh, corners, material):
    a, b, _, d = corners

    def position(u, v, z):
        return (
            a[0] + u * (b[0] - a[0]) + v * (d[0] - a[0]),
            a[1] + u * (b[1] - a[1]) + v * (d[1] - a[1]),
            a[2] - z,
        )

    for y in (7, 55):
        upper = [
            (0.13, y / 64),
            (0.89, y / 64),
            (0.89, (y + 2) / 64),
            (0.13, (y + 2) / 64),
        ]
        lower = [
            (0.115, (y - 1) / 64),
            (0.905, (y - 1) / 64),
            (0.905, (y + 3) / 64),
            (0.115, (y + 3) / 64),
        ]
        up = [position(u, v, 0.002) for u, v in upper]
        down = [position(u, v, 0.012) for u, v in lower]
        mesh.face(up, material, upper)
        mesh.face(down[::-1], material, lower[::-1])
        for i in range(4):
            j = (i + 1) % 4
            mesh.face(
                [up[i], down[i], down[j], up[j]],
                material,
                [upper[i], lower[i], lower[j], upper[j]],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    level = NAMES.index(name)
    if (props.get("GroupName"), props.get("CustomName"), props.get("Surface")) != (
        "Ro-MG AC-01",
        "Crate",
        str(32 * (level + 1)),
    ):
        raise ValueError(f"Crate metadata changed: {name}")
    if (
        not source_art
        or name not in source_art
        or tuple(values[2:]) != (110, 120, 8, 129 - level * 62, 128, 256)
    ):
        raise ValueError(f"Unexpected crate art: {name}")
    keys = _materials(name, image, images)
    x0, x1 = -0.461, 0.399
    y0, y1 = -0.445, 0.415
    z0, z1 = level * HEIGHT, (level + 1) * HEIGHT
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    mesh = Mesh()
    # Rings run outward; the first UV row is the physical top edge of each panel.
    for corners, normal, mat in (
        ((h, g, c, d), (0, 1, 0), "skull"),
        ((g, f, b, c), (1, 0, 0), "emblem"),
        ((f, e, a, b), (0, -1, 0), "reverse"),
        ((e, h, d, a), (-1, 0, 0), "reverse"),
        ((h, e, f, g), (0, 0, 1), "lid"),
    ):
        _panel(mesh, corners, normal, keys[mat], 0.009 if mat == "lid" else 0.018)
    _lid_ribs(mesh, (h, e, f, g), keys["lid"])
    mesh.face([a, d, c, b], keys["bottom"], [(0, 0), (0, 1), (1, 1), (1, 0)])
    return (
        mesh,
        "Stackable framed steel crate with source-painted lid and panels, corrugated reverse faces, and a flat support rim.",
    )
