"""Finite source-fitted Cuckoo wall paintings for Constown."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = ("pineville_artworks_8", "pineville_artworks_9")
PREFIX = "constown_cuckoo_painting_"
K = 78.383666
WALL = -0.5
FRONT = -0.455
SPECS = {
    "pineville_artworks_8": {
        "facing": "E",
        "outer": [(14, 75), (49, 59), (49, 121), (14, 136)],
        "inner": [(18, 83), (45, 70), (45, 115), (18, 128)],
    },
    "pineville_artworks_9": {
        "facing": "S",
        "outer": [(80, 59), (115, 75), (115, 136), (80, 121)],
        "inner": [(84, 68), (111, 81), (111, 126), (84, 113)],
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
    return (x, y, (224 + 32 * (x + y) - v) / K)


def _project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def _uv(p):
    u, v = _project(p)
    return (u / 127.0, v / 255.0)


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
    edge_key = PREFIX + name + "_sampled_frame_edge"
    back_key = PREFIX + name + "_opaque_reverse"
    if source_key in images:
        return source_key, edge_key, back_key
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    spec = SPECS[name]
    outer, inner = spec["outer"], spec["inner"]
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
                if max(r, g, b) < 160 and r >= g - 20 and g >= b - 24:
                    border.append((r, g, b))
            elif min(r, g, b) > 100:
                paper.append((r, g, b))

    def median_rgb(pixels, fallback):
        if not pixels:
            return fallback
        return tuple(sorted(c[i] for c in pixels)[len(pixels) // 2] for i in range(3))

    frame = median_rgb(border, (58, 52, 45))
    paperbase = median_rgb(paper, (198, 197, 191))
    opaque = Image.new("RGBA", full.size, (*frame, 255))
    opaque.alpha_composite(full)
    normal = 0.4 if facing == "S" else 0.3
    images[source_key] = _expose(opaque, normal)
    images[edge_key] = Image.new("RGBA", (12, 12), (*frame, 255))
    images[back_key] = Image.new(
        "RGBA", (16, 16), tuple(round(c * 0.76) for c in frame) + (255,)
    )
    printfield = Image.new("RGBA", full.size, (*paperbase, 255))
    printfield.alpha_composite(full)
    images[PREFIX + name + "_source_print"] = _expose(printfield, normal)
    return source_key, edge_key, back_key


def _mesh(name, values, image, images):
    spec = SPECS[name]
    facing = spec["facing"]
    front_key, edge_key, back_key = _fields(name, image, values, images, facing)
    print_key = PREFIX + name + "_source_print"
    axis = 1 if facing == "S" else 0
    outer_front = [_point(p, facing, FRONT) for p in spec["outer"]]
    inner_front = [_point(p, facing, FRONT) for p in spec["inner"]]
    inset = FRONT - 0.008
    outer_back = [
        tuple(WALL if i == axis else p[i] for i in range(3)) for p in outer_front
    ]
    inner_print = [
        tuple(inset if i == axis else p[i] for i in range(3)) for p in inner_front
    ]
    m = Mesh()
    # This single closed stepped shell has no duplicate rail/backing faces.
    m.face(list(reversed(outer_back)), back_key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        j = (i + 1) % 4
        m.face([outer_front[i], outer_back[i], outer_back[j], outer_front[j]], edge_key)
    for i in range(4):
        j = (i + 1) % 4
        quad = [outer_front[i], outer_front[j], inner_front[j], inner_front[i]]
        m.face(quad, front_key, [_uv(p) for p in quad])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [inner_front[i], inner_front[j], inner_print[j], inner_print[i]], edge_key
        )
    m.face(inner_print, print_key, [_uv(p) for p in inner_print])
    m.authored_parts = [("complete_stepped_painting_shell", 0, len(m.faces))]
    return m, front_key, print_key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "Painting" or props.get("MoveType") != "WallObject":
        raise ValueError(f"Unexpected Cuckoo painting metadata: {name}")
    if props.get("Facing") != SPECS[name]["facing"]:
        raise ValueError(f"Facing differs from exact source: {name}")
    if source_art is not None and name not in source_art:
        raise ValueError("Missing original source variant")
    mesh, _, _ = _mesh(name, values, image, images)
    return (
        mesh,
        "Closed finite framed Cuckoo print with source-sampled image, inset reveal and full wall-contact rear face",
    )
