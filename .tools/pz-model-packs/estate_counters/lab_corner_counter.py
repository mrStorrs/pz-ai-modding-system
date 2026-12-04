"""Source-derived Ro-Miku Lab corner counter."""

from __future__ import annotations

import math
from collections import deque

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_lab_corner_counter_"
NAMES = {
    "robin_cooking01_0": "N",
    "robin_cooking01_2": "E",
    "robin_cooking01_4": "S",
    "robin_cooking01_6": "W",
}


def _color_image(color):
    return Image.new("RGBA", (16, 16), tuple(color) + (255,))


def _palette(images, image, source_art):
    """Use source pixels for the smooth painted fields visible on the cabinet."""
    rgba = image.convert("RGBA")
    opaque = [pixel[:3] for pixel in rgba.getdata() if pixel[3] >= 240]
    top = (204, 202, 202)
    case = (154, 155, 157)
    plinth = (133, 135, 137)
    teal = (56, 152, 147)
    door = (27, 25, 22)
    hinge = (188, 186, 185)
    rim = (138, 134, 133)

    # Keep sampled values stable across facing build order; source art uses the
    # same gray field while only the two inner doors vary in visibility.
    observed = set(opaque)
    if top not in observed:
        top = min(opaque, key=lambda c: sum(abs(c[i] - top[i]) for i in range(3)))
    for label, color in (
        ("top", top),
        ("case", case),
        ("plinth", plinth),
        ("teal", teal),
        ("door", door),
        ("hinge", hinge),
        ("rim", rim),
    ):
        key = PREFIX + label
        images.setdefault(key, _color_image(color))
    door_key = PREFIX + "door"
    if source_art and "robin_cooking01_4" in source_art:
        source_door = source_art["robin_cooking01_4"][1].convert("RGBA")
        # This crop lies inside the source's left black inset, excluding the
        # turquoise surround; retaining its native stripe pixels preserves the
        # photographed diagonal leaf finish on the real modeled door surface.
        door_image = source_door.crop((46, 52, 59, 109)).resize(
            (16, 32), Image.Resampling.NEAREST
        )
        door_image.putalpha(Image.new("L", door_image.size, 255))
        images[door_key] = door_image
    return {
        label: PREFIX + label
        for label in ("top", "case", "plinth", "teal", "door", "hinge", "rim")
    }


def _face(mesh, points, material, uv=None):
    if uv is None:
        uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    mesh.face(points, material, uv)


def _oriented_face(mesh, points, material, target):
    a = tuple(points[1][j] - points[0][j] for j in range(3))
    b = tuple(points[2][j] - points[0][j] for j in range(3))
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if sum(normal[j] * target[j] for j in range(3)) < 0:
        points = (points[0], points[3], points[2], points[1])
    _face(mesh, points, material)


def _point(x, y, z):
    return (float(x), float(y), float(z))


def _opaque_source(values, image):
    """Restore the exact canvas, then fill transparent texels without alpha masking."""
    full = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    pixels = list(full.getdata())
    width, height = full.size
    owner = [pixel[:3] if pixel[3] > 0 else None for pixel in pixels]
    queue = deque(index for index, color in enumerate(owner) if color is not None)
    while queue:
        index = queue.popleft()
        x, y = index % width, index // width
        for neighbor in (
            (index - 1 if x else -1),
            (index + 1 if x + 1 < width else -1),
            (index - width if y else -1),
            (index + width if y + 1 < height else -1),
        ):
            if neighbor >= 0 and owner[neighbor] is None:
                owner[neighbor] = owner[index]
                queue.append(neighbor)
    full.putdata([tuple(owner[i]) + (255,) for i in range(len(owner))])
    return full


