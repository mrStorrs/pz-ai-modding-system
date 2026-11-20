"""Build the three cell-owned sections of the HavenFall flower trough."""

import hashlib
import math
import random

from PIL import Image, ImageDraw

from model_geometry import Mesh


PREFIX = "hf_decorate48_"
NAMES = {
    "HavenFall-decorate-01_48": (2, 4),
    "HavenFall-decorate-01_49": (1, 4),
    "HavenFall-decorate-01_50": (0, 2),
}
SOIL_Z = 0.30
WOOD_TOP = 0.41
RIM_TOP = 0.51
PLANTS = {
    "HavenFall-decorate-01_48": [
        (38.5, 193.0, 35.0, 167.0),
        (64.0, 206.0, 65.0, 185.0),
        (74.0, 186.0, 78.0, 142.0),
        (99.0, 189.0, 105.0, 154.0),
    ],
    "HavenFall-decorate-01_49": [
        (42.5, 195.0, 40.0, 168.0),
        (68.5, 208.0, 70.0, 186.0),
        (78.0, 188.0, 83.0, 144.0),
        (103.0, 191.0, 110.0, 156.0),
    ],
    "HavenFall-decorate-01_50": [
        (51.0, 193.0, 51.0, 157.0),
        (77.0, 204.0, 82.0, 159.0),
    ],
}


def _canvas(name, source_art):
    values, crop = source_art[name]
    image = Image.new("RGBA", (values[6], values[7]))
    image.alpha_composite(crop.convert("RGBA"), tuple(values[4:6]))
    return image


