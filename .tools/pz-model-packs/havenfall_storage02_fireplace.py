"""Three source-specific HavenFall fireplace and corner-shelf models."""

from hashlib import sha256

from PIL import Image

from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces


PREFIX = "hf_bookcase07_fireplace"
NAMES = {
    "HavenFall-Storage-02_120",
    "HavenFall-Storage-02_121",
    "HavenFall-Storage-02_124",
}
OWNER = "HavenFall"
HEIGHT = 2.4495
AUDITED = {
    "HavenFall-Storage-02_120": (
        (445, 793, 64, 225, 2, 0, 128, 256),
        "088b283aa7904237622b09fa88f246e7791d1f841b9351b82615188e79ee69fa",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "CustomName": "Fireplace",
            "Facing": "E",
            "GroupName": "ESHF_bookcase07",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Screws",
            "PickUpWeight": "50",
            "ScrapSize": "Large",
            "collideW": "",
            "container": "fireplace",
        },
    ),
    "HavenFall-Storage-02_121": (
        (901, 419, 64, 223, 60, 0, 128, 256),
        "205b81035db543c2fc947b6402019c63dd1b2610e35834be0758c2735a170ab6",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "CustomName": "Fireplace",
            "Facing": "S",
            "GroupName": "ESHF_bookcase07",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Screws",
            "PickUpWeight": "50",
            "ScrapSize": "Large",
            "collideN": "",
            "container": "fireplace",
        },
    ),
    "HavenFall-Storage-02_124": (
        (0, 0, 127, 256, 0, 0, 128, 256),
        "0841d045f4857ebe18b08516ddc1b1d7170d4b414af329a67bb4b91919e0c1b7",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "CustomName": "Fireplace",
            "Facing": "W",
            "GroupName": "ESHF_bookcase07",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Screws",
            "PickUpWeight": "50",
            "ScrapSize": "Large",
            "collideN": "",
            "container": "shelves",
        },
    ),
}


def _box(mesh, bounds, material):
    if not hasattr(mesh, "boxes"):
        mesh.boxes = []
    mesh.boxes.append((tuple(bounds), material))


def _voxel_union(mesh, carve=None, extra_coordinates=()):
    boxes = mesh.boxes
    axes = [set(), set(), set()]
    for bounds, material in boxes:
        for axis in range(3):
            axes[axis].add(round(bounds[axis * 2], 7))
            axes[axis].add(round(bounds[axis * 2 + 1], 7))
    for axis, values in enumerate(extra_coordinates):
        axes[axis].update(round(value, 7) for value in values)
    coords = [sorted(values) for values in axes]
    centers = [[(a + b) * 0.5 for a, b in zip(values, values[1:])] for values in coords]
    occupied = {}
    for ix, x in enumerate(centers[0]):
        for iy, y in enumerate(centers[1]):
            for iz, z in enumerate(centers[2]):
                material = None
                for bounds, candidate in boxes:
                    if (
                        bounds[0] - 1e-9 <= x <= bounds[1] + 1e-9
                        and bounds[2] - 1e-9 <= y <= bounds[3] + 1e-9
                        and bounds[4] - 1e-9 <= z <= bounds[5] + 1e-9
                    ):
                        material = candidate
                if material is not None and not (carve and carve(x, y, z, material)):
                    occupied[(ix, iy, iz)] = material

    tiles = {}
    for (ix, iy, iz), material in occupied.items():
        neighbors = (
            (0, ix, -1, (ix - 1, iy, iz), (iy, iz)),
            (0, ix + 1, 1, (ix + 1, iy, iz), (iy, iz)),
            (1, iy, -1, (ix, iy - 1, iz), (ix, iz)),
            (1, iy + 1, 1, (ix, iy + 1, iz), (ix, iz)),
            (2, iz, -1, (ix, iy, iz - 1), (ix, iy)),
            (2, iz + 1, 1, (ix, iy, iz + 1), (ix, iy)),
        )
        for axis, plane, sign, neighbor, tile in neighbors:
            if neighbor not in occupied:
                tiles.setdefault((axis, plane, sign, material), set()).add(tile)

    for (axis, plane, sign, material), remaining in tiles.items():
        a_axis, b_axis = ((1, 2), (0, 2), (0, 1))[axis]
        while remaining:
            a0, b0 = min(remaining)
            a1 = a0 + 1
            while (a1, b0) in remaining:
                a1 += 1
            b1 = b0 + 1
            while all((a, b1) in remaining for a in range(a0, a1)):
                b1 += 1
            remaining.difference_update(
                (a, b) for a in range(a0, a1) for b in range(b0, b1)
            )
            p = [0, 0, 0]
            q = [0, 0, 0]
            p[axis] = q[axis] = coords[axis][plane]
            p[a_axis], q[a_axis] = coords[a_axis][a0], coords[a_axis][a1]
            p[b_axis], q[b_axis] = coords[b_axis][b0], coords[b_axis][b1]
            x0, y0, z0 = p
            x1, y1, z1 = q
            if axis == 0 and sign < 0:
                points = [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]
            elif axis == 0:
                points = [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)]
            elif axis == 1 and sign < 0:
                points = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
            elif axis == 1:
                points = [(x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)]
            elif sign < 0:
                points = [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)]
            else:
                points = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
            mesh.face(points, material, ((0, 0), (1, 0), (1, 1), (0, 1)))
    _conform_mesh(mesh)
    del mesh.boxes


