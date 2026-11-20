"""Physical source-matched four-cell scrap barricade and concrete end obstacles."""

import math
import random

from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition


NAMES = {f"shisan_wasteland_{i}" for i in range(40, 48)}
S_NAMES = tuple(f"shisan_wasteland_{i}" for i in range(40, 44))
E_NAMES = tuple(f"shisan_wasteland_{i}" for i in range(44, 48))
S_CELLS = [(i, 0) for i in range(4)]
E_CELLS = [(0, i) for i in range(4)]
P = "wasteland_discard_obstacle3_"

WOOD_REGIONS = {
    "shisan_wasteland_41": [(31, 0, 65, 70)],
    "shisan_wasteland_42": [(0, 0, 66, 100)],
    "shisan_wasteland_43": [(0, 0, 76, 90)],
    "shisan_wasteland_44": [(25, 0, 127, 104)],
    "shisan_wasteland_45": [(0, 0, 64, 100)],
    "shisan_wasteland_46": [(0, 0, 61, 100)],
}
METAL_REGIONS = {
    "shisan_wasteland_41": [(0, 45, 65, 114)],
    "shisan_wasteland_42": [(0, 74, 66, 140)],
    "shisan_wasteland_43": [(0, 52, 70, 136)],
    "shisan_wasteland_44": [(48, 74, 127, 146)],
    "shisan_wasteland_45": [(0, 78, 64, 146)],
    "shisan_wasteland_46": [(0, 56, 61, 112)],
}
STONE_REGIONS = {
    "shisan_wasteland_40": [(0, 0, 29, 67)],
    "shisan_wasteland_41": [(0, 0, 30, 68)],
    "shisan_wasteland_43": [(61, 70, 121, 136)],
    "shisan_wasteland_44": [(0, 70, 65, 146)],
    "shisan_wasteland_47": [(0, 0, 45, 75)],
}


def _pixels(source_art, regions, predicate):
    result = []
    for name, boxes in regions.items():
        if name not in source_art:
            continue
        image = source_art[name][1].convert("RGBA")
        for x0, y0, x1, y1 in boxes:
            for y in range(max(0, y0), min(image.height, y1)):
                for x in range(max(0, x0), min(image.width, x1)):
                    r, g, b, a = image.getpixel((x, y))
                    if a >= 112 and predicate(r, g, b):
                        result.append((r, g, b))
    return result


def _field(images, key, source_pixels, fallback, seed, size=(32, 32), cells=(8, 8)):
    if key in images:
        return key
    if not source_pixels:
        raise ValueError("No original pixels support material " + key)
    rng = random.Random(seed)
    out = Image.new("RGBA", size)
    cw, ch = cells
    for cy in range(ch):
        for cx in range(cw):
            if source_pixels:
                color = source_pixels[rng.randrange(len(source_pixels))]
            else:
                color = fallback
            noise = rng.randrange(-5, 6)
            color = tuple(max(0, min(255, c + noise)) for c in color)
            x0, x1 = round(cx * size[0] / cw), round((cx + 1) * size[0] / cw)
            y0, y1 = round(cy * size[1] / ch), round((cy + 1) * size[1] / ch)
            for y in range(y0, y1):
                for x in range(x0, x1):
                    out.putpixel((x, y), color + (255,))
    images[key] = out
    return key


