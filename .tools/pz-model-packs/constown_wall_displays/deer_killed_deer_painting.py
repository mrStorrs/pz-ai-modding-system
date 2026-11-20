"""Finite wall-mounted frame and source-rectified deer print."""

import statistics

from PIL import Image

from model_geometry import Mesh


PREFIX = "constown_deer_killed_deer_painting_"
SPRITES = {"pineville_artworks_18", "pineville_artworks_19"}
PRINT_CORNERS = {
    "pineville_artworks_18": ((18, 66), (56, 50), (56, 121), (18, 137)),
    "pineville_artworks_19": ((74, 50), (114, 63), (114, 134), (74, 121)),
}
FACING = {"pineville_artworks_18": "E", "pineville_artworks_19": "S"}

WIDTH = 0.74
HEIGHT = 1.12
INNER_WIDTH = 0.58
INNER_HEIGHT = 0.92
Z_CENTER = 1.50
BACK_Y = -0.50
FRONT_Y = -0.39
PRINT_BACK_Y = -0.442
PRINT_FRONT_Y = -0.434


def _opaque_color(samples, factor=1.0):
    if not samples:
        raise ValueError("Missing source finish samples")
    median = tuple(statistics.median(p[i] for p in samples) for i in range(3))
    return tuple(max(0, min(255, round(channel * factor))) for channel in median) + (
        255,
    )


def _paper_color(source_art):
    samples = []
    for name in sorted(SPRITES):
        values, image = source_art[name]
        for r, g, b, a in image.convert("RGBA").getdata():
            if a >= 240 and min(r, g, b) > 115 and max(r, g, b) - min(r, g, b) < 35:
                samples.append((r, g, b))
    if not samples:
        raise ValueError("No opaque source paper samples")
    return _opaque_color(samples)


def _materials(source_art, images):
    keys = {
        "frame": PREFIX + "frame",
        "rear": PREFIX + "rear",
        "paper": PREFIX + "paper",
    }
    print_keys = {name: PREFIX + "print_" + name.rsplit("_", 1)[1] for name in SPRITES}
    if all(key in images for key in (*keys.values(), *print_keys.values())):
        return keys, print_keys

    frame_samples = []
    highlight_samples = []
    for name in sorted(SPRITES):
        values, packed = source_art[name]
        for r, g, b, a in packed.convert("RGBA").getdata():
            luminance = (r + g + b) / 3
            if a >= 220 and luminance < 100:
                frame_samples.append((r, g, b))
            elif (
                a >= 220 and 95 <= luminance < 145 and max(r, g, b) - min(r, g, b) < 35
            ):
                highlight_samples.append((r, g, b))
    if not frame_samples:
        raise ValueError("No source-sampled dark frame finish")
    frame_rgb = _opaque_color(frame_samples, 1.35)
    highlight_rgb = _opaque_color(highlight_samples or frame_samples, 1.2)
    paper_rgb = _paper_color(source_art)
    images[keys["frame"]] = Image.new("RGBA", (8, 8), frame_rgb)
    images[keys["rear"]] = Image.new("RGBA", (8, 8), _opaque_color(frame_samples, 1.05))
    images[keys["paper"]] = Image.new("RGBA", (8, 8), paper_rgb)
    images[PREFIX + "highlight"] = Image.new("RGBA", (8, 8), highlight_rgb)

    for name in sorted(SPRITES):
        values, packed = source_art[name]
        canvas = Image.new("RGBA", (values[6], values[7]), paper_rgb)
        canvas.alpha_composite(packed.convert("RGBA"), (values[4], values[5]))
        top_left, top_right, bottom_right, bottom_left = PRINT_CORNERS[name]
        quad = tuple(
            component
            for point in (top_left, bottom_left, bottom_right, top_right)
            for component in point
        )
        texture = canvas.transform(
            (64, 96), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
        )
        if texture.getchannel("A").getextrema()[0] < 240:
            texture = Image.alpha_composite(
                Image.new("RGBA", texture.size, paper_rgb), texture
            )
        texture.putalpha(255)
        images[print_keys[name]] = texture
    return keys, print_keys


