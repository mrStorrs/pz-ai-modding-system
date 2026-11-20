"""Tipped round pedestal tables and the stacked wood tables in the source sheet."""

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from havenfall_tables.round_tables import (
    CENTER,
    HEIGHT,
    BREAKS,
    foot,
    insert_break,
    ring,
    slab,
)
from model_geometry import Mesh
from .fitted_pose import fit

OWNER = "HavenFall"
NAMES = {f"HavenFall-tables-01_{n}" for n in (9, 10, 13, 14, 15)}
WOOD = "havenfall_furniture_stack_wood"
FRAME = "havenfall_furniture_stack_frame"


def tipped(reverse):
    m = Mesh()
    slab(
        m,
        insert_break(ring(0.515), BREAKS[8 if not reverse else 12]),
        HEIGHT,
        0.055,
        WOOD,
    )
    m.frustum(*CENTER, 0.017, 0.05, 0.055, HEIGHT - 0.055, FRAME, 10)
    for angle in (11, 120, 254):
        foot(m, angle, 0.85)
    # Round-table feet retain the authored dimensions while sharing the debris palette.
    m.faces = [
        (points, WOOD if material == WOOD else FRAME, uv)
        for points, material, uv in m.faces
    ]
    return m


def wooden_table(width, depth, height):
    m = Mesh()
    ax, ay = width / 2 - 0.052, depth / 2 - 0.052
    for x in (-ax, ax):
        for y in (-ay, ay):
            m.box(x - 0.028, x + 0.028, y - 0.029, y + 0.029, 0, height - 0.036, FRAME)
    for x in (-ax, ax):
        m.box(
            x - 0.026,
            x + 0.026,
            -ay - 0.010,
            ay + 0.010,
            height - 0.163,
            height - 0.034,
            FRAME,
        )
    for y in (-ay, ay):
        m.box(
            -ax - 0.013,
            ax + 0.013,
            y - 0.029,
            y + 0.029,
            height - 0.164,
            height - 0.036,
            FRAME,
        )
    spacing = depth / 4
    for j in range(4):
        y = -depth / 2 + j * spacing
        m.box(
            -width / 2,
            width / 2,
            y + 0.001,
            y + spacing - 0.001,
            height - 0.062,
            height,
            WOOD,
        )
    return m


def stack(n):
    m = wooden_table(1.0, 1.0, 0.762)
    if n == 15:
        layouts = ((-0.241, 0.009, 0.589, 0.892), (0.25, -0.007, 0.397, 0.905))
    else:
        layouts = ((0.018, 0.046, 0.752, 0.670),)
    for x, y, w, d in layouts:
        item = wooden_table(w, d, 0.603)
        for points, material, uv in item.faces:
            m.face(
                [(px + x, -py + y, 0.759 + 0.603 - pz) for px, py, pz in points],
                material,
                uv,
            )
    return m.transformed(90 if n == 14 else 0, dx=-0.011, dy=0.012)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    m = fit(tipped(n == 10) if n in (9, 10) else stack(n), n, FRAME)
    images[WOOD] = Image.new("RGBA", (1, 1), (101, 71, 45, 255))
    images[FRAME] = Image.new("RGBA", (1, 1), (79, 56, 35, 255))
    paint_observed_faces(m, name, values, image, images)
    return m, (
        "Tipped round table with a fractured top and attached pedestal"
        if n < 13
        else "Grounded plank table with the nested upside-down furniture visible in the source"
    )
