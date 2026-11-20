"""Build the Stars office guitar and its floor stand from the exact source art."""

from statistics import median

from PIL import Image

from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_rpd5_47"
PREFIX = "stars_office_musical_instrument1_"
K = 78.383666
CAMERA = (0.519615, 0.69282, 0.5)
BASE_T = (207 - 224) / 32


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def projected_point(px, py, depth):
    screen_x = (px - 64) / 64
    screen_depth = BASE_T + depth
    z = (224 + 32 * screen_depth - py) / K
    return ((screen_x + screen_depth) / 2, (screen_depth - screen_x) / 2, z)


def point_at_z(px, py, z):
    screen_x = (px - 64) / 64
    screen_depth = (py - 224 + K * z) / 32
    return ((screen_x + screen_depth) / 2, (screen_depth - screen_x) / 2, z)


def source_uv(px, py):
    return (max(0, min(1, px / 127)), max(0, min(1, py / 255)))


def solid(images, key, image, region, darken=1.0):
    if key in images:
        return key
    x0, y0, x1, y1 = region
    pixels = [
        px[:3]
        for py in range(y0, y1)
        for px in (image.getpixel((x, py)) for x in range(x0, x1))
        if px[3] >= 96
    ]
    rgb = tuple(
        round(median(px[channel] for px in pixels) * darken) for channel in range(3)
    )
    images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def source_texture(images, image, values):
    key = PREFIX + "front"
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (48, 47, 44, 255))
    trimmed = Image.new("RGBA", canvas.size)
    trimmed.alpha_composite(image, (values[4], values[5]))
    src, dst = trimmed.load(), canvas.load()
    for y in range(values[5], values[5] + image.height):
        for x in range(values[4], values[4] + image.width):
            r, g, b, a = src[x, y]
            if (
                172 <= y <= 175
                and 75 <= x <= 80
                and a >= 96
                and max(r, g, b) - min(r, g, b) < 14
                and (r + g + b) // 3 < 78
            ):
                candidates = [
                    src[x, yy]
                    for yy in (y - 2, y + 2)
                    if values[5] <= yy < values[5] + image.height
                ]
                candidates = [
                    pixel
                    for pixel in candidates
                    if pixel[3] >= 96 and pixel[0] + pixel[1] + pixel[2] > r + g + b
                ]
                if candidates:
                    r, g, b, a = max(
                        candidates, key=lambda pixel: pixel[0] + pixel[1] + pixel[2]
                    )
            if a >= 128:
                dst[x, y] = (r, g, b, 255)
            elif a >= 24:
                bg = dst[x, y]
                dst[x, y] = tuple(
                    (c * a + base * (255 - a) + 127) // 255
                    for c, base in zip((r, g, b), bg[:3])
                ) + (255,)
    images[key] = canvas
    return key


