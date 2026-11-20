"""Finite L-shaped counter corner matched to HavenFall ESHF_messy corner03."""

from PIL import Image

from model_geometry import Mesh


PREFIX = "hf_counter_corner24_"
CAMERA_Z = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
NAMES = {f"HavenFall-conuters-01_{i}" for i in (24, 26, 28, 30)}


def _source_finish(name, values, image, images, suffix, exposure):
    key = PREFIX + "source_" + name + "_" + suffix
    if key not in images:
        source = image.convert("RGBA")
        opaque = [p[:3] for p in source.getdata() if p[3] >= 128]
        base = tuple(
            round(sum(p[c] for p in opaque) / max(1, len(opaque))) for c in range(3)
        )
        canvas = Image.new("RGBA", (128, 256), base + (255,))
        canvas.alpha_composite(source, (int(values[4]), int(values[5])))
        crop = canvas.crop((0, 112, 128, 256))
        rgb = crop.convert("RGB").point(lambda value: min(255, round(value * exposure)))
        images[key] = Image.merge("RGBA", (*rgb.split(), crop.getchannel("A")))
    return key


def _plain_wood(name, image, images):
    key = PREFIX + "wood_" + name
    if key not in images:
        rgba = image.convert("RGBA")

        def luminance(pixel):
            return 0.299 * pixel[0] + 0.587 * pixel[1] + 0.114 * pixel[2]

        def deviation(values):
            mean = sum(values) / len(values)
            return (sum((value - mean) ** 2 for value in values) / len(values)) ** 0.5

        candidates = []
        for y in range(int(rgba.height * 0.52), int(rgba.height * 0.83) - 15, 2):
            for x in range(int(rgba.width * 0.12), int(rgba.width * 0.78) - 15, 2):
                patch_pixels = [
                    rgba.getpixel((xx, yy))
                    for yy in range(y, y + 16)
                    for xx in range(x, x + 16)
                ]
                if min(pixel[3] for pixel in patch_pixels) < 240:
                    continue
                values = [luminance(pixel) for pixel in patch_pixels]
                rows = [
                    sum(values[row * 16 : (row + 1) * 16]) / 16 for row in range(16)
                ]
                columns = [
                    sum(values[row * 16 + column] for row in range(16)) / 16
                    for column in range(16)
                ]
                candidates.append((deviation(columns) - 0.7 * deviation(rows), y, x))
        if not candidates:
            raise ValueError(f"No opaque source wood patch found for {name}")
        _, y, x = min(candidates)
        patch = rgba.crop((x, y, x + 16, y + 16))
        rgb = patch.convert("RGB").point(lambda value: min(255, round(value * 1.5)))
        images[key] = Image.merge("RGBA", (*rgb.split(), Image.new("L", (16, 16), 255)))
    return key


def _screen_uv(points):
    uv = []
    for x, y, z in points:
        sx = 64 + 64 * (x - y)
        sy = 224 + 32 * (x + y) - CAMERA_Z * z
        uv.append((max(0.0, min(1.0, sx / 128)), max(0.0, min(1.0, (sy - 112) / 144))))
    return uv


def _local_uv(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    horizontal = max((i for i in range(3) if i != 2), key=lambda i: spans[i])
    axes = [horizontal, 2]
    lows = [min(p[i] for p in points) for i in axes]
    widths = [max(spans[i], 1e-9) for i in axes]
    return [
        tuple(
            max(0.0, min(1.0, (p[a] - lo) / width))
            for a, lo, width in zip(axes, lows, widths)
        )
        for p in points
    ]


def _face(mesh, points, outward):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, "finish")


def _ring_vertices(outer, notch):
    return [
        (-outer, -outer),
        (notch, -outer),
        (outer, -outer),
        (outer, notch),
        (notch, notch),
        (notch, outer),
        (-outer, outer),
        (-outer, notch),
    ]


def _cap(mesh, outer, notch, z, normal_z):
    a, g, b, c, d, e, f, p = [(x, y, z) for x, y in _ring_vertices(outer, notch)]
    tiles = [(a, g, d, p), (p, d, e, f), (g, b, c, d)]
    for tile in tiles:
        _face(mesh, list(tile if normal_z > 0 else reversed(tile)), (0, 0, normal_z))


def _shell():
    mesh = Mesh()
    rings = [
        (0.000, 0.98),
        (0.045, 0.98),
        (0.045, 0.94),
        (0.090, 0.94),
        (0.770, 0.94),
        (0.770, 1.00),
        (0.867, 1.00),
    ]
    outer_size = 0.4805
    notch_size = 0.167
    scaled = [
        (
            z,
            outer_size * scale,
            notch_size * scale,
            _ring_vertices(outer_size * scale, notch_size * scale),
        )
        for z, scale in rings
    ]

    for (z0, _, _, low), (z1, _, _, high) in zip(scaled, scaled[1:]):
        if abs(z1 - z0) > 1e-10:
            for i in range(len(low)):
                j = (i + 1) % len(low)
                dx = low[j][0] - low[i][0]
                dy = low[j][1] - low[i][1]
                outward = (dy, -dx, 0)
                _face(
                    mesh,
                    [
                        (low[i][0], low[i][1], z0),
                        (low[j][0], low[j][1], z0),
                        (high[j][0], high[j][1], z1),
                        (high[i][0], high[i][1], z1),
                    ],
                    outward,
                )

    # An exposed ring makes the lower plinth and the overhanging top slab real.
    for z, scale_out, scale_in, normal_z in (
        (0.045, 0.98, 0.94, 1),
        (0.770, 1.00, 0.94, -1),
    ):
        outer = _ring_vertices(outer_size * scale_out, notch_size * scale_out)
        inner = _ring_vertices(outer_size * scale_in, notch_size * scale_in)
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            quad = [
                (outer[i][0], outer[i][1], z),
                (outer[j][0], outer[j][1], z),
                (inner[j][0], inner[j][1], z),
                (inner[i][0], inner[i][1], z),
            ]
            _face(mesh, quad, (0, 0, normal_z))

    _cap(mesh, outer_size * 0.98, notch_size * 0.98, 0.0, -1)
    _cap(mesh, outer_size, notch_size, 0.867, 1)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "Counter"
        or props.get("GroupName") != "ESHF_messy corner03"
    ):
        return None
    mesh = _shell().transformed(ROTATION.get(props.get("Facing", "S"), 0))
    projected = {
        0: _source_finish(name, values, image, images, "x", 1 / 0.755),
        1: _source_finish(name, values, image, images, "y", 1 / 0.790),
        2: _source_finish(name, values, image, images, "top", 1 / 0.953),
    }
    plain = _plain_wood(name, image, images)
    finished = []
    for points, _, _ in mesh.faces:
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(normal[i] * CAMERA[i] for i in range(3)) > 1e-9:
            axis = max(range(3), key=lambda i: abs(normal[i]))
            finished.append((points, projected[axis], _screen_uv(points)))
        else:
            finished.append((points, plain, _local_uv(points)))
    mesh.faces = finished
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "HavenFall ESHF_messy corner03 closed L-plan wood corner counter with open inside notch, integrated toe plinth, overhanging worktop, and opaque source-facing wood finish",
    )
