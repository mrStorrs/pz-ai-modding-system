"""Source-shaped, finite signs, drawn whiteboards, and mounted decorative prints."""

from hashlib import sha256
from statistics import median

from PIL import Image, ImageFilter

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from mesh_clip import partition
from model_geometry import Mesh


GROUPS = {
    "shisan_poster_40": (
        "S",
        (("shisan_poster_40", (0, 0)), ("shisan_poster_41", (1, 0))),
    ),
    "shisan_poster_41": (
        "S",
        (("shisan_poster_40", (0, 0)), ("shisan_poster_41", (1, 0))),
    ),
    "shisan_poster_42": (
        "E",
        (("shisan_poster_42", (0, 1)), ("shisan_poster_43", (0, 0))),
    ),
    "shisan_poster_43": (
        "E",
        (("shisan_poster_42", (0, 1)), ("shisan_poster_43", (0, 0))),
    ),
    "shisan_poster_44": ("S", (("shisan_poster_44", (0, 0)),)),
    "shisan_poster_45": ("E", (("shisan_poster_45", (0, 0)),)),
    "shisan_poster_46": ("S", (("shisan_poster_46", (0, 0)),)),
    "shisan_poster_47": ("E", (("shisan_poster_47", (0, 0)),)),
    "shisan_poster_48": ("S", (("shisan_poster_48", (0, 0)),)),
    "shisan_poster_49": ("E", (("shisan_poster_49", (0, 0)),)),
    "shisan_poster_50": ("S", (("shisan_poster_50", (0, 0)),)),
    "shisan_poster_51": ("E", (("shisan_poster_51", (0, 0)),)),
    "shisan_rpd5_10": ("E", (("shisan_rpd5_10", (0, 1)), ("shisan_rpd5_11", (0, 0)))),
    "shisan_rpd5_11": ("E", (("shisan_rpd5_10", (0, 1)), ("shisan_rpd5_11", (0, 0)))),
    "shisan_rpd5_56": (
        "E",
        (
            ("shisan_rpd5_56", (0, 3)),
            ("shisan_rpd5_57", (0, 2)),
            ("shisan_rpd5_58", (0, 1)),
            ("shisan_rpd5_59", (0, 0)),
        ),
    ),
    "shisan_rpd5_57": (
        "E",
        (
            ("shisan_rpd5_56", (0, 3)),
            ("shisan_rpd5_57", (0, 2)),
            ("shisan_rpd5_58", (0, 1)),
            ("shisan_rpd5_59", (0, 0)),
        ),
    ),
    "shisan_rpd5_58": (
        "E",
        (
            ("shisan_rpd5_56", (0, 3)),
            ("shisan_rpd5_57", (0, 2)),
            ("shisan_rpd5_58", (0, 1)),
            ("shisan_rpd5_59", (0, 0)),
        ),
    ),
    "shisan_rpd5_59": (
        "E",
        (
            ("shisan_rpd5_56", (0, 3)),
            ("shisan_rpd5_57", (0, 2)),
            ("shisan_rpd5_58", (0, 1)),
            ("shisan_rpd5_59", (0, 0)),
        ),
    ),
    "shisan_rpd5_8": ("S", (("shisan_rpd5_8", (0, 0)), ("shisan_rpd5_9", (1, 0)))),
    "shisan_rpd5_9": ("S", (("shisan_rpd5_8", (0, 0)), ("shisan_rpd5_9", (1, 0)))),
    "shisan_rpd_40": ("S", (("shisan_rpd_40", (0, 0)), ("shisan_rpd_41", (1, 0)))),
    "shisan_rpd_41": ("S", (("shisan_rpd_40", (0, 0)), ("shisan_rpd_41", (1, 0)))),
    "shisan_rpd_42": ("E", (("shisan_rpd_42", (0, 1)), ("shisan_rpd_43", (0, 0)))),
    "shisan_rpd_43": ("E", (("shisan_rpd_42", (0, 1)), ("shisan_rpd_43", (0, 0)))),
    "shisan_rpd_66": ("E", (("shisan_rpd_66", (0, 1)), ("shisan_rpd_67", (0, 0)))),
    "shisan_rpd_67": ("E", (("shisan_rpd_66", (0, 1)), ("shisan_rpd_67", (0, 0)))),
}


def source_canvas(group, art):
    crops = []
    for sprite, (gx, gy) in group:
        values, bitmap = art[sprite]
        crops.append((values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy), bitmap))
    left = min(x for x, _, _ in crops)
    top = min(y for _, y, _ in crops)
    right = max(x + bitmap.width for x, _, bitmap in crops)
    bottom = max(y + bitmap.height for _, y, bitmap in crops)
    combined = Image.new("RGBA", (right - left + 4, bottom - top + 4))
    left -= 2
    top -= 2
    for x, y, bitmap in crops:
        combined.alpha_composite(bitmap, (x - left, y - top))
    return combined, (0, 0, *combined.size, left, top, 128, 256)


def store(images, label, image):
    digest = sha256(image.tobytes()).hexdigest()[:16]
    key = f"raccoon_{label}_{image.width}x{image.height}_{digest}"
    images[key] = image
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in GROUPS:
        return None
    facing, group = GROUPS[name]
    canvas, projected = source_canvas(group, source_art)
    pixels = [rgb for rgb in canvas.getdata() if rgb[3] > 180]
    rgb = tuple(round(median(pixel[i] for pixel in pixels)) for i in range(3))
    visual = store(images, "wall_ink", finish(canvas, facing))
    back = store(
        images,
        "wall_edge",
        Image.new("RGBA", (1, 1), (*(round(channel * 0.67) for channel in rgb), 255)),
    )
    thin = name.startswith("shisan_poster_")
    letters = name.startswith("shisan_rpd_")
    profile = canvas.copy()
    cleaned = canvas.getchannel("A").point(lambda a: 255 if a >= 100 else 0)
    if not letters:
        cleaned = cleaned.filter(ImageFilter.MaxFilter(3)).filter(
            ImageFilter.MinFilter(3)
        )
    # A one-pixel bridge resolves diagonal-only contact between printed shapes.
    source_alpha = canvas.getchannel("A").load()
    mask = cleaned.load()
    for y in range(cleaned.height - 1):
        for x in range(cleaned.width - 1):
            corners = ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
            a, b, c, d = (mask[corner] != 0 for corner in corners)
            if a == d and b == c and a != b:
                candidates = [corner for corner in corners if not mask[corner]]
                mask[max(candidates, key=lambda corner: source_alpha[corner])] = 255
    profile.putalpha(cleaned)
    thickness = 0.012 if thin else (0.039 if letters else 0.060)
    mesh = Mesh()
    add_panel(
        mesh,
        _components(profile),
        name,
        projected,
        facing,
        -0.5 + thickness,
        -0.5,
        visual,
        back,
        canvas.size,
    )
    cell = dict(group)[name]
    if len(group) > 1:
        mesh = partition(
            mesh.transformed(dx=-cell[0], dy=-cell[1]),
            {
                **props,
                "_GridCells": [position for _, position in group],
            },
        )
    if thin:
        label = "Wall-seated original paper decorations with retained marks and opaque backing"
    elif letters:
        label = "Raised cutout signage with original painted faces, open letter counters and fitted mounting surfaces"
    else:
        label = "Mounted board with original artwork, continuous facing across original sections and matte backing"
    return mesh, label
