"""Source-shaped thin wall reliefs for Cathaya's bored emoji sprites."""

from collections import deque
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_86", "cathaya_furniture_03_87"}
PREFIX = "cathaya_emoji_bored_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.012


def _canvas(values, image):
    out = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    out.alpha_composite(image, (values[4], values[5]))
    return out


def _largest_component(canvas):
    alpha = canvas.getchannel("A")
    pixels = alpha.load()
    seen = set()
    best = []
    for y in range(canvas.height):
        for x in range(canvas.width):
            if pixels[x, y] < 128 or (x, y) in seen:
                continue
            queue = deque([(x, y)])
            seen.add((x, y))
            points = []
            while queue:
                px, py = queue.popleft()
                points.append((px, py))
                for q in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                    qx, qy = q
                    if (
                        0 <= qx < canvas.width
                        and 0 <= qy < canvas.height
                        and q not in seen
                        and pixels[qx, qy] >= 128
                    ):
                        seen.add(q)
                        queue.append(q)
            if len(points) > len(best):
                best = points
    if not best:
        raise ValueError("Emoji source has no opaque connected face")
    return best


def _hull(points):
    points = sorted(set((x, -y) for x, y in points))
    if len(points) < 3:
        raise ValueError("Emoji silhouette is degenerate")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    return [(x, -y) for x, y in hull]


def _world(name, pixel, plane):
    u, v = pixel
    if name.endswith("_87"):
        y = plane
        x = plane + (u - 64) / 64
    else:
        x = plane
        y = plane - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(pixel):
    return (pixel[0] / 127, pixel[1] / 255)


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _mat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _mesh(name, canvas, images):
    opaque = _largest_component(canvas)
    outline = _hull(opaque)
    facing = "S" if name.endswith("_87") else "E"
    props_plane = WALL + THICKNESS
    front = [_world(name, p, props_plane) for p in outline]
    back = [_world(name, p, WALL) for p in outline]
    wanted = (0, 1, 0) if facing == "S" else (1, 0, 0)
    normal = _normal(front)
    if sum(normal[i] * wanted[i] for i in range(3)) < 0:
        outline.reverse()
        front.reverse()
        back.reverse()
    pixels = canvas.load()
    edge_colors = []
    opaque_set = set(opaque)
    for x, y in opaque:
        near = any(
            (x + dx, y + dy) not in opaque_set
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if near:
            r, g, b, a = pixels[x, y]
            if a >= 128:
                edge_colors.append((r, g, b))
    side_rgb = (
        tuple(
            sorted(p[i] for p in edge_colors)[len(edge_colors) // 2] for i in range(3)
        )
        if edge_colors
        else (65, 67, 70)
    )
    name_key = PREFIX + name
    art = name_key + "_source_art"
    images.setdefault(art, canvas.copy())
    side = _mat(images, name_key + "_edge", side_rgb)
    backing = _mat(images, name_key + "_back", tuple(round(c * 0.72) for c in side_rgb))

    mesh = Mesh()
    mesh.face(front, art, [_uv(p) for p in outline])
    mesh.face(back[::-1], backing)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[j], front[i], back[i], back[j]], side)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_86") else "S"
    attachment = "attachedW" if facing == "E" else "attachedN"
    if (
        props.get("GroupName") != "Emoji"
        or props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or props.get(attachment) != ""
    ):
        raise ValueError(f"Unexpected wall attachment metadata for {name}")
    canvas = _canvas(values, image)
    mesh = _mesh(name, canvas, images)
    return (
        mesh,
        "source-art bored emoji relief with a thin closed profile and full-area wall-contact backing",
    )
