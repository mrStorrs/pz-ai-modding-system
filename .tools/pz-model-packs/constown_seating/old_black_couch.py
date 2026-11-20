"""Source-shaped, two-cell worn charcoal loveseat for PineVille."""

import math
import random
import statistics
from collections import deque

from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition


PREFIX = "constown_old_black_couch_"
NAMES = {f"pineville_tiles_02_{i}" for i in range(24, 32)}
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
GRID = {
    24: ("S", (0, 0)),
    25: ("S", (1, 0)),
    26: ("E", (0, 1)),
    27: ("E", (0, 0)),
    28: ("W", (0, 1)),
    29: ("W", (0, 0)),
    30: ("N", (0, 0)),
    31: ("N", (1, 0)),
}
SOURCE_NAMES = {
    view: tuple(f"pineville_tiles_02_{i}" for i in ids)
    for view, ids in {
        "S": (24, 25),
        "E": (27, 26),
        "W": (29, 28),
        "N": (30, 31),
    }.items()
}


def unit(v):
    length = math.sqrt(sum(x * x for x in v))
    return tuple(x / length for x in v) if length else (0.0, 0.0, 1.0)


def rounded_box(mesh, bounds, radius, material, steps=4):
    """Tessellate one welded, closed rounded box with a shared edge lattice."""
    x0, x1, y0, y1, z0, z1 = bounds
    center = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    half = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    r = min(radius, *(h * 0.48 for h in half))
    template = Mesh()
    template.box(*bounds, material)

    def point(p):
        q = tuple(p[i] - center[i] for i in range(3))
        core = tuple(max(-half[i] + r, min(half[i] - r, q[i])) for i in range(3))
        n = unit(tuple(q[i] - core[i] for i in range(3)))
        return tuple(center[i] + core[i] + r * n[i] for i in range(3))

    for face, _, _ in template.faces:
        a, b, c, d = face
        rows = []
        for j in range(steps + 1):
            v = j / steps
            row = []
            for i in range(steps + 1):
                u = i / steps
                row.append(
                    point(
                        tuple(
                            (1 - v) * ((1 - u) * a[k] + u * b[k])
                            + v * ((1 - u) * d[k] + u * c[k])
                            for k in range(3)
                        )
                    )
                )
            rows.append(row)
        for j in range(steps):
            for i in range(steps):
                quad = (rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])
                mesh.face(quad, material)


