"""Finite, source-fitted geometry for the Ro-Miku MA-VM02 display machine."""

import hashlib
import json

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_light01_12_"
NAMES = {"robin_furniture_light01_12", "robin_furniture_light01_14"}
K = 78.383666
SOURCE = {
    "robin_furniture_light01_12": {
        "values": [0, 701, 105, 196, 5, 50, 128, 256],
        "facing": "E",
        "hash": "8925ea238515b36155c3914d8fab554ab17a0fa281ab63b35e51e86ce4cbe4f1",
    },
    "robin_furniture_light01_14": {
        "values": [218, 575, 105, 196, 16, 50, 128, 256],
        "facing": "S",
        "hash": "7ebf6b311c12a63cadb36a6f11242935fac19fabac6c0bdfc2ac6ed74a04f1b8",
    },
}

# The source-projected E bounds match the pre-existing measured cuboid envelope.
E_BOUNDS = (-0.4145, 0.1855, -0.4718, 0.4776, 0.0, 1.86)
S_BOUNDS = (-0.4718, 0.4776, -0.4145, 0.1855, 0.0, 1.86)
TRAY_HEIGHTS = (0.455, 0.705, 0.955, 1.205, 1.455)
_BOX_SERIAL = 0


def _digest(values, image):
    return hashlib.sha256(
        json.dumps(list(values[2:])).encode() + image.convert("RGBA").tobytes()
    ).hexdigest()


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _source_uv(point, values):
    u, v = _project(point)
    x = u - values[4]
    y = v - values[5]
    return (
        max(0.0, min(1.0, (x - 0.5) / max(1, values[2] - 1))),
        max(0.0, min(1.0, (y - 0.5) / max(1, values[3] - 1))),
    )