def _materials(images, source_art):
    wood = _pixels(
        source_art,
        WOOD_REGIONS,
        lambda r, g, b: r > 55 and r > g + 7 and g > b + 5 and r - b > 25,
    )
    rustwood = _pixels(
        source_art,
        METAL_REGIONS,
        lambda r, g, b: r > 38 and r > g + 8 and r > b + 10 and r < 160,
    )
    darkmetal = _pixels(
        source_art,
        METAL_REGIONS,
        lambda r, g, b: max(r, g, b) < 78,
    )
    concrete = _pixels(
        source_art,
        STONE_REGIONS,
        lambda r, g, b: max(r, g, b) - min(r, g, b) < 38 and 58 < (r + g + b) / 3 < 184,
    )
    iron = _pixels(
        source_art,
        METAL_REGIONS,
        lambda r, g, b: r > 25 and g > 18 and b > 12 and r > b * 1.05,
    )
    wood_key = P + "sun_bleached_plank"
    if wood_key not in images:
        rows = [[] for _ in range(64)]
        for name, boxes in WOOD_REGIONS.items():
            if name not in source_art:
                continue
            im = source_art[name][1].convert("RGBA")
            for x0, y0, x1, y1 in boxes:
                span = max(1, y1 - y0 - 1)
                for y in range(max(0, y0), min(im.height, y1)):
                    row = min(63, round((y - y0) * 63 / span))
                    for x in range(max(0, x0), min(im.width, x1)):
                        r, g, b, a = im.getpixel((x, y))
                        if (
                            a >= 112
                            and r > 55
                            and r > g + 7
                            and g > b + 5
                            and r - b > 25
                        ):
                            rows[row].append((r, g, b))
        rng = random.Random(6011)
        fallback = wood or [(137, 103, 68)]
        palette = [c for row in rows for c in row] or fallback
        avg = tuple(sum(c[i] for c in palette) / len(palette) for i in range(3))
        columns = [rng.uniform(-6, 6) for _ in range(32)]
        field = Image.new("RGBA", (32, 64))
        for y in range(64):
            shade = 3 * math.sin(y * math.tau / 31) + rng.uniform(-1, 1)
            for x in range(32):
                sample = palette[rng.randrange(len(palette))]
                color = tuple(
                    max(
                        0,
                        min(
                            255,
                            round(
                                avg[i] * 0.82 + sample[i] * 0.18 + columns[x] + shade
                            ),
                        ),
                    )
                    for i in range(3)
                )
                field.putpixel((x, y), color + (255,))
        images[wood_key] = field
    return {
        "wood": wood_key,
        "wood_dark": _field(
            images,
            P + "weathered_edges",
            rustwood + wood,
            (91, 61, 42),
            6012,
            cells=(8, 12),
        ),
        "rust": _field(
            images,
            P + "oxide_painted_steel",
            rustwood,
            (88, 48, 31),
            6013,
            cells=(8, 8),
        ),
        "metal": _field(
            images,
            P + "sooted_iron",
            darkmetal + iron,
            (46, 43, 38),
            6014,
            cells=(8, 8),
        ),
        "concrete": _field(
            images, P + "rough_concrete", concrete, (117, 116, 108), 6015, cells=(8, 8)
        ),
        "concrete_dark": _field(
            images,
            P + "concrete_shadow",
            concrete + darkmetal,
            (79, 78, 72),
            6016,
            cells=(8, 8),
        ),
        "cavity": _field(
            images,
            P + "rusted_core",
            rustwood + darkmetal,
            (61, 33, 23),
            6017,
            cells=(4, 4),
        ),
    }


def _box(mesh, bounds, material, directional=False):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, material)
    if not directional:
        return
    for i in range(start, len(mesh.faces)):
        points, mat, _ = mesh.faces[i]
        ranges = [
            max(p[j] for p in points) - min(p[j] for p in points) for j in range(3)
        ]
        if ranges[2] > max(ranges[0], ranges[1]) * 1.5:
            axes = [0, 2]
        else:
            axes = sorted(range(3), key=lambda j: ranges[j], reverse=True)[:2]
        a0, a1 = min(p[axes[0]] for p in points), max(p[axes[0]] for p in points)
        b0, b1 = min(p[axes[1]] for p in points), max(p[axes[1]] for p in points)
        uv = [
            (
                0.5 if a1 == a0 else (p[axes[0]] - a0) / (a1 - a0),
                0.5 if b1 == b0 else (p[axes[1]] - b0) / (b1 - b0),
            )
            for p in points
        ]
        mesh.faces[i] = (points, mat, uv)


def _tilt_x(mesh, angle, pivot_y, pivot_z):
    c, s = math.cos(angle), math.sin(angle)
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        turned = []
        for x, y, z in points:
            dy, dz = y - pivot_y, z - pivot_z
            turned.append((x, pivot_y + dy * c + dz * s, pivot_z - dy * s + dz * c))
        out.face(turned, material, uv, mesh.face_normals.get(index))
    return out


def _rod(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides=sides)