def _source_fields(source_art, images):
    fields = {}
    swatches = []
    pale_samples = []
    for view, names in SOURCE_NAMES.items():
        canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        for name in names:
            values, image = source_art[name]
            grid = GRID[int(name.rsplit("_", 1)[1])][1]
            x = 128 + 64 * (grid[0] - grid[1]) + values[4]
            y = 32 * (grid[0] + grid[1]) + values[5]
            canvas.alpha_composite(image.convert("RGBA"), (x, y))
        source_pixels = canvas.load()
        occupied = Image.new("L", canvas.size)
        mask_pixels = occupied.load()
        for y in range(canvas.height):
            for x in range(canvas.width):
                r, g, b, a = source_pixels[x, y]
                brown = a >= 160 and r > 18 and r >= g * 1.025 and g >= b * 0.98
                pale_mark = (
                    a >= 160 and min(r, g, b) > 125 and max(r, g, b) - min(r, g, b) < 75
                )
                mask_pixels[x, y] = 255 if brown or pale_mark else 0
        bbox = occupied.getbbox()
        if bbox is None:
            raise ValueError(f"No source pixels for {view}")
        x0, y0, x1, y1 = bbox
        x0, y0 = max(0, x0 - 5), max(0, y0 - 5)
        x1, y1 = min(canvas.width, x1 + 5), min(canvas.height, y1 + 5)
        crop = canvas.crop((x0, y0, x1, y1))
        raw = list(crop.getdata())
        w, h = crop.size
        opaque = [
            i
            for i, p in enumerate(raw)
            if p[3] >= 160
            and (
                (p[0] > 18 and p[0] >= p[1] * 1.025 and p[1] >= p[2] * 0.98)
                or (min(p[:3]) > 125 and max(p[:3]) - min(p[:3]) < 75)
            )
        ]
        if not opaque:
            raise ValueError(f"No opaque upholstery pixels for {view}")
        # Nearest source-covered paint fills the UV field; opacity belongs to the
        # modeled upholstery shell, never to the source alpha silhouette.
        pixels = raw[:]
        queue = deque(opaque)
        seen = set(opaque)
        for i in opaque:
            p = raw[i]
            pixels[i] = (p[0], p[1], p[2], 255)
        while queue:
            i = queue.popleft()
            x, y = i % w, i // w
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                j = ny * w + nx
                if 0 <= nx < w and 0 <= ny < h and j not in seen:
                    seen.add(j)
                    pixels[j] = pixels[i]
                    queue.append(j)
        field = Image.new("RGBA", crop.size)
        field.putdata(pixels)
        fields[view] = (field, x0 - 128, y0)
        swatches.extend(
            p[:3]
            for p in raw
            if p[3] >= 220
            and 24 <= p[0] <= 125
            and p[0] >= p[1] * 1.04
            and p[1] >= p[2] * 1.04
        )
        pale_samples.extend(
            p[:3]
            for p in raw
            if p[3] >= 220 and min(p[:3]) > 125 and max(p[:3]) - min(p[:3]) < 75
        )
    if not swatches:
        raise ValueError("No source-sampled upholstery colors")
    base = tuple(statistics.median(p[i] for p in swatches) for i in range(3))
    rng = random.Random(24031)
    texture = Image.new("RGBA", (32, 32))
    texture.putdata(
        [
            tuple(
                max(
                    0,
                    min(
                        255,
                        round(
                            base[i] * 1.20
                            + (rng.choice(swatches)[i] - base[i]) * 0.30
                            + rng.randrange(-3, 4)
                        ),
                    ),
                )
                for i in range(3)
            )
            + (255,)
            for _ in range(32 * 32)
        ]
    )
    images[PREFIX + "upholstery"] = texture
    base_texture = Image.new("RGBA", texture.size)
    base_texture.putdata(
        [tuple(round(c * 1.0) for c in p[:3]) + (255,) for p in texture.getdata()]
    )
    images[PREFIX + "lower_frame"] = base_texture
    patch_color = (
        tuple(round(statistics.median(p[i] for p in pale_samples)) for i in range(3))
        if pale_samples
        else (174, 157, 139)
    )
    images[PREFIX + "pale_patch"] = Image.new("RGBA", (8, 8), patch_color + (255,))
    for view, (field, x0, y0) in fields.items():
        field.info["source_rect"] = (x0, y0, field.width, field.height)
        images[PREFIX + "surface_" + view] = field
    return fields


