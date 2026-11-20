"""Source-matched finite geometry for HavenFall's ESHF_messy 02 counter."""

from PIL import Image

from model_geometry import Mesh


PREFIX = "hf_counter17_"
CAMERA_Z = 78.383666
CANVAS = (128, 256)
FACING_ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
ANCHOR_CORRECTION = {
    "S": (0.005, -0.004),
    "E": (-0.033, 0.003),
    "N": (0.014, 0.063),
    "W": (0.050, 0.010),
}


def _source_texture(name, values, image, images):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    rgba = image.convert("RGBA")
    pixels = [pixel[:3] for pixel in rgba.getdata() if pixel[3] >= 128]
    if not pixels:
        pixels = [(61, 46, 32)]
    base = tuple(
        round(sum(pixel[i] for pixel in pixels) / len(pixels)) for i in range(3)
    )
    canvas = Image.new("RGBA", CANVAS, base + (255,))
    canvas.alpha_composite(rgba, (int(values[4]), int(values[5])))
    images[key] = canvas.crop((0, 112, 128, 256))
    return key


def _uv(points):
    result = []
    for x, y, z in points:
        sx = 64.0 + 64.0 * (x - y)
        sy = 224.0 + 32.0 * (x + y) - CAMERA_Z * z
        result.append(
            (max(0.0, min(1.0, sx / 128.0)), max(0.0, min(1.0, (sy - 112.0) / 144.0)))
        )
    return result


def _local_uv(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda axis: spans[axis], reverse=True)[:2]
    lows = [min(p[axis] for p in points) for axis in axes]
    widths = [max(spans[axis], 1e-9) for axis in axes]
    return [
        tuple(
            max(0.0, min(1.0, (p[a] - lo) / w)) for a, lo, w in zip(axes, lows, widths)
        )
        for p in points
    ]


