"""Finite two-cell hall desk with source-observed lamps, papers and books."""

import hashlib
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_rpd2_83", "shisan_rpd2_84"}
SOURCE = {
    "shisan_rpd2_83": (
        (589, 0, 103, 95, 24, 148, 128, 256),
        "e9bce97e52b3f3d5239093ef4d0c38e13ddca803143b950f44a5cd103bd6b26d",
    ),
    "shisan_rpd2_84": (
        (483, 0, 104, 108, 0, 147, 128, 256),
        "e274fe1dd052c05cdbf4feb41216d963efd42257690390bbc5130a05f88ebfbc",
    ),
}
P = "hall_table1_"


def block(m, bounds, material):
    m.box(*bounds, material)


def whole(images):
    m = Mesh()
    # Cool grey-blue steel laminate top, split into two fitted cell panels.
    block(m, (0.015, 0.985, 0.015, 1.985, 0.785, 0.845), P + "top")
    # Drawer pedestal occupies the rear half of the source assembly.
    block(m, (0.08, 0.68, 1.05, 1.92, 0.07, 0.793), P + "cabinet")
    for z in (0.12, 0.30, 0.48, 0.66):
        block(m, (0.105, 0.655, 1.910, 1.952, z, z + 0.145), P + "cabinet")
        block(m, (0.355, 0.415, 1.950, 1.968, z + 0.067, z + 0.078), P + "metal")
    # Narrow exposed support rails and the open steel frame below the clear half.
    for x in (0.12, 0.88):
        for y in (0.12, 1.88):
            m.segment((x, y, 0), (x, y, 0.792), 0.020, P + "metal", 8)
    block(m, (0.071, 0.085, 1.054, 1.934, 0.068, 0.775), P + "edge")
    block(m, (0.674, 0.690, 1.054, 1.934, 0.068, 0.775), P + "edge")
    for x in (0.12, 0.88):
        m.segment((x, 0.108, 0.12), (x, 0.887, 0.12), 0.014, P + "metal", 8)
    m.segment((0.107, 0.12, 0.12), (0.892, 0.12, 0.12), 0.014, P + "metal", 8)
    m.segment((0.107, 0.88, 0.12), (0.892, 0.88, 0.12), 0.014, P + "metal", 8)
    # Perimeter and cross brace make the open leg frame structurally joined.
    m.segment((0.12, 0.12, 0.72), (0.12, 0.88, 0.72), 0.012, P + "metal", 8)
    m.segment((0.88, 0.12, 0.72), (0.88, 0.88, 0.72), 0.012, P + "metal", 8)
    # Book and paper stacks: distinct hard covers and pale page blocks.
    for x, y, w, d, cover in (
        (0.29, 0.27, 0.34, 0.25, P + "maroon"),
        (0.49, 0.38, 0.29, 0.21, P + "blue"),
        (0.25, 1.48, 0.38, 0.26, P + "maroon"),
        (0.52, 1.61, 0.25, 0.22, P + "blue"),
    ):
        block(m, (x, x + w, y, y + d, 0.841, 0.871), cover)
        block(
            m,
            (x + 0.008, x + w - 0.008, y + 0.008, y + d - 0.008, 0.871, 0.899),
            P + "paper",
        )
        block(m, (x, x + w, y, y + d, 0.899, 0.917), cover)
    # Loose offset papers on the first desktop.
    block(m, (0.08, 0.27, 0.45, 0.72, 0.842, 0.853), P + "paper")
    block(m, (0.10, 0.29, 0.48, 0.75, 0.851, 0.859), P + "paper")
    # Paper file/stack at the far edge of the second desktop.
    block(m, (0.10, 0.38, 0.10, 0.31, 0.841, 1.03), P + "paper")
    block(m, (0.115, 0.39, 0.105, 0.305, 1.03, 1.052), P + "paper")
    block(m, (0.12, 0.40, 0.10, 0.125, 1.052, 1.06), P + "metal")
    # Small green-based lamp and articulated black desk lamp; rods physically meet shades.
    m.frustum(0.36, 0.72, 0.841, 0.105, 0.075, 0.045, P + "green", 12)
    m.segment((0.36, 0.72, 0.89), (0.38, 0.69, 1.02), 0.018, P + "metal", 8)
    m.ellipsoid(0.385, 0.685, 1.045, 0.105, 0.085, 0.07, P + "white", 12, 6)
    m.frustum(0.72, 0.33, 0.841, 0.09, 0.075, 0.028, P + "darkmetal", 12)
    m.segment((0.72, 0.33, 0.865), (0.68, 0.37, 1.05), 0.014, P + "darkmetal", 8)
    m.segment((0.681, 0.369, 1.046), (0.784, 0.421, 1.186), 0.014, P + "darkmetal", 8)
    m.ellipsoid(0.80, 0.43, 1.20, 0.105, 0.075, 0.055, P + "white", 12, 6)
    # First-cell papers and tabletop fixtures.
    block(m, (0.71, 0.91, 0.52, 0.70, 0.842, 0.853), P + "paper")
    # texture tiles are source-palette fields, isolated per material.
    colors = {
        "top": (125, 132, 132),
        "cabinet": (111, 115, 114),
        "metal": (133, 139, 139),
        "edge": (144, 147, 141),
        "maroon": (100, 47, 39),
        "blue": (24, 55, 104),
        "paper": (191, 190, 172),
        "green": (107, 126, 94),
        "darkmetal": (45, 47, 46),
        "white": (205, 204, 190),
    }
    for key, rgb in colors.items():
        im = Image.new("RGBA", (16, 16), (*rgb, 255))
        images[P + key] = im
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    expected, digest = SOURCE[name]
    if (
        tuple(values) != expected
        or hashlib.sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError("Source identity changed: " + name)
    if props.get("CustomName") != "Table1" or props.get("GroupName") != "Hall":
        raise ValueError("Unexpected Hall table properties")
    if props.get("Facing") != "E":
        raise ValueError("Unexpected facing")
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Both exact Hall table sources are required")
    for n, (v, h) in SOURCE.items():
        sv, si = source_art[n]
        if tuple(sv) != v or hashlib.sha256(si.tobytes()).hexdigest() != h:
            raise ValueError("Family source identity changed: " + n)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = whole(images)
    mesh = MeshWithAdjustedHeight(mesh, 0.60).transformed(dx=-gx - 0.5, dy=-gy - 0.5)
    section = partition(mesh, dict(props, _GridCells=[(0, 0), (0, 1)]))
    if section.triangles() > 5000:
        raise ValueError("triangle budget")
    return (
        section,
        "Two-cell steel hall desk with one drawer pedestal, open tubular frame, books, papers and two desk lamps",
    )


def MeshWithAdjustedHeight(mesh, factor):
    adjusted = Mesh()
    for points, material, uv in mesh.faces:
        adjusted.face([(x, y, z * factor) for x, y, z in points], material, uv)
    return adjusted
