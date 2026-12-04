"""Source-projected, finite geometry for the Estate Miku double bed."""

from PIL import Image

from model_geometry import Mesh


NAMES = [f"robin_furniture01_{i}" for i in range(8)]


def _source_fields(images, source_art, facing):
    key = f"miku_bed_source_{facing}"
    pillow = key + "_cotton"
    if key not in images:
        origin = (-64, 0)
        full = Image.new("RGBA", (256, 320), (57, 74, 72, 255))
        first = 0 if facing == "S" else 4
        order = (1, 0, 3, 2) if facing == "S" else (2, 0, 3, 1)
        grids = (
            ((0, 1), (0, 0), (1, 1), (1, 0))
            if facing == "S"
            else ((0, 1), (1, 1), (0, 0), (1, 0))
        )
        for i in order:
            values, crop = source_art[NAMES[first + i]]
            gx, gy = grids[i]
            full.alpha_composite(
                crop,
                (
                    values[4] + 64 * (gx - gy) - origin[0],
                    values[5] + 32 * (gx + gy) - origin[1],
                ),
            )
        images[key] = full
        cotton = Image.new("RGBA", full.size)
        cotton.putdata(
            [
                (r, g, b, 255)
                if min(r, g, b) > 92 and max(r, g, b) - min(r, g, b) < 40
                else (213, 212, 205, 255)
                for r, g, b, _ in full.getdata()
            ]
        )
        images[pillow] = cotton
    return key, pillow


def _finish(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))


def _uv_source(mesh, key, pillow_key, grid):
    camera = (0.6123724357, 0.6123724357, 0.5)
    updated = []
    for points, material, uv in mesh.faces:
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        facing_source = sum(normal[i] * camera[i] for i in range(3)) > 1e-8
        uvs = []
        for x, y, z in points:
            world_x, world_y = x + grid[0], y + grid[1]
            screen_x = 128 + 64 * (world_x - world_y)
            screen_y = 224 + 32 * (world_x + world_y) - 78.383666 * z
            uvs.append(
                (
                    max(0, min(1, (screen_x - 0.5) / 255)),
                    max(0, min(1, (screen_y - 0.5) / 319)),
                )
            )
        if facing_source and material in {
            "miku_bed_fabric",
            "miku_bed_pillow",
        }:
            projected_material = pillow_key if material == "miku_bed_pillow" else key
            updated.append((points, projected_material, uvs))
        else:
            updated.append((points, material, uv))
    mesh.faces = updated


def _bed(images, cx, cy):
    m = Mesh()
    wood = "miku_bed_wood"
    dark = "miku_bed_dark_wood"
    white = "miku_bed_neutral"
    fabric = "miku_bed_fabric"
    pillow = "miku_bed_pillow"
    _finish(images, wood, (44, 40, 39))
    _finish(images, dark, (29, 27, 26))
    _finish(images, white, (223, 222, 219))
    _finish(images, fabric, (83, 84, 82))
    _finish(images, pillow, (213, 212, 205))

    def box(x0, x1, y0, y1, z0, z1, material):
        if cx:
            x0 = max(x0, 0.5)
        else:
            x1 = min(x1, 0.5)
        if cy:
            y0 = max(y0, 0.5)
        else:
            y1 = min(y1, 0.5)
        if x0 < x1 and y0 < y1:
            m.box(x0, x1, y0, y1, z0, z1, material)

    for x in (-0.43, 1.43):
        for y in (-0.43, 1.43):
            box(x - 0.038, x + 0.038, y - 0.038, y + 0.038, 0, 0.43, dark)

    # Deep perimeter frame with two cross slats and a center bearer.
    box(-0.43, 1.43, -0.43, -0.32, 0.32, 0.49, dark)
    box(-0.43, 1.43, 1.32, 1.43, 0.23, 0.411, dark)
    box(-0.43, -0.32, -0.32, 1.32, 0.23, 0.411, dark)
    box(1.32, 1.43, -0.32, 1.32, 0.23, 0.411, dark)
    box(-0.32, 1.32, 0.12, 0.20, 0.26, 0.34, dark)
    box(-0.32, 1.32, 0.78, 0.86, 0.26, 0.34, dark)
    box(0.42, 0.58, -0.30, 1.30, 0.30, 0.44, dark)

    # Mattress shell is finite; the lofted blanket and pillows sit above its top.
    box(-0.40, 1.40, -0.30, 1.30, 0.42, 0.62, white)

    # Open headboard rails and uprights rise behind the pillows.
    box(-0.48, 1.48, -0.50, -0.34, 0.96, 1.03, dark)
    box(-0.45, -0.34, -0.50, -0.31, 0.42, 1.01, dark)
    box(1.34, 1.45, -0.50, -0.31, 0.42, 1.01, dark)

    # A white turned-down duvet at the head and a checker comforter over the foot.
    box(-0.40, 1.40, -0.29, 0.24, 0.42, 0.705, white)
    box(-0.43, 1.43, 0.20, 1.43, 0.411, 0.713, "miku_checker")

    # Two shaped pillows at the head; 4 rings retain a soft rounded cross-section.
    if cy == 0:
        m.ellipsoid(float(cx), -0.08, 0.80, 0.48, 0.27, 0.18, pillow, sides=12, rings=4)
    m.smooth({pillow})
    return m


def _checker_uv(mesh, source, facing):
    # The two source facings carry independently readable lettering.
    for index, (points, material, _) in enumerate(mesh.faces):
        if material != "miku_checker":
            continue
        top = all(z > 0.70 for _, _, z in points)
        if any(all(abs(p[axis] - 0.5) < 1e-8 for p in points) for axis in (0, 1)):
            mesh.faces[index] = (points, "miku_bed_fabric", mesh.faces[index][2])
            continue
        side = all(x < -0.42 for x, _, _ in points) or all(
            x > 1.42 for x, _, _ in points
        )
        uv = []
        for x, y, z in points:
            across = (x + 0.43) / 1.86
            if facing == "E":
                across = 1 - across
            along = (y - 0.20) / 1.23
            if not top and side:
                across = 1
            if not top and not side:
                along = 1
            px = 94 + across * 108 - along * 79
            py = 166 + across * 53.5 + along * 41.3
            if not top:
                py += (0.713 - z) / 0.302 * 22.0
            if facing == "E":
                px = 255 - px
            uv.append((px / 255, py / 319))
        mesh.faces[index] = (points, source, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Miku bed requires the complete audited source art")
    facing = props.get("Facing", "S")
    source_key, pillow_key = _source_fields(images, source_art, facing)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cx, cy = (gx, gy) if facing == "S" else (1 - gy, gx)
    mesh = _bed(images, cx, cy)
    _checker_uv(mesh, source_key, facing)
    scaled = Mesh()
    for points, material, uv in mesh.faces:
        scaled.face(
            [(0.5 + 0.92 * (x - 0.5), 0.5 + 0.92 * (y - 0.5), z) for x, y, z in points],
            material,
            uv,
        )
    mesh = scaled.smooth({"miku_bed_fabric"})
    if facing == "E":
        mesh = mesh.transformed(270, dy=1)
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    _uv_source(mesh, source_key, pillow_key, (gx, gy))

    mesh.smooth({pillow_key, "miku_bed_pillow"})
    return (
        mesh,
        "2x2 Miku double bed with wood frame, two pillows, duvet and checker comforter",
    )
