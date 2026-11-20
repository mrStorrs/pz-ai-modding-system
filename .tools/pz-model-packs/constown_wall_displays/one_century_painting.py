"""Finite wall frame carrying the two source views of the One Century print."""

import statistics

from PIL import Image, ImageDraw

from model_geometry import Mesh


PREFIX = "constown_one_century_painting_"
SPRITES = {"pineville_artworks_0", "pineville_artworks_1"}
FACING = {"pineville_artworks_0": "E", "pineville_artworks_1": "S"}
PRINT_CORNERS = {
    "pineville_artworks_0": ((15, 58), (53, 42), (53, 113), (15, 129)),
    "pineville_artworks_1": ((71, 42), (111, 55), (111, 126), (71, 113)),
}

WIDTH = 0.74
HEIGHT = 1.12
INNER_WIDTH = 0.58
INNER_HEIGHT = 0.92
Z_CENTER = 1.60
BACK_Y = -0.50
FRONT_Y = -0.39
PRINT_BACK_Y = -0.442
PRINT_FRONT_Y = -0.434


def _color(samples, factor=1.0):
    if not samples:
        raise ValueError("Missing source finish samples")
    values = tuple(statistics.median(p[i] for p in samples) for i in range(3))
    return tuple(max(0, min(255, round(v * factor))) for v in values) + (255,)


def _source_textures(source_art, images):
    frame_key = PREFIX + "frame"
    rear_key = PREFIX + "rear"
    paper_key = PREFIX + "paper"
    print_keys = {name: PREFIX + "print_" + name.rsplit("_", 1)[1] for name in SPRITES}
    if all(
        key in images for key in (frame_key, rear_key, paper_key, *print_keys.values())
    ):
        return frame_key, rear_key, paper_key, print_keys

    frame_samples = []
    highlight_samples = []
    paper_samples = []
    for name in sorted(SPRITES):
        values, packed = source_art[name]
        image = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
        image.alpha_composite(packed.convert("RGBA"), (values[4], values[5]))
        panel = Image.new("L", image.size, 0)
        ImageDraw.Draw(panel).polygon(PRINT_CORNERS[name], fill=255)
        panel_pixels = panel.load()
        for y in range(image.height):
            for x in range(image.width):
                r, g, b, a = image.getpixel((x, y))
                luminance = (r + g + b) / 3
                neutral = max(r, g, b) - min(r, g, b) < 35
                in_panel = panel_pixels[x, y] > 0
                if a >= 220 and not in_panel and luminance < 145:
                    frame_samples.append((r, g, b))
                elif a >= 220 and not in_panel and 80 <= luminance < 190 and neutral:
                    highlight_samples.append((r, g, b))
                elif a >= 220 and in_panel and luminance > 125 and neutral:
                    paper_samples.append((r, g, b))
    if not frame_samples or not paper_samples:
        raise ValueError("Source frame or paper pixels were not recovered")
    frame = _color(frame_samples, 1.28)
    highlight = _color(highlight_samples or frame_samples, 1.15)
    paper = _color(paper_samples)
    images[frame_key] = Image.new("RGBA", (8, 8), frame)
    images[rear_key] = Image.new("RGBA", (8, 8), _color(frame_samples, 1.05))
    images[paper_key] = Image.new("RGBA", (8, 8), paper)
    images[PREFIX + "highlight"] = Image.new("RGBA", (8, 8), highlight)

    for name in sorted(SPRITES):
        values, packed = source_art[name]
        canvas = Image.new("RGBA", (values[6], values[7]), paper)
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
                Image.new("RGBA", texture.size, paper), texture
            )
        texture.putalpha(255)
        images[print_keys[name]] = texture
    return frame_key, rear_key, paper_key, print_keys


def _rectangle(cx, zc, width, height, y):
    x0, x1 = cx - width / 2, cx + width / 2
    z0, z1 = zc - height / 2, zc + height / 2
    return [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)]


def _normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _oriented_face(mesh, points, material, target):
    normal = _normal(points)
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _frame_ring(mesh, cx, frame_key, highlight_key):
    outer_back = _rectangle(cx, Z_CENTER, WIDTH - 0.04, HEIGHT - 0.04, BACK_Y)
    outer_front = _rectangle(cx, Z_CENTER, WIDTH, HEIGHT, FRONT_Y)
    inner_front = _rectangle(cx, Z_CENTER, INNER_WIDTH, INNER_HEIGHT, FRONT_Y)
    inner_back = _rectangle(
        cx, Z_CENTER, INNER_WIDTH + 0.05, INNER_HEIGHT + 0.05, FRONT_Y - 0.055
    )
    for i in range(4):
        j = (i + 1) % 4
        _oriented_face(
            mesh,
            [outer_front[i], outer_front[j], inner_front[j], inner_front[i]],
            frame_key,
            (0, 1, 0),
        )
        _oriented_face(
            mesh,
            [outer_back[j], outer_back[i], inner_back[i], inner_back[j]],
            frame_key,
            (0, -1, 0),
        )

        outer = [outer_back[i], outer_back[j], outer_front[j], outer_front[i]]
        if i in (0, 2):
            target = (-1 if i == 0 else 1, 0, 0)
        else:
            target = (0, 0, -1 if i == 3 else 1)
        _oriented_face(mesh, outer, frame_key, target)

        inner = [inner_front[i], inner_front[j], inner_back[j], inner_back[i]]
        if i in (0, 2):
            target = (1 if i == 0 else -1, 0, 0)
        else:
            target = (0, 0, 1 if i == 3 else -1)
        _oriented_face(mesh, inner, highlight_key, target)


def _print_shell(mesh, cx, paper_key, print_key):
    width, height = INNER_WIDTH - 0.018, INNER_HEIGHT - 0.018
    first = len(mesh.faces)
    mesh.box(
        cx - width / 2,
        cx + width / 2,
        PRINT_BACK_Y - 0.006,
        PRINT_FRONT_Y,
        Z_CENTER - height / 2,
        Z_CENTER + height / 2,
        paper_key,
    )
    points, _, _ = mesh.faces[first + 3]
    mesh.faces[first + 3] = (points, print_key, [(0, 1), (0, 0), (1, 0), (1, 1)])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in SPRITES:
        return None
    if source_art is None or not SPRITES.issubset(source_art):
        raise ValueError("Both exact One Century source facings are required")
    if props.get("Facing") != FACING[name]:
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")

    frame_key, rear_key, paper_key, print_keys = _source_textures(source_art, images)
    cx = 0.01
    mesh = Mesh()
    backing_width = INNER_WIDTH + 0.05
    backing_height = INNER_HEIGHT + 0.05
    mesh.box(
        cx - backing_width / 2,
        cx + backing_width / 2,
        BACK_Y,
        PRINT_BACK_Y + 0.006,
        Z_CENTER - backing_height / 2,
        Z_CENTER + backing_height / 2,
        rear_key,
    )
    _frame_ring(mesh, cx, frame_key, PREFIX + "highlight")
    _print_shell(mesh, cx, paper_key, print_keys[name])
    if props["Facing"] == "E":
        mesh = mesh.transformed(degrees=270)
    description = "Thin beveled dark frame with a rectified opaque One Century print and a rear support face on the verified wall plane"
    return mesh, description