def _source_front_point(name, values, u, v, offset=0.0):
    spec = SOURCE[name]
    u += values[4]
    v += values[5]
    if spec["facing"] == "E":
        x0, x1, _, _, _, _ = E_BOUNDS
        x = x1 + offset
        y = x - (u - 64) / 64
    else:
        _, _, y0, y1, _, _ = S_BOUNDS
        y = y1 + offset
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _source_glass(image, box, key, images, alpha=112):
    pixels = image.crop(box).convert("RGBA")
    samples = [p for p in pixels.getdata() if p[3] >= 128]
    if not samples:
        raise ValueError("source glass region has no opaque pixels")
    rgb = tuple(
        sorted(p[channel] for p in samples)[len(samples) // 2] for channel in range(3)
    )
    glass = Image.new("RGBA", (8, 8), rgb + (alpha,))
    images.setdefault(key, glass)
    return key


def _sample(image, box, key, images, predicate=None):
    pixels = [p[:3] for p in image.crop(box).convert("RGBA").getdata() if p[3] >= 128]
    if predicate is not None:
        pixels = [p for p in pixels if predicate(p)]
    if not pixels:
        pixels = [p[:3] for p in image.convert("RGBA").getdata() if p[3] >= 128]
    from collections import Counter

    rgb = Counter(pixels).most_common(1)[0][0]
    images.setdefault(key, Image.new("RGBA", (8, 8), rgb + (255,)))
    return key


def _box(mesh, bounds, material, images, values, projected=()):
    global _BOX_SERIAL
    x0, x1, y0, y1, z0, z1 = bounds
    overlap = 0.0001 + (_BOX_SERIAL % 31) * 0.00001
    _BOX_SERIAL += 1
    x0, x1 = x0 - overlap, x1 + overlap
    y0, y1 = y0 - overlap, y1 + overlap
    if z0 > 0:
        z0 -= overlap
    z1 += overlap
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = {
        "z-": [a, d, c, b],
        "z+": [e, f, g, h],
        "y-": [a, b, f, e],
        "y+": [d, h, g, c],
        "x-": [a, e, h, d],
        "x+": [b, c, g, f],
    }
    projected = set(projected)
    for side, points in faces.items():
        uv = (
            [_source_uv(point, values) for point in points]
            if side in projected
            else None
        )
        face_material = material
        if isinstance(material, dict):
            face_material = material.get(side, material["default"])
        if "_outer_enamel" in face_material:
            uv=[(0,0),(1,0),(1,1),(0,1)]
        mesh.face(points, face_material, uv)


def _box_screen(
    mesh,
    name,
    values,
    screen_corners,
    normal_interval,
    material,
    images,
    project_front=True,
):
    points = [_source_front_point(name, values, u, v) for u, v in screen_corners]
    if SOURCE[name]["facing"] == "E":
        low, high = normal_interval
        bounds = (
            low,
            high,
            min(p[1] for p in points),
            max(p[1] for p in points),
            min(p[2] for p in points),
            max(p[2] for p in points),
        )
        projected = ("x+",) if project_front else ()
    else:
        low, high = normal_interval
        bounds = (
            min(p[0] for p in points),
            max(p[0] for p in points),
            low,
            high,
            min(p[2] for p in points),
            max(p[2] for p in points),
        )
        projected = ("y+",) if project_front else ()
    _box(mesh, bounds, material, images, values, projected)
    return bounds


def _build(name, values, image, images):
    global _BOX_SERIAL
    _BOX_SERIAL = 0
    facing = SOURCE[name]["facing"]
    mesh = Mesh()
    parts = []

    def add_box(label, bounds, material, projected=()):
        component = Mesh()
        _box(component, bounds, material, images, values, projected)
        mesh.add(component)
        parts.append((label, component))
        return component

    source_key = PREFIX + name + "_source"
    images.setdefault(source_key, image.convert("RGBA"))
    black = _sample(image, (2, 70, 28, 120), PREFIX + name + "_side_black", images)
    casing = _sample(image, (28, 18, 47, 30), PREFIX + name + "_teal_shell", images)
    frame = _sample(
        image,
        (42, 50, 45, 145),
        PREFIX + name + "_teal_frame",
        images,
        lambda p: p[1] > 100 and p[2] > 95 and p[1] > p[0] * 1.8 and p[2] > p[0] * 1.8,
    )
    shelf_surface = _sample(image, (55, 105, 67, 111), PREFIX + name + "_shelf", images)
    gold = _sample(
        image,
        (42, 96, 50, 145),
        PREFIX + name + "_clips",
        images,
        lambda p: p[0] > 90 and p[1] > 60 and p[0] > p[2] * 1.3 and p[1] > p[2] * 1.2,
    )
    interior = _sample(image, (54, 79, 65, 88), PREFIX + name + "_interior", images)
    cavity = _sample(image, (68, 157, 76, 165), PREFIX + name + "_bay", images)
    magenta = _sample(
        image,
        (0, 0, image.width, image.height),
        PREFIX + name + "_magenta_trim",
        images,
        lambda p: p[0] > 100 and p[1] < 60 and p[2] > 80,
    )
    button_colors = [
        _sample(
            image,
            (
                (96, 76 + i * 5, 104, 80 + i * 5)
                if facing == "E"
                else (0, 76 + i * 5, 8, 80 + i * 5)
            ),
            PREFIX + name + f"_button_{i}",
            images,
        )
        for i in range(6)
    ]

    if facing == "E":
        x0, x1, y0, y1, z0, z1 = E_BOUNDS
        front = x1
        width0, width1 = y0, y1
    else:
        x0, x1, y0, y1, z0, z1 = S_BOUNDS
        front = y1
        width0, width1 = x0, x1

    wall = 0.032
    base_top = 0.235
    exterior=PREFIX+name+"_outer_enamel"
    side_crop=(8,47,16,69) if facing=="E" else (88,55,96,77)
    swatch=image.crop(side_crop).convert("RGBA")
    pixels=[p for p in swatch.getdata() if p[3]>220 and max(p[:3])<94]
    paint=Image.new("RGBA",(8,8))
    shade=sorted(sum(p[:3])//3 for p in pixels)[len(pixels)//2]
    shade=min(46,max(32,shade))
    paint.putdata([(shade+i%3-1,shade+i%3-1,shade+i%3,255) for i in range(64)])
    images[exterior]=paint
    # Back, side, roof and floor slabs form an open-front carcass around a real cavity.
    if facing == "E":
        add_box("rear carcass panel", (x0, x0 + wall, y0, y1, z0, z1), {"default":interior,"x-":exterior})
        add_box("left carcass wall", (x0, x1, y0, y0 + wall, z0, z1), {"default":interior,"y-":exterior})
    else:
        add_box("rear carcass panel", (x0, x1, y0, y0 + wall, z0, z1), {"default":interior,"y-":exterior})
        add_box("left carcass wall", (x0, x0 + wall, y0, y1, z0, z1), {"default":interior,"x-":exterior})
    for z,h,color in ((0.040,0.018,magenta),(1.81,0.026,casing)):
        if facing=="E":
            bounds=(x0,x1,y0-0.004,y0,z,z+h)
        else:
            bounds=(x0-0.004,x0,y0,y1,z,z+h)
        add_box("side trim",bounds,color)
    def back_panel(width,lower,upper,depth0,depth1,finish):
        if facing=="E":
            bounds=(x0-depth1,x0-depth0,-width,width,lower,upper)
        else:
            bounds=(-width,width,y0-depth1,y0-depth0,lower,upper)
        add_box("rear access panel",bounds,finish)
    access=exterior+"_access"
    images[access]=Image.new("RGBA",(4,4),(shade+9,shade+8,shade+8,255))
    back_panel(0.31,0.14,0.72,0,0.006,access)
    for j in range(7):
        back_panel(0.23,0.32+j*0.036,0.331+j*0.036,0.006,0.011,exterior)
    side_face = ("y+",) if facing == "E" else ("x+",)
    side_materials = {"default": interior, side_face[0]: source_key}
    vent_z0, vent_z1 = 0.14, 0.27
    span0, span1 = (x0, x1) if facing == "E" else (y0, y1)
    vent_margin = 0.055
    vent_centers = [
        span0 + vent_margin + index * (span1 - span0 - 2 * vent_margin) / 5
        for index in range(6)
    ]
    vent_half = 0.009

    def side_segment(label, along0, along1, height0, height1):
        component = Mesh()
        if facing == "E":
            bounds = (along0, along1, y1 - wall, y1, height0, height1)
        else:
            bounds = (x1 - wall, x1, along0, along1, height0, height1)
        _box(component, bounds, side_materials, images, values, side_face)
        mesh.add(component)
        parts.append((label, component))

    side_segment("music panel below slotted vent", span0, span1, z0, vent_z0)
    side_segment("music panel above slotted vent", span0, span1, vent_z1, z1)
    cursor = span0
    for slot_index, center in enumerate(vent_centers):
        lo, hi = center - vent_half, center + vent_half
        if lo > cursor:
            side_segment(
                f"music panel vent web {slot_index + 1}", cursor, lo, vent_z0, vent_z1
            )
        cursor = hi
    if cursor < span1:
        side_segment("music panel final vent web", cursor, span1, vent_z0, vent_z1)
    add_box("cabinet roof", (x0, x1, y0, y1, z1 - 0.045, z1), casing, ("z+",))
    add_box("base support slab", (x0, x1, y0, y1, z0, 0.055), black)
    add_box(
        "cabinet floor",
        (x0 + wall, x1 - wall, y0 + wall, y1 - wall, 0.045, 0.095),
        interior,
    )
    if facing == "E":
        add_box(
            "lower front skirt",
            (front - 0.045, front + 0.006, y0, y1, 0.025, 0.10),
            black,
            ("x+",),
        )
    else:
        add_box(
            "lower front skirt",
            (x0, x1, front - 0.045, front + 0.006, 0.025, 0.10),
            black,
            ("y+",),
        )

    # Front stiles and header leave the main display window and lower retrieval bay open.
    frame_end = min(0.075, (width1 - width0) * 0.12)
    stile_z0, stile_z1 = base_top, z1 - 0.04
    if facing == "E":
        add_box(
            "left front stile",
            (
                front - 0.045,
                front + 0.006,
                width0,
                width0 + frame_end,
                stile_z0,
                stile_z1,
            ),
            frame,
            ("x+",),
        )
        add_box(
            "right front stile",
            (
                front - 0.045,
                front + 0.006,
                width1 - frame_end,
                width1,
                stile_z0,
                stile_z1,
            ),
            frame,
            ("x+",),
        )
    else:
        add_box(
            "left front stile",
            (
                width0,
                width0 + frame_end,
                front - 0.045,
                front + 0.006,
                stile_z0,
                stile_z1,
            ),
            frame,
            ("y+",),
        )
        add_box(
            "right front stile",
            (
                width1 - frame_end,
                width1,
                front - 0.045,
                front + 0.006,
                stile_z0,
                stile_z1,
            ),
            frame,
            ("y+",),
        )

    # Source pixels locate the glass opening and its physical pane at pixel-center scale.
    if facing == "E":
        pane_corners = ((42, 50), (96, 23), (42, 145), (96, 118))
        pane_width = (width0 + frame_end, width1 - frame_end)
    else:
        pane_corners = ((4, 40), (60, 70), (4, 139), (60, 169))
        pane_width = (width0 + frame_end, width1 - frame_end)
    pane_points = [
        _source_front_point(name, values, u, v, offset=-0.010) for u, v in pane_corners
    ]
    pane_lo = (
        min(p[1] for p in pane_points)
        if facing == "E"
        else min(p[0] for p in pane_points)
    )
    pane_hi = (
        max(p[1] for p in pane_points)
        if facing == "E"
        else max(p[0] for p in pane_points)
    )
    pane_z0, pane_z1 = min(p[2] for p in pane_points), max(p[2] for p in pane_points)
    # Use measured source extents, clipped to the physical jambs.
    pane_lo, pane_hi = max(pane_lo, pane_width[0]), min(pane_hi, pane_width[1])
    pane_z0 = max(base_top + 0.035, pane_z0)
    pane_z1 = min(z1 - 0.12, pane_z1)
    glass = _source_glass(
        image, (46, 70, 73, 90), PREFIX + name + "_tinted_glass", images, alpha=19
    )
    if facing == "E":
        pane_bounds = (front - 0.025, front - 0.014, pane_lo, pane_hi, pane_z0, pane_z1)
        pane_front = ("x+",)
    else:
        pane_bounds = (pane_lo, pane_hi, front - 0.025, front - 0.014, pane_z0, pane_z1)
        pane_front = ("y+",)
    pane = Mesh()
    _box(pane, pane_bounds, glass, images, values, pane_front)
    mesh.add(pane)
    parts.append(("tinted display glazing", pane))

    shelf_levels = reversed(TRAY_HEIGHTS)
    inner_width = (pane_lo + 0.01, pane_hi - 0.01)
    for index, level in enumerate(shelf_levels):
        shelf = Mesh()
        if facing == "E":
            shelf_bounds = (
                x0 + wall - 0.002,
                front - 0.035,
                inner_width[0],
                inner_width[1],
                level - 0.018,
                level + 0.012,
            )
            lip_bounds = (
                front - 0.034,
                front - 0.014,
                inner_width[0],
                inner_width[1],
                level - 0.018,
                level + 0.035,
            )
        else:
            shelf_bounds = (
                inner_width[0],
                inner_width[1],
                y0 + wall - 0.002,
                front - 0.035,
                level - 0.018,
                level + 0.012,
            )
            lip_bounds = (
                inner_width[0],
                inner_width[1],
                front - 0.034,
                front - 0.014,
                level - 0.018,
                level + 0.035,
            )
        _box(shelf, shelf_bounds, shelf_surface, images, values, ("z+",))
        _box(
            shelf,
            lip_bounds,
            frame,
            images,
            values,
            ("x+",) if facing == "E" else ("y+",),
        )
        mesh.add(shelf)
        parts.append((f"shelf tier {index + 1}", shelf))
        rails = Mesh()
        rail_z = (level - 0.05, level - 0.018)
        if facing == "E":
            depth = (x0 + wall - 0.002, front - 0.035)
            _box(
                rails,
                (*depth, y0 + wall - 0.002, inner_width[0] + 0.002, *rail_z),
                interior,
                images,
                values,
            )
            _box(
                rails,
                (*depth, inner_width[1] - 0.002, y1 - wall + 0.002, *rail_z),
                interior,
                images,
                values,
            )
        else:
            depth = (y0 + wall - 0.002, front - 0.035)
            _box(
                rails,
                (x0 + wall - 0.002, inner_width[0] + 0.002, *depth, *rail_z),
                interior,
                images,
                values,
            )
            _box(
                rails,
                (inner_width[1] - 0.002, x1 - wall + 0.002, *depth, *rail_z),
                interior,
                images,
                values,
            )
        mesh.add(rails)
        parts.append((f"shelf tier {index + 1} side support rails", rails))
        # Small gold supports seat each shelf against the side walls and visible front edge.
        for side_index, pos in enumerate(
            (inner_width[0] + 0.025, inner_width[1] - 0.025)
        ):
            bracket = Mesh()
            if facing == "E":
                bounds = (
                    front - 0.075,
                    front - 0.032,
                    pos - 0.013,
                    pos + 0.013,
                    level - 0.027,
                    level + 0.018,
                )
            else:
                bounds = (
                    pos - 0.013,
                    pos + 0.013,
                    front - 0.075,
                    front - 0.032,
                    level - 0.027,
                    level + 0.018,
                )
            _box(bracket, bounds, gold, images, values)
            mesh.add(bracket)
            parts.append((f"tier {index + 1} support {side_index + 1}", bracket))

    # A lower, genuinely open delivery recess has a floor tray, side returns, ceiling and rear.
    bay_floor_z, bay_ceiling_z = 0.105, 0.42
    bay_lo = (y0 + wall, y1 - wall) if facing == "E" else (x0 + wall, x1 - wall)
    bay_lo, bay_hi = bay_lo
    bay_back = x0 + wall - 0.005 if facing == "E" else y0 + wall - 0.005

    def tray_part(label, bounds, material, projected=()):
        component = Mesh()
        _box(component, bounds, material, images, values, projected)
        mesh.add(component)
        parts.append((label, component))

    if facing == "E":
        tray_part(
            "delivery tray floor",
            (bay_back, front - 0.055, bay_lo, bay_hi, bay_floor_z, bay_floor_z + 0.035),
            frame,
            ("z+",),
        )
        tray_part(
            "delivery lip",
            (
                front - 0.06,
                front + 0.025,
                bay_lo,
                bay_hi,
                bay_floor_z + 0.01,
                bay_floor_z + 0.085,
            ),
            source_key,
            ("x+",),
        )
        for side_index, y in enumerate((bay_lo, bay_hi - 0.018)):
            tray_part(
                f"delivery tray return {side_index + 1}",
                (bay_back, front - 0.045, y, y + 0.018, bay_floor_z, bay_ceiling_z),
                interior,
            )
        tray_part(
            "delivery bay ceiling",
            (
                bay_back,
                front - 0.045,
                bay_lo,
                bay_hi,
                bay_ceiling_z - 0.025,
                bay_ceiling_z,
            ),
            interior,
        )
        tray_part(
            "delivery bay rear",
            (bay_back, bay_back + 0.022, bay_lo, bay_hi, bay_floor_z, bay_ceiling_z),
            cavity,
        )
    else:
        tray_part(
            "delivery tray floor",
            (bay_lo, bay_hi, bay_back, front - 0.055, bay_floor_z, bay_floor_z + 0.035),
            frame,
            ("z+",),
        )
        tray_part(
            "delivery lip",
            (
                bay_lo,
                bay_hi,
                front - 0.06,
                front + 0.025,
                bay_floor_z + 0.01,
                bay_floor_z + 0.085,
            ),
            source_key,
            ("y+",),
        )
        for side_index, x in enumerate((bay_lo, bay_hi - 0.018)):
            tray_part(
                f"delivery tray return {side_index + 1}",
                (x, x + 0.018, bay_back, front - 0.045, bay_floor_z, bay_ceiling_z),
                interior,
            )
        tray_part(
            "delivery bay ceiling",
            (
                bay_lo,
                bay_hi,
                bay_back,
                front - 0.045,
                bay_ceiling_z - 0.025,
                bay_ceiling_z,
            ),
            interior,
        )
        tray_part(
            "delivery bay rear",
            (bay_lo, bay_hi, bay_back, bay_back + 0.022, bay_floor_z, bay_ceiling_z),
            cavity,
        )

    # A source-matched upper fascia and lower magenta toe trim are physical bands.
    fascia = Mesh()
    if facing == "E":
        _box(
            fascia,
            (
                front - 0.05,
                front + 0.01,
                width0 + frame_end,
                width1 - frame_end,
                1.72,
                1.83,
            ),
            source_key,
            images,
            values,
            ("x+",),
        )
        _box(
            fascia,
            (front - 0.025, front + 0.018, width0, width1, 0.025, 0.055),
            magenta,
            images,
            values,
            ("x+",),
        )
    else:
        _box(
            fascia,
            (
                width0 + frame_end,
                width1 - frame_end,
                front - 0.05,
                front + 0.01,
                1.72,
                1.83,
            ),
            source_key,
            images,
            values,
            ("y+",),
        )
        _box(
            fascia,
            (width0, width1, front - 0.025, front + 0.018, 0.025, 0.055),
            magenta,
            images,
            values,
            ("y+",),
        )
    mesh.add(fascia)
    parts.append(("fascia and toe trim", fascia))

    # The payment / selection strip is a finite backplate with six raised colored buttons.
    control = Mesh()
    if facing == "E":
        cbounds = (
            front - 0.005,
            front + 0.006,
            width0 + 0.003,
            min(width1, pane_lo + 0.055),
            0.76,
            1.34,
        )
        normal_face = "x+"
    else:
        cbounds = (
            width0 + 0.003,
            min(width1, pane_lo + 0.055),
            front - 0.005,
            front + 0.006,
            0.76,
            1.34,
        )
        normal_face = "y+"
    control_materials = {"default": black, normal_face: source_key}
    _box(control, cbounds, control_materials, images, values, (normal_face,))
    for row in range(6):
        for col in range(2):
            button = Mesh()
            z = 0.82 + row * 0.085
            if facing == "E":
                y = cbounds[2] + 0.012 + col * 0.017
                bounds = (front + 0.006, front + 0.014, y, y + 0.011, z, z + 0.026)
            else:
                x = cbounds[0] + 0.012 + col * 0.017
                bounds = (x, x + 0.011, front + 0.006, front + 0.014, z, z + 0.026)
            _box(
                button,
                bounds,
                button_colors[(row + col) % len(button_colors)],
                images,
                values,
            )
            control.add(button)
    mesh.add(control)
    parts.append(("selection and payment panel", control))

    mesh.components = parts
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = SOURCE[name]
    if list(values) != spec["values"] or props.get("Facing") != spec["facing"]:
        raise ValueError("source metadata changed for " + name)
    expected = {
        "GroupName": "Ro-Miku MA-VM02",
        "CustomName": "Machine",
        "ContainerCapacity": "100",
        "container": "shelves",
        "Surface": "74",
        "LightRadius": "1",
        "lightR": "255",
        "lightG": "100",
        "lightB": "80",
    }
    if any(props.get(key) != value for key, value in expected.items()):
        raise ValueError("movable identity or metadata changed for " + name)
    if _digest(values, image) != spec["hash"]:
        raise ValueError("source pixels changed for " + name)
    mesh = _build(name, values, image, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Floor-supported display machine with source-fitted casing, five product trays, tinted glazing, controls, venting and an open delivery recess; Surface=74 remains interaction metadata because IsSurfaceOffset is absent",
    )
