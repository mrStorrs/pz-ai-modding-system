"""Source-derived open wooden-style garbage bin for Estate 39."""

import hashlib

import numpy as np
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture02_30": "S", "robin_furniture02_31": "E"}
VALUES = {
    "robin_furniture02_30": (514, 710, 68, 101, 29, 141, 128, 256),
    "robin_furniture02_31": (770, 471, 68, 101, 29, 141, 128, 256),
}
HASHES = {
    "robin_furniture02_30": "bc8eb656a11faf2e2e1a1b342626ddf849b3681a0b3bdb091b54738f3e255c9c",
    "robin_furniture02_31": "6a7520d12282fd2d4e0624a53e3a50ea8db7dcc853dce35ddb60c1936ed6cbd4",
}
K = 78.383666
HALF = 0.246
HEIGHT = 0.78
BODY_TOP = 0.778
BASE_TOP = 0.018
SOURCE_DX = -1 / 128
SOURCE_DY = 1 / 128
TURN = {"S": 0, "E": 90}


def _canvas(values, image):
    out = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return out


def _rotate_point(p, facing):
    x, y, z = p
    if facing == "E":
        return -y, x, z
    return x, y, z


def _source_panel(images, name, face, source, facing):
    key = f"estate_wb_bin_{name}_{face}"
    if key in images:
        return key
    width, height = 32, 61
    out = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    pixels = out.load()
    # Reproject each face texel through the exact 128x256 source camera.
    for py in range(height):
        z = HEIGHT * (1 - (py + 0.5) / height)
        for px in range(width):
            q = (px + 0.5) / width * (2 * HALF)
            if face == "sign":
                x = -HALF + q
                y = HALF if facing == "S" else -HALF
            else:
                x = HALF
                y = HALF - q
            x, y, z = _rotate_point((x, y, z), facing)
            x += SOURCE_DX
            y += SOURCE_DY
            sx = int(round(64 + 64 * (x - y)))
            sy = int(round(224 + 32 * (x + y) - K * z))
            sample = (
                source.getpixel((sx, sy))
                if 0 <= sx < 128 and 0 <= sy < 256
                else (91, 62, 39, 255)
            )
            if sample[3] < 32:
                sample = (91, 62, 39, 255)
            # Source art already contains sprite lighting. Pre-expose for the
            # model renderer's fixed diffuse term on the corresponding face.
            if face == "sign":
                shade = 0.79 if facing == "S" else 0.755
            else:
                shade = 0.755 if facing == "S" else 0.79
            pixels[px, py] = tuple(
                min(255, int(round(c / shade))) for c in sample[:3]
            ) + (255,)
    images[key] = out
    return key


def _top_texture(images, name, source):
    key = f"estate_wb_bin_{name}_top"
    if key in images:
        return key
    # The observed upper rim projects to the 64x32 diamond bounding rectangle.
    out = Image.new("RGBA", (64, 32), (75, 49, 31, 255))
    for y in range(32):
        for x in range(64):
            sample = source.getpixel((32 + x, 145 + y))
            if sample[3] < 32:
                sample = (83, 56, 35, 255)
            out.putpixel(
                (x, y),
                tuple(min(255, int(round(c / 0.95))) for c in sample[:3]) + (255,),
            )
    images[key] = out
    return key


def _fill_texture(images, name, source):
    key = f"estate_wb_bin_{name}_fill"
    if key in images:
        return key
    out = Image.new("RGBA", (46, 23), (53, 51, 50, 255))
    for y in range(23):
        for x in range(46):
            sample = source.getpixel((41 + x, 154 + y))
            r, g, b = sample[:3]
            # The small bright refuse visible above the dark fill is modeled
            # separately so it is not baked twice into this material.
            if sample[3] < 32 or max(r, g, b) > 118 or (r > 78 and r > g * 1.3):
                r, g, b = (53, 51, 50)
            out.putpixel(
                (x, y),
                tuple(min(255, int(round(c / 0.953))) for c in (r, g, b)) + (255,),
            )
    images[key] = out
    return key


def _sample_material(images, image, name, label, target):
    key = f"estate_wb_bin_{name}_{label}"
    if key not in images:
        pixels = np.asarray(image.convert("RGBA")).astype(float)
        patches = np.lib.stride_tricks.sliding_window_view(pixels, (4, 4), axis=(0, 1))
        score = np.abs(patches[:, :, :3] - np.asarray(target)[:, None, None]).mean(
            axis=(2, 3, 4)
        )
        score += (255 - patches[:, :, 3].min(axis=(2, 3))) * 4
        y, x = np.unravel_index(score.argmin(), score.shape)
        patch = pixels[y : y + 4, x : x + 4, :3]
        rgb = np.asarray(target) + np.clip(patch - patch.mean(axis=(0, 1)), -9, 9)
        images[key] = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert(
            "RGBA"
        )
    return key


def _square(h, z):
    return [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]


def _top_uv(point):
    x, y, z = point
    x += SOURCE_DX
    y += SOURCE_DY
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - K * z
    return (max(0, min(1, (px - 32) / 64)), max(0, min(1, (py - 145) / 32)))


