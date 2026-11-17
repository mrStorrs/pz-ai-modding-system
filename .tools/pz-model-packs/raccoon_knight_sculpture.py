"""Source-fitted equestrian sculpture with an adapted licensed anatomical mesh."""

import math, gzip, json, hashlib
from pathlib import Path
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition
from raccoon_morgue_bag import fit_source
from begonia_furniture import chamfer
from raccoon_bedroom import planar_uv

NAMES = {f"shisan_furniture_4_{i}" for i in range(122, 128)}
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]
ATTRIBUTION_FILES = tuple(
    Path(__file__).parent / "assets" / name
    for name in ("knight_sculpture.NOTICE.md", "knight_sculpture.PROVENANCE.json")
)
DATA_SHA256 = "4ae8a7c53ba3d3f8c0cb632640b05032a57f0e3a298bef17ce34f4835d6e9329"


def sculpture():
    blob = (Path(__file__).parent / "assets/knight_sculpture.json.gz").read_bytes()
    if hashlib.sha256(blob).hexdigest() != DATA_SHA256:
        raise ValueError("Licensed statue mesh has changed without provenance review")
    return json.loads(gzip.decompress(blob))


def solid(images, key, rgb):
    key = "knight_sculpture_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def materials(images, art):
    silver = "knight_sculpture_metal"
    stone = "knight_sculpture_stone"
    if silver not in images:
        for key, n, b in (
            (silver, 123, (54, 100, 63, 114)),
            (stone, 124, (78, 226, 88, 230)),
        ):
            v, im = art[f"shisan_furniture_4_{n}"]
            c = Image.new("RGBA", (128, 256))
            c.paste(im, (v[4], v[5]))
            patch = c.crop(b)
            if patch.getextrema()[3][0] < 240:
                raise ValueError("Sculpture finish sample crosses alpha: " + key)
            patch.putalpha(255)
            if key == silver:
                avg = patch.resize((1, 1)).getpixel((0, 0))
                images[key] = Image.new(
                    "RGBA",
                    (16, 16),
                    tuple(min(205, int(c * 1.28)) for c in avg[:3]) + (255,),
                )
            else:
                images[key] = (
                    patch.convert("RGB")
                    .convert("RGBA")
                    .resize((64, 64), Image.Resampling.BICUBIC)
                )
    return silver, stone


def box(m, b, key):
    start = len(m.faces)
    m.box(*b, key)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (ps, k, UV.copy())


def metal_finish(m, images, key):
    if key + "_reflections" not in images:
        base = images[key].getpixel((0, 0))[:3]
        texture = Image.new("RGBA", (64, 64))
        for y in range(64):
            ny = 2 * y / 63 - 1
            for x in range(64):
                nx = 2 * x / 63 - 1
                nz = math.sqrt(max(0, 1 - min(1, nx * nx + ny * ny)))
                light = max(0, 0.28 * nx + 0.45 * ny + 0.85 * nz)
                reflection = abs(0.78 * nx - 0.60 * ny + 0.17 * nz)
                gain = (
                    0.40
                    + 0.48 * nz
                    + 0.90 * math.exp(-(((nx + 0.30) / 0.14) ** 2))
                    + 0.80 * math.exp(-(((ny - 0.35) / 0.11) ** 2))
                )
                texture.putpixel(
                    (x, y), tuple(min(235, round(q * gain)) for q in base) + (255,)
                )
        images[key + "_reflections"] = texture
    normals = {}
    for ps, k, uv in m.faces:
        if k != key:
            continue
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = [
            u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
            for j in range(3)
        ]
        for p in ps:
            q = tuple(round(v, 8) for v in p)
            old = normals.setdefault(q, [0, 0, 0])
            for j in range(3):
                old[j] += n[j]
    for i, (ps, k, uv) in enumerate(m.faces):
        if k != key:
            continue
        uv = []
        for p in ps:
            n = normals[tuple(round(v, 8) for v in p)]
            length = math.sqrt(sum(q * q for q in n))
            uv.append((0.5 + 0.48 * n[0] / length, 0.5 + 0.48 * n[1] / length))
        m.faces[i] = (ps, key + "_reflections", uv)