def _rect(cx, zc, width, height, y):
    x0, x1 = cx - width / 2, cx + width / 2
    z0, z1 = zc - height / 2, zc + height / 2
    return [
        (x0, y, z0),
        (x0, y, z1),
        (x1, y, z1),
        (x1, y, z0),
    ]


def _normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _ring_face(mesh, points, material, direction):
    n = _normal(points)
    if sum(n[i] * direction[i] for i in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _frame_ring(mesh, cx, zc, frame_material, highlight_material):
    outer_back = _rect(cx, zc, WIDTH - 0.04, HEIGHT - 0.04, BACK_Y)
    outer_front = _rect(cx, zc, WIDTH, HEIGHT, FRONT_Y)
    inner_front = _rect(cx, zc, INNER_WIDTH, INNER_HEIGHT, FRONT_Y)
    inner_back = _rect(cx, zc, INNER_WIDTH + 0.05, INNER_HEIGHT + 0.05, FRONT_Y - 0.055)
    for i in range(4):
        j = (i + 1) % 4
        _ring_face(
            mesh,
            [outer_front[i], outer_front[j], inner_front[j], inner_front[i]],
            frame_material,
            (0, 1, 0),
        )
        _ring_face(
            mesh,
            [outer_back[j], outer_back[i], inner_back[i], inner_back[j]],
            frame_material,
            (0, -1, 0),
        )

        outer_side = [outer_back[i], outer_back[j], outer_front[j], outer_front[i]]
        points = outer_side
        normal = _normal(points)
        if i in (0, 2):
            direction = (-1 if i == 0 else 1, 0, 0)
        else:
            direction = (0, 0, -1 if i == 3 else 1)
        if sum(normal[k] * direction[k] for k in range(3)) < 0:
            points = list(reversed(points))
        mesh.face(points, frame_material)

        inner_side = [inner_front[i], inner_front[j], inner_back[j], inner_back[i]]
        normal = _normal(inner_side)
        if i in (0, 2):
            direction = (1 if i == 0 else -1, 0, 0)
        else:
            direction = (0, 0, 1 if i == 3 else -1)
        if sum(normal[k] * direction[k] for k in range(3)) < 0:
            inner_side = list(reversed(inner_side))
        mesh.face(inner_side, highlight_material)


def _paper_box(mesh, cx, zc, paper_key, print_key):
    width, height = INNER_WIDTH - 0.018, INNER_HEIGHT - 0.018
    start = len(mesh.faces)
    mesh.box(
        cx - width / 2,
        cx + width / 2,
        PRINT_BACK_Y,
        PRINT_FRONT_Y,
        zc - height / 2,
        zc + height / 2,
        paper_key,
    )
    front_index = start + 3
    points, _, _ = mesh.faces[front_index]
    mesh.faces[front_index] = (
        points,
        print_key,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in SPRITES:
        return None
    if source_art is None or not SPRITES.issubset(source_art):
        raise ValueError("Both exact deer-painting source facings are required")
    if props.get("Facing") != FACING[name]:
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")

    keys, print_keys = _materials(source_art, images)
    cx = 0.06
    mesh = Mesh()

    # The closed backing shell supplies an opaque rear and meets the wall plane.
    backing_width = INNER_WIDTH + 0.05
    backing_height = INNER_HEIGHT + 0.05
    mesh.box(
        cx - backing_width / 2,
        cx + backing_width / 2,
        BACK_Y,
        PRINT_BACK_Y + 0.006,
        Z_CENTER - backing_height / 2,
        Z_CENTER + backing_height / 2,
        keys["rear"],
    )
    _frame_ring(mesh, cx, Z_CENTER, keys["frame"], PREFIX + "highlight")
    _paper_box(mesh, cx, Z_CENTER, keys["paper"], print_keys[name])

    if props["Facing"] == "E":
        mesh = mesh.transformed(degrees=270)
    description = "Thin wall-mounted dark wood frame with recessed opaque deer-head print and rear contact at the installed wall plane"
    return mesh, description