def _source_projection(mesh, name, values, image, images):
    source_key = PREFIX + name + "_source"
    source = images.setdefault(source_key, _opaque_source(values, image))
    camera = (0.519615, 0.69282, 0.5)
    light = (0.3, 0.4, 0.8660254)
    result = Mesh()
    for points, material, uv in mesh.faces:
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(value * value for value in normal))
        normal = tuple(value / length for value in normal)
        if sum(normal[i] * camera[i] for i in range(3)) > 0.02:
            shade = 0.65 + 0.35 * max(0.0, sum(normal[i] * light[i] for i in range(3)))
            shade_key = round(shade, 6)
            material_key = f"{source_key}_{shade_key:.6f}"
            if material_key not in images:
                pixels = [
                    tuple(min(255, round(channel / shade)) for channel in pixel[:3])
                    + (255,)
                    for pixel in source.getdata()
                ]
                corrected = Image.new("RGBA", source.size)
                corrected.putdata(pixels)
                images[material_key] = corrected
            uvs = []
            for x, y, z in points:
                px = 64 + 64 * (x - y)
                sample_z = max(z, 0.065) if material == PREFIX + "plinth" else z
                py = 224 + 32 * (x + y) - 78.383666 * sample_z
                uvs.append(
                    (
                        max(0.0, min(1.0, (px - 0.5) / (source.width - 1))),
                        max(0.0, min(1.0, (py - 0.5) / (source.height - 1))),
                    )
                )
            result.face(points, material_key, uvs)
        else:
            result.face(points, material, uv)
    return result