def polygon_triangles(points):
    """Ear-clip a simple pixel-space outline, retaining its winding."""
    area = sum(
        points[i][0] * points[(i + 1) % len(points)][1]
        - points[(i + 1) % len(points)][0] * points[i][1]
        for i in range(len(points))
    )
    sign = 1 if area > 0 else -1
    remaining = list(range(len(points)))
    triangles = []

    def turn(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        return all(
            (
                sign * turn(a, b, p) >= -1e-8,
                sign * turn(b, c, p) >= -1e-8,
                sign * turn(c, a, p) >= -1e-8,
            )
        )

    while len(remaining) > 3:
        for offset, curr in enumerate(remaining):
            prev = remaining[offset - 1]
            nxt = remaining[(offset + 1) % len(remaining)]
            a, b, c = points[prev], points[curr], points[nxt]
            if sign * turn(a, b, c) <= 1e-8:
                continue
            if any(
                inside(points[candidate], a, b, c)
                for candidate in remaining
                if candidate not in (prev, curr, nxt)
            ):
                continue
            triangles.append((prev, curr, nxt))
            del remaining[offset]
            break
        else:
            raise ValueError("Could not triangulate guitar outline")
    triangles.append(tuple(remaining))
    return triangles


def face_outward(mesh, points, material, uv, direction):
    normal = cross(sub(points[1], points[0]), sub(points[2], points[0]))
    if dot(normal, direction) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
    mesh.face(points, material, uv)


def solid_outline(mesh, outline, depth_front, depth_back, front, back, side):
    center_px = (
        sum(p[0] for p in outline) / len(outline),
        sum(p[1] for p in outline) / len(outline),
    )
    center = projected_point(*center_px, (depth_front + depth_back) / 2)
    a = [projected_point(x, y, depth_front) for x, y in outline]
    b = [projected_point(x, y, depth_back) for x, y in outline]
    triangles = polygon_triangles(outline)
    for ids in triangles:
        points = [a[i] for i in ids]
        uv = [source_uv(*outline[i]) for i in ids]
        face_outward(mesh, points, front, uv, CAMERA)
        face_outward(
            mesh, [b[i] for i in ids], back, [(0.5, 0.5)] * 3, tuple(-v for v in CAMERA)
        )
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        points = [a[i], a[j], b[j], b[i]]
        mid = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        target = (mid[0] - center[0], mid[1] - center[1], mid[2] - center[2])
        face_outward(mesh, points, side, [(0.5, 0.5)] * 4, target)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if (
        props.get("CustomName") != "musical instrument1"
        or props.get("GroupName") != "Stars office"
    ):
        raise ValueError("Unexpected guitar source metadata")

    full_art = Image.new("RGBA", (128, 256))
    full_art.alpha_composite(image, (values[4], values[5]))
    guitar_front = source_texture(images, image, values)
    guitar_back = solid(images, PREFIX + "back", full_art, (68, 177, 87, 202), 0.82)
    head_finish = solid(
        images, PREFIX + "head_hardware", full_art, (72, 135, 84, 149), 0.8
    )
    stand = solid(images, PREFIX + "stand", full_art, (65, 167, 74, 207), 0.9)
    steel = solid(images, PREFIX + "steel", full_art, (72, 135, 84, 149), 0.96)
    darksteel = solid(images, PREFIX + "darksteel", full_art, (65, 168, 73, 180), 0.75)
    mesh = Mesh()

    body = [
        (69, 177),
        (74, 177),
        (75, 179),
        (79, 179),
        (80, 177),
        (85, 177),
        (85, 182),
        (84, 185),
        (82, 188),
        (85, 191),
        (85, 195),
        (83, 198),
        (80, 200),
        (76, 201),
        (72, 200),
        (69, 198),
        (68, 195),
        (68, 191),
        (70, 188),
        (69, 185),
        (70, 181),
    ]
    neck = [
        (78, 148),
        (80, 148),
        (80, 160),
        (79, 171),
        (78, 181),
        (74, 181),
        (75, 169),
        (76, 158),
        (77, 154),
    ]
    headstock = [
        (79, 136),
        (81, 136),
        (82, 138),
        (83, 141),
        (82, 144),
        (81, 147),
        (79, 149),
        (78, 147),
        (78, 143),
        (78, 139),
    ]
    solid_outline(mesh, body, 0.05, -0.04, guitar_front, guitar_back, guitar_back)
    solid_outline(mesh, neck, 0.035, -0.025, guitar_front, guitar_back, guitar_back)
    solid_outline(
        mesh, headstock, 0.045, -0.025, guitar_front, guitar_back, guitar_back
    )

    # Six real strings run from the headstock nut over the frets and pickups.
    for string in range(6):
        offset = -0.6 + string * 0.24

        def string_point(y, depth):
            center_x = 79 - 2.5 * (y - 148) / 30
            return projected_point(center_x + offset, y, depth)

        path = [
            string_point(145.5, 0.0455),
            string_point(148, 0.0355),
            string_point(178, 0.0355),
            string_point(178, 0.0507),
            string_point(191.5, 0.0507),
        ]
        for start, end in zip(path, path[1:]):
            mesh.segment(start, end, 0.0010, steel, 4)
    for y in (154, 158, 162, 166, 170, 174):
        neck_center = 79 - 2.5 * (y - 148) / 30
        mesh.segment(
            projected_point(neck_center - 1.1, y, 0.0358),
            projected_point(neck_center + 1.1, y, 0.0358),
            0.0014,
            steel,
            5,
        )
    for y in (187.5, 190):
        mesh.segment(
            projected_point(76.5, y, 0.052),
            projected_point(80.3, y, 0.052),
            0.004,
            darksteel,
            6,
        )

    # Tuning pegs and keys are visible at both sides of the source headstock.
    for base_x, tip_x, y in (
        (82, 85, 138.5),
        (82, 85, 141.5),
        (81.5, 84.5, 144.5),
        (79, 77, 140),
        (79, 77, 143),
    ):
        base = projected_point(base_x, y, 0.047)
        end = projected_point(tip_x, y, 0.047)
        mesh.segment(base, end, 0.0035, steel, 6)
        mesh.ellipsoid(*end, 0.005, 0.004, 0.004, head_finish, 8, 3)

    # A padded yoke, a rear support post, and body cradles carry the guitar.
    post_bottom = projected_point(76, 202, -0.05)
    post_top = projected_point(69, 171, -0.055)
    mesh.segment(post_bottom, post_top, 0.007, stand, 8)
    mesh.segment(
        projected_point(69, 171, -0.055),
        projected_point(67, 169, -0.045),
        0.008,
        stand,
        8,
    )
    mesh.segment(
        projected_point(67, 169, -0.045),
        projected_point(67, 173, -0.015),
        0.008,
        stand,
        8,
    )
    mesh.segment(
        projected_point(67, 173, -0.015),
        projected_point(79, 173, -0.015),
        0.008,
        stand,
        8,
    )
    mesh.segment(
        projected_point(79, 173, -0.015),
        projected_point(80, 169, -0.045),
        0.008,
        stand,
        8,
    )
    mesh.segment(
        projected_point(80, 169, -0.045),
        projected_point(82, 171, -0.055),
        0.008,
        stand,
        8,
    )
    post_cradle = projected_point(69 + 7 * (190 - 171) / (201 - 171), 190, -0.055)
    mesh.segment(post_cradle, projected_point(65.7, 192, 0.005), 0.010, stand, 8)
    mesh.segment(post_cradle, projected_point(86.3, 192, 0.005), 0.010, stand, 8)
    mesh.segment(
        projected_point(70, 184, -0.035),
        projected_point(68, 197, -0.035),
        0.008,
        stand,
        8,
    )
    mesh.segment(
        projected_point(83, 184, -0.035),
        projected_point(85, 197, -0.035),
        0.008,
        stand,
        8,
    )

    hub = projected_point(76, 202, -0.05)
    foot_specs = ((80.5, 204), (81.5, 204), (81, 205))
    for x, y in foot_specs:
        foot = point_at_z(x, y, 0.010)
        support_end = (foot[0], foot[1], 0.018)
        mesh.segment(hub, support_end, 0.007, stand, 8)
        mesh.box(
            foot[0] - 0.0035,
            foot[0] + 0.0035,
            foot[1] - 0.004,
            foot[1] + 0.004,
            0,
            0.007,
            darksteel,
        )
        mesh.ellipsoid(*foot, 0.005, 0.006, 0.010, darksteel, 8, 3)

    mesh.smooth({guitar_front, stand, steel, darksteel, head_finish})
    mesh.parts = [("guitar_and_stand", 0, len(mesh.faces))]
    return (
        mesh,
        "Gray electric guitar with six strings, tuning hardware, and a three-foot steel floor stand",
    )
