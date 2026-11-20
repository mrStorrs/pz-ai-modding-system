"""Source-matched geometry for the four HavenFall medicine-cabinet facings."""

import math
import random

from PIL import Image, ImageDraw

from model_geometry import Mesh


PREFIX = "hfmed20_"
NAMES = {f"HavenFall-bathroom-01_{i}" for i in range(20, 24)}


def _sample(image, values, box, fallback):
    x0, y0 = values[4], values[5]
    crop = image.crop((box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0))
    samples = [p[:3] for p in crop.getdata() if p[3] >= 128]
    if not samples:
        return fallback
    return tuple(sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3))


def _material(images, name, rgb, source=None, size=(32, 32)):
    key = PREFIX + name
    if key in images:
        return key
    im = Image.new("RGBA", size, tuple(rgb) + (255,))
    if source is not None:
        crop = source.convert("RGBA").resize(size, Image.Resampling.BILINEAR)
        im.alpha_composite(crop)
    images[key] = im
    return key


def _stone(images, name, sample, vein=()):
    key = PREFIX + name
    if key in images:
        return key
    # Colors come from the opaque marble fields in this exact source family.
    rng = random.Random("HavenFall medicine marble " + name)
    tex = Image.new("RGBA", (48, 48))
    px = tex.load()
    for y in range(48):
        for x in range(48):
            n = rng.randrange(-3, 4)
            px[x, y] = tuple(max(0, min(255, c + n)) for c in sample) + (255,)
    draw = ImageDraw.Draw(tex)
    for points, color, width in vein:
        draw.line(points, fill=tuple(color) + (255,), width=width)
    images[key] = tex
    return key


def _transform(mesh, fn):
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face([fn(p) for p in points], material, uv)
    return out


def _map_point(facing, bounds, p):
    x0, x1, y0, y1, _, _ = bounds
    u, v, z = p
    if facing == "S":
        return x0 + u, y0 + v, z
    if facing == "E":
        return x0 + v, y0 + u, z
    if facing == "W":
        return x1 - v, y0 + u, z
    return x0 + u, y1 - v, z


def _map_mesh(mesh, facing, bounds):
    out = Mesh()
    reverse = facing in ("E", "N")
    for points, material, uv in mesh.faces:
        points = [_map_point(facing, bounds, p) for p in points]
        if reverse:
            points.reverse()
            uv = list(reversed(uv))
        out.face(points, material, uv)
    return out


def _face(mesh, points, material, uv=None):
    mesh.face(points, material, uv)