def _tapered_rod(mesh, a, b, r0, r1, material, sides=8):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in axis))
    if length <= 1e-8:
        raise ValueError("zero length tapered obstacle member")
    w = tuple(v / length for v in axis)
    ref = (1, 0, 0) if abs(w[0]) < 0.85 else (0, 1, 0)
    u = (
        w[1] * ref[2] - w[2] * ref[1],
        w[2] * ref[0] - w[0] * ref[2],
        w[0] * ref[1] - w[1] * ref[0],
    )
    ul = math.sqrt(sum(v * v for v in u))
    u = tuple(v / ul for v in u)
    v = (
        w[1] * u[2] - w[2] * u[1],
        w[2] * u[0] - w[0] * u[2],
        w[0] * u[1] - w[1] * u[0],
    )
    rings = []
    for center, radius in ((a, r0), (b, r1)):
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[1], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], material)


def _hollow_concrete_post(mesh, x, y, material, cavity):
    n = 12
    z0, z1, r0, r1, ri = 0.0, 0.88, 0.17, 0.125, 0.052
    bottom = [
        (x + r0 * math.cos(i * math.tau / n), y + r0 * math.sin(i * math.tau / n), z0)
        for i in range(n)
    ]
    top = [
        (x + r1 * math.cos(i * math.tau / n), y + r1 * math.sin(i * math.tau / n), z1)
        for i in range(n)
    ]
    inner_top = [
        (x + ri * math.cos(i * math.tau / n), y + ri * math.sin(i * math.tau / n), z1)
        for i in range(n)
    ]
    inner_floor = [
        (
            x + ri * math.cos(i * math.tau / n),
            y + ri * math.sin(i * math.tau / n),
            z0 + 0.11,
        )
        for i in range(n)
    ]
    mesh.face(bottom[::-1], material)
    for i in range(n):
        j = (i + 1) % n
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)
        mesh.face([top[i], top[j], inner_top[j], inner_top[i]], material)
        mesh.face(
            [inner_top[i], inner_top[j], inner_floor[j], inner_floor[i]], material
        )
    mesh.face(inner_floor, cavity)


def _concrete_caltrop(mesh, cx, cy, mat, dark):
    core = Mesh()
    _hollow_concrete_post(core, cx, cy, mat, dark)
    # Four tapering concrete arms are buried into the central upright core.
    parts = {"core": core}
    for label, (dx, dy) in (
        ("+x", (1, 0)),
        ("-x", (-1, 0)),
        ("+y", (0, 1)),
        ("-y", (0, -1)),
    ):
        arm = Mesh()
        start = (cx + dx * 0.09, cy + dy * 0.09, 0.30)
        end = (cx + dx * 0.46, cy + dy * 0.46, 0.0)
        _tapered_rod(arm, start, end, 0.135, 0.072, mat, sides=8)
        parts[label] = arm
    return parts


def _pallet(mesh, cx, ybase, zbase, width, height, lean_deg, wood, dark):
    local = Mesh()
    thickness = 0.055
    count, gap = 7, 0.047
    plank_w = (width - (count - 1) * gap) / count
    for i in range(count):
        x0 = cx - width / 2 + i * (plank_w + gap)
        tone = wood if i % 3 else dark
        _box(
            local,
            (
                x0,
                x0 + plank_w,
                ybase - thickness / 2,
                ybase + thickness / 2,
                zbase,
                zbase + height,
            ),
            tone,
            directional=True,
        )
    rail_h, rail_depth = 0.085, 0.055
    for z in (zbase + 0.13, zbase + height * 0.49, zbase + height - 0.13):
        _box(
            local,
            (
                cx - width / 2 - 0.025,
                cx + width / 2 + 0.025,
                ybase + 0.022,
                ybase + 0.022 + rail_depth,
                z - rail_h / 2,
                z + rail_h / 2,
            ),
            dark,
            directional=True,
        )
    leaned = _tilt_x(local, math.radians(lean_deg), ybase, zbase)
    mesh.add(leaned)