def _source_texture(name, image, kind):
    pixels = image.convert("RGBA")
    if kind == "wood":
        crop = pixels.crop((40, 218, 120, 250))
        predicate = lambda p: p[0] > p[1] * 1.12 and p[1] > p[2] * 1.05 and p[0] < 150
        fallback = (67, 47, 30)
    elif kind == "soil":
        crop = pixels.crop((35, 185, 112, 215))
        predicate = (
            lambda p: p[0] > p[1] * 1.08
            and p[1] > p[2] * 1.08
            and p[0] < 125
            and p[1] < 100
        )
        fallback = (61, 43, 20)
    elif kind == "rim":
        crop = pixels.crop((15, 185, 112, 210))
        predicate = lambda p: p[0] > p[1] * 1.08 and p[1] > p[2] * 1.16 and p[0] > 60
        fallback = (120, 85, 52)
    else:
        raise ValueError(kind)
    source_pixels = list(crop.getdata())
    selected = [
        (r, g, b) for r, g, b, a in source_pixels if a > 96 and predicate((r, g, b))
    ]
    if not selected:
        selected = [fallback]
    rng_seed = int(hashlib.sha256((name + kind).encode()).hexdigest()[:8], 16)
    rng = random.Random(rng_seed)
    # Preserve the pixel character of the source while keeping atlas memory small.
    out = Image.new("RGBA", (64, 32), fallback + (255,))
    original = list(crop.getdata())
    candidates = [
        (r, g, b) for r, g, b, a in original if a > 96 and predicate((r, g, b))
    ]
    if not candidates:
        candidates = [fallback]
    if kind == "wood":
        base = tuple(
            min(
                255,
                int(sorted(p[i] for p in candidates)[len(candidates) // 2] * 1.15 + 2),
            )
            for i in range(3)
        )
        for y in range(out.height):
            seam = y in (15, 16)
            for x in range(out.width):
                grain = (
                    0.97
                    + 0.025 * math.sin(y * math.tau / 9)
                    + 0.015 * math.sin((x + y * 0.35) * math.tau / 23)
                )
                factor = 0.45 if seam else grain
                jitter = rng.randrange(-2, 3)
                out.putpixel(
                    (x, y),
                    tuple(max(0, min(255, int(c * factor + jitter))) for c in base)
                    + (255,),
                )
        return out
    source_width, source_height = crop.size
    for y in range(out.height):
        sy = min(source_height - 1, int((y + 0.5) * source_height / out.height))
        for x in range(out.width):
            sx = min(source_width - 1, int((x + 0.5) * source_width / out.width))
            r, g, b, alpha = crop.getpixel((sx, sy))
            if alpha > 96 and predicate((r, g, b)):
                sample = (r, g, b)
            else:
                row_candidates = [
                    (rr, gg, bb)
                    for rr, gg, bb, aa in [
                        crop.getpixel((xx, sy)) for xx in range(source_width)
                    ]
                    if aa > 96 and predicate((rr, gg, bb))
                ]
                sample = (
                    row_candidates[(x * max(1, len(row_candidates))) // out.width]
                    if row_candidates
                    else candidates[rng.randrange(len(candidates))]
                )
            shade = rng.randrange(-2, 3)
            out.putpixel(
                (x, y), tuple(max(0, min(255, c + shade)) for c in sample) + (255,)
            )
    return out


def _palette(image):
    rgba = image.convert("RGBA")
    colors = [
        (r, g, b)
        for r, g, b, a in rgba.getdata()
        if a > 32 and g > r * 1.08 and g > b * 1.08 and g > 38
    ]
    if not colors:
        colors = [(53, 96, 39)]
    greens = sorted(colors, key=lambda p: p[1])
    return {
        "leaf_dark": greens[max(0, len(greens) // 8)],
        "leaf_mid": greens[len(greens) // 2],
        "leaf_light": greens[min(len(greens) - 1, 7 * len(greens) // 8)],
        "flower": (143, 97, 163),
        "petal": (171, 124, 179),
        "center": (218, 188, 65),
        "stem": (39, 82, 31),
    }


def _uv_face(mesh, points, material, uv=None):
    if uv is None:
        uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)][: len(points)]
    mesh.face(points, material, uv)


def _box(mesh, bounds, material, uv_faces=None):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]
    uv_faces = uv_faces or []
    for i, face in enumerate(faces):
        # Object-space grain stays horizontal on the long exterior walls.
        if i in (2, 3):
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        elif i == 4:
            uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
        elif i == 5:
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        else:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        _uv_face(mesh, face, uv_faces[i] if i < len(uv_faces) else material, uv)


def _soil_volume(mesh, material, gy):
    x0, x1 = -0.395, 0.395
    y0 = -0.395 if gy == 0 else -0.5
    y1 = 0.395 if gy == 2 else 0.5
    z0, z1 = 0.045, SOIL_Z
    _uv_face(mesh, [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], material)
    _uv_face(mesh, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], material)
    _uv_face(mesh, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], material)
    _uv_face(mesh, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], material)
    if gy == 0:
        _uv_face(
            mesh, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], material
        )
    if gy == 2:
        _uv_face(
            mesh, [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], material
        )


def _triangle_prism(mesh, a, b, c, thickness, material):
    points = [a, b, c]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(v * v for v in normal)) or 1.0
    normal = tuple(v * thickness / (2 * length) for v in normal)
    low = [tuple(p[i] - normal[i] for i in range(3)) for p in points]
    high = [tuple(p[i] + normal[i] for i in range(3)) for p in points]
    _uv_face(mesh, list(reversed(low)), material, [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)])
    _uv_face(mesh, high, material, [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)])
    for i in range(3):
        j = (i + 1) % 3
        _uv_face(mesh, [low[i], low[j], high[j], high[i]], material)


