"""Source-matched open woven basket for HavenFall Storage 02 sprite 24."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "hf_storage02_24_"
NAME = "HavenFall-Storage-02_24"
SOURCE_HASH = "44dfdb1b019222c348b292af78d066b2af0b1cdc3a8c917776601c3952e2f68e"
SOURCE_VALUES = [739, 952, 45, 53, 41, 182, 128, 256]


def _sample_material(image, box, size, repeats):
    x0, y0, x1, y1 = box
    crop = image.crop((x0, y0, x1, y1)).convert("RGBA")
    crop = crop.resize(
        (size[0] // repeats[0], size[1] // repeats[1]), Image.Resampling.NEAREST
    )
    texture = Image.new("RGBA", size)
    for y in range(repeats[1]):
        for x in range(repeats[0]):
            texture.alpha_composite(crop, (x * crop.width, y * crop.height))
    return texture


def _expose(image, factor):
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (
                min(255, round(r * factor)),
                min(255, round(g * factor)),
                min(255, round(b * factor)),
                255,
            )
    return image


def _solid(rgb):
    return Image.new("RGBA", (1, 1), tuple(rgb) + (255,))


def _sample_mean(image, box, darken=1.0):
    crop = image.crop(box).convert("RGBA")
    pixels = [p for p in crop.getdata() if p[3] >= 128]
    rgb = tuple(
        round(sum(p[i] for p in pixels) / len(pixels) * darken) for i in range(3)
    )
    return rgb


def _projected_wicker(image, values, cx, cy):
    texture = _sample_material(image, (7, 28, 39, 49), (128, 64), (4, 4))
    pixels = texture.load()
    for y in range(texture.height):
        z = 0.375 * (y + 0.5) / texture.height
        radius = _profile_radius(z)
        for x in range(texture.width):
            angle = math.tau * (x + 0.5) / texture.width
            if math.cos(angle) + math.sin(angle) < 0:
                continue
            px = 64 + 64 * (
                cx + radius * math.cos(angle) - cy - radius * math.sin(angle)
            )
            py = (
                224
                + 32 * (cx + cy + radius * math.cos(angle) + radius * math.sin(angle))
                - 78.383666 * z
            )
            sx, sy = math.floor(px - values[4]), math.floor(py - values[5])
            if not (0 <= sx < image.width and 24 <= sy < image.height):
                continue
            sample = image.getpixel((sx, sy))
            if sample[3] >= 128:
                pixels[x, y] = sample
    _expose(texture, 1.22)
    return texture


def _ring_points(cx, cy, radius, z, sides):
    return [
        (
            cx + radius * math.cos(math.tau * i / sides),
            cy + radius * math.sin(math.tau * i / sides),
            z,
        )
        for i in range(sides)
    ]


def _mesh_shell(mesh, cx, cy):
    sides = 20
    profile = [
        (0.200, 0.000),
        (0.210, 0.025),
        (0.225, 0.090),
        (0.235, 0.175),
        (0.235, 0.270),
        (0.225, 0.350),
        (0.215, 0.375),
    ]
    rings = [_ring_points(cx, cy, r, z, sides) for r, z in profile]
    inner_top = _ring_points(cx, cy, 0.181, 0.375, sides)
    inner_wall = [
        _ring_points(cx, cy, 0.177, 0.340, sides),
        _ring_points(cx, cy, 0.166, 0.270, sides),
        _ring_points(cx, cy, 0.149, 0.175, sides),
        _ring_points(cx, cy, 0.165, 0.080, sides),
        _ring_points(cx, cy, 0.160, 0.035, sides),
    ]
    total_height = 0.375

    # A source-sampled wicker swatch repeats around the real shell; the cavity remains geometry.
    for (lower, (_, z0)), (upper, (_, z1)) in zip(
        zip(rings, profile), zip(rings[1:], profile[1:])
    ):
        for i in range(sides):
            j = (i + 1) % sides
            u0, u1 = i / sides, (i + 1) / sides
            mesh.face(
                [lower[i], lower[j], upper[j], upper[i]],
                PREFIX + "wicker",
                [
                    (u0, z0 / total_height),
                    (u1, z0 / total_height),
                    (u1, z1 / total_height),
                    (u0, z1 / total_height),
                ],
            )

    outer_top = rings[-1]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [outer_top[i], outer_top[j], inner_top[j], inner_top[i]], PREFIX + "rim"
        )

    # Inner surfaces face into the hollow basket and terminate at a real interior floor.
    inner_rings = [inner_top] + inner_wall
    for upper, lower in zip(inner_rings, inner_rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([upper[i], upper[j], lower[j], lower[i]], PREFIX + "inside")

    bottom = rings[0]
    mesh.face(list(reversed(bottom)), PREFIX + "base")
    inside_floor = inner_wall[-1]
    mesh.face(inside_floor, PREFIX + "inside")


def _profile_radius(z):
    pairs = [
        (0.0, 0.200),
        (0.025, 0.210),
        (0.090, 0.225),
        (0.175, 0.235),
        (0.270, 0.235),
        (0.350, 0.225),
        (0.375, 0.215),
    ]
    for (za, ra), (zb, rb) in zip(pairs, pairs[1:]):
        if za <= z <= zb:
            t = (z - za) / (zb - za)
            return ra + (rb - ra) * t
    return pairs[0][1] if z < 0 else pairs[-1][1]


def _wicker_rings(mesh, cx, cy):
    for z in (0.052, 0.103, 0.154, 0.205, 0.256, 0.307, 0.348):
        radius = _profile_radius(z) + 0.0025
        mesh.torus(cx, cy, z, radius, 0.0040, PREFIX + "weave", sides=16, rings=3)


def _warp_strand(mesh, cx, cy, angle):
    # Each slender closed tube follows one source-visible upright reed with slight over/under relief.
    count, sides = 16, 4
    centers = []
    for k in range(count):
        z = 0.032 + (0.337 * k / (count - 1))
        phase = math.sin((z - 0.032) * math.tau / 0.050 + angle * 3.0)
        radius = _profile_radius(z) + 0.0018 + phase * 0.0022
        centers.append(
            (cx + radius * math.cos(angle), cy + radius * math.sin(angle), z)
        )
    rows = []
    for k, point in enumerate(centers):
        before = centers[k - 1] if k else centers[0]
        after = centers[k + 1] if k < count - 1 else centers[-1]
        tangent = [after[i] - before[i] for i in range(3)]
        mag = math.sqrt(sum(v * v for v in tangent))
        tangent = [v / mag for v in tangent]
        ref = (math.cos(angle), math.sin(angle), 0.0)
        a = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        al = math.sqrt(sum(v * v for v in a))
        a = [v / al for v in a]
        b = (
            tangent[1] * a[2] - tangent[2] * a[1],
            tangent[2] * a[0] - tangent[0] * a[2],
            tangent[0] * a[1] - tangent[1] * a[0],
        )
        rows.append(
            [
                tuple(
                    point[i]
                    + 0.0040
                    * (
                        a[i] * math.cos(j * math.tau / sides)
                        + b[i] * math.sin(j * math.tau / sides)
                    )
                    for i in range(3)
                )
                for j in range(sides)
            ]
        )
    for k in range(count - 1):
        for j in range(sides):
            jj = (j + 1) % sides
            mesh.face(
                [rows[k][j], rows[k][jj], rows[k + 1][jj], rows[k + 1][j]],
                PREFIX + "weave",
            )
    mesh.face(list(reversed(rows[0])), PREFIX + "weave")
    mesh.face(rows[-1], PREFIX + "weave")


def _handle(mesh, cx, cy, theta, top_z):
    # Oval wicker loop seated into the basket's rolled rim at both ends.
    sides = 6
    radial = (math.cos(theta), math.sin(theta))
    tangent = (-radial[1], radial[0])
    center_r = 0.205
    half_width = 0.032
    base_z = 0.351
    samples = 18
    path = []
    for i in range(samples):
        a = math.tau * i / samples
        t = math.cos(a)
        z = base_z + (top_z - base_z) * (0.5 + 0.5 * math.sin(a))
        r = center_r + half_width * t
        path.append((cx + radial[0] * r, cy + radial[1] * r, z))
    rows = []
    for i, p in enumerate(path):
        before, after = path[(i - 1) % samples], path[(i + 1) % samples]
        v = [after[j] - before[j] for j in range(3)]
        n = math.sqrt(sum(x * x for x in v))
        v = [x / n for x in v]
        ref = (tangent[0], tangent[1], 0.0)
        b = (
            v[1] * ref[2] - v[2] * ref[1],
            v[2] * ref[0] - v[0] * ref[2],
            v[0] * ref[1] - v[1] * ref[0],
        )
        n = math.sqrt(sum(x * x for x in b))
        b = [x / n for x in b]
        c = (
            v[1] * b[2] - v[2] * b[1],
            v[2] * b[0] - v[0] * b[2],
            v[0] * b[1] - v[1] * b[0],
        )
        rows.append(
            [
                tuple(
                    p[j]
                    + 0.008
                    * (
                        b[j] * math.cos(k * math.tau / sides)
                        + c[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    for i in range(samples):
        ni = (i + 1) % samples
        for k in range(sides):
            nk = (k + 1) % sides
            mesh.face(
                [rows[i][k], rows[i][nk], rows[ni][nk], rows[ni][k]], PREFIX + "handle"
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != NAME:
        return None
    if list(values) != SOURCE_VALUES or image.size != (45, 53):
        raise ValueError("HavenFall basket source packing changed")
    from match_semantics import art_hash

    if art_hash(values, image) != SOURCE_HASH:
        raise ValueError("HavenFall basket pixels changed")
    if props != {
        "BlocksPlacement": "",
        "ContainerCapacity": "100",
        "ContainerPosition": "Low",
        "CustomName": "box",
        "Facing": "S",
        "GroupName": "ESHF_fish01",
        "IsLow": "",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "PickUpWeight": "20",
        "container": "crate",
        "solidtrans": "",
    }:
        raise ValueError("HavenFall basket properties changed")

    cx = cy = 0.005
    wicker = _projected_wicker(image, values, cx, cy)
    images[PREFIX + "wicker"] = wicker
    inner_rgb = _sample_mean(image, (12, 8, 34, 17), 1.05)
    lining = Image.new("RGBA", (16, 16))
    lining.putdata(
        [
            tuple(
                min(255, round(value * (0.93 + 0.017 * ((x * 5 + y * 3 + x * y) % 9))))
                for value in inner_rgb
            )
            + (255,)
            for y in range(16)
            for x in range(16)
        ]
    )
    images[PREFIX + "inside"] = lining
    images[PREFIX + "base"] = _solid(_sample_mean(image, (15, 45, 30, 52), 0.80))
    images[PREFIX + "rim"] = _solid(_sample_mean(image, (8, 21, 38, 27), 1.18))
    images[PREFIX + "weave"] = _solid(_sample_mean(image, (8, 30, 37, 49), 1.25))
    images[PREFIX + "handle"] = _solid(_sample_mean(image, (5, 15, 17, 24), 1.20))

    mesh = Mesh()
    _mesh_shell(mesh, cx, cy)
    _wicker_rings(mesh, cx, cy)
    for i in range(12):
        _warp_strand(mesh, cx, cy, math.tau * i / 12)
    for angle, top_z in ((3.545, 0.400), (5.050, 0.490)):
        _handle(mesh, cx, cy, angle, top_z)
    mesh.torus(cx, cy, 0.374, 0.198, 0.009, PREFIX + "rim", sides=20, rings=5)

    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"Basket exceeds triangle budget: {triangles}")
    return (
        mesh,
        "Open tapered woven basket with source-sampled wicker, rolled rim, two raised loop handles and a real dark inner cavity",
    )