def _fill_uv(point, facing):
    x, y, z = _rotate_point(point, facing)
    x += SOURCE_DX
    y += SOURCE_DY
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - K * z
    return (max(0, min(1, (px - 41) / 46)), max(0, min(1, (py - 154) / 23)))


def _fill_box(mesh, material, facing, x0, x1, y0, y1, z0, z1, sides):
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    mesh.face([a, b, f, e], sides)
    mesh.face([d, h, g, c], sides)
    mesh.face([a, e, h, d], sides)
    mesh.face([b, c, g, f], sides)
    mesh.face([a, d, c, b], sides)
    points = [e, f, g, h]
    mesh.face(points, material, [_fill_uv(p, facing) for p in points])


def _top_ring(mesh, wood, edge, facing):
    outer0 = _square(HALF + 0.001, BODY_TOP)
    outer1 = _square(HALF + 0.001, BODY_TOP + 0.042)
    inner0 = _square(HALF - 0.06, BODY_TOP)
    inner1 = _square(HALF - 0.06, BODY_TOP + 0.042)
    mesh.face([outer0[0], inner0[0], inner0[1], outer0[1]], edge)
    mesh.face([outer0[1], inner0[1], inner0[2], outer0[2]], edge)
    mesh.face([outer0[2], inner0[2], inner0[3], outer0[3]], edge)
    mesh.face([outer0[3], inner0[3], inner0[0], outer0[0]], edge)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], edge)
        mesh.face([inner1[i], inner1[j], inner0[j], inner0[i]], edge)
        points = (outer1[i], outer1[j], inner1[j], inner1[i])
        mesh.face(points, wood, [_top_uv(_rotate_point(p, facing)) for p in points])


def _quad_y(mesh, x0, x1, y, z0, z1, material, sign, uv_fn=None):
    if sign > 0:
        points = [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)]
    else:
        points = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    uv = [uv_fn(p) for p in points] if uv_fn else None
    mesh.face(points, material, uv)


def _quad_x(mesh, x, y0, y1, z0, z1, material, sign, uv_fn=None):
    if sign > 0:
        points = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
    else:
        points = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
    uv = [uv_fn(p) for p in points] if uv_fn else None
    mesh.face(points, material, uv)


def _sign_panel(mesh, y, sign, texture, inner, wood):
    # Wall thickness .04 with a real rectangular disposal opening.
    yfront = sign * HALF
    yback = sign * (HALF - 0.04)
    x0, x1 = -HALF + 0.001, HALF - 0.001
    z0, z1 = BASE_TOP, BODY_TOP
    left, right = (7, 21) if sign > 0 else (10, 24)
    hx0, hx1 = (2 * HALF * u / 32 - HALF for u in (left, right))
    hz0, hz1 = (HEIGHT * (1 - v / 61) for v in (25, 10))
    uv_sign = lambda p: ((p[0] + HALF) / (2 * HALF), 1 - p[2] / HEIGHT)
    uv_other = lambda p: ((p[0] + HALF) / (2 * HALF), 1 - p[2] / HEIGHT)
    for material, y, side_sign, uvfn in (
        (texture, yfront, sign, uv_sign),
        (inner, yback, -sign, uv_other),
    ):
        for xa, xb in ((x0, hx0), (hx0, hx1), (hx1, x1)):
            _quad_y(mesh, xa, xb, y, z0, hz0, material, side_sign, uvfn)
            _quad_y(mesh, xa, xb, y, hz1, z1, material, side_sign, uvfn)
        _quad_y(mesh, x0, hx0, y, hz0, hz1, material, side_sign, uvfn)
        _quad_y(mesh, hx1, x1, y, hz0, hz1, material, side_sign, uvfn)
    # Outer perimeter, panel edges and the finite tunnel through the aperture.
    for x, n in ((x0, -1), (x1, 1)):
        for low, high in ((z0, hz0), (hz0, hz1), (hz1, z1)):
            pts = [
                (x, yback, low),
                (x, yfront, low),
                (x, yfront, high),
                (x, yback, high),
            ]
            if (n < 0 and sign > 0) or (n > 0 and sign < 0):
                pts.reverse()
            mesh.face(pts, wood)
    for z, n in ((z0, -1), (z1, 1)):
        for xa, xb in ((x0, hx0), (hx0, hx1), (hx1, x1)):
            pts = [(xa, yback, z), (xb, yback, z), (xb, yfront, z), (xa, yfront, z)]
            if (n < 0 and sign > 0) or (n > 0 and sign < 0):
                pts.reverse()
            mesh.face(pts, wood)
    # Hole jambs; normals point into the aperture.
    aperture = [
        [(hx0, yback, hz0), (hx0, yfront, hz0), (hx0, yfront, hz1), (hx0, yback, hz1)],
        [(hx1, yback, hz0), (hx1, yback, hz1), (hx1, yfront, hz1), (hx1, yfront, hz0)],
        [(hx0, yback, hz0), (hx1, yback, hz0), (hx1, yfront, hz0), (hx0, yfront, hz0)],
        [(hx0, yback, hz1), (hx0, yfront, hz1), (hx1, yfront, hz1), (hx1, yback, hz1)],
    ]
    for points in aperture:
        mesh.face(points if sign > 0 else list(reversed(points)), wood)