def _hollow_cabinet(mesh, facing, bounds, mats):
    x0, x1, y0, y1, z0, z1 = bounds
    stone, interior, edge, _, _, cap, back, side = mats
    side_a = side if facing == "E" else stone
    side_b = side if facing in ("S", "W") else stone
    du, dv = x1 - x0, y1 - y0
    if facing in ("E", "W"):
        du, dv = y1 - y0, x1 - x0
    depth, width = dv, du
    bevel, wall = (
        min(0.035, min(width, depth) * 0.08),
        min(0.034, min(width, depth) * 0.075),
    )
    bu0, bu1 = bevel, width - bevel
    bv0, bv1 = bevel, depth - bevel
    ztop = z1 - 0.055
    il, ih = z0 + wall, ztop - wall
    ui0, ui1 = bu0 + wall, bu1 - wall
    vi0, vi1 = bv0 + wall, bv1
    # Closed outer skin; the internal faces and front annulus close the real cavity.
    _face(
        mesh,
        [(bu0, bv0, z0), (bu1, bv0, z0), (bu1, bv0, ztop), (bu0, bv0, ztop)],
        back,
        [(0, 1), (1, 1), (1, 0), (0, 0)],
    )
    _face(
        mesh,
        [(bu0, bv0, z0), (bu0, bv0, ztop), (bu0, bv1, ztop), (bu0, bv1, z0)],
        side_a,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    side_b_uv = (
        [(1, 1), (0, 1), (0, 0), (1, 0)]
        if facing == "N"
        else [(0, 1), (1, 1), (1, 0), (0, 0)]
    )
    _face(
        mesh,
        [(bu1, bv0, z0), (bu1, bv1, z0), (bu1, bv1, ztop), (bu1, bv0, ztop)],
        side_b,
        side_b_uv,
    )
    _face(mesh, [(bu0, bv0, z0), (bu0, bv1, z0), (bu1, bv1, z0), (bu1, bv0, z0)], stone)
    # Cap bevel rises outward from the body, with four corner facets and one top face.
    _face(
        mesh,
        [(bu0, bv0, ztop), (bu1, bv0, ztop), (width - bevel, 0, z1), (bevel, 0, z1)],
        cap,
    )
    _face(
        mesh,
        [
            (bu0, bv1, ztop),
            (bevel, depth, z1),
            (width - bevel, depth, z1),
            (bu1, bv1, ztop),
        ],
        cap,
    )
    _face(
        mesh,
        [(bu0, bv0, ztop), (0, bevel, z1), (0, depth - bevel, z1), (bu0, bv1, ztop)],
        cap,
    )
    _face(
        mesh,
        [
            (bu1, bv0, ztop),
            (bu1, bv1, ztop),
            (width, depth - bevel, z1),
            (width, bevel, z1),
        ],
        cap,
    )
    # Corner transitions fill the four bevel gaps without duplicate coplanar panels.
    _face(mesh, [(bu0, bv0, ztop), (bevel, 0, z1), (0, bevel, z1)], cap)
    _face(mesh, [(bu1, bv0, ztop), (width, bevel, z1), (width - bevel, 0, z1)], cap)
    _face(
        mesh,
        [(bu1, bv1, ztop), (width - bevel, depth, z1), (width, depth - bevel, z1)],
        cap,
    )
    _face(mesh, [(bu0, bv1, ztop), (0, depth - bevel, z1), (bevel, depth, z1)], cap)
    ring = [
        (bevel, 0),
        (width - bevel, 0),
        (width, bevel),
        (width, depth - bevel),
        (width - bevel, depth),
        (bevel, depth),
        (0, depth - bevel),
        (0, bevel),
    ]
    _face(
        mesh,
        [(u, v, z1) for u, v in ring],
        cap,
        [(u / width, v / depth) for u, v in ring],
    )
    # Inner cavity walls terminate at a closed back and a fully measurable front aperture.
    _face(
        mesh, [(ui0, vi0, il), (ui0, vi0, ih), (ui1, vi0, ih), (ui1, vi0, il)], interior
    )
    _face(
        mesh, [(ui0, vi0, il), (ui0, vi1, il), (ui0, vi1, ih), (ui0, vi0, ih)], interior
    )
    _face(
        mesh, [(ui1, vi0, il), (ui1, vi0, ih), (ui1, vi1, ih), (ui1, vi1, il)], interior
    )
    _face(
        mesh, [(ui0, vi0, il), (ui1, vi0, il), (ui1, vi1, il), (ui0, vi1, il)], interior
    )
    _face(
        mesh, [(ui0, vi0, ih), (ui0, vi1, ih), (ui1, vi1, ih), (ui1, vi0, ih)], interior
    )
    # The four front-rim faces connect the outside perimeter to the cavity opening.
    _face(
        mesh, [(bu0, bv1, z0), (bu0, bv1, ztop), (ui0, bv1, ih), (ui0, bv1, il)], stone
    )
    _face(
        mesh, [(ui1, bv1, il), (ui1, bv1, ih), (bu1, bv1, ztop), (bu1, bv1, z0)], stone
    )
    _face(
        mesh,
        [(ui0, bv1, ih), (bu0, bv1, ztop), (bu1, bv1, ztop), (ui1, bv1, ih)],
        stone,
    )
    _face(mesh, [(ui0, bv1, il), (ui1, bv1, il), (bu1, bv1, z0), (bu0, bv1, z0)], stone)
    canonical = Mesh()
    canonical.faces = mesh.faces[:]
    mesh.faces.clear()
    mesh.add(_map_mesh(canonical, facing, bounds))
    opening = (ui0, ui1, vi1, il + 0.008, ih - 0.008)
    return opening


def _textured_door(mesh, bounds, opening, facing, state, materials, images):
    u0, u1, vfront, z0, z1 = opening
    if state == "open":
        z1 += 0.10
    width = (u1 - u0) * (0.72 if state == "open" else 0.96)
    uhinge = u1 - 0.004
    du0 = uhinge - width
    thick = 0.024
    v0 = vfront + (0.035 if state == "open" else -0.001)
    v1 = v0 + thick
    frontmat, edge, hardware = materials
    door = Mesh()
    # Six faces form one closed door leaf; only the outward face uses the fitted mirror field.
    _face(
        door, [(du0, v0, z0), (uhinge, v0, z0), (uhinge, v0, z1), (du0, v0, z1)], edge
    )
    _face(
        door,
        [(du0, v1, z0), (du0, v1, z1), (uhinge, v1, z1), (uhinge, v1, z0)],
        frontmat,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    _face(
        door, [(du0, v0, z0), (du0, v1, z0), (uhinge, v1, z0), (uhinge, v0, z0)], edge
    )
    _face(
        door, [(du0, v0, z1), (uhinge, v0, z1), (uhinge, v1, z1), (du0, v1, z1)], edge
    )
    _face(door, [(du0, v0, z0), (du0, v0, z1), (du0, v1, z1), (du0, v1, z0)], edge)
    _face(
        door,
        [(uhinge, v0, z0), (uhinge, v1, z0), (uhinge, v1, z1), (uhinge, v0, z1)],
        edge,
    )
    if state == "open":
        angle = math.radians(38)

        def swing(p):
            u, v, z = p
            a, b = u - uhinge, v - v0
            return (
                uhinge + a * math.cos(angle) + b * math.sin(angle),
                v0 - a * math.sin(angle) + b * math.cos(angle),
                z,
            )

        door = _transform(door, swing)
    mesh.add(_map_mesh(door, facing, bounds))

    def local_world(u, v, z):
        return _map_point(facing, bounds, (u, v, z))

    # Knob is a small closed sphere that intersects the actual leaf face.
    knob_u = du0 + 0.065 if state == "open" else uhinge - 0.065
    knob_v = v1 + 0.004
    if state == "open":
        a, b = knob_u - uhinge, knob_v - v0
        angle = math.radians(38)
        knob_u, knob_v = (
            uhinge + a * math.cos(angle) + b * math.sin(angle),
            v0 - a * math.sin(angle) + b * math.cos(angle),
        )
    knob_radius = 0.030 if facing in ("W", "N") else 0.021
    mesh.ellipsoid(
        *local_world(knob_u, knob_v, z0 + 0.09),
        knob_radius,
        knob_radius,
        knob_radius,
        hardware,
        sides=10,
        rings=4,
    )
    # Hinge barrels cross the leaf edge and inner stile, so the door is not a floating shell.
    for z in (z0 + 0.12, z1 - 0.12):
        mesh.ellipsoid(
            *local_world(uhinge, vfront + 0.018, z),
            0.028,
            0.032,
            0.032,
            edge,
            sides=8,
            rings=4,
        )
    return mesh


def _fit_bounds(facing, bounds):
    x0, x1, y0, y1, z0, z1 = bounds
    factor = 0.96
    if facing == "S":
        cx = (x0 + x1) / 2
        x0, x1 = cx - (x1 - x0) * factor / 2, cx + (x1 - x0) * factor / 2
        y1 = y0 + (y1 - y0) * factor
    elif facing == "E":
        cy = (y0 + y1) / 2
        y0, y1 = cy - (y1 - y0) * factor / 2, cy + (y1 - y0) * factor / 2
        x1 = x0 + (x1 - x0) * factor
    elif facing == "W":
        cy = (y0 + y1) / 2
        y0, y1 = cy - (y1 - y0) * factor / 2, cy + (y1 - y0) * factor / 2
        x0 = x1 - (x1 - x0) * factor
    else:
        cx = (x0 + x1) / 2
        x0, x1 = cx - (x1 - x0) * factor / 2, cx + (x1 - x0) * factor / 2
        y0 = y1 - (y1 - y0) * factor
    return x0, x1, y0, y1, z0 + 0.02, z1 - 0.02


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    facing = props.get("Facing", "S")
    # Preserve the source camera's measured bounds and anchor; these are the installed
    # box extents until the actual fixture is resolved, not a Surface-derived lift.
    bounds_by_id = {
        20: (-0.2973, 0.4109, -0.4354, -0.0190, 1.4252, 2.1560),
        21: (-0.435521, -0.018879, -0.268772, 0.432172, 1.4252, 2.1560),
        22: (-0.607172, 0.101172, -0.103922, 0.312722, 1.4252, 2.1560),
        23: (-0.127922, 0.288722, -0.556672, 0.151672, 1.4252, 2.1560),
    }
    bounds = _fit_bounds(facing, bounds_by_id[index])
    stone_rgb = _sample(
        image,
        values,
        (
            values[4] + 5,
            values[5] + 25,
            values[4] + values[2] - 5,
            values[5] + values[3] - 5,
        ),
        (190, 195, 198),
    )
    stone_rgb = tuple(max(0, min(248, int(c * 1.32))) for c in stone_rgb)
    stone = _stone(images, f"stone_{index}", stone_rgb)
    vein_color = tuple(max(55, c - 58) for c in stone_rgb)
    crack_paths = {
        20: [
            (36, 2),
            (36, 8),
            (39, 14),
            (37, 20),
            (35, 26),
            (38, 32),
            (34, 38),
            (34, 46),
        ],
        21: [(38, 3), (36, 9), (39, 16), (36, 22), (35, 30), (37, 37), (34, 45)],
        22: [(4, 1), (6, 8), (8, 15), (5, 22), (7, 29), (10, 36), (8, 46)],
        23: [(44, 1), (42, 9), (45, 17), (44, 25), (41, 33), (43, 41), (39, 47)],
    }
    side = _stone(
        images, f"side_{index}", stone_rgb, [(crack_paths[index], vein_color, 2)]
    )
    cap_sample = _sample(
        image,
        values,
        (values[4] + 2, values[5] + 2, values[4] + values[2] - 2, values[5] + 18),
        (220, 226, 232),
    )
    cap_rgb = tuple(min(255, int(c * 1.12)) for c in cap_sample)
    cap_vein = tuple(max(60, c - 38) for c in cap_rgb)
    cap = _stone(
        images,
        f"cap_{index}",
        cap_rgb,
        [([(28, 11), (32, 13), (36, 10), (39, 12), (43, 9)], cap_vein, 2)]
        if index in (22, 23)
        else [],
    )
    interior_rgb = tuple(max(0, c - 28) for c in stone_rgb)
    interior = _material(images, f"interior_{index}", interior_rgb)
    edge = _material(images, f"door_edge_{index}", cap_rgb)
    hardware = _material(images, "dark_knob", (49, 49, 48))
    # Source-sampled mirror blue and pale diagonal reflected light.
    blue_box = (
        (values[4] + 36, values[5] + 40, values[4] + 56, values[5] + 74)
        if index == 21
        else (values[4] + 8, values[5] + 18, values[4] + 43, values[5] + 67)
    )
    blue = _sample(image, values, blue_box, (180, 216, 228))
    blue = tuple(min(250, max(0, int(c * 1.14))) for c in blue)
    door_tex = Image.new("RGBA", (64, 64), tuple(cap_rgb) + (255,))
    draw = ImageDraw.Draw(door_tex)
    draw.rectangle((6, 6, 57, 57), fill=tuple(blue) + (255,))
    if index == 20:
        draw.line((12, 48, 28, 13), fill=(245, 249, 250, 255), width=3)
        draw.line((24, 53, 38, 16), fill=(232, 244, 247, 255), width=2)
    door_key = PREFIX + f"door_{index}"
    images[door_key] = door_tex
    back_texture = Image.new("RGBA", (48, 48), tuple(stone_rgb) + (255,))
    if index == 23:
        back_draw = ImageDraw.Draw(back_texture)
        crack = tuple(max(45, c - 86) for c in stone_rgb) + (255,)
        back_draw.line(
            [(7, 3), (8, 9), (10, 15), (8, 22), (11, 29), (9, 37), (12, 45)],
            fill=crack,
            width=2,
        )
    back_key = PREFIX + f"back_{index}"
    images[back_key] = back_texture
    matset = (stone, interior, edge, door_key, hardware, cap, back_key, side)
    mesh = Mesh()
    opening = _hollow_cabinet(mesh, facing, bounds, matset)
    door_state = "open" if index == 20 else "closed"
    _textured_door(
        mesh, bounds, opening, facing, door_state, (door_key, edge, hardware), images
    )
    wall_planes = {"S": ("y", -0.5), "E": ("x", -0.5), "W": ("x", 0.5), "N": ("y", 0.5)}
    axis, wall = wall_planes[facing]
    x0, x1, y0, y1, _, _ = bounds
    bevel = min(0.035, min(x1 - x0, y1 - y0) * 0.08)
    current = {"S": y0 + bevel, "E": x0 + bevel, "W": x1 - bevel, "N": y1 - bevel}[
        facing
    ]
    # This diagonal translation lies along the source camera ray and preserves every
    # source pixel while moving the actual back shell onto its attachment wall.
    depth_shift = wall - current
    mesh = mesh.transformed(
        dx=depth_shift, dy=depth_shift, dz=depth_shift * (64 / 78.383666)
    )
    # Refine the retained source alpha-center residual while leaving the back exactly
    # on its wall plane; the paired height adjustment preserves the fixed-camera vertical.
    pixel_adjust = {20: (-2.0, 3.0), 21: (-0.5, 0.0), 22: (-3.0, 0.0), 23: (1.5, -1.5)}[
        index
    ]
    dx_pixels, dy_pixels = pixel_adjust
    if facing in ("S", "N"):
        lateral = dx_pixels / 64
        dy = 0.0
        dx = lateral
    else:
        lateral = -dx_pixels / 64
        dx = 0.0
        dy = lateral
    dz = (32 * (dx + dy) - dy_pixels) / 78.383666
    mesh = mesh.transformed(dx=dx, dy=dy, dz=dz)
    return (
        mesh,
        f"HavenFall medicine cabinet {facing} view; {door_state} mirror-front leaf, closed hollow carcass with real aperture and bevelled stone cap",
    )
