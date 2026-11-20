"""Finite two-cell Ro-Miku MF-MCT counter assembled from its observed sections."""

import math

from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {f"robin_furniture01_{i}" for i in range(56, 64)}
CELL_GROUPS = {
    "E": ((0, 1), (0, 0)),
    "S": ((0, 0), (1, 0)),
    "W": ((0, 1), (0, 0)),
    "N": ((0, 0), (1, 0)),
}
FACE_INFO = {
    "E": ("y", "+x", "doors", -0.175, 0.525),
    "S": ("x", "+y", "doors", -0.170, 0.520),
    "W": ("y", "+x", "plain", 0.163, 0.519),
    "N": ("x", "+y", "plain", 0.1625, 0.519),
}
GRID_POSITIONS = {
    56: (0, 1),
    57: (0, 0),
    58: (0, 0),
    59: (1, 0),
    60: (0, 1),
    61: (0, 0),
    62: (0, 0),
    63: (1, 0),
}


def image_texture(images, art, key, source_name, crop, size=(32, 32)):
    if key not in images:
        source = art[source_name][1].crop(crop).convert("RGBA")
        if source.getchannel("A").getextrema()[0] < 255:
            raise ValueError(f"Transparent source texture crop: {key}")
        images[key] = source.resize(size, Image.Resampling.NEAREST)
    return key