def _wood_material(name, image, images):
    key = PREFIX + "wood_" + name
    if key not in images:
        rgba = image.convert("RGBA")
        y0 = int(rgba.height * 0.48)
        samples = [
            p[:3]
            for p in rgba.crop((0, y0, rgba.width, rgba.height)).getdata()
            if p[3] >= 128
        ]
        if not samples:
            samples = [(57, 42, 29)]
        base = tuple(
            min(112, round(sorted(p[i] for p in samples)[len(samples) // 2] * 1.5))
            for i in range(3)
        )
        images[key] = Image.new("RGBA", (16, 16), base + (255,))
    return key


def _face(mesh, points, normal, material="finish"):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    cross = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(cross[i] * normal[i] for i in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _counter():
    mesh = Mesh()

    body_x = 0.366
    body_y = 0.366
    body_bottom, body_top = 0.090, 0.770
    base_x = base_y = 0.376
    cap_x = cap_y = 0.400
    floor_z, cap_z = 0.0, 0.867
    xs = sorted(
        {
            -body_x,
            -0.343,
            -0.325,
            -0.033,
            -0.015,
            -0.006,
            0.012,
            0.015,
            0.033,
            0.325,
            0.343,
            body_x,
        }
    )
    zs = sorted(
        {body_bottom, 0.155, 0.179, 0.310, 0.320, 0.390, 0.400, 0.676, 0.700, body_top}
    )

    def ledge(outer_x, outer_y, inner_x, inner_y, z, normal_z):
        rx = sorted(set(xs + [-outer_x, outer_x]))
        ry = sorted({-outer_y, -inner_y, inner_y, outer_y})
        for a, b in zip(rx, rx[1:]):
            for c, d in zip(ry, ry[1:]):
                cx, cy = (a + b) * 0.5, (c + d) * 0.5
                if abs(cx) < inner_x - 1e-9 and abs(cy) < inner_y - 1e-9:
                    continue
                _face(
                    mesh, [(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, normal_z)
                )

    # The front is one watertight heightfield; the raised door stiles surround
    # recessed central fields without overlapping boxes or hidden duplicate faces.
    door_ranges = ((-0.343, -0.015), (0.015, 0.343))
    panel_y = []
    for z0, z1 in zip(zs, zs[1:]):
        zc = (z0 + z1) * 0.5
        row = []
        for x0, x1 in zip(xs, xs[1:]):
            xc = (x0 + x1) * 0.5
            y = body_y
            if -0.006 < xc < 0.012 and 0.320 < zc < 0.390:
                y = 0.408
            else:
                for d0, d1 in door_ranges:
                    if d0 < xc < d1 and 0.155 < zc < 0.700:
                        in_frame = (
                            xc < d0 + 0.018
                            or xc > d1 - 0.018
                            or zc < 0.179
                            or zc > 0.676
                        )
                        y = 0.392 if in_frame else 0.378
                        break
            row.append(y)
        panel_y.append(row)
    for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            y = panel_y[j][i]
            _face(mesh, [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], (0, 1, 0))
            if i + 1 < len(xs) - 1:
                other = panel_y[j][i + 1]
                if abs(y - other) > 1e-8:
                    _face(
                        mesh,
                        [(x1, y, z0), (x1, other, z0), (x1, other, z1), (x1, y, z1)],
                        (1 if y > other else -1, 0, 0),
                    )
            if j + 1 < len(zs) - 1:
                other = panel_y[j + 1][i]
                if abs(y - other) > 1e-8:
                    _face(
                        mesh,
                        [(x0, y, z1), (x0, other, z1), (x1, other, z1), (x1, y, z1)],
                        (0, 0, 1 if y > other else -1),
                    )

    # Body back and sides follow the front grid so every split edge is paired.
    for z0, z1 in zip(zs, zs[1:]):
        for x0, x1 in zip(xs, xs[1:]):
            _face(
                mesh,
                [
                    (x0, -body_y, z0),
                    (x1, -body_y, z0),
                    (x1, -body_y, z1),
                    (x0, -body_y, z1),
                ],
                (0, -1, 0),
            )
    for z0, z1 in zip(zs, zs[1:]):
        _face(
            mesh,
            [
                (body_x, -body_y, z0),
                (body_x, body_y, z0),
                (body_x, body_y, z1),
                (body_x, -body_y, z1),
            ],
            (1, 0, 0),
        )
        _face(
            mesh,
            [
                (-body_x, -body_y, z0),
                (-body_x, body_y, z0),
                (-body_x, body_y, z1),
                (-body_x, -body_y, z1),
            ],
            (-1, 0, 0),
        )

    # Stepped lower plinth meets the cabinet sides through one annular ledge.
    ledge(base_x, base_y, body_x, body_y, body_bottom, 1)
    for x0, x1 in zip(
        sorted(set(xs + [-base_x, base_x])), sorted(set(xs + [-base_x, base_x]))[1:]
    ):
        _face(
            mesh,
            [
                (x0, base_y, floor_z),
                (x1, base_y, floor_z),
                (x1, base_y, body_bottom),
                (x0, base_y, body_bottom),
            ],
            (0, 1, 0),
        )
        _face(
            mesh,
            [
                (x0, -base_y, floor_z),
                (x1, -base_y, floor_z),
                (x1, -base_y, body_bottom),
                (x0, -base_y, body_bottom),
            ],
            (0, -1, 0),
        )
    for y0, y1 in zip((-base_y, -body_y, body_y), (-body_y, body_y, base_y)):
        _face(
            mesh,
            [
                (base_x, y0, floor_z),
                (base_x, y1, floor_z),
                (base_x, y1, body_bottom),
                (base_x, y0, body_bottom),
            ],
            (1, 0, 0),
        )
        _face(
            mesh,
            [
                (-base_x, y0, floor_z),
                (-base_x, y1, floor_z),
                (-base_x, y1, body_bottom),
                (-base_x, y0, body_bottom),
            ],
            (-1, 0, 0),
        )

    # Thick overhanging counter slab and its underside reveal.
    ledge(cap_x, cap_y, body_x, body_y, body_top, -1)
    slab_xs = sorted(set(xs + [-cap_x, cap_x]))
    for x0, x1 in zip(slab_xs, slab_xs[1:]):
        _face(
            mesh,
            [
                (x0, cap_y, body_top),
                (x1, cap_y, body_top),
                (x1, cap_y, cap_z),
                (x0, cap_y, cap_z),
            ],
            (0, 1, 0),
        )
        _face(
            mesh,
            [
                (x0, -cap_y, body_top),
                (x1, -cap_y, body_top),
                (x1, -cap_y, cap_z),
                (x0, -cap_y, cap_z),
            ],
            (0, -1, 0),
        )
    for y0, y1 in zip((-cap_y, -body_y, body_y), (-body_y, body_y, cap_y)):
        _face(
            mesh,
            [
                (cap_x, y0, body_top),
                (cap_x, y1, body_top),
                (cap_x, y1, cap_z),
                (cap_x, y0, cap_z),
            ],
            (1, 0, 0),
        )
        _face(
            mesh,
            [
                (-cap_x, y0, body_top),
                (-cap_x, y1, body_top),
                (-cap_x, y1, cap_z),
                (-cap_x, y0, cap_z),
            ],
            (-1, 0, 0),
        )

    # Floor cap and work surface cap are tiled to match each perimeter edge.
    ys = sorted({-base_y, -body_y, body_y, base_y})
    for x0, x1 in zip(
        sorted(set(xs + [-base_x, base_x])), sorted(set(xs + [-base_x, base_x]))[1:]
    ):
        for y0, y1 in zip(ys, ys[1:]):
            _face(
                mesh,
                [
                    (x0, y0, floor_z),
                    (x0, y1, floor_z),
                    (x1, y1, floor_z),
                    (x1, y0, floor_z),
                ],
                (0, 0, -1),
            )
    slab_ys = sorted({-cap_y, -body_y, body_y, cap_y})
    for x0, x1 in zip(slab_xs, slab_xs[1:]):
        for y0, y1 in zip(slab_ys, slab_ys[1:]):
            _face(
                mesh,
                [(x0, y0, cap_z), (x1, y0, cap_z), (x1, y1, cap_z), (x0, y1, cap_z)],
                (0, 0, 1),
            )

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or not name.startswith("HavenFall-conuters-01_"):
        return None
    if (
        props.get("CustomName") != "Counter"
        or props.get("GroupName") != "ESHF_messy 02"
    ):
        return None
    facing = props["Facing"]
    mesh = _counter()
    # The worn slab has a wider span and shallower depth than the draft square shape.
    mesh.faces = [
        ([(x * 1.265, y * 0.75 - 0.13, z) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    mesh = mesh.transformed(FACING_ROTATION[facing], *ANCHOR_CORRECTION[facing])
    material = _source_texture(name, values, image, images)
    plain = _wood_material(name, image, images)
    camera = (0.6123724357, 0.6123724357, 0.5)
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
        if sum(normal[i] * camera[i] for i in range(3)) > 1e-9:
            finished.append((points, material, _uv(points)))
        else:
            finished.append((points, plain, _local_uv(points)))
    mesh.faces = finished
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "HavenFall detailed closed wood counter with a two-leaf inset front, overhanging thick top, lower plinth, and source-projected opaque wood finish",
    )