def _close_partition_caps(mesh):
    edges = {}
    for points, material, uv in mesh.faces:
        for i, point in enumerate(points):
            other = points[(i + 1) % len(points)]
            a = tuple(round(v, 7) for v in point)
            b = tuple(round(v, 7) for v in other)
            key = tuple(sorted((a, b)))
            edges.setdefault(key, []).append((a, b, material))
    boundary = [edge[0] for edge in edges.values() if len(edge) == 1]
    adjacent = {}
    for a, b, _ in boundary:
        adjacent.setdefault(a, []).append(b)
        adjacent.setdefault(b, []).append(a)
    unused = {key for key, occurrences in edges.items() if len(occurrences) == 1}
    while unused:
        first = next(iter(unused))
        loop = [first[0], first[1]]
        unused.remove(first)
        previous = loop[0]
        while loop[-1] != loop[0]:
            candidates = [
                v
                for v in adjacent[loop[-1]]
                if v != previous and tuple(sorted((loop[-1], v))) in unused
            ]
            if len(candidates) != 1:
                raise ValueError(
                    "Partition cut did not produce simple closed boundary loops"
                )
            nxt = candidates[0]
            unused.remove(tuple(sorted((loop[-1], nxt))))
            previous = loop[-1]
            loop.append(nxt)
        loop.pop()
        if len(loop) < 3:
            raise ValueError("Partition cap has fewer than three boundary vertices")
        points = [tuple(float(v) for v in p) for p in loop]
        spans = [
            max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)
        ]
        if min(spans) > 1e-5:
            raise ValueError("Partition boundary is not planar on a cell cut")
        cut_axis = spans.index(min(spans))
        cut_coord = sum(p[cut_axis] for p in points) / len(points)
        normal = [0.0, 0.0, 0.0]
        normal[cut_axis] = 1.0 if cut_coord >= 0 else -1.0
        polygon_normal = [0.0, 0.0, 0.0]
        for i, point in enumerate(points):
            other = points[(i + 1) % len(points)]
            polygon_normal[0] += (point[1] - other[1]) * (point[2] + other[2])
            polygon_normal[1] += (point[2] - other[2]) * (point[0] + other[0])
            polygon_normal[2] += (point[0] - other[0]) * (point[1] + other[1])
        if sum(polygon_normal[i] * normal[i] for i in range(3)) < 0:
            points.reverse()
        axes = [i for i in range(3) if spans[i] > 1e-5]
        a0, a1 = min(p[axes[0]] for p in points), max(p[axes[0]] for p in points)
        b0, b1 = min(p[axes[1]] for p in points), max(p[axes[1]] for p in points)
        uv = [
            (
                0.5 if a1 == a0 else (p[axes[0]] - a0) / (a1 - a0),
                0.5 if b1 == b0 else (p[axes[1]] - b0) / (b1 - b0),
            )
            for p in points
        ]
        material = edges[first][0][2]
        mesh.face(points, material, uv)