def sampled_solid(images, art, key, source_name, crop, predicate=None):
    if key not in images:
        colors = [
            p[:3]
            for p in art[source_name][1].crop(crop).convert("RGBA").getdata()
            if p[3] >= 240 and (predicate is None or predicate(p[:3]))
        ]
        if not colors:
            raise ValueError(f"No opaque source pixels for {key}")
        rgb = tuple(sorted(p[i] for p in colors)[len(colors) // 2] for i in range(3))
        images[key] = Image.new("RGBA", (12, 12), rgb + (255,))
    return key


def textures(images, art):
    if "estate_counter_white_panel" in images:
        return
    source = "robin_furniture01_61"
    image_texture(
        images, art, "estate_counter_white_panel", source, (55, 50, 75, 70), (32, 40)
    )
    sampled_solid(
        images,
        art,
        "estate_counter_top",
        "robin_furniture01_57",
        (15, 4, 40, 28),
        lambda c: max(c) < 80,
    )
    sampled_solid(
        images,
        art,
        "estate_counter_top_stripe",
        "robin_furniture01_57",
        (8, 3, 90, 30),
        lambda c: 70 < max(c) < 170 and max(c) - min(c) < 25,
    )
    sampled_solid(
        images,
        art,
        "estate_counter_black",
        "robin_furniture01_57",
        (9, 31, 22, 46),
        lambda c: max(c) < 75,
    )
    sampled_solid(
        images,
        art,
        "estate_counter_teal",
        "robin_furniture01_61",
        (0, 25, 103, 94),
        lambda c: c[1] > c[0] * 1.45 and c[2] > c[0] * 1.4,
    )
    sampled_solid(
        images,
        art,
        "estate_counter_pull",
        "robin_furniture01_56",
        (34, 40, 100, 75),
        lambda c: max(c) < 75,
    )
    sampled_solid(
        images,
        art,
        "estate_counter_grille",
        "robin_furniture01_56",
        (0, 39, 22, 83),
        lambda c: 45 < min(c) and max(c) - min(c) < 22,
    )
    sampled_solid(
        images,
        art,
        "estate_counter_foot",
        "robin_furniture01_56",
        (8, 82, 43, 111),
        lambda c: max(c) < 90,
    )


def box(mesh, x0, x1, y0, y1, z0, z1, material):
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def oriented_box(mesh, axis, width0, width1, s0, s1, z0, z1, material):
    if axis == "y":
        x0, x1 = width0, width1
        y0, y1 = s0, s1
    else:
        x0, x1 = s0, s1
        y0, y1 = width0, width1
    box(mesh, x0, x1, y0, y1, z0, z1, material)


def visible_face_box(
    mesh, axis, normal, plane, s0, s1, z0, z1, depth, material, texture=None
):
    """Add one finite cabinet part with its finish on the outward-facing plane."""
    if axis == "y":
        if normal == "+x":
            box(mesh, plane - depth, plane, s0, s1, z0, z1, material)
            face = len(mesh.faces) - 1
            s_axis = 1
        else:
            start = len(mesh.faces)
            box(mesh, plane, plane + depth, s0, s1, z0, z1, material)
            face = start + 4
            s_axis = 1
    else:
        if normal == "+y":
            start = len(mesh.faces)
            box(mesh, s0, s1, plane - depth, plane, z0, z1, material)
            face = start + 3
            s_axis = 0
        else:
            start = len(mesh.faces)
            box(mesh, s0, s1, plane, plane + depth, z0, z1, material)
            face = start + 2
            s_axis = 0
    if texture:
        points = mesh.faces[face][0]
        uv0, uv1 = s0, s1
        uv = [
            (((p[s_axis] - uv0) / (uv1 - uv0)), 1 - (p[2] - z0) / (z1 - z0))
            for p in points
        ]
        mesh.faces[face] = (points, texture, uv)


def front_pull(mesh, axis, side, s, z, mat):
    if axis == "y":
        x = side + (0.008 if side > 0 else -0.008)
        mesh.ellipsoid(x, s, z, 0.030, 0.032, 0.028, mat, 12, 5)
    else:
        y = side + (0.008 if side > 0 else -0.008)
        mesh.ellipsoid(s, y, z, 0.032, 0.030, 0.028, mat, 12, 5)


def front_handle(mesh, axis, side, s, z, mat):
    if axis == "y":
        y = s
        x = side + (0.009 if side > 0 else -0.009)
        mesh.segment((x, y - 0.105, z), (x, y + 0.105, z), 0.009, mat, 8)
    else:
        x = s
        y = side + (0.009 if side > 0 else -0.009)
        mesh.segment((x - 0.105, y, z), (x + 0.105, y, z), 0.009, mat, 8)


def fastener(mesh, axis, side, s, z, mat):
    if axis == "y":
        x = side + (0.006 if side > 0 else -0.006)
        mesh.ellipsoid(x, s, z, 0.012, 0.012, 0.012, mat, 8, 4)
    else:
        y = side + (0.006 if side > 0 else -0.006)
        mesh.ellipsoid(s, y, z, 0.012, 0.012, 0.012, mat, 8, 4)


def counter_whole(facing, images):
    axis, visible_normal, visible_style, width_center, long_center = FACE_INFO[facing]
    axis_name = axis
    width = 0.52
    length = 1.86
    s0, s1 = long_center - length / 2, long_center + length / 2
    w0, w1 = width_center - width / 2, width_center + width / 2
    z_floor, z_body0, z_panel0, z_panel1, z_top0, z_top1 = (
        0.0,
        0.18,
        0.245,
        0.705,
        0.775,
        0.840,
    )
    mats = {
        "top": "estate_counter_top",
        "stripe": "estate_counter_top_stripe",
        "black": "estate_counter_black",
        "teal": "estate_counter_teal",
        "white": "estate_counter_white_panel",
        "pull": "estate_counter_pull",
        "grille": "estate_counter_grille",
        "foot": "estate_counter_foot",
    }
    mesh = Mesh()

    # The carcass remains a closed volume behind doors and the plain rear panel.
    oriented_box(mesh, axis_name, w0, w1, s0, s1, z_body0, z_top0, mats["black"])
    oriented_box(
        mesh,
        axis_name,
        w0 - 0.015,
        w1 + 0.015,
        s0 - 0.015,
        s1 + 0.015,
        z_top0 - 0.012,
        z_top1,
        mats["top"],
    )
    # The source countertop has close, pale parallel inlays running the long axis.
    cross0, cross1 = (w0 - 0.012, w1 + 0.012)
    stripe_count = 12
    step = (cross1 - cross0) / stripe_count
    for i in range(stripe_count):
        lo = cross0 + i * step + step * 0.20
        hi = cross0 + i * step + step * 0.65
        if axis_name == "y":
            box(
                mesh,
                lo,
                hi,
                s0 - 0.012,
                s1 + 0.012,
                z_top1,
                z_top1 + 0.0004,
                mats["stripe"],
            )
        else:
            box(
                mesh,
                s0 - 0.012,
                s1 + 0.012,
                lo,
                hi,
                z_top1,
                z_top1 + 0.0004,
                mats["stripe"],
            )

    # Four short dark feet overlap the lower rails and carry the carcass to Z=0.
    long_ends = (s0 + 0.105, s1 - 0.105)
    width_ends = (w0 + 0.095, w1 - 0.095)
    for s in long_ends:
        for w in width_ends:
            if axis_name == "y":
                mesh.segment((w, s, z_floor), (w, s, 0.215), 0.040, mats["foot"], 8)
            else:
                mesh.segment((s, w, z_floor), (s, w, 0.215), 0.040, mats["foot"], 8)

    # Dark fascia and horizontal rails leave the legs visibly separate.
    for side_width in (w0 + 0.012, w1 - 0.035):
        if axis_name == "y":
            box(
                mesh,
                side_width,
                side_width + 0.023,
                s0 + 0.045,
                s1 - 0.045,
                0.155,
                0.225,
                mats["black"],
            )
        else:
            box(
                mesh,
                s0 + 0.045,
                s1 - 0.045,
                side_width,
                side_width + 0.023,
                0.155,
                0.225,
                mats["black"],
            )

    # The visible and opposite faces keep the observed facing-specific hardware.
    visible_side = 0.5 if visible_normal in ("+x", "+y") else -0.5
    # The source grid anchors place the viewed cabinet planes on the outer depth edge.
    if axis_name == "y":
        visible_side = w1 if visible_normal == "+x" else w0
        opposite_side = w0 if visible_normal == "+x" else w1
    else:
        visible_side = w1 if visible_normal == "+y" else w0
        opposite_side = w0 if visible_normal == "+y" else w1

    def panel_face(side, style, opposite=False):
        face_normal = (
            visible_normal
            if not opposite
            else (
                "-x"
                if visible_normal == "+x"
                else "+x"
                if visible_normal == "-x"
                else "-y"
                if visible_normal == "+y"
                else "+y"
            )
        )
        sign = 1 if face_normal in ("+x", "+y") else -1
        panel_plane = side + sign * 0.003
        trim_plane = side + sign * 0.009
        seam = math.floor(long_center) + 0.5
        cell0_mid = (s0 + seam) / 2
        cell1_mid = (seam + s1) / 2

        def slab(a, b, low=z_panel0, high=z_panel1, material="white"):
            visible_face_box(
                mesh,
                axis_name,
                face_normal,
                panel_plane,
                a,
                b,
                low,
                high,
                0.026,
                mats[material],
                mats[material] if material == "white" else None,
            )

        if style == "plain":
            for a, b in ((s0 + 0.045, seam - 0.015), (seam + 0.015, s1 - 0.045)):
                slab(a, b)
            screw_sites = (s0 + 0.075, seam - 0.075, seam + 0.075, s1 - 0.075)
            for site in screw_sites:
                for z in (0.285, 0.48, 0.665):
                    fastener(mesh, axis_name, panel_plane, site, z, mats["pull"])
        else:
            # Cell 0 has a paired cupboard; cell 1 has one door beside three drawers.
            cupboard_doors = (
                (s0 + 0.055, cell0_mid - 0.025),
                (cell0_mid + 0.025, seam - 0.015),
                (cell1_mid + 0.025, s1 - 0.055),
            )
            for a, b in cupboard_doors:
                slab(a, b)
            drawer_lo, drawer_hi = seam + 0.015, cell1_mid - 0.025
            for d in range(3):
                zlo = z_panel0 + d * (z_panel1 - z_panel0) / 3 + 0.004
                zhi = z_panel0 + (d + 1) * (z_panel1 - z_panel0) / 3 - 0.004
                slab(drawer_lo, drawer_hi, zlo, zhi)
                front_handle(
                    mesh,
                    axis_name,
                    panel_plane,
                    (drawer_lo + drawer_hi) / 2,
                    (zlo + zhi) / 2,
                    mats["pull"],
                )
            for site in (cell0_mid - 0.04, cell0_mid + 0.04, cell1_mid + 0.065):
                front_pull(mesh, axis_name, panel_plane, site, 0.475, mats["pull"])

        # The cyan perimeter is proud of the flush doors and leaves the seam visible.
        for zlo, zhi in ((0.218, 0.242), (0.708, 0.735)):
            visible_face_box(
                mesh,
                axis_name,
                face_normal,
                trim_plane,
                s0 + 0.018,
                s1 - 0.018,
                zlo,
                zhi,
                0.012,
                mats["teal"],
            )
        for s in (s0 + 0.018, s1 - 0.018):
            mat = mats["teal"]
            visible_face_box(
                mesh,
                axis_name,
                face_normal,
                trim_plane,
                s - 0.010,
                s + 0.010,
                0.218,
                0.735,
                0.012,
                mat,
            )

    # On E/S the viewed face has the doors; on W/N the viewed face is the plain back.
    panel_face(visible_side, visible_style)
    panel_face(opposite_side, "plain" if visible_style == "doors" else "doors", True)

    # The positive-longitudinal end is the source's slatted vented cheek.
    end_s = s1
    vent0, vent1 = 0.245, 0.655
    if axis_name == "y":
        # End plane at Y=s1; bars span the cabinet depth.
        box(
            mesh,
            w0 + 0.012,
            w1 - 0.012,
            end_s - 0.012,
            end_s + 0.006,
            vent0,
            vent1,
            mats["black"],
        )
        for i in range(13):
            x = w0 + 0.035 + i * (width - 0.07) / 12
            mesh.segment(
                (x, end_s + 0.013, vent0 + 0.010),
                (x, end_s + 0.013, vent1 - 0.010),
                0.007,
                mats["grille"],
                8,
            )
    else:
        box(
            mesh,
            end_s - 0.012,
            end_s + 0.006,
            w0 + 0.012,
            w1 - 0.012,
            vent0,
            vent1,
            mats["black"],
        )
        for i in range(13):
            y = w0 + 0.035 + i * (width - 0.07) / 12
            mesh.segment(
                (end_s + 0.013, y, vent0 + 0.010),
                (end_s + 0.013, y, vent1 - 0.010),
                0.007,
                mats["grille"],
                8,
            )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("The counter requires all eight exact source sections")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Unexpected counter source canvas scale or trim")
    index = int(name.rsplit("_", 1)[1])
    if props.get("Facing") not in FACE_INFO:
        raise ValueError("Counter facing metadata changed")
    if (
        tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
        != GRID_POSITIONS[index]
    ):
        raise ValueError("Counter grid position metadata changed")
    textures(images, source_art)
    gx, gy = GRID_POSITIONS[index]
    whole = counter_whole(props["Facing"], images)
    local = whole.transformed(dx=-gx, dy=-gy)
    section = partition(local, dict(props, _GridCells=CELL_GROUPS[props["Facing"]]))
    if not section.faces:
        raise ValueError(f"Counter section is empty: {name}")
    return (
        section,
        "Two-cell Ro-Miku MF-MCT cabinet counter section with source-matched facing, doors/drawers, plain back, slatted end, tapered feet, and striped top",
    )