def _make_l_shell(mesh, mats):
    """Extrude three half-tile cabinet bays, leaving the source-visible notch."""
    # Coordinates are a centered, one-tile footprint. The missing +X,+Y
    # quadrant is the concave inner corner shown in the four original views.
    cells = ((-0.5, 0.0, -0.5, 0.0), (0.0, 0.5, -0.5, 0.0), (-0.5, 0.0, 0.0, 0.5))
    ztop = (35.0 / 96.0) * 2.4494896
    occupied = {(x0, y0) for x0, _, y0, _ in cells}
    # Bottom and top are emitted per occupied bay; shared faces are omitted.
    for x0, x1, y0, y1 in cells:
        xs = (
            (x0, x0 + 0.04, x0 + 0.08, x1 - 0.08, x1 - 0.04, x1)
            if (x0 == 0 and y1 == 0)
            else (x0, x1)
        )
        ys = (
            (y0, y0 + 0.04, y0 + 0.08, y1 - 0.08, y1 - 0.04, y1)
            if (x1 == 0 and y0 == 0)
            else (y0, y1)
        )
        for ax, bx in zip(xs, xs[1:]):
            for ay, by in zip(ys, ys[1:]):
                _face(
                    mesh,
                    (
                        _point(ax, ay, 0),
                        _point(ax, by, 0),
                        _point(bx, by, 0),
                        _point(bx, ay, 0),
                    ),
                    mats["case"],
                )
                _face(
                    mesh,
                    (
                        _point(ax, ay, ztop),
                        _point(bx, ay, ztop),
                        _point(bx, by, ztop),
                        _point(ax, by, ztop),
                    ),
                    mats["top"],
                )

    # Face cell neighbors in the x/y grid. Inner door planes are split around
    # a true opening so the dark inset panel closes it as a physical component.
    step = 0.5
    for x0, x1, y0, y1 in cells:
        # West/east/north/south boundaries. Each record stores its outward
        # normal and a point function mapping normalized length/height to XYZ.
        boundaries = [
            (
                "west",
                x0,
                y0,
                y1,
                lambda t, z, x=x0, ya=y0, yb=y1: _point(x, ya + t * (yb - ya), z),
            ),
            (
                "east",
                x1,
                y0,
                y1,
                lambda t, z, x=x1, ya=y0, yb=y1: _point(x, ya + t * (yb - ya), z),
            ),
            (
                "south",
                y0,
                x0,
                x1,
                lambda t, z, y=y0, xa=x0, xb=x1: _point(xa + t * (xb - xa), y, z),
            ),
            (
                "north",
                y1,
                x0,
                x1,
                lambda t, z, y=y1, xa=x0, xb=x1: _point(xa + t * (xb - xa), y, z),
            ),
        ]
        for side, coordinate, _start, _end, at in boundaries:
            neighbor = None
            if side == "west":
                neighbor = (x0 - step, y0)
            elif side == "east":
                neighbor = (x0 + step, y0)
            elif side == "south":
                neighbor = (x0, y0 - step)
            else:
                neighbor = (x0, y0 + step)
            if neighbor in occupied:
                continue
            is_door = (side == "east" and abs(coordinate) < 1e-8 and y0 >= -1e-8) or (
                side == "north" and abs(coordinate) < 1e-8 and x0 >= -1e-8
            )
            # Match the narrow framed cabinet doors inset in both inner faces.
            hole_lo, hole_hi, hole_z0, hole_z1 = 0.08, 0.92, 0.20, 0.69
            panel_depth = 0.008
            zcuts = (
                0.0,
                0.14,
                hole_z0,
                0.225,
                0.31,
                0.345,
                0.55,
                0.585,
                0.665,
                hole_z1,
                0.80,
                0.84,
                ztop,
            )
            for z0, z1 in zip(zcuts, zcuts[1:]):
                midz = (z0 + z1) * 0.5
                mat = (
                    mats["plinth"]
                    if midz < 0.14
                    else mats["rim"]
                    if 0.80 <= midz < 0.84
                    else mats["case"]
                )
                split_edge = (x0 == 0 and y1 == 0 and side in ("south", "north")) or (
                    x1 == 0 and y0 == 0 and side in ("west", "east")
                )
                intervals = (
                    [
                        (0.0, hole_lo),
                        (hole_lo, 0.16),
                        (0.16, 0.84),
                        (0.84, hole_hi),
                        (hole_hi, 1.0),
                    ]
                    if is_door or split_edge
                    else [(0.0, 1.0)]
                )
                for t0, t1 in intervals:
                    corners = (at(t0, z0), at(t1, z0), at(t1, z1), at(t0, z1))
                    finish = mat
                    if is_door:
                        in_door_height = z0 >= hole_z0 - 1e-9 and z1 <= hole_z1 + 1e-9
                        in_door_width = t0 >= hole_lo - 1e-9 and t1 <= hole_hi + 1e-9
                        if in_door_height and in_door_width:
                            finish = (
                                mats["teal"]
                                if t1 <= 0.16 + 1e-9 or t0 >= 0.84 - 1e-9
                                else mats["door"]
                            )
                            if (z0, z1) in ((0.31, 0.345), (0.55, 0.585)) and (
                                t0 >= hole_lo - 1e-9
                                and t1 <= 0.16 + 1e-9
                                or t0 >= 0.84 - 1e-9
                                and t1 <= hole_hi + 1e-9
                            ):
                                finish = mats["hinge"]
                        elif (
                            z0 >= hole_z0 - 1e-9
                            and z1 <= hole_z1 + 1e-9
                            and t1 <= hole_lo + 1e-9
                        ):
                            finish = mats["teal"]
                    # Boundary functions follow the positive edge direction. The
                    # order below is outward for each of the four side normals.
                    if side == "west":
                        corners = (corners[1], corners[0], corners[3], corners[2])
                    elif side == "south":
                        corners = (corners[0], corners[1], corners[2], corners[3])
                    elif side == "east":
                        corners = (corners[0], corners[1], corners[2], corners[3])
                    else:
                        corners = (corners[1], corners[0], corners[3], corners[2])
                    panel = (
                        is_door
                        and z0 >= hole_z0 - 1e-9
                        and z1 <= hole_z1 + 1e-9
                        and t0 >= hole_lo - 1e-9
                        and t1 <= hole_hi + 1e-9
                    )
                    if panel:
                        outward = {
                            "west": (-1, 0, 0),
                            "east": (1, 0, 0),
                            "south": (0, -1, 0),
                            "north": (0, 1, 0),
                        }[side]
                        corners = tuple(
                            _point(
                                p[0] + panel_depth * outward[0],
                                p[1] + panel_depth * outward[1],
                                p[2],
                            )
                            for p in corners
                        )
                    _face(mesh, corners, finish)
            if is_door:
                outward = {
                    "west": (-1, 0, 0),
                    "east": (1, 0, 0),
                    "south": (0, -1, 0),
                    "north": (0, 1, 0),
                }[side]

                def raised(point):
                    return _point(
                        point[0] + panel_depth * outward[0],
                        point[1] + panel_depth * outward[1],
                        point[2],
                    )

                t_segments = ((hole_lo, 0.16), (0.16, 0.84), (0.84, hole_hi))
                z_segments = tuple(
                    (a, b)
                    for a, b in zip(zcuts, zcuts[1:])
                    if a >= hole_z0 - 1e-9 and b <= hole_z1 + 1e-9
                )
                center = at(0.5, (hole_z0 + hole_z1) * 0.5)
                for ta, tb in t_segments:
                    for zedge, sign in ((hole_z0, -1), (hole_z1, 1)):
                        p0, p1 = at(ta, zedge), at(tb, zedge)
                        midpoint = at((ta + tb) * 0.5, zedge)
                        target = (
                            midpoint[0] - center[0],
                            midpoint[1] - center[1],
                            sign,
                        )
                        _oriented_face(
                            mesh, (p0, p1, raised(p1), raised(p0)), mats["case"], target
                        )
                for tedge, sign in ((hole_lo, -1), (hole_hi, 1)):
                    for za, zb in z_segments:
                        p0, p1 = at(tedge, za), at(tedge, zb)
                        midpoint = at(tedge, (za + zb) * 0.5)
                        target = (midpoint[0] - center[0], midpoint[1] - center[1], 0)
                        if side in ("south", "north"):
                            target = (sign, 0, 0)
                        elif side in ("west", "east"):
                            target = (0, sign, 0)
                        _oriented_face(
                            mesh, (p0, p1, raised(p1), raised(p0)), mats["case"], target
                        )

    # Continuous plinth reveal on the exposed L edges, split into small real
    # panels. It terminates at the floor and does not float above the footprint.
    # The side wall lower band above already carries the darker source tone.

    # The cupboard leaves, turquoise trim and pale hinge plates are source
    # finishes on the solid inner case panels; the open L corner remains a
    # true empty volume rather than being painted across.