def _conform_mesh(mesh):
    if not mesh.faces:
        return
    line_coordinates = {}
    for points, material, uv in mesh.faces:
        for point in points:
            for axis in range(3):
                fixed = tuple(round(point[i], 7) for i in range(3) if i != axis)
                line_coordinates.setdefault((axis, fixed), set()).add(
                    round(point[axis], 7)
                )

    result = []
    for points, material, uv in mesh.faces:
        outline, outline_uv = [], []
        for index, start in enumerate(points):
            end = points[(index + 1) % len(points)]
            uv_start, uv_end = uv[index], uv[(index + 1) % len(points)]
            axis = next((a for a in range(3) if abs(start[a] - end[a]) > 1e-8), None)
            candidates = []
            if axis is not None:
                fixed = tuple(round(start[i], 7) for i in range(3) if i != axis)
                coords_on_line = line_coordinates[(axis, fixed)]
                lo, hi = sorted((start[axis], end[axis]))
                candidates = sorted(
                    (
                        value
                        for value in coords_on_line
                        if lo + 1e-8 < value < hi - 1e-8
                    ),
                    reverse=end[axis] < start[axis],
                )
            outline.append(start)
            outline_uv.append(uv_start)
            for value in candidates:
                t = (value - start[axis]) / (end[axis] - start[axis])
                point = list(start)
                point[axis] = value
                outline.append(tuple(point))
                outline_uv.append(
                    tuple(uv_start[j] + t * (uv_end[j] - uv_start[j]) for j in range(2))
                )
        center = tuple(sum(p[i] for p in outline) / len(outline) for i in range(3))
        center_uv = tuple(
            sum(pair[i] for pair in outline_uv) / len(outline_uv) for i in range(2)
        )
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            result.append(
                (
                    [center, outline[i], outline[j]],
                    material,
                    [center_uv, outline_uv[i], outline_uv[j]],
                )
            )
    mesh.faces = result


def _sample(image, values, box, key, images):
    if key in images:
        return
    x0, y0, x1, y1 = box
    crop = image.convert("RGBA").crop(
        (x0 - values[4], y0 - values[5], x1 - values[4], y1 - values[5])
    )
    if crop.getchannel("A").getextrema() != (255, 255):
        raise ValueError(f"Finish crop is not opaque for {key}")
    texture = Image.new("RGBA", (crop.width * 2, crop.height * 2))
    for ox in (0, crop.width):
        for oy in (0, crop.height):
            texture.paste(crop, (ox, oy))
    images[key] = texture


def _fireplace_bookcase(keys):
    mesh = Mesh()
    wood, trim, dark = keys["wood"], keys["trim"], keys["dark"]
    x0, x1 = -0.359, 0.414
    y0, y1 = -0.5, -0.32
    side = 0.035
    back = 0.023

    _box(mesh, (x0 + 0.004, x1 - 0.004, y0, y0 + back, 0, HEIGHT), wood)
    _box(mesh, (x0, x0 + side, y0 + 0.003, y1, 0, HEIGHT), wood)
    _box(mesh, (x1 - side, x1, y0 + 0.003, y1, 0, HEIGHT), wood)
    _box(mesh, (x0 + 0.003, x1 - 0.003, y0 + 0.003, y1, HEIGHT - 0.035, HEIGHT), trim)
    _box(
        mesh,
        (x0 + side - 0.003, x1 - side + 0.003, y0 + 0.003, y1 + 0.002, 1.40, 1.435),
        trim,
    )
    for level in (1.75, 2.10):
        _box(
            mesh,
            (
                x0 + side - 0.003,
                x1 - side + 0.003,
                y0 + 0.003,
                y1 + 0.002,
                level,
                level + 0.035,
            ),
            trim,
        )

    front = y1 + 0.008
    _box(mesh, (x0, x1, y1 - 0.005, y1 + 0.021, 0, 0.066), trim)
    _box(mesh, (x0 + 0.018, x1 - 0.018, y1 - 0.025, y1 + 0.030, 0.053, 1.35), trim)
    center = (x0 + x1) / 2
    radius, opening_bottom, jamb = 0.21, 0.15, 0.66
    arch_top = jamb + radius
    _box(
        mesh,
        (
            center - radius,
            center + radius,
            y0 + back,
            front - 0.055,
            opening_bottom,
            arch_top,
        ),
        dark,
    )
    _box(
        mesh,
        (
            center - radius,
            center + radius,
            front - 0.09,
            front - 0.045,
            opening_bottom - 0.03,
            opening_bottom,
        ),
        trim,
    )

    # The source shows a shallow bed of dark ash and clinker, without flames.
    for i, (offset, size) in enumerate(
        (
            (-0.13, 0.035),
            (-0.075, 0.028),
            (-0.012, 0.040),
            (0.061, 0.031),
            (0.132, 0.026),
        )
    ):
        z = opening_bottom - 0.001
        _box(
            mesh,
            (
                center + offset - size / 2,
                center + offset + size / 2,
                front - 0.068,
                front - 0.047,
                z,
                z + size * 0.38,
            ),
            dark,
        )

    def arch_cut(x, y, z, material):
        if y < front - 0.055 or z < opening_bottom or z >= jamb + radius:
            return False
        dx = abs(x - center)
        return (
            dx < radius
            and z < jamb + (radius * radius - dx * dx) ** 0.5
            and material != dark
        )

    arch_x = [center - radius + 2 * radius * i / 16 for i in range(17)]
    arch_z = [jamb + (radius * radius - (x - center) ** 2) ** 0.5 for x in arch_x]
    _voxel_union(
        mesh,
        arch_cut,
        ([*arch_x], [front - 0.055], [opening_bottom, jamb, arch_top, *arch_z]),
    )
    return mesh