def _plain_panel_x(mesh, x, sign, texture, inner, wood):
    xfront = sign * HALF
    xback = sign * (HALF - 0.04)
    # Label texture is parameterized from the same projected face order as S.
    if sign > 0:
        uv = lambda p: ((HALF - p[1]) / (2 * HALF), 1 - p[2] / HEIGHT)
    else:
        uv = lambda p: ((p[1] + HALF) / (2 * HALF), 1 - p[2] / HEIGHT)
    y0, y1 = -HALF + 0.001, HALF - 0.001
    _quad_x(mesh, xfront, y0, y1, BASE_TOP, BODY_TOP, texture, sign, uv)
    _quad_x(mesh, xback, y0, y1, BASE_TOP, BODY_TOP, inner, -sign)
    xlo, xhi = sorted((xfront, xback))
    a = (xlo, y0, BASE_TOP)
    b = (xhi, y0, BASE_TOP)
    c = (xhi, y1, BASE_TOP)
    d = (xlo, y1, BASE_TOP)
    e = (xlo, y0, BODY_TOP)
    f = (xhi, y0, BODY_TOP)
    g = (xhi, y1, BODY_TOP)
    h = (xlo, y1, BODY_TOP)
    mesh.face([a, b, f, e], wood)
    mesh.face([d, h, g, c], wood)
    mesh.face([a, d, c, b], wood)
    mesh.face([e, f, g, h], wood)


def _panel_world(mesh, facing):
    return mesh if facing == "S" else mesh.transformed(90)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    if (
        tuple(values) != VALUES[name]
        or props.get("Facing") != facing
        or props.get("GroupName") != "Ro-Miku WB"
        or props.get("CustomName") != "Bin"
    ):
        raise ValueError(f"Unexpected metadata for {name}")
    if hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Source art changed for {name}")
    if source_art is None or set(source_art).intersection(NAMES) != set(NAMES):
        raise ValueError("Both exact source facings are required")
    source = _canvas(values, image)
    sign_tex = _source_panel(images, name, "sign", source, facing)
    label_tex = _source_panel(images, name, "labels", source, facing)
    top_tex = _top_texture(images, name, source)
    fill_tex = _fill_texture(images, name, source)
    dark = _sample_material(images, image, name, "inside", (42, 39, 37))
    frame = _sample_material(images, image, name, "frame", (91, 57, 34))
    scraps = _sample_material(images, image, name, "scraps", (178, 174, 169))
    red = _sample_material(images, image, name, "red_refuse", (153, 61, 44))
    mesh = Mesh()

    mesh.box(
        -HALF - 0.002, HALF + 0.002, -HALF - 0.002, HALF + 0.002, 0, BASE_TOP, frame
    )
    opening_side = 1 if facing == "S" else -1
    sign_source = images[sign_tex]
    timber = f"estate_wb_bin_{name}_rear_timber"
    # Use vertical grain beside the opening to finish the unprinted panels.
    strip = sign_source.crop((2, 5, 6, 28))
    panel = Image.new("RGBA", (32, 61))
    for column in range(8):
        grain = (
            strip
            if column % 2 == 0
            else strip.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        )
        panel.paste(grain.resize((4, 61), Image.Resampling.NEAREST), (column * 4, 0))
    edge = sign_source.crop((0, 2, 2, 30)).resize((2, 61), Image.Resampling.NEAREST)
    panel.paste(edge, (0, 0))
    panel.paste(edge.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (30, 0))
    plinth = sign_source.crop((2, 57, 29, 60)).resize((32, 3), Image.Resampling.NEAREST)
    panel.paste(plinth, (0, 58))
    images[timber] = panel
    _sign_panel(mesh, opening_side * HALF, opening_side, sign_tex, dark, frame)
    back = Mesh()
    _plain_panel_x(back, HALF, -opening_side, timber, dark, frame)
    mesh.add(back.transformed(90))
    _plain_panel_x(mesh, HALF, 1, label_tex, dark, frame)
    _plain_panel_x(mesh, -HALF, -1, timber, dark, frame)

    # Top is an actual open rim, not a textured lid. The inner black cavity
    # walls and floor terminate below the lip.
    _top_ring(mesh, top_tex, frame, facing)
    _fill_box(mesh, fill_tex, facing, -0.208, 0.208, -0.208, 0.208, 0.732, 0.768, dark)

    # A small red/white refuse fragment is visible above the dark fill; its
    # exact identity is uncertain, so it is represented as a simple closed can.
    mesh.segment(
        (-0.135, -0.095, 0.782), (-0.025, -0.095, 0.782), 0.016, scraps, sides=10
    )
    mesh.segment((-0.135, -0.095, 0.784), (-0.095, -0.095, 0.784), 0.017, red, sides=10)

    mesh = _panel_world(mesh, facing).transformed(dx=SOURCE_DX, dy=SOURCE_DY)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Open square refuse bin with source-projected sign and notices, true side aperture, dark cavity, frame stiles, and small visible refuse",
    )