def _whole(images, source_art):
    mats = _materials(images, source_art)
    m = Mesh()
    source_edge_panel = Mesh()

    # End obstacles are returned separately for the source's non-Voronoi end cuts.
    obstacles = (
        _concrete_caltrop(Mesh(), 0.0, 0.0, mats["concrete"], mats["cavity"]),
        _concrete_caltrop(Mesh(), 3.0, 0.0, mats["concrete"], mats["cavity"]),
    )

    # Weathered low frame and seat spanning the four authored tile centers.
    _box(
        source_edge_panel,
        (0.40, 1.00, -0.235, 0.235, 0.49, 0.59),
        mats["rust"],
        directional=True,
    )
    for x0, x1 in ((1.14, 1.80), (1.94, 2.48)):
        _box(m, (x0, x1, -0.235, 0.235, 0.49, 0.59), mats["rust"], directional=True)
    for y in (-0.205, 0.205):
        _rod(m, (0.54, y, 0.479), (2.48, y, 0.479), 0.034, mats["metal"], 8)
        _rod(m, (0.47, y * 1.10, 0.22), (2.49, y * 1.10, 0.22), 0.04, mats["metal"], 8)
    support_x = (0.56, 1.20, 1.84, 2.40)
    for x in support_x:
        target = source_edge_panel if x < 0.7 else m
        for side in (-1, 1):
            foot = (x + side * 0.18, side * 0.26, 0.035)
            shoulder = (x, side * 0.205, 0.485)
            _rod(target, foot, shoulder, 0.022, mats["rust"], 8)
            _box(
                target,
                (
                    foot[0] - 0.065,
                    foot[0] + 0.065,
                    foot[1] - 0.04,
                    foot[1] + 0.04,
                    0.0,
                    0.045,
                ),
                mats["metal"],
            )
        _rod(
            target,
            (x - 0.155, -0.24, 0.13),
            (x + 0.155, 0.24, 0.13),
            0.035,
            mats["metal"],
            8,
        )

    # Three salvage pallets have distinct, gapped boards and rear cross slats.
    pallet_specs = (
        (0.68, 0.16, 24, 0.46, 0.76, 0.54),
        (1.43, 0.19, 16, 0.58, 0.84, 0.52),
        (2.18, 0.17, 11, 0.60, 0.76, 0.48),
    )
    for pallet_index, (cx, ybase, lean, width, height, zbase) in enumerate(
        pallet_specs
    ):
        target = source_edge_panel if pallet_index == 0 else m
        _pallet(
            target,
            cx,
            ybase,
            zbase,
            width,
            height,
            lean,
            mats["wood"],
            mats["wood_dark"],
        )
        # Rear kickers meet each pallet's low cross-slat and the seat frame.
        top_y = ybase + height * math.sin(math.radians(lean))
        for dx in (-0.32, 0.32):
            _rod(
                target,
                (cx + dx * 0.68, ybase + 0.02, zbase - 0.024),
                (cx + dx * 0.57, top_y - 0.062, zbase + height * 0.81),
                0.017,
                mats["rust"],
                7,
            )

    # Loose broken plank across the left frame; it rests on the seat rather than floating.
    loose = Mesh()
    _box(
        loose,
        (-0.40, 0.40, -0.070, 0.070, -0.035, 0.035),
        mats["wood_dark"],
        directional=True,
    )
    source_edge_panel.add(loose.transformed(18, dx=0.68, dy=-0.08, dz=0.595))

    # Three bent iron stakes and crosspieces remain visible between pallet boards.
    for index, (x, lean) in enumerate(((0.72, -0.10), (1.54, 0.12), (2.30, -0.08))):
        target = source_edge_panel if index == 0 else m
        _rod(
            target,
            (x - 0.10, -0.02, 0.507),
            (x + lean, -0.05, 1.34),
            0.019,
            mats["rust"],
            7,
        )
        _rod(
            target,
            (x + lean, -0.05, 1.08),
            (x + lean - 0.16, -0.02, 1.20),
            0.014,
            mats["metal"],
            7,
        )
    return m, obstacles, source_edge_panel


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Obstacle3 requires all eight original sections and facings")
    facing = props["Facing"]
    if facing not in ("S", "E"):
        raise ValueError("Unexpected Obstacle3 facing: " + facing)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh, obstacles, source_edge_panel = _whole(images, source_art)
    cells = S_CELLS if facing == "S" else E_CELLS
    if facing == "E":
        mesh = mesh.transformed(270, dy=3.0)
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    mesh = partition(mesh, dict(props, _GridCells=cells))
    if facing == "S":
        obstacle_cells = {
            0: ((0, "-x"),),
            1: tuple((0, part) for part in ("core", "+x", "+y", "-y")),
            3: tuple((1, part) for part in ("core", "+x", "-x", "+y", "-y")),
        }
        section = gx
        edge_panel_cells = {1}
    else:
        obstacle_cells = {
            3: tuple((0, part) for part in ("core", "+x", "-x", "+y", "-y")),
            1: tuple((1, part) for part in ("core", "-x", "+y", "-y")),
            0: ((1, "+x"),),
        }
        section = gy
        edge_panel_cells = {3}
    if section in edge_panel_cells:
        panel = source_edge_panel
        if facing == "E":
            panel = panel.transformed(270, dy=3.0)
        mesh.add(panel.transformed(dx=-gx, dy=-gy))
    for obstacle_index, part_name in obstacle_cells.get(section, ()):
        part = obstacles[obstacle_index][part_name]
        if facing == "E":
            part = part.transformed(270, dy=3.0)
        mesh.add(part.transformed(dx=-gx, dy=-gy))
    return (
        mesh,
        "Four-cell salvage barricade with two hollow-topped concrete star obstacles, a grounded rusted iron bench frame, three gapped leaning pallets, rear kickers, bent iron stakes, and one loose supported plank",
    )