def _rotate(mesh, facing):
    # The original source set uses cardinal sprite facings around one common
    # object footprint. S is the photographed inside corner; other entries
    # rotate the same cabinet so backs/one inner leaf appear in the matching view.
    degrees = {"S": 0, "E": -90, "W": 90, "N": 180}[facing]
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    result = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        rotated = [
            (c * (x + 0.05) - s * (y + 0.05), s * (x + 0.05) + c * (y + 0.05), z)
            for x, y, z in points
        ]
        normals = mesh.face_normals.get(index)
        if normals is not None:
            normals = [(c * x - s * y, s * x + c * y, z) for x, y, z in normals]
            result.face(rotated, material, uv, normals)
        else:
            result.face(rotated, material, uv)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    mats = _palette(images, image, source_art)
    mesh = Mesh()
    _make_l_shell(mesh, mats)
    facing = props.get("Facing", NAMES[name])
    if facing != NAMES[name]:
        raise ValueError(f"Source facing changed for {name}: {facing}")
    # The two opposing source sprites expose the inset doors and the outer case separately.
    front_name = next(n for n, side in NAMES.items() if side == "S")
    back_name = next(n for n, side in NAMES.items() if side == "N")
    front = _source_projection(_rotate(mesh, "S"), front_name, *source_art[front_name], images)
    back = _source_projection(_rotate(mesh, "N"), back_name, *source_art[back_name], images)
    # Both perpendicular runs use a 0.63-tile top and end at the square boundary.
    def footprint(v):
        return 0.13 + (1.26 if v < 0 else 0.74) * v

    oriented = Mesh()
    for points, material, uv in mesh.faces:
        oriented.face([(footprint(x), footprint(y), z) for x, y, z in points], material, uv)
    oriented = oriented.transformed({"S": 0, "E": -90, "W": 90, "N": 180}[facing])
    for i, (points, material, uv) in enumerate(oriented.faces):
        if material == mats["top"]:
            continue
        _, face_key, face_uv = front.faces[i]
        if face_key == material:
            _, face_key, face_uv = back.faces[i]
        oriented.faces[i] = (points, face_key, face_uv)
    mesh = oriented
    return (
        mesh,
        "Estate39 source-derived one-tile L counter / two inner framed doors / "
        + facing,
    )
