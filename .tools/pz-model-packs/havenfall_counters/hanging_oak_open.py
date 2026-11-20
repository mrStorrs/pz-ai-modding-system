"""Finite wall-mounted ESHF messy hanging 05 counter sections."""

from collections import deque
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "HavenFall"
TASK = "havenfall_conuters01_60"
NAMES = {"HavenFall-conuters-01_60", "HavenFall-conuters-01_62"}
K = 78.383666
FACING_ANGLE = {"S": 0, "E": -90}

# Source-canvas bounds solve both anchored facings at 128x256: the rear plane
# is on the tile wall edge and the upper and lower corners land at y=0 and 100.
X0, X1 = -0.4815, 0.4185
Y0, Y1 = -0.5000, 0.1250
Z0, Z1 = 1.8000, 2.4500
FACE_Z_OFFSET = {"S": 0.013, "E": 0.045}
AP_X0, AP_X1 = 0.0600, 0.4000
AP_Z0, AP_Z1 = 1.9050, 2.3150


def full_source(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def opaque_source(canvas, key):
    if key in _FIELDS:
        return _FIELDS[key]
    src = canvas.convert("RGBA")
    pixels = list(src.getdata())
    w, h = src.size
    seeds = [i for i, pixel in enumerate(pixels) if pixel[3] >= 128]
    if not seeds:
        raise ValueError("Source canvas has no opaque furniture pixels")
    labels = [-1] * (w * h)
    queue = deque()
    for i in seeds:
        labels[i] = i
        queue.append(i)
    while queue:
        i = queue.popleft()
        x, y = i % w, i // w
        label = labels[i]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                j = ny * w + nx
                if labels[j] < 0:
                    labels[j] = label
                    queue.append(j)
    out = Image.new("RGBA", (w, h))
    out.putdata([(*pixels[labels[i]][:3], 255) for i in range(w * h)])
    _FIELDS[key] = out
    return out


_FIELDS = {}


def screen(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def source_uv(point, size):
    sx, sy = screen(point)
    width, height = size
    return (
        max(0.0, min(1.0, (sx - 0.5) / (width - 1))),
        max(0.0, min(1.0, (sy - 0.5) / (height - 1))),
    )


def _face(mesh, points, normal, finish="projected"):
    points = list(points)
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    cross = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(cross[i] * normal[i] for i in range(3)) < 0:
        points.reverse()
    mesh.face(points, finish)


def _shell():
    mesh = Mesh()
    x0, x1, y0, y1, z0, z1 = X0, X1, Y0, Y1, Z0, Z1
    ax0, ax1, az0, az1 = AP_X0, AP_X1, AP_Z0, AP_Z1
    inner_y = y0 + 0.085
    xs = (x0, ax0, ax1, x1)
    zs = (z0, az0, az1, z1)

    # Split shared boundary edges at the aperture vertices so the shell stays
    # a closed directed manifold after OBJ polygon triangulation.
    for xa, xb in zip(xs, xs[1:]):
        for za, zb in zip(zs, zs[1:]):
            _face(
                mesh,
                [(xa, y0, za), (xa, y0, zb), (xb, y0, zb), (xb, y0, za)],
                (0, -1, 0),
                "hidden",
            )
    for za, zb in zip(zs, zs[1:]):
        _face(
            mesh, [(x0, y0, za), (x0, y1, za), (x0, y1, zb), (x0, y0, zb)], (-1, 0, 0)
        )
        _face(mesh, [(x1, y0, za), (x1, y0, zb), (x1, y1, zb), (x1, y1, za)], (1, 0, 0))
    for xa, xb in zip(xs, xs[1:]):
        _face(mesh, [(xa, y0, z1), (xa, y1, z1), (xb, y1, z1), (xb, y0, z1)], (0, 0, 1))
        _face(
            mesh,
            [(xa, y0, z0), (xb, y0, z0), (xb, y1, z0), (xa, y1, z0)],
            (0, 0, -1),
            "hidden",
        )

    # Left door/panel; its right edge is partitioned around the real opening.
    for za, zb in zip(zs, zs[1:]):
        _face(
            mesh, [(x0, y1, za), (ax0, y1, za), (ax0, y1, zb), (x0, y1, zb)], (0, 1, 0)
        )

    # Timber header, lower rail and right stile frame the open cavity.
    _face(
        mesh, [(ax0, y1, az1), (ax1, y1, az1), (ax1, y1, z1), (ax0, y1, z1)], (0, 1, 0)
    )
    _face(mesh, [(ax1, y1, az1), (x1, y1, az1), (x1, y1, z1), (ax1, y1, z1)], (0, 1, 0))
    _face(
        mesh, [(ax0, y1, z0), (ax1, y1, z0), (ax1, y1, az0), (ax0, y1, az0)], (0, 1, 0)
    )
    _face(mesh, [(ax1, y1, z0), (x1, y1, z0), (x1, y1, az0), (ax1, y1, az0)], (0, 1, 0))
    _face(
        mesh, [(ax1, y1, az0), (x1, y1, az0), (x1, y1, az1), (ax1, y1, az1)], (0, 1, 0)
    )

    # Recess returns and back close the cavity while leaving its opening real.
    _face(
        mesh,
        [(ax0, y1, az0), (ax0, inner_y, az0), (ax0, inner_y, az1), (ax0, y1, az1)],
        (1, 0, 0),
        "cavity",
    )
    _face(
        mesh,
        [(ax1, y1, az0), (ax1, y1, az1), (ax1, inner_y, az1), (ax1, inner_y, az0)],
        (-1, 0, 0),
        "cavity",
    )
    _face(
        mesh,
        [(ax0, y1, az1), (ax1, y1, az1), (ax1, inner_y, az1), (ax0, inner_y, az1)],
        (0, 0, -1),
        "cavity",
    )
    _face(
        mesh,
        [(ax0, y1, az0), (ax0, inner_y, az0), (ax1, inner_y, az0), (ax1, y1, az0)],
        (0, 0, 1),
        "cavity",
    )
    _face(
        mesh,
        [
            (ax0, inner_y, az0),
            (ax0, inner_y, az1),
            (ax1, inner_y, az1),
            (ax1, inner_y, az0),
        ],
        (0, 1, 0),
        "cavity",
    )

    # Source-observed pale broken contents rest on the lower cavity ledge.
    for bounds in (
        (0.075, 0.155, 0.025, 0.075, 1.904, 1.955),
        (0.170, 0.250, 0.045, 0.105, 1.904, 1.941),
        (0.275, 0.365, 0.015, 0.065, 1.904, 1.963),
    ):
        _closed_box(mesh, bounds)

    # A small knob is mounted to the intact left panel.
    knob = Mesh()
    knob.ellipsoid(
        -0.105, y1 + 0.019, 2.275, 0.020, 0.020, 0.020, "projected", sides=8, rings=4
    )
    mesh.add(knob)
    return mesh


def _closed_box(mesh, b):
    x0, x1, y0, y1, z0, z1 = b
    a, b0, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, normal in (
        ((a, d, c, b0), (0, 0, -1)),
        ((e, f, g, h), (0, 0, 1)),
        ((a, b0, f, e), (0, -1, 0)),
        ((d, h, g, c), (0, 1, 0)),
        ((a, e, h, d), (-1, 0, 0)),
        ((b0, c, g, f), (1, 0, 0)),
    ):
        _face(mesh, points, normal)


def _oriented(base, angle, material, hidden_material, size, dz):
    mesh = Mesh()
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for points, finish, _uv in base.faces:
        oriented = [(x * c - y * s, x * s + y * c, z + dz) for x, y, z in points]
        a, b, d = oriented[:3]
        ab = [b[i] - a[i] for i in range(3)]
        ad = [d[i] - a[i] for i in range(3)]
        normal = (
            ab[1] * ad[2] - ab[2] * ad[1],
            ab[2] * ad[0] - ab[0] * ad[2],
            ab[0] * ad[1] - ab[1] * ad[0],
        )
        front_visible = (
            normal[0] * 0.6123724357 + normal[1] * 0.6123724357 + normal[2] * 0.5 > 1e-9
        )
        texture = (
            material
            if finish == "cavity" or (finish == "projected" and front_visible)
            else hidden_material
        )
        mesh.face(oriented, texture, [source_uv(point, size) for point in oriented])
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") not in FACING_ANGLE:
        raise ValueError(f"Unexpected counter facing: {name} / {props.get('Facing')}")
    canvas = full_source(values, image)
    key = f"{TASK}_{name.rsplit('_', 1)[-1]}_opaque_source"
    if key not in images:
        images[key] = opaque_source(canvas, key)
    hidden_key = f"{TASK}_{name.rsplit('_', 1)[-1]}_sampled_hidden_wood"
    if hidden_key not in images:
        pixels = canvas.load()
        bounds = range(108, 123) if props["Facing"] == "S" else range(2, 18)
        samples = [
            pixels[x, y][:3]
            for y in range(52, 85)
            for x in bounds
            if 0 <= x < canvas.width and pixels[x, y][3] >= 128
        ]
        if not samples:
            raise ValueError(f"No observed side wood to sample: {name}")
        color = tuple(
            sorted(sample[i] for sample in samples)[len(samples) // 2] for i in range(3)
        )
        images[hidden_key] = Image.new("RGBA", (8, 8), color + (255,))
    mesh = _oriented(
        _shell(),
        FACING_ANGLE[props["Facing"]],
        key,
        hidden_key,
        canvas.size,
        FACE_Z_OFFSET[props["Facing"]],
    )
    return (
        mesh,
        "HavenFall detailed wall-flush broken wooden counter with recessed contents",
    )
