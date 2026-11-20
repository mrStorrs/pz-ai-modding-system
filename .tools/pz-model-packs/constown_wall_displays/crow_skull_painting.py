"""Finite source-fitted Crow and Skull wall paintings for Constown."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = ("pineville_tiles_02_6", "pineville_tiles_02_7")
PREFIX = "constown_crow_skull_painting_"
K = 78.383666
WALL = -0.5
FRONT = -0.455
SPECS = {
    "pineville_tiles_02_6": {
        "facing": "E",
        "outer": [(11, 70), (47, 53), (47, 105), (11, 122)],
        "inner": [(17, 76), (42, 63), (42, 102), (17, 115)],
    },
    "pineville_tiles_02_7": {
        "facing": "S",
        "outer": [(76, 50), (114, 69), (114, 123), (76, 104)],
        "inner": [(81, 58), (106, 70), (106, 114), (81, 101)],
    },
}


def _point(pixel, facing, plane):
    u, v = pixel
    if facing == "S":
        x = (u - 64) / 64 + plane
        y = plane
    else:
        x = plane
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def _uv(p):
    u, v = _project(p)
    return (u / 127.0, v / 255.0)


def _bounds(points, facing):
    if facing == "S":
        q = [p[0] for p in points]
    else:
        q = [p[1] for p in points]
    return min(q), max(q), min(p[2] for p in points), max(p[2] for p in points)


def _expose(image, normal):
    shade = 0.65 + 0.35 * normal
    pix = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pix[x, y]
            pix[x, y] = (
                min(255, round(r / shade)),
                min(255, round(g / shade)),
                min(255, round(b / shade)),
                255,
            )
    return image


def _fields(name, image, values, images, facing):
    source_key = PREFIX + name + "_source_field"
    side_key = PREFIX + name + "_sampled_frame_edge"
    back_key = PREFIX + name + "_opaque_reverse"
    if source_key in images:
        return source_key, side_key, back_key
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    spec = SPECS[name]
    outer = spec["outer"]
    inner = spec["inner"]
    u0, u1 = min(p[0] for p in outer), max(p[0] for p in outer)
    v0, v1 = min(p[1] for p in outer), max(p[1] for p in outer)
    iu0, iu1 = min(p[0] for p in inner), max(p[0] for p in inner)
    iv0, iv1 = min(p[1] for p in inner), max(p[1] for p in inner)
    border = []
    paper = []
    src = full.load()
    for y in range(v0, v1 + 1):
        for x in range(u0, u1 + 1):
            r, g, b, a = src[x, y]
            if a < 220:
                continue
            if x < iu0 or x > iu1 or y < iv0 or y > iv1:
                # Restrict finish samples to the physical painted frame footprint.
                if max(r, g, b) < 150 and r >= g - 16 and g >= b - 22:
                    border.append((r, g, b))
            else:
                if a >= 220 and min(r, g, b) > 90:
                    paper.append((r, g, b))

    def med(items, fallback):
        if not items:
            return fallback
        return tuple(sorted(c[i] for c in items)[len(items) // 2] for i in range(3))

    wood = med(border, (59, 53, 44))
    paper_base = med(paper, (196, 194, 184))
    opaque = Image.new("RGBA", full.size, (*wood, 255))
    opaque.alpha_composite(full)
    normal = 0.4 if facing == "S" else 0.3
    images[source_key] = _expose(opaque, normal)
    images[side_key] = Image.new("RGBA", (12, 12), (*wood, 255))
    images[back_key] = Image.new(
        "RGBA",
        (16, 16),
        (
            max(0, round(wood[0] * 0.76)),
            max(0, round(wood[1] * 0.76)),
            max(0, round(wood[2] * 0.76)),
            255,
        ),
    )
    # Keep the print texture's antialiased edge opaque; the source mask never controls geometry.
    paperfield = Image.new("RGBA", full.size, (*paper_base, 255))
    paperfield.alpha_composite(full)
    images[PREFIX + name + "_source_print"] = _expose(paperfield, normal)
    return source_key, side_key, back_key


def _mesh(name, props, values, image, images):
    spec = SPECS[name]
    facing = spec["facing"]
    front_key, edge_key, back_key = _fields(name, image, values, images, facing)
    print_key = PREFIX + name + "_source_print"
    axis = 1 if facing == "S" else 0
    outer = [_point(p, facing, FRONT) for p in spec["outer"]]
    inner = [_point(p, facing, FRONT) for p in spec["inner"]]
    ou0, ou1, oz0, oz1 = _bounds(outer, facing)
    iu0, iu1, iz0, iz1 = _bounds(inner, facing)
    otop = sum(p[2] for p in outer[:2]) / 2
    obottom = sum(p[2] for p in outer[2:]) / 2
    itop = sum(p[2] for p in inner[:2]) / 2
    ibottom = sum(p[2] for p in inner[2:]) / 2
    if facing == "S":
        outer_front = [
            (ou0, FRONT, otop),
            (ou1, FRONT, otop),
            (ou1, FRONT, obottom),
            (ou0, FRONT, obottom),
        ]
        inner_front = [
            (iu0, FRONT, itop),
            (iu1, FRONT, itop),
            (iu1, FRONT, ibottom),
            (iu0, FRONT, ibottom),
        ]
    else:
        # Source U grows as world Y falls, so the screen-left corner is the high-Y corner.
        outer_front = [
            (FRONT, ou1, otop),
            (FRONT, ou0, otop),
            (FRONT, ou0, obottom),
            (FRONT, ou1, obottom),
        ]
        inner_front = [
            (FRONT, iu1, itop),
            (FRONT, iu0, itop),
            (FRONT, iu0, ibottom),
            (FRONT, iu1, ibottom),
        ]
    inset_plane = FRONT - 0.008
    outer_back = [
        tuple(WALL if i == axis else p[i] for i in range(3)) for p in outer_front
    ]
    inner_inset = [
        tuple(inset_plane if i == axis else p[i] for i in range(3)) for p in inner_front
    ]
    m = Mesh()

    # One connected stepped shell removes coplanar rail/backer overlaps and carries the print.
    def add(points, material, uv=None):
        m.face(points, material, uv)

    # Rear board is a single opaque rectangle exactly on the support wall.
    add(list(reversed(outer_back)), back_key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Four outer sides wrap the opaque panel to the front perimeter.
    for i in range(4):
        j = (i + 1) % 4
        add(
            [outer_front[i], outer_back[i], outer_back[j], outer_front[j]],
            edge_key,
            None,
        )
    # Source-projected frame face is a clean annulus with no overlapping coplanar rails.
    for i in range(4):
        j = (i + 1) % 4
        quad = [outer_front[i], outer_front[j], inner_front[j], inner_front[i]]
        add(quad, front_key, [_uv(p) for p in quad])
    # The inset reveals connect the frame opening to the finite printed panel.
    for i in range(4):
        j = (i + 1) % 4
        add(
            [inner_front[i], inner_front[j], inner_inset[j], inner_inset[i]],
            edge_key,
            None,
        )
    add(inner_inset, print_key, [_uv(p) for p in inner_inset])
    m.authored_parts = [("complete_stepped_painting_shell", 0, len(m.faces))]
    return m, front_key, print_key, (ou0, ou1, obottom, otop), (iu0, iu1, ibottom, itop)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        name not in SPECS
        or props.get("CustomName") != "Painting"
        or props.get("MoveType") != "WallObject"
    ):
        raise ValueError(f"Unexpected Crow and Skull metadata: {name}")
    if props.get("Facing") != SPECS[name]["facing"]:
        raise ValueError(f"Facing differs from exact source: {name}")
    if source_art is not None and name not in source_art:
        raise ValueError("Missing original source variant")
    m, _, _, _, _ = _mesh(name, props, values, image, images)
    return (
        m,
        "Finite framed Crow and Skull print with a solid opaque back reaching the source-facing wall plane",
    )