def _corner_shelves(keywood, keyedge):
    mesh = Mesh()
    board = 0.034
    # Only the two wall-side returns are solid; the central L remains open.
    _box(mesh, (-0.5, 0.5, -0.5, -0.476, 0.0, HEIGHT), keywood)
    _box(mesh, (-0.5, -0.476, -0.476, 0.5, 0.0, HEIGHT), keywood)

    levels = (0.0, 0.35, 0.70, 1.05, 1.40, 1.75, 2.10, 2.415)
    for level in levels:
        top = min(level + board, HEIGHT)
        _box(mesh, (-0.5, 0.5, -0.5, -0.25, level, top), keyedge)
        _box(mesh, (-0.5, -0.25, -0.25, 0.5, level, top), keyedge)

    # Front rails stand at the observed ends, mid-bays and inside corner.
    for x in (-0.486, -0.004, 0.486):
        _box(mesh, (x - 0.014, x + 0.014, -0.276, -0.244, 0.0, HEIGHT), keyedge)
    for y in (-0.486, -0.004, 0.486):
        _box(mesh, (-0.276, -0.244, y - 0.014, y + 0.014, 0.0, HEIGHT), keyedge)
    _voxel_union(mesh)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected_values, digest, expected = AUDITED[name]
    properties = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if properties != expected:
        raise ValueError(
            f"Audited HavenFall fireplace or corner shelf properties changed: {name}"
        )
    if not source_art or name not in source_art:
        raise ValueError(f"Exact HavenFall artwork is required: {name}")
    for record, crop in ((values, image), source_art[name]):
        if (
            tuple(record) != expected_values
            or crop.mode != "RGBA"
            or crop.size != expected_values[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall fireplace artwork changed: {name}")
    facing = props["Facing"]
    suffix = name.rsplit("_", 1)[1]
    keys = {key: f"{PREFIX}_{suffix}_{key}" for key in ("wood", "trim", "dark")}
    if suffix == "120":
        crops = {
            "wood": (38, 29, 46, 37),
            "trim": (38, 29, 46, 37),
            "dark": (22, 155, 38, 171),
        }
    elif suffix == "121":
        crops = {
            "wood": (80, 27, 88, 35),
            "trim": (80, 27, 88, 35),
            "dark": (88, 155, 104, 171),
        }
    else:
        crops = {
            "wood": (36, 20, 44, 28),
            "trim": (36, 20, 44, 28),
            "dark": (14, 115, 30, 123),
        }
    for key, box in crops.items():
        _sample(image, values, box, keys[key], images)

    if name.endswith("_124"):
        mesh = _corner_shelves(keys["wood"], keys["trim"])
        description = (
            "L-shaped open corner shelving with a continuous bent rear carcass, "
            "two divided bays per arm, seven open shelf rows and grounded end supports."
        )
    else:
        mesh = _fireplace_bookcase(keys)
        if facing == "E":
            mesh = mesh.transformed(270, dy=0.1094)
        else:
            mesh = mesh.transformed(dx=0.0234)
        description = (
            "Wall-backed fireplace hutch with three open wooden display bays, "
            "a physically recessed arched firebox, carved surround and ash bed."
        )
    canvas = Image.new("RGBA", expected_values[-2:])
    canvas.alpha_composite(image, expected_values[4:6])
    finish_source_surfaces(mesh, canvas, images, PREFIX + "_" + suffix + "_")
    return mesh, description