def _leaf(mesh, base, tip, width, material, roll=0.0):
    axis = tuple(tip[i] - base[i] for i in range(3))
    length = math.sqrt(sum(q * q for q in axis))
    axis = tuple(q / length for q in axis)
    view = (0.6123724357, 0.6123724357, 0.5)
    side = (
        view[1] * axis[2] - view[2] * axis[1],
        view[2] * axis[0] - view[0] * axis[2],
        view[0] * axis[1] - view[1] * axis[0],
    )
    norm = math.sqrt(sum(v * v for v in side))
    if norm < 1e-8:
        ref = (0.0, 1.0, 0.0)
        side = (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
        norm = math.sqrt(sum(v * v for v in side))
    side = tuple(v / norm for v in side)
    ca, sa = math.cos(roll), math.sin(roll)
    cross_axis_side = (
        axis[1] * side[2] - axis[2] * side[1],
        axis[2] * side[0] - axis[0] * side[2],
        axis[0] * side[1] - axis[1] * side[0],
    )
    side = tuple(ca * side[i] + sa * cross_axis_side[i] for i in range(3))
    normal = (
        axis[1] * side[2] - axis[2] * side[1],
        axis[2] * side[0] - axis[0] * side[2],
        axis[0] * side[1] - axis[1] * side[0],
    )
    rings = []
    ring_uv = []
    for fraction, breadth in ((0.18, 0.62), (0.50, 1.0), (0.82, 0.64)):
        center = tuple(base[i] + axis[i] * length * fraction for i in range(3))
        ring, uvs = [], []
        for index in range(6):
            angle = index * math.tau / 6
            offset = tuple(
                side[i] * math.cos(angle) * width * breadth
                + normal[i] * math.sin(angle) * width * breadth * 0.18
                for i in range(3)
            )
            ring.append(tuple(center[i] + offset[i] for i in range(3)))
            uvs.append((index / 6, fraction))
        rings.append(ring)
        ring_uv.append(uvs)
    for index in range(6):
        following = (index + 1) % 6
        _uv_face(
            mesh,
            [base, rings[0][following], rings[0][index]],
            material,
            [(0.5, 0.0), ring_uv[0][following], ring_uv[0][index]],
        )
        _uv_face(
            mesh,
            [rings[-1][index], rings[-1][following], tip],
            material,
            [ring_uv[-1][index], ring_uv[-1][following], (0.5, 1.0)],
        )
    for lower, upper in zip(range(2), range(1, 3)):
        for index in range(6):
            following = (index + 1) % 6
            _uv_face(
                mesh,
                [
                    rings[lower][index],
                    rings[lower][following],
                    rings[upper][following],
                    rings[upper][index],
                ],
                material,
                [
                    ring_uv[lower][index],
                    ring_uv[lower][following],
                    ring_uv[upper][following],
                    ring_uv[upper][index],
                ],
            )


def _flower(mesh, x, y, z, palette, images, name, index):
    petal = PREFIX + name + f"_petal{index}"
    center = PREFIX + name + f"_center{index}"
    if petal not in images:
        images[petal] = _flat(palette["petal"], (palette["flower"], palette["petal"]))
        images[center] = _flat(palette["center"], (palette["center"], (238, 218, 105)))
    m = Mesh()
    # Six rounded petals and a small raised yellow core make a finite flower head.
    for i in range(5):
        angle = i * math.tau / 5
        px, py = x + math.cos(angle) * 0.024, y + math.sin(angle) * 0.024
        m.ellipsoid(px, py, z, 0.025, 0.015, 0.010, petal, sides=5, rings=2)
    m.ellipsoid(x, y, z + 0.004, 0.018, 0.018, 0.012, center, sides=6, rings=2)
    return m


def _flat(base, alternates=()):
    image = Image.new("RGBA", (16, 16), tuple(base) + (255,))
    draw = ImageDraw.Draw(image)
    for y in range(16):
        for x in range(16):
            if (x * 7 + y * 11) % 9 == 0 and alternates:
                image.putpixel(
                    (x, y), tuple(alternates[(x + y) % len(alternates)]) + (255,)
                )
    return image


def _projected_point(u, v, z):
    du = (u - 64.0) / 64.0
    su = (v - 224.0 + 78.383666 * z) / 32.0
    return ((du + su) / 2.0, (su - du) / 2.0, z)


def _profile_height(y):
    phase = y + 0.5
    return (
        0.475
        + 0.015 * math.sin(math.tau * 5 * phase)
        + 0.008 * math.sin(math.tau * 11 * phase + 0.4)
    )


def _long_face(mesh, points, material, side, z0, z1, reverse=False):
    if reverse:
        points = list(reversed(points))
    uv = []
    for x, y, z in points:
        u = y + 0.5
        v = 1 - (z - z0) / max(z1 - z0, 1e-9)
        uv.append((u, v))
    _uv_face(mesh, points, material, uv)


def _planter_shell(mesh, wood, soil, rim, gy, images):
    y0, y1 = -0.5, 0.5
    soil_y0 = -0.395 if gy == 0 else y0
    soil_y1 = 0.395 if gy == 2 else y1
    inner_cuts = sorted(
        set(
            [soil_y0, soil_y1]
            + [soil_y0 + (soil_y1 - soil_y0) * i / 12 for i in range(13)]
        )
    )
    outer_cuts = sorted(set([y0, y1] + inner_cuts))
    # One exterior bottom and one continuous cell-owned soil cap form the filled trough volume.
    for xa, xb in ((-0.46, -0.36), (-0.36, 0.36), (0.36, 0.46)):
        for a, b in zip(outer_cuts, outer_cuts[1:]):
            _uv_face(mesh, [(xa, a, 0), (xa, b, 0), (xb, b, 0), (xb, a, 0)], wood)
    for a, b in zip(inner_cuts, inner_cuts[1:]):
        _uv_face(
            mesh,
            [
                (-0.36, a, SOIL_Z),
                (0.36, a, SOIL_Z),
                (0.36, b, SOIL_Z),
                (-0.36, b, SOIL_Z),
            ],
            soil,
            [(0, a + 0.5), (1, a + 0.5), (1, b + 0.5), (0, b + 0.5)],
        )
    for side in (-1, 1):
        x_outer, x_inner = side * 0.46, side * 0.36
        for a, b in zip(outer_cuts, outer_cuts[1:]):
            points = [
                (x_outer, a, 0),
                (x_outer, b, 0),
                (x_outer, b, WOOD_TOP),
                (x_outer, a, WOOD_TOP),
            ]
            _long_face(mesh, points, wood, side, 0.0, WOOD_TOP, reverse=side < 0)
            rim_wall = [
                (x_outer, a, WOOD_TOP),
                (x_outer, b, WOOD_TOP),
                (x_outer, b, _profile_height(gy + b)),
                (x_outer, a, _profile_height(gy + a)),
            ]
            _long_face(mesh, rim_wall, rim, side, WOOD_TOP, RIM_TOP, reverse=side < 0)
        for a, b in zip(inner_cuts, inner_cuts[1:]):
            inner_wall = [
                (x_inner, a, SOIL_Z),
                (x_inner, b, SOIL_Z),
                (x_inner, b, _profile_height(gy + b)),
                (x_inner, a, _profile_height(gy + a)),
            ]
            _long_face(mesh, inner_wall, rim, side, SOIL_Z, RIM_TOP, reverse=side > 0)
        for a, b in zip(outer_cuts, outer_cuts[1:]):
            za, zb = _profile_height(gy + a), _profile_height(gy + b)
            if side > 0:
                points = [
                    (x_outer, a, za),
                    (x_outer, b, zb),
                    (x_inner, b, zb),
                    (x_inner, a, za),
                ]
            else:
                points = [
                    (x_outer, b, zb),
                    (x_outer, a, za),
                    (x_inner, a, za),
                    (x_inner, b, zb),
                ]
            _uv_face(
                mesh, points, rim, [((x + 0.46) / 0.92, y + 0.5) for x, y, _ in points]
            )
    if gy == 0:
        z = _profile_height(gy + y0)
        for xa, xb in ((-0.46, -0.36), (-0.36, 0.36), (0.36, 0.46)):
            _uv_face(
                mesh,
                [(xa, y0, 0), (xb, y0, 0), (xb, y0, WOOD_TOP), (xa, y0, WOOD_TOP)],
                wood,
            )
        for xa, xb in ((-0.46, -0.36), (-0.36, 0.36), (0.36, 0.46)):
            _uv_face(
                mesh,
                [(xa, y0, WOOD_TOP), (xb, y0, WOOD_TOP), (xb, y0, z), (xa, y0, z)],
                rim,
            )
        inner_y = soil_y0
        zi = _profile_height(gy + inner_y)
        _uv_face(
            mesh,
            [
                (0.36, inner_y, SOIL_Z),
                (-0.36, inner_y, SOIL_Z),
                (-0.36, inner_y, zi),
                (0.36, inner_y, zi),
            ],
            rim,
        )
        _uv_face(
            mesh,
            [(-0.36, y0, z), (0.36, y0, z), (0.36, inner_y, zi), (-0.36, inner_y, zi)],
            rim,
        )
    if gy == 2:
        z = _profile_height(gy + y1)
        for xa, xb in ((-0.46, -0.36), (-0.36, 0.36), (0.36, 0.46)):
            _uv_face(
                mesh,
                [(xa, y1, 0), (xa, y1, WOOD_TOP), (xb, y1, WOOD_TOP), (xb, y1, 0)],
                wood,
            )
        for xa, xb in ((-0.46, -0.36), (-0.36, 0.36), (0.36, 0.46)):
            _uv_face(
                mesh,
                [(xa, y1, WOOD_TOP), (xa, y1, z), (xb, y1, z), (xb, y1, WOOD_TOP)],
                rim,
            )
        inner_y = soil_y1
        zi = _profile_height(gy + inner_y)
        _uv_face(
            mesh,
            [
                (0.36, inner_y, SOIL_Z),
                (0.36, inner_y, zi),
                (-0.36, inner_y, zi),
                (-0.36, inner_y, SOIL_Z),
            ],
            rim,
        )
        _uv_face(
            mesh,
            [(-0.36, inner_y, zi), (0.36, inner_y, zi), (0.36, y1, z), (-0.36, y1, z)],
            rim,
        )
    # Small dark fasteners sit on the outer boards and overlap their supporting wood surface.
    nail = PREFIX + "wood_nail"
    if nail not in images:
        images[nail] = _flat((30, 24, 19), ((46, 34, 24), (23, 20, 17)))
    for side in (-1, 1):
        for y in (-0.43, 0.43):
            for z in (0.12, 0.32):
                mesh.ellipsoid(
                    side * 0.462, y, z, 0.008, 0.011, 0.011, nail, sides=6, rings=3
                )


def _plant(mesh, image, name, index, anchors, palette, images):
    root_u, root_v, head_u, head_v = anchors
    root = _projected_point(root_u, root_v, SOIL_Z - 0.025)
    # Keep the crown depth close to its root; derive its height from the source pixel center.
    root_sum = root[0] + root[1]
    du = (head_u - 64.0) / 64.0
    hx, hy = (du + root_sum) / 2, (root_sum - du) / 2
    crown_z = (224.0 + 32.0 * root_sum - head_v) / 78.383666
    crown = (hx, hy, crown_z)
    stem = PREFIX + name + "_stem"
    branch = PREFIX + name + "_branch"
    for k, color in ((stem, palette["stem"]), (branch, palette["leaf_dark"])):
        if k not in images:
            images[k] = _flat(color, (palette["leaf_dark"], palette["leaf_mid"]))
    mesh.segment(root, crown, 0.009, stem, sides=6)
    rng = random.Random(index * 1051 + int(name.rsplit("_", 1)[1]))
    # Two flowering laterals plus low and high foliage arranged around the stalk.
    for bi, fraction in enumerate((0.22, 0.35, 0.48, 0.61, 0.74, 0.87)):
        base = tuple(root[i] + (crown[i] - root[i]) * fraction for i in range(3))
        for side_i in range(2):
            angle = rng.random() * math.tau + side_i * math.pi
            length = (0.17 if fraction < 0.6 else 0.14) * (0.8 + rng.random() * 0.35)
            tip = (
                base[0] + math.cos(angle) * length * 0.35,
                base[1] + math.sin(angle) * length * 0.35,
                base[2] + 0.025,
            )
            mesh.segment(base, tip, 0.0055, branch, sides=5)
            leafmat = (
                PREFIX
                + name
                + ("_leaflight" if (bi + side_i + index) % 3 == 0 else "_leaf")
            )
            c = palette["leaf_light"] if "light" in leafmat else palette["leaf_mid"]
            if leafmat not in images:
                images[leafmat] = _flat(c, (palette["leaf_dark"], palette["leaf_mid"]))
            leaf_base = (
                tip[0] - math.cos(angle) * 0.012,
                tip[1] - math.sin(angle) * 0.012,
                tip[2] - 0.004,
            )
            leaf_length = 0.078 + rng.random() * 0.032
            leaf_width = (
                (0.047 + rng.random() * 0.012)
                if fraction < 0.6
                else (0.043 + rng.random() * 0.012)
            )
            _leaf(
                mesh,
                leaf_base,
                (
                    tip[0] + math.cos(angle) * leaf_length,
                    tip[1] + math.sin(angle) * leaf_length,
                    tip[2] + 0.045 + rng.random() * 0.025,
                ),
                leaf_width,
                leafmat,
                roll=angle * 0.7,
            )
    # A small forked cluster retains the source's branching flowering tips.
    for fi, lateral in enumerate((-0.075, 0.0, 0.075)):
        fx, fy = hx + lateral, hy + (0.045 if fi % 2 else -0.045)
        fz = crown_z - abs(lateral) * 0.18
        mesh.segment(crown, (fx, fy, fz), 0.0045, branch, sides=6)
        flower = _flower(mesh, fx, fy, fz, palette, images, name, index * 3 + fi)
        mesh.add(flower)
    # Crown leaves sit behind the flowers and remain closed finite volumes.
    for li, angle in enumerate((0.0, 1.3, 2.6, 3.8, 5.0)):
        start = (hx, hy, crown_z - 0.08)
        tip = (
            hx + math.cos(angle) * 0.085,
            hy + math.sin(angle) * 0.085,
            crown_z + 0.02 + (li % 2) * 0.02,
        )
        leafmat = PREFIX + name + "_leaf"
        _leaf(mesh, start, tip, 0.07, leafmat, roll=angle)


def _build(name, props, values, image, images, source_art):
    gy, count = NAMES[name]
    source_canvas = _canvas(name, source_art) if source_art is not None else image
    mesh = Mesh()
    wood = PREFIX + name + "_wood"
    soil = PREFIX + name + "_soil"
    rim = PREFIX + name + "_rim"
    if wood not in images:
        images[wood] = _source_texture(name, source_canvas, "wood")
        images[soil] = _source_texture(name, source_canvas, "soil")
        images[rim] = _source_texture(name, source_canvas, "rim")
    _planter_shell(mesh, wood, soil, rim, gy, images)
    palette = _palette(source_canvas)
    for index, anchors in enumerate(PLANTS[name]):
        _plant(mesh, image, name, index, anchors, palette, images)
    return (
        mesh,
        f"Raised soil-filled wooden trough section at world grid y={gy}; {count} supported flowering plants, shared longitudinal cell seams, and source-sampled wood/soil/earth finishes.",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("Facing") != "E"
        or props.get("SpriteGridPos") != f"0,{NAMES[name][0]}"
    ):
        raise ValueError(f"Unexpected placement metadata for {name}: {props}")
    if values[6:8] != [128, 256]:
        raise ValueError(f"Unexpected source canvas for {name}: {values[6:8]}")
    return _build(name, props, values, image, images, source_art)
