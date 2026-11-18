"""Finite source-shaped gilt portrait bodies with raised inner frame lips."""

from statistics import median
from PIL import Image, ImageDraw
from model_geometry import Mesh
from raccoon_rpd_police_badge import _contours, _ear, _area

OWNER = "RaccoonCityB42"
NAMES = {"shisan_poster_52", "shisan_poster_53"}
K = 78.383666
AXES = {"shisan_poster_52": 1, "shisan_poster_53": 0}
PHOTO = {
    "shisan_poster_52": ((74, 20), (114, 42), (114, 131), (74, 111)),
    "shisan_poster_53": ((13, 42), (54, 21), (54, 116), (13, 137)),
}
BASE = -0.458
FRONT = -0.454


def point(u, v, axis, depth=BASE):
    if axis == 1:
        x, y = (u - 64) / 64 + depth, depth
    else:
        x, y = depth, depth - (u - 64) / 64
    return x, y, (224 + 32 * (x + y) - v) / K


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def simple_rings(mask):
    result = []
    pending = _contours(mask)
    while pending:
        ring = pending.pop()
        seen = {}
        for j, p in enumerate(ring):
            if p in seen:
                i = seen[p]
                for part in (ring[i:j], ring[j:] + ring[:i]):
                    if len(part) >= 3 and abs(_area(part)) > 4:
                        pending.append(part)
                break
            seen[p] = j
        else:
            if _area(ring) > 0:
                result.append(ring)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    return build_frame(name, props, values, image, images, AXES[name], PHOTO[name])


def build_frame(name, props, values, image, images, axis, photo, prefix=None):
    if props.get("Facing") != ("S" if axis == 1 else "E"):
        raise ValueError("Portrait facing changed")
    source = Image.new("RGBA", tuple(values[-2:]))
    source.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    prefix = prefix or "xianbei_closed_" + name + "_"
    key = prefix + "source"
    edge = prefix + "gilt_edge"
    backkey = prefix + "hidden_back"
    x0, y0 = values[4] - 1, values[5] - 1
    size = (image.width + 2, image.height + 2)
    mask = source.getchannel("A").point(lambda a: 255 if a >= 64 else 0)
    rings = simple_rings(mask)
    if not rings:
        raise ValueError("No coherent portrait silhouette")
    portrait_mask = Image.new("L", source.size)
    ImageDraw.Draw(portrait_mask).polygon(photo, fill=255)
    if key not in images:
        gilt = []
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source.getpixel((x, y))
                if (
                    not portrait_mask.getpixel((x, y))
                    and a >= 220
                    and r > g * 1.05
                    and g > b * 1.3
                ):
                    gilt.append((r, g, b))
        if not gilt:
            raise ValueError("No observed gilt finish")
        color = tuple(round(median(p[c] for p in gilt)) for c in range(3))
        images[edge] = Image.new("RGBA", (4, 4), color + (255,))
        images[backkey] = Image.new(
            "RGBA", (4, 4), tuple(round(c * 0.58) for c in color) + (255,)
        )
        tex = Image.new("RGBA", size)
        shade = 0.79 if axis == 1 else 0.755
        for y in range(size[1]):
            for x in range(size[0]):
                u, v = x + x0, y + y0
                p = (
                    source.getpixel((u, v))
                    if 0 <= u < source.width and 0 <= v < source.height
                    else (0, 0, 0, 0)
                )
                rgb = p[:3] if p[3] >= 32 else color
                tex.putpixel(
                    (x, y), tuple(min(255, round(c / shade)) for c in rgb) + (255,)
                )
        images[key] = tex

    def uv(p):
        u, v = project(p)
        return ((u - x0 - 0.5) / (size[0] - 1), (v - y0 - 0.5) / (size[1] - 1))

    m = Mesh()

    def face(ps, material, printed=False):
        m.face(ps, material, [uv(p) for p in ps] if printed else [(0.5, 0.5)] * len(ps))

    for ring in rings:
        outer = [point(u, v, axis) for u, v in ring]
        center = tuple(sum(p[j] for p in outer) / len(outer) for j in range(3))

        def level(scale, depth):
            return [
                tuple(
                    depth if j == axis else center[j] + scale * (p[j] - center[j])
                    for j in range(3)
                )
                for p in outer
            ]

        inner = level(0.985, FRONT)
        back = level(0.90, -0.5)
        for a, b, c in _ear(ring):
            face([inner[a], inner[b], inner[c]], key, True)
            face([back[c], back[b], back[a]], backkey)
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            face([inner[j], inner[i], outer[i], outer[j]], key, True)
            face([outer[j], outer[i], back[i], back[j]], edge)
    # A continuous annular lip raises the observed inner moulding above the print.
    pixels = photo
    cx = sum(p[0] for p in pixels) / 4
    cy = sum(p[1] for p in pixels) / 4
    inner = [point(u, v, axis, FRONT) for u, v in pixels]
    outside = [
        point(cx + 1.08 * (u - cx), cy + 1.08 * (v - cy), axis, FRONT)
        for u, v in pixels
    ]

    def depth(ps, d):
        return [tuple(d if j == axis else p[j] for j in range(3)) for p in ps]

    a = depth(outside, -0.444)
    b = depth(inner, -0.446)
    c = depth(inner, -0.456)
    d = depth(outside, -0.456)
    for i in range(4):
        j = (i + 1) % 4
        face([a[i], a[j], b[j], b[i]], key, True)
        face([d[j], d[i], c[i], c[j]], edge)
        face([a[i], d[i], d[j], a[j]], edge)
        face([b[j], c[j], c[i], b[i]], edge)
    return (
        m,
        "Closed source-contoured gilt frame with recessed original portrait, raised inner lip and finite wall-contact backing; rear construction inferred",
    )
