from __future__ import annotations


from PIL import Image

from model_geometry import Mesh

PREFIX = "hf_messy_corner_counter"
HEIGHT = 0.8742
SHAPES = {
    "HavenFall-conuters-01_8": {
        "facing": "N",
        "points": [
            (-0.470274, -0.521603),
            (0.124326, -0.521603),
            (0.124326, -0.124769),
            (0.521906, -0.124769),
            (0.521906, 0.487203),
            (-0.470274, 0.487203),
        ],
        "notch_probe": (0.32, -0.32),
        "wood": (22, 184, 46, 232),
    },
    "HavenFall-conuters-01_10": {
        "facing": "E",
        "points": [
            (-0.124769, -0.521906),
            (0.486997, -0.521906),
            (0.486997, 0.470274),
            (-0.521603, 0.470274),
            (-0.521603, -0.124631),
            (-0.124769, -0.124631),
        ],
        "notch_probe": (-0.32, -0.32),
        "wood": (8, 183, 32, 232),
    },
    "HavenFall-conuters-01_12": {
        "facing": "S",
        "points": [
            (-0.466602, -0.470266),
            (0.496403, -0.470266),
            (0.496403, 0.124666),
            (0.142936, 0.124666),
            (0.142936, 0.495506),
            (-0.466602, 0.495506),
        ],
        "notch_probe": (0.32, 0.32),
        "wood": (82, 182, 107, 231),
    },
    "HavenFall-conuters-01_14": {
        "facing": "W",
        "points": [
            (-0.521905, -0.468672),
            (0.488570, -0.468672),
            (0.488570, 0.519303),
            (-0.103305, 0.519303),
            (-0.103305, 0.142929),
            (-0.521905, 0.142929),
        ],
        "notch_probe": (-0.32, 0.32),
        "wood": (47, 186, 73, 231),
    },
}


def _canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _opaque_canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (45, 31, 19, 255))
    result.alpha_composite(_canvas(values, image))
    return result


def _uv(point):
    x, y, z = point
    px = max(0.0, min(127.0, 64 + 64 * (x - y)))
    py = max(0.0, min(255.0, 224 + 32 * (x + y) - 78.383666 * z))
    return px / 127, py / 255


def _face(mesh, points, material, projected=True):
    if projected:
        uv = [_uv(point) for point in points]
    else:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)][: len(points)]
    mesh.face(points, material, uv)


def _scaled(points, scale):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    return [(cx + (x - cx) * scale, cy + (y - cy) * scale) for x, y in points]


def _ring(points, scale, z):
    return [(x, y, z) for x, y in _scaled(points, scale)]


def _inside_triangle(p, a, b, c):
    def cross(o, q, r):
        return (q[0] - o[0]) * (r[1] - o[1]) - (q[1] - o[1]) * (r[0] - o[0])

    return (
        cross(a, b, p) >= -1e-10
        and cross(b, c, p) >= -1e-10
        and cross(c, a, p) >= -1e-10
    )


def _triangulate(points):
    remaining = list(range(len(points)))
    result = []
    while len(remaining) > 3:
        ear = None
        for j, current in enumerate(remaining):
            previous = remaining[j - 1]
            following = remaining[(j + 1) % len(remaining)]
            a, b, c = points[previous], points[current], points[following]
            area = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if area <= 1e-10:
                continue
            if any(
                _inside_triangle(points[k], a, b, c)
                for k in remaining
                if k not in (previous, current, following)
            ):
                continue
            ear = (previous, current, following)
            break
        if ear is None:
            raise ValueError("Could not triangulate the corner counter's concave cap")
        result.append(ear)
        remaining.remove(ear[1])
    result.append(tuple(remaining))
    return result


def _l_shell(mesh, points, source_key, wood_key):
    profile = [
        _ring(points, 0.978, 0.0),
        _ring(points, 0.978, 0.062),
        _ring(points, 1.0, 0.104),
        _ring(points, 1.0, 0.765),
        _ring(points, 1.0, 0.817),
        _ring(points, 0.986, 0.866),
        _ring(points, 0.986, HEIGHT),
    ]
    cap_points = [(x, y, HEIGHT) for x, y in _scaled(points, 0.986)]
    for tri in _triangulate(_scaled(points, 0.986)):
        _face(mesh, [cap_points[i] for i in tri], source_key)
    for lower, upper in zip(profile, profile[1:]):
        for i in range(len(points)):
            j = (i + 1) % len(points)
            a2, b2 = points[i], points[j]
            dx, dy = b2[0] - a2[0], b2[1] - a2[1]
            nx, ny = dy, -dx
            visible = nx > 1e-8 or ny > 1e-8
            _face(
                mesh,
                [lower[i], lower[j], upper[j], upper[i]],
                source_key if visible else wood_key,
                visible,
            )
    bottom = [(x, y, 0.0) for x, y in _scaled(points, 0.978)]
    for tri in _triangulate(_scaled(points, 0.978)):
        _face(mesh, [bottom[i] for i in reversed(tri)], wood_key, False)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in SHAPES:
        return None
    spec = SHAPES[name]
    source_key = f"{PREFIX}_{name}_source"
    wood_key = f"{PREFIX}_{name}_wood"
    if source_key not in images:
        images[source_key] = _opaque_canvas(values, image)
        crop = _canvas(values, image).crop(spec["wood"]).convert("RGBA")
        wood = Image.new("RGBA", crop.size, (45, 31, 19, 255))
        wood.alpha_composite(crop)
        images[wood_key] = wood.resize((64, 128), Image.Resampling.BILINEAR)
    mesh = Mesh()
    _l_shell(mesh, spec["points"], source_key, wood_key)
    return (
        mesh,
        f"HavenFall source-projected solid L-corner counter, {spec['facing']} facing, with notched footprint, dark wood carcass, top rim and finite plinth",
    )