def _rounded_whole(images, view):
    mesh = Mesh()
    # Canonical south-facing footprint: one continuous upholstered carcass,
    # paired seat/back cushions, two rounded arms, and four grounded feet.
    fabric = PREFIX + "upholstery"
    lower_frame = PREFIX + "lower_frame"
    foot = PREFIX + "dark_foot"

    def add_round(bounds, radius, key, divisions=5):
        temporary = Mesh()
        rounded_box(temporary, bounds, radius, key, divisions)
        x0, x1, y0, y1, z0, z1 = bounds
        for points, _material, _ in temporary.faces:
            a, b, c = points[:3]
            ab = tuple(b[i] - a[i] for i in range(3))
            ac = tuple(c[i] - a[i] for i in range(3))
            n = unit(
                (
                    ab[1] * ac[2] - ab[2] * ac[1],
                    ab[2] * ac[0] - ab[0] * ac[2],
                    ab[0] * ac[1] - ab[1] * ac[0],
                )
            )
            axis = max(range(3), key=lambda i: abs(n[i]))
            uvs = []
            for x, y, z in points:
                if axis == 2:
                    u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0)
                elif axis == 1:
                    u, v = (x - x0) / (x1 - x0), (z - z0) / (z1 - z0)
                else:
                    u, v = (y - y0) / (y1 - y0), (z - z0) / (z1 - z0)
                uvs.append((max(0, min(1, u)), max(0, min(1, v))))
            mesh.face(points, _material, uvs)

    # Upholstered lower frame and edge band.
    add_round((0.13, 1.87, 0.08, 0.92, 0.29, 0.40), 0.025, lower_frame, 3)
    # Individual seat pads with softly crowned, visibly rounded profiles.
    add_round((0.20, 0.995, 0.08, 0.90, 0.34, 0.62), 0.032, fabric, 4)
    add_round((1.005, 1.80, 0.08, 0.90, 0.34, 0.62), 0.032, fabric, 4)
    # The source shows a continuous, lightly seamed back cushion.
    add_round((0.18, 1.82, 0.05, 0.24, 0.50, 1.06), 0.030, fabric, 4)
    # Padded arm blocks connect into both the base and the seat/back shells.
    add_round((0.12, 0.28, 0.12, 0.88, 0.30, 1.08), 0.030, fabric, 4)
    add_round((1.72, 1.88, 0.12, 0.88, 0.30, 1.08), 0.030, fabric, 4)
    # Small dark square feet meet the floor and overlap the upholstered base.
    for x in (0.30, 1.62):
        for y in (0.22, 0.65):
            mesh.box(x, x + 0.075, y, y + 0.075, 0, 0.34, foot)
    return mesh.smooth({fabric})


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or not all(
        n in source_art for ids in SOURCE_NAMES.values() for n in ids
    ):
        raise ValueError("Exact eight source facings are required for finish recovery")
    if PREFIX + "upholstery" not in images:
        _source_fields(source_art, images)
        images[PREFIX + "dark_foot"] = Image.new("RGBA", (8, 8), (25, 24, 24, 255))
    view, (gx, gy) = GRID[int(name.rsplit("_", 1)[1])]
    mesh = _rounded_whole(images, view)
    mesh.faces = [
        (
            [(1 + (x - 1) * 0.95, 0.5 + (y - 0.5) * 0.95, z) for x, y, z in points],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    # Rotate the one canonical physical couch into its source facing, then
    # partition surfaces at the exact metadata cell centers. Shared seams are
    # assigned by mesh_clip's deterministic lower-index ownership rule.
    mesh = mesh.transformed(degrees=ANGLES[view])
    extents = {"S": (0.0, 0.0), "E": (0.0, 2.0), "N": (2.0, 1.0), "W": (1.0, 0.0)}
    dx, dy = extents[view]
    if dx or dy:
        mesh = mesh.transformed(dx=dx, dy=dy)
    (sx, sy, sz, tx, ty, wx, wy), (px, py) = {
        "S": ((1.016, 0.721, 1.0, -0.065, 0.0, -0.0081, -0.04455), (0.5, 0)),
        "E": ((0.828, 0.966, 0.992, -0.131, -0.081, 0.04365, 0.0585), (0, 0.5)),
        "W": ((0.77, 0.967, 1.131, 0.0, 0.0, 0.0441, 0.02205), (0, 0.5)),
        "N": ((0.958, 0.82, 1.115, -0.081, 0.0, 0.0594, -0.03375), (0.5, 0)),
    }[view]
    mesh.faces = [
        (
            [
                (
                    px + (x - px) * sx + tx + z * wx,
                    py + (y - py) * sy + ty + z * wy,
                    z * sz,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    source_key = PREFIX + "surface_" + view
    source_x, source_y, source_w, source_h = images[source_key].info["source_rect"]
    camera = (0.6123724357, 0.6123724357, 0.5)
    for i, (points, material, _) in enumerate(mesh.faces):
        if material != PREFIX + "upholstery":
            continue
        a, b, c = points[:3]
        ab = tuple(b[k] - a[k] for k in range(3))
        ac = tuple(c[k] - a[k] for k in range(3))
        normal = unit(
            (
                ab[1] * ac[2] - ab[2] * ac[1],
                ab[2] * ac[0] - ab[0] * ac[2],
                ab[0] * ac[1] - ab[1] * ac[0],
            )
        )
        mean_z = sum(p[2] for p in points) / len(points)
        if sum(normal[k] * camera[k] for k in range(3)) <= 0.08 or (
            normal[2] <= 0.45 and mean_z < 0.72
        ):
            continue
        uvs = []
        for x, y, z in points:
            u = (64 + 64 * (x - y) - source_x) / max(1, source_w - 1)
            v = (224 + 32 * (x + y) - 78.383666 * z - source_y) / max(1, source_h - 1)
            uvs.append((max(0, min(1, u)), max(0, min(1, v))))
        mesh.faces[i] = (points, source_key, uvs)
    grid_cells = tuple(GRID[i][1] for i in range(24, 32) if GRID[i][0] == view)
    local_props = dict(props)
    local_props["SpriteGridPos"] = "0,0"
    local_props["_GridCells"] = tuple((x - gx, y - gy) for x, y in grid_cells)
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    mesh = partition(mesh, local_props)
    mesh = mesh.smooth({PREFIX + "upholstery", source_key})
    description = "Two-cell worn black loveseat with rounded paired seat/back pads, upholstered arms, continuous grounded base and four dark feet"
    return mesh, description