def observed_finish(m, images, canvas, facing):
    from PIL import ImageDraw, ImageFilter, ImageChops

    key = "knight_sculpture_observed_" + facing
    if key not in images:
        mask = Image.new("L", canvas.size)
        draw = ImageDraw.Draw(mask)
        for ps, mat, uv in m.faces:
            if mat != "knight_sculpture_metal_reflections":
                continue
            draw.polygon(
                [
                    (128 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)
                    for x, y, z in ps
                ],
                fill=255,
            )
        mask = mask.filter(ImageFilter.MinFilter(3))
        mask = ImageChops.multiply(
            mask, canvas.getchannel("A").point(lambda a: 255 if a >= 240 else 0)
        )
        finish = canvas.convert("RGB").point(lambda v: min(245, round(v * 1.15)))
        bounds = mask.getbbox()
        if bounds is None:
            raise ValueError("No original statue surface remains in the finish mask")
        x0, y0, x1, y1 = bounds
        bounds = (
            max(0, x0 - 4),
            max(0, y0 - 4),
            min(canvas.width, x1 + 4),
            min(canvas.height, y1 + 4),
        )
        images[key] = (
            Image.composite(
                finish, Image.new("RGB", canvas.size, (121, 125, 124)), mask
            )
            .convert("RGBA")
            .crop(bounds)
        )
        images[key].info["projection_crop"] = bounds
    x0, y0, x1, y1 = images[key].info["projection_crop"]
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat != "knight_sculpture_metal_reflections":
            continue
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = [
            u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
            for j in range(3)
        ]
        if 0.612 * (n[0] + n[1]) + 0.5 * n[2] <= 0:
            continue
        samples = [
            (round(128 + 64 * (x - y)), round(224 + 32 * (x + y) - 78.383666 * z))
            for x, y, z in ps
        ]
        if any(z < 0.35 for x, y, z in ps):
            continue
        if any(
            not (0 <= x < canvas.width and 0 <= y < canvas.height)
            or canvas.getpixel((x, y))[3] < 240
            for x, y in samples
        ):
            continue

        m.faces[i] = (
            ps,
            key,
            [
                (
                    (128 + 64 * (x - y) - x0) / (x1 - x0),
                    (224 + 32 * (x + y) - 78.383666 * z - y0) / (y1 - y0),
                )
                for x, y, z in ps
            ],
        )


def whole(images, art):
    silver, stone = materials(images, art)
    gold = solid(images, "plaque", (162, 125, 52))
    reins = solid(images, "reins", (60, 61, 52))
    m = Mesh()
    chamfer(m, -0.48, 2.50, -0.46, 0.46, 0, 0.12, 0.025, stone)
    chamfer(m, -0.46, 2.48, -0.44, 0.44, 0.12, 0.15, 0.015, stone)
    box(m, (0.78, 1.14, 0.461, 0.467, 0.035, 0.088), gold)
    data = sculpture()
    for face in data["faces"]:
        m.face([data["vertices"][i] for i in face], silver)
    for side in (-1, 1):
        target = (1.48, side * 0.16, 2.38)
        start = min(
            data["vertices"],
            key=lambda p: sum((p[j] - target[j]) ** 2 for j in range(3)),
        )
        target = (2.2, side * 0.13, 2.2)
        end = min(
            data["vertices"],
            key=lambda p: sum((p[j] - target[j]) ** 2 for j in range(3)),
        )
        path = [start, (1.73, side * 0.20, 2.23), (1.99, side * 0.17, 2.18), end]
        for a, b in zip(path, path[1:]):
            m.segment(a, b, 0.006, reins, 5)
    planar_uv(m, stone, 0.15)
    metal_finish(m, images, silver)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Knight sculpture requires all original source_art")
    p = dict(props)
    p["_GridCells"] = (
        ((0, 0), (1, 0), (2, 0)) if p["Facing"] == "S" else ((0, 0), (0, 1), (0, 2))
    )
    m = whole(images, source_art)
    facing = p["Facing"]
    canvas = Image.new("RGBA", (512, 448))
    ids = (
        ((122, 0, 0), (123, 1, 0), (124, 2, 0))
        if facing == "S"
        else ((127, 0, 0), (126, 0, 1), (125, 0, 2))
    )
    for index, gx, gy in ids:
        v, im = source_art[f"shisan_furniture_4_{index}"]
        canvas.alpha_composite(im, (192 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy)))
    # Existing fitter expects the source origin at64; retain that convention in a crop.
    canvas = canvas.crop((128, 0, 448, 384))
    if facing == "E":
        m = m.transformed(90)
    m = fit_source(m, canvas)
    observed_finish(m, images, canvas, facing)
    gx, gy = map(int, p["SpriteGridPos"].split(","))
    m = partition(m.transformed(dx=-gx, dy=-gy), p)
    return (
        m,
        "Source-fitted equestrian sculpture with adapted licensed anatomy, posed rein hand, raised foreleg, sculpted drapery, silver patina and stone plinth",
    )
