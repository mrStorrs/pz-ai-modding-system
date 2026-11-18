"""Source-shaped thin reliefs for Cathaya's heavy-load emoji sprites."""

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_94", "cathaya_furniture_03_95"}
PREFIX = "cathaya_emoji_heavy_load_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.006
MIN_ALPHA = 16


def _rectangles(image):
    active = {}
    finished = []
    alpha = image.getchannel("A")
    for y in range(image.height + 1):
        spans = []
        if y < image.height:
            x = 0
            while x < image.width:
                if alpha.getpixel((x, y)) < MIN_ALPHA:
                    x += 1
                    continue
                start = x
                x += 1
                while x < image.width and alpha.getpixel((x, y)) >= MIN_ALPHA:
                    x += 1
                spans.append((start, x))
        current = set(spans)
        for span, (first, last) in list(active.items()):
            if span not in current:
                finished.append((span[0], first, span[1], last + 1))
                del active[span]
        for span in spans:
            first, _ = active.get(span, (y, y))
            active[span] = (first, y)
    return finished


def _boundary(image):
    alpha = image.getchannel("A")
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x, y)) < MIN_ALPHA:
                continue
            if y == 0 or alpha.getpixel((x, y - 1)) < MIN_ALPHA:
                yield (x, y), (x + 1, y), (x, y)
            if x == image.width - 1 or alpha.getpixel((x + 1, y)) < MIN_ALPHA:
                yield (x + 1, y), (x + 1, y + 1), (x, y)
            if y == image.height - 1 or alpha.getpixel((x, y + 1)) < MIN_ALPHA:
                yield (x + 1, y + 1), (x, y + 1), (x, y)
            if x == 0 or alpha.getpixel((x - 1, y)) < MIN_ALPHA:
                yield (x, y + 1), (x, y), (x, y)


def _point(name, pixel, values, plane, z=None):
    u = values[4] + pixel[0]
    v = values[5] + pixel[1]
    if name.endswith("_95"):
        x, y = plane + (u - 64) / 64, plane
    else:
        x, y = plane, plane - (u - 64) / 64
    if z is None:
        z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(pixel, image):
    return (pixel[0] / image.width, pixel[1] / image.height)


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _mat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _mesh(name, values, image, images):
    if image.size != (values[2], values[3]) or values[6:] != [128, 256]:
        raise ValueError(
            f"Unexpected source packing for {name}: {image.size}, {values}"
        )
    is_south = name.endswith("_95")
    facing = "S" if is_south else "E"
    wanted = (0, 1, 0) if is_south else (1, 0, 0)
    outline_pixels = sum(
        alpha >= MIN_ALPHA for alpha in image.getchannel("A").getdata()
    )
    if outline_pixels < 1000:
        raise ValueError(f"Incomplete source alpha for {name}")

    front_plane = WALL + THICKNESS
    key = PREFIX + name
    art = key + "_source_art"
    images.setdefault(art, image.copy())
    edge_samples = [image.getpixel((x, y))[:3] for _, _, (x, y) in _boundary(image)]
    edge_rgb = tuple(
        sorted(p[i] for p in edge_samples)[len(edge_samples) // 2] for i in range(3)
    )
    rear = _mat(images, key + "_rear", tuple(round(c * 0.48) for c in edge_rgb))

    mesh = Mesh()
    rectangles = _rectangles(image)
    corners = {
        point
        for x0, y0, x1, y1 in rectangles
        for point in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    }
    split_points = corners | {p for a, b, _ in _boundary(image) for p in (a, b)}
    for x0, y0, x1, y1 in rectangles:
        ring = []
        ring.extend(
            (x, y0)
            for x in sorted(
                p[0] for p in split_points if p[1] == y0 and x0 <= p[0] <= x1
            )
        )
        ring.extend(
            (x1, y)
            for y in sorted(
                p[1] for p in split_points if p[0] == x1 and y0 < p[1] <= y1
            )
        )
        ring.extend(
            (x, y1)
            for x in sorted(
                (p[0] for p in split_points if p[1] == y1 and x0 <= p[0] < x1),
                reverse=True,
            )
        )
        ring.extend(
            (x0, y)
            for y in sorted(
                (p[1] for p in split_points if p[0] == x0 and y0 < p[1] < y1),
                reverse=True,
            )
        )
        center = ((x0 + x1) / 2, (y0 + y1) / 2)
        center_front = _point(name, center, values, front_plane)
        center_back = _point(name, center, values, WALL, center_front[2])
        for i, pixel in enumerate(ring):
            next_pixel = ring[(i + 1) % len(ring)]
            front_a = _point(name, pixel, values, front_plane)
            front_b = _point(name, next_pixel, values, front_plane)
            if (
                sum(
                    _cross(center_front, front_a, front_b)[j] * wanted[j]
                    for j in range(3)
                )
                < 0
            ):
                front_a, front_b = front_b, front_a
                pixel, next_pixel = next_pixel, pixel
            back_a = _point(name, pixel, values, WALL, front_a[2])
            back_b = _point(name, next_pixel, values, WALL, front_b[2])
            mesh.face(
                [center_front, front_a, front_b],
                art,
                [_uv(center, image), _uv(pixel, image), _uv(next_pixel, image)],
            )
            mesh.face([center_back, back_b, back_a], rear)
    for a, b, pixel in _boundary(image):
        front_a = _point(name, a, values, front_plane)
        front_b = _point(name, b, values, front_plane)
        back_a = _point(name, a, values, WALL, front_a[2])
        back_b = _point(name, b, values, WALL, front_b[2])
        quad = [front_b, front_a, back_a, back_b]
        side_uv = (
            pixel[0] / max(1, image.width - 1),
            pixel[1] / max(1, image.height - 1),
        )
        mesh.face(quad, art, [side_uv] * 4)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "S" if name.endswith("_95") else "E"
    attachment = "attachedN" if facing == "S" else "attachedW"
    if (
        props.get("GroupName") != "Emoji"
        or props.get("CustomName") != "Heavy load"
        or props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or props.get(attachment) != ""
    ):
        raise ValueError(f"Unexpected source metadata for {name}")
    mesh = _mesh(name, values, image, images)
    return (
        mesh,
        "alpha-shaped heavy-load emoji wall relief, with individual source-pixel panels and a closed thin profile",
    )
