"""HavenFall's bookcase door and its slid-open positions."""

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_bookcase_door_"
COLORS = {
    "wood": (125, 76, 42),
    "dark": (87, 52, 34),
    "woodedge": (132, 85, 53),
    "paper": (192, 179, 151),
    "red": (122, 65, 45),
    "blue": (49, 77, 81),
    "green": (74, 88, 63),
    "grey": (75, 70, 70),
    "brass": (115, 103, 72),
}


def book(mesh, x, y, z, width, height, depth, lean, cover):
    front = x + 0.078
    back = front - depth
    y1 = y + width

    def solid(x0, x1, y0, y1, z0, z1, key):
        part = Mesh()
        part.box(x0, x1, y0, y1, z0, z1, PREFIX + key)
        mesh.faces.extend(
            ([(x, y + lean * (zz - z), zz) for x, y, zz in points], role, uv)
            for points, role, uv in part.faces
        )

    solid(back, front, y, y1, z, z + height, cover)
    solid(
        back - 0.002,
        front - 0.014,
        y + 0.010,
        y1 - 0.008,
        z + 0.012,
        z + height - 0.009,
        "paper",
    )
    for h in (0.19, 0.79):
        zz = z + h * height
        solid(
            front - 0.006,
            front + 0.004,
            y + 0.003,
            y1 - 0.002,
            zz - 0.006,
            zz + 0.005,
            "brass",
        )


def bookcase(opened):
    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, role):
        m.box(x0, x1, y0, y1, z0, z1, PREFIX + role)

    x = -0.511
    # Both door states share the same frame and the same floor and ceiling rails.
    for y in (-0.519, 0.487):
        box(x - 0.080, x + 0.040, y, y + 0.027, 0, 2.477, "woodedge")
    box(x - 0.072, x + 0.048, -0.520, 0.514, 0, 0.052, "woodedge")
    box(x - 0.071, x + 0.048, -0.521, 0.516, 2.422, 2.479, "woodedge")
    start = -0.227 if opened else -0.500
    end = 0.505
    door_depth = 0.012 if opened else 0
    box(
        x - 0.142 + door_depth, x - 0.089 + door_depth, start, end, 0.038, 2.443, "dark"
    )
    box(
        x - 0.097 + door_depth,
        x + 0.063 + door_depth,
        start,
        start + 0.032,
        0.026,
        2.452,
        "woodedge",
    )
    box(
        x - 0.097 + door_depth,
        x + 0.067 + door_depth,
        end - 0.031,
        end,
        0.028,
        2.449,
        "woodedge",
    )
    divider = start + (end - start) * 0.468
    box(
        x - 0.090 + door_depth,
        x + 0.057 + door_depth,
        divider - 0.015,
        divider + 0.017,
        0.033,
        2.435,
        "wood",
    )
    rows = (0.050, 0.393, 0.739, 1.087, 1.443, 1.793, 2.139)
    layouts = (
        ((), (0.14, 0.31, 0.72, 0.84)),
        ((0.15, 0.36, 0.66), (0.18, 0.32)),
        ((0.17, 0.33, 0.44), (0.18, 0.49, 0.61)),
        ((0.16, 0.28, 0.41, 0.54), (0.25, 0.41, 0.55)),
        ((0.12, 0.25), ()),
        ((0.11, 0.28, 0.40), (0.74, 0.87)),
        ((0.14, 0.26, 0.39), ()),
    )
    swatches = ("red", "blue", "green", "grey", "wood", "green", "grey")
    for i, (z, bays) in enumerate(zip(rows, layouts)):
        box(
            x - 0.107 + door_depth,
            x + 0.056 + door_depth,
            start + 0.014,
            end - 0.014,
            z - 0.022,
            z + 0.022,
            "wood",
        )
        box(
            x + 0.055 + door_depth,
            x + 0.071 + door_depth,
            start + 0.011,
            end - 0.009,
            z - 0.019,
            z + 0.006,
            "woodedge",
        )
        for j, (lo, hi, readings) in enumerate(
            (
                (start + 0.035, divider - 0.032, bays[0]),
                (divider + 0.026, end - 0.052, bays[1]),
            )
        ):
            for k, pos in enumerate(readings):
                width = 0.036 + 0.007 * ((i + 2 * k + j) % 3)
                yy = lo + (hi - lo - width) * pos
                height = 0.137 + 0.051 * ((i + k * 3 + j) % 3)
                depth = 0.082 + 0.019 * ((i + 2 * k) % 3)
                lean = (
                    (-0.15 if (i + k) % 5 == 0 else 0.118)
                    if (i + j + k) % 3 == 0
                    else 0
                )
                book(
                    m,
                    x - 0.010 + door_depth,
                    yy,
                    z + 0.018,
                    width,
                    height,
                    depth,
                    lean,
                    swatches[(2 * i + k + 3 * j) % len(swatches)],
                )
    box(
        x + 0.068 + door_depth,
        x + 0.078 + door_depth,
        start + 0.036,
        start + 0.093,
        1.073,
        1.172,
        "brass",
    )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in {
        f"HavenFall-doors-01_{n}" for n in (116, 117, 118, 119)
    }:
        return None
    n = int(name.rsplit("_", 1)[1])
    for role, rgb in COLORS.items():
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))
    m = bookcase(n >= 118)
    # Recess the frame into the wall while keeping its measured opening at ground level.
    face_plane = -0.4625
    m.faces = [
        (
            [
                (
                    x,
                    y + (x - face_plane),
                    z + (x - face_plane) * 0.816497 * min(1, z / 0.22),
                )
                for x, y, z in points
            ],
            role,
            uv,
        )
        for points, role, uv in m.faces
    ]
    if n % 2:
        m.faces = [
            ([(y, x, z) for x, y, z in reversed(points)], role, uv[::-1])
            for points, role, uv in m.faces
        ]
    paint_observed_faces(m, name, values, image, images)
    return (
        m,
        "Timber bookcase door with separate shelf rows, hardcovers, and a real sliding doorway opening",
    )
