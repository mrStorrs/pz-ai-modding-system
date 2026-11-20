"""Finite wall-mounted Ro-Miku Matrix prints with source-exact front art."""

from collections import defaultdict
import hashlib
import statistics
from PIL import Image
from model_geometry import Mesh

NAMES = {"robin_furniture04_56", "robin_furniture04_57"}
EXPECTED = {
    "robin_furniture04_56": (
        "E",
        "d34d018c734f08d6932a185e7b155b098e10946183805ced26969d7380f3de07",
    ),
    "robin_furniture04_57": (
        "S",
        "70416ab49136a2fb73e93554eede4c121eef6bf810b9db7c52ddf471f1d717d6",
    ),
}
FRONT_XY = {"E": -0.47, "S": -0.47}
BACK_XY = {"E": -0.50, "S": -0.50}
THRESHOLD = 128


def _world(u, v, facing, depth):
    """Invert the verified 128x256 source camera onto its actual wall plane."""
    if facing == "E":
        x = depth
        y = x + 1.0 - u / 64.0
        z = (224.0 + 32.0 * (x + y) - v) / 78.383666
    else:
        y = depth
        x = u / 64.0 + y - 1.0
        z = (224.0 + 32.0 * (x + y) - v) / 78.383666
    return (x, y, z)


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _signed_area(points):
    return (
        sum(
            points[i][0] * points[(i + 1) % len(points)][1]
            - points[(i + 1) % len(points)][0] * points[i][1]
            for i in range(len(points))
        )
        / 2.0
    )


def _outline(image):
    width, height = image.size
    alpha = image.getchannel("A")
    mask = [
        [alpha.getpixel((x, y)) >= THRESHOLD for x in range(width)]
        for y in range(height)
    ]
    edges = set()
    for y in range(height):
        for x in range(width):
            if not mask[y][x]:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.add(((x, y), (x + 1, y)))
            if x + 1 == width or not mask[y][x + 1]:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y + 1 == height or not mask[y + 1][x]:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not mask[y][x - 1]:
                edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for start, end in edges:
        outgoing[start].append(end)
    loops = []
    while edges:
        edge = next(iter(edges))
        start, current = edge
        loop = [start]
        while (start, current) in edges:
            edges.remove((start, current))
            loop.append(current)
            following = [
                (current, end) for end in outgoing[current] if (current, end) in edges
            ]
            if not following:
                break
            start, current = following[0]
        if loop[-1] == loop[0]:
            loop.pop()
        loops.append(loop)
    if len(loops) != 1:
        raise ValueError(f"Expected one solid frame outline, found {len(loops)}")
    points = loops[0]
    simplified = []
    for i, p in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % len(points)]
        if ((p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0])) != 0:
            simplified.append(p)
    return simplified


def _inside(point, a, b, c, orientation):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    return (
        orientation * side(a, b, point) >= -1e-8
        and orientation * side(b, c, point) >= -1e-8
        and orientation * side(c, a, point) >= -1e-8
    )


def _triangulate(points):
    orientation = 1.0 if _signed_area(points) > 0 else -1.0
    indices = list(range(len(points)))
    triangles = []
    while len(indices) > 3:
        found = False
        for j, current in enumerate(indices):
            previous = indices[j - 1]
            following = indices[(j + 1) % len(indices)]
            a, b, c = points[previous], points[current], points[following]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if orientation * cross <= 1e-8:
                continue
            if any(
                _inside(points[candidate], a, b, c, orientation)
                for candidate in indices
                if candidate not in (previous, current, following)
            ):
                continue
            triangles.append((previous, current, following))
            del indices[j]
            found = True
            break
        if not found:
            raise ValueError("Could not triangulate source frame outline")
    triangles.append(tuple(indices))
    return triangles


def _frame_samples(image):
    pixels = [p for p in image.getdata() if p[3] >= THRESHOLD]
    neutral = [p for p in pixels if min(p[:3]) > 35 and max(p[:3]) - min(p[:3]) < 24]
    if not neutral:
        raise ValueError("Source frame has no opaque neutral metal pixels")
    side = tuple(int(statistics.median(p[k] for p in neutral)) for k in range(3))
    dark = [p for p in pixels if max(p[:3]) < 36]
    back = (
        tuple(int(statistics.median(p[k] for p in dark)) for k in range(3))
        if dark
        else (12, 12, 12)
    )
    return side, back


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing, expected_hash = EXPECTED[name]
    if props.get("Facing") != facing or tuple(values[-2:]) != (128, 256):
        raise ValueError(f"Unexpected source metadata for {name}")
    if (
        props.get("GroupName") != "Ro-Miku Matrix"
        or props.get("CustomName") != "Painting"
    ):
        raise ValueError(f"Unexpected family properties for {name}")
    full = Image.new("RGBA", (int(values[6]), int(values[7])))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    if hashlib.sha256(full.tobytes()).hexdigest() != expected_hash:
        raise ValueError(f"Original canvas changed for {name}")
    key = f"estate_ro_miku_matrix_{facing}_print_opaque"
    side_key = f"estate_ro_miku_matrix_{facing}_frame_side"
    back_key = f"estate_ro_miku_matrix_{facing}_opaque_back"
    if key not in images:
        print_image = full.copy()
        print_image.putalpha(255)
        images[key] = print_image
        side, back = _frame_samples(image.convert("RGBA"))
        images[side_key] = Image.new("RGBA", (1, 1), (*side, 255))
        images[back_key] = Image.new("RGBA", (1, 1), (*back, 255))

    outline = _outline(full)
    screen_points = outline
    front = [_world(u, v, facing, FRONT_XY[facing]) for u, v in screen_points]
    center_u = sum(point[0] for point in screen_points) / len(screen_points)
    center_v = sum(point[1] for point in screen_points) / len(screen_points)
    # The metal frame bevels inward toward the wall-contacting backing.
    back_screen = [
        (center_u + (u - center_u) * 0.98, center_v + (v - center_v) * 0.98)
        for u, v in screen_points
    ]
    back = [_world(u, v, facing, BACK_XY[facing]) for u, v in back_screen]
    wall_normal = (1.0, 0.0, 0.0) if facing == "E" else (0.0, 1.0, 0.0)
    if (
        sum(_cross(front[0], front[1], front[2])[k] * wall_normal[k] for k in range(3))
        < 0
    ):
        outline.reverse()
        screen_points.reverse()
        front.reverse()
        back.reverse()
    triangles = _triangulate(screen_points)
    mesh = Mesh()
    for tri in triangles:
        points = [front[i] for i in tri]
        uvs = [
            ((screen_points[i][0] - 0.5) / 127.0, (screen_points[i][1] - 0.5) / 255.0)
            for i in tri
        ]
        if sum(_cross(*points)[k] * wall_normal[k] for k in range(3)) < 0:
            points.reverse()
            uvs.reverse()
        mesh.face(points, key, uvs)
        back_points = [back[tri[0]], back[tri[2]], back[tri[1]]]
        mesh.face(back_points, back_key, [(0.5, 0.5)] * 3)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        points = [front[j], front[i], back[i], back[j]]
        mesh.face(points, side_key, [(0.5, 0.5)] * 4)
    return (
        mesh,
        f"Opaque source-exact {facing} Matrix print on a closed finite frame/back, rear face contacts wall plane -0.5",
    )
