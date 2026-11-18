"""Measured source portraits on continuous carved frames and wall backings."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

K = 78.383666
SPECS = {
    "shisan_rpd7_37": (
        "E",
        0,
        -0.455,
        ((4, 173), (38, 156), (51, 209), (16, 230)),
        ((11, 182), (34, 168), (43, 208), (19, 219)),
        (112, 88, 54),
    ),
    "shisan_rpd7_38": (
        "S",
        1,
        -0.455,
        ((66, 54), (112, 61), (124, 133), (79, 122)),
        ((75, 65), (106, 71), (116, 122), (84, 115)),
        (163, 153, 111),
    ),
    "shisan_rpd7_39": (
        "S",
        1,
        -0.455,
        ((83, 64), (117, 80), (117, 136), (83, 120)),
        ((88, 71), (114, 83), (114, 128), (88, 118)),
        (159, 143, 83),
    ),
}


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def point(pixel, axis, depth):
    u, v = pixel
    if axis == 0:
        x = depth
        y = x + 1 - u / 64
    else:
        y = depth
        x = (u - 64) / 64 + y
    return (x, y, (224 + 32 * (x + y) - v) / K)


def normal(points):
    a, b, c = points[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    d = math.sqrt(sum(x * x for x in n))
    return tuple(x / d for x in n)


def source_face(mesh, points, source, images, key, fallback):
    projected = [project(p) for p in points]
    x0 = math.floor(min(p[0] for p in projected)) - 1
    y0 = math.floor(min(p[1] for p in projected)) - 1
    x1 = math.ceil(max(p[0] for p in projected)) + 1
    y1 = math.ceil(max(p[1] for p in projected)) + 1
    size = (x1 - x0 + 1, y1 - y0 + 1)
    n = normal(points)
    shade = 0.65 + 0.35 * max(0, sum(n[i] * (0.3, 0.4, 0.8660254)[i] for i in range(3)))
    if key not in images:
        tex = Image.new("RGBA", size)
        for j in range(size[1]):
            for i in range(size[0]):
                x = x0 + i
                y = y0 + j
                p = (
                    source.getpixel((x, y))
                    if 0 <= x < source.width and 0 <= y < source.height
                    else (*fallback, 0)
                )
                # The silhouette belongs to the solid frame; antialiased margins
                # must not paint the wood black or punch transparent edge holes.
                rgb = p[:3] if p[3] >= 96 else fallback
                tex.putpixel(
                    (i, j), tuple(min(255, round(c / shade)) for c in rgb) + (255,)
                )
        images[key] = tex
    uv = [
        ((u - x0 - 0.5) / (size[0] - 1), (v - y0 - 0.5) / (size[1] - 1))
        for u, v in projected
    ]
    mesh.face(points, key, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in SPECS:
        return None
    facing, axis, depth, outer_pixels, inner_pixels, wood = SPECS[name]
    if props.get("Facing") != facing or props.get("MoveType") != "WallObject":
        raise ValueError("Unexpected source portrait placement")
    source = Image.new("RGBA", tuple(values[-2:]))
    source.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    prefix = "art_room_measured_" + name + "_"
    outer = [point(p, axis, depth) for p in outer_pixels]
    inner = [point(p, axis, depth) for p in inner_pixels]

    # Lateral coordinates stay fixed through the real frame thickness.
    def at_depth(p, d):
        q = list(p)
        q[axis] = d
        return tuple(q)

    middle = []
    for a, b in zip(outer, inner):
        q = tuple(a[k] + 0.72 * (b[k] - a[k]) for k in range(3))
        middle.append(at_depth(q, depth + 0.003))
    photo = [at_depth(p, depth - 0.012) for p in inner]
    center = tuple(sum(p[k] for p in outer) / 4 for k in range(3))
    back = [
        at_depth(tuple(center[k] + 0.94 * (p[k] - center[k]) for k in range(3)), -0.5)
        for p in outer
    ]
    edge = prefix + "observed_wood_edge"
    rear = prefix + "inferred_backing"
    if edge not in images:
        # A clean strip of this frame supplies edge grain; no portrait pixels.
        strip = []
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source.getpixel((x, y))
                if (
                    a >= 220
                    and r > b * 1.25
                    and g > b * 1.12
                    and abs(r - wood[0]) < 45
                    and abs(g - wood[1]) < 45
                ):
                    strip.append((r, g, b))
        color = (
            tuple(round(median([p[k] for p in strip])) for k in range(3))
            if strip
            else wood
        )
        images[edge] = Image.new("RGBA", (4, 4), color + (255,))
        images[rear] = Image.new(
            "RGBA", (4, 4), tuple(round(c * 0.68) for c in color) + (255,)
        )
    mesh = Mesh()
    uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    for i in range(4):
        j = (i + 1) % 4
        for label, a, b in [("outer", outer, middle), ("inner", middle, inner)]:
            source_face(
                mesh,
                [a[i], a[j], b[j], b[i]],
                source,
                images,
                prefix + label + str(i),
                wood,
            )
        mesh.face([inner[i], inner[j], photo[j], photo[i]], edge, uv)
        mesh.face([outer[j], outer[i], back[i], back[j]], edge, uv)
    source_face(mesh, photo, source, images, prefix + "original_print", (12, 12, 10))
    mesh.face(list(reversed(back)), rear, uv)
    return (
        mesh,
        "continuous source-carved frame, recessed original print and finite wall-contact backing",
    )
