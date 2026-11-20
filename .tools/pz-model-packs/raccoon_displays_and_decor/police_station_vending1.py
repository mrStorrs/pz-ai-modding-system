"""Source-fitted four-facing vending machine with separate structural surfaces."""

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd6_{i}" for i in range(56, 60)}
PREFIX = "police_vending1_"
FACING = {
    "shisan_rpd6_56": "S",
    "shisan_rpd6_57": "E",
    "shisan_rpd6_58": "N",
    "shisan_rpd6_59": "W",
}
ROTATION = {"S": 0, "E": -90, "N": 180, "W": 90}


def _patch(image, quad, size, label, offsets):
    patch = image.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in quad for v in p),
        Image.Resampling.BICUBIC,
    )
    if patch.getchannel("A").getextrema()[0] < 220:
        raise ValueError("Source finish crop crosses transparent pixels: " + label)
    patch.putalpha(255)
    return patch


def _textures(images, art):
    keys = {
        k: PREFIX + k
        for k in (
            "front_S",
            "front_E",
            "stone",
            "side",
            "top",
            "back",
            "black",
            "steel",
            "foot",
        )
    }
    if all(k in images for k in keys.values()):
        return keys
    s = art["shisan_rpd6_56"][1]
    e = art["shisan_rpd6_57"][1]
    n = art["shisan_rpd6_58"][1]
    w = art["shisan_rpd6_59"][1]
    # Quad order is upper-left, lower-left, lower-right, upper-right.
    front_s = _patch(
        s,
        [(3, 25), (7, 133), (62, 143), (60, 42)],
        (96, 128),
        "S front",
        art["shisan_rpd6_56"][0][4:6],
    )
    front_e = _patch(
        e,
        [(31, 47), (32, 155), (80, 138), (82, 36)],
        (96, 128),
        "E front",
        art["shisan_rpd6_57"][0][4:6],
    )
    side = _patch(
        s,
        [(64, 45), (63, 158), (84, 143), (84, 36)],
        (48, 128),
        "S cabinet side",
        art["shisan_rpd6_56"][0][4:6],
    )
    top = _patch(
        s,
        [(27, 14), (5, 23), (55, 39), (73, 31)],
        (96, 48),
        "cabinet top",
        art["shisan_rpd6_56"][0][4:6],
    )
    # Sample the stone from the actual large exterior casing panels and keep its mottling.
    stone_pixels = []
    for image in (n, w, s, e):
        for r, g, b, a in image.getdata():
            if (
                a > 220
                and r > 80
                and r < 230
                and g > 70
                and g < 225
                and b > 55
                and b < 210
                and max(r, g, b) - min(r, g, b) < 75
            ):
                stone_pixels.append((r, g, b))
    if not stone_pixels:
        raise ValueError("No opaque stone casing samples")
    med = tuple(
        sorted(p[c] for p in stone_pixels)[len(stone_pixels) // 2] for c in range(3)
    )
    # A real source crop supplies the back finish; the small color tile only finishes hidden edges.
    back = _patch(
        n,
        [(10, 31), (10, 134), (70, 153), (75, 39)],
        (64, 128),
        "N rear casing",
        art["shisan_rpd6_58"][0][4:6],
    )
    images[keys["front_S"]] = front_s
    images[keys["front_E"]] = front_e
    images[keys["stone"]] = Image.new("RGBA", (32, 32), med + (255,))
    images[keys["side"]] = side
    images[keys["top"]] = top
    images[keys["back"]] = back
    images[keys["black"]] = Image.new("RGBA", (16, 16), (34, 34, 32, 255))
    images[keys["steel"]] = Image.new("RGBA", (16, 16), (133, 137, 132, 255))
    images[keys["foot"]] = Image.new("RGBA", (16, 16), (48, 48, 44, 255))
    return keys


def _prism(mesh, bounds, mats):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    names = ("bottom", "top", "rear", "front", "left", "right")
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    for points, name in zip(faces, names):
        mesh.face(points, mats[name], uv)


def _source_world(sx, sy, y_front=0.025):
    x = (sx - 64) / 64 + y_front
    z = (224 + 32 * (x + y_front) - sy) / 78.383666
    return (x, y_front, z)


def _front_panel(mesh, values, material):
    # Source quadrilateral and geometry both use UL, LL, LR, UR order.
    face_quad = [(3, 25), (2, 126), (62, 143), (60, 42)]
    ox, oy = values[4:6]
    corners = [_source_world(ox + x, oy + y) for x, y in face_quad]
    # Reverse into positive-Y outward winding, retaining the rectified print direction.
    points = [corners[1], corners[0], corners[3], corners[2]]
    back = [(x, y - 0.02, z) for x, y, z in points]
    mesh.face(points, material, [(0, 1), (0, 0), (1, 0), (1, 1)])
    mesh.face(list(reversed(back)), material, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [points[i], back[i], back[j], points[j]],
            "police_vending1_black",
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four vending-machine views are required")
    facing = FACING[name]
    if (
        props.get("Facing") != facing
        or props.get("CustomName") != "vending machine1"
        or props.get("GroupName") != "Police station"
    ):
        raise ValueError("Unexpected vending-machine source metadata: " + name)
    if (
        props.get("ContainerCapacity") != "100"
        or props.get("container") != "vendingpop"
        or props.get("ItemHeight") != "61"
    ):
        raise ValueError("Vending-machine gameplay properties changed")
    t = _textures(images, source_art)
    m = Mesh()
    # Source projection places the main body from x=-.40 to .53 and y=-.42 to 0.
    _prism(
        m,
        (-0.40, 0.53, -0.42, 0, 0.10, 1.75),
        {
            "bottom": t["foot"],
            "top": t["stone"],
            "rear": t["back"],
            "front": t["black"],
            "left": t["stone"],
            "right": t["side"],
        },
    )
    # Limestone cap, with the original textured top surface and a narrow lower lip.
    _prism(
        m,
        (-0.42, 0.55, -0.44, 0.02, 1.70, 1.82),
        {
            "bottom": t["stone"],
            "top": t["top"],
            "rear": t["stone"],
            "front": t["stone"],
            "left": t["stone"],
            "right": t["side"],
        },
    )
    # Four steel feet connect the box to the floor with a small visible shadow gap.
    for x in (-0.34, 0.39):
        for y in (-0.35, -0.06):
            _prism(
                m,
                (x, x + 0.055, y, y + 0.055, 0, 0.10),
                {
                    k: t["foot"]
                    for k in ("bottom", "top", "rear", "front", "left", "right")
                },
            )
    # Separate dark lower kick rail and front border are physical, not painted shadows.
    _prism(
        m,
        (-0.39, 0.52, -0.01, 0.018, 0.10, 0.16),
        {k: t["black"] for k in ("bottom", "top", "rear", "front", "left", "right")},
    )
    if facing in ("S", "E"):
        geometry_values = source_art["shisan_rpd6_56"][0]
        _front_panel(m, geometry_values, t["front_" + facing])
        # The original source print contains the glass, two stocked rows, illuminated sign,
        # delivery hatch and coin hardware; the fitted image is the actual front treatment.
    m = m.transformed(ROTATION[facing])
    return (
        m,
        "Four-facing limestone-and-metal vending cabinet with fitted original product-front artwork, source-textured top/side/back, connected floor feet, and solid service body",
    )
