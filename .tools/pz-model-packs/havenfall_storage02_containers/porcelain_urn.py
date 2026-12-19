"""Source-fitted blue-and-white porcelain vessel for HavenFall.

Geometry comes from the Blender-authored spin export. The finish is one
full-360 cylindrical wrap: the authored south-facing art is rectified onto the
front arc, painted bands continue around by periodic tiling, and the floral
body continues with translated source motif patches on clean worn glaze. Every
outer and rim face samples that single wrap, so no viewing angle mixes two
mapping conventions and the flanks carry no mirrored fold.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from model_geometry import Mesh

PREFIX = "havenfall_storage02_30"
NAME = "HavenFall-Storage-02_30"
SOURCE_KEY = PREFIX + "_porcelain"
BASE_KEY = PREFIX + "_underside"
K = 78.383666
ROOT2 = math.sqrt(2.0)
THETA_SOUTH = math.pi / 4.0
PARTS_FILE = Path(__file__).resolve().parent / "porcelain_urn_parts.obj"

# (z, rh) silhouette rows shared with the Blender authoring script; rv = rh/ASPECT.
ASPECT = 1.215
OUTER_ROWS = (
    (0.000, 0.2740),
    (0.064, 0.3260),
    (0.166, 0.3920),
    (0.268, 0.4250),
    (0.370, 0.4475),
    (0.421, 0.4590),
    (0.574, 0.4360),
    (0.625, 0.4140),
    (0.676, 0.4475),
    (0.753, 0.4586),
    (0.765, 0.4600),
)
OUTER_PROFILE = tuple((rh, rh / ASPECT, z) for z, rh in OUTER_ROWS)

Z_TOP = 0.782
FOOT_TOP = 0.052
BAND_FOOT_TOP = 0.128
MEANDER_FOOT = 0.600
MEANDER_TOP = 0.750

CANVAS_W, CANVAS_H = 512, 128
PANEL_X = 256
PANEL_W = 256
PANEL_ROWS = 62
CANVAS_MARGIN = 12
RECT_HALF = math.radians(75.0)
FEATHER = math.radians(15.0)
STRIP_COLS = 107
COLS_PER_RAD = STRIP_COLS / (2 * RECT_HALF)
# Ring resolution shared with the Blender authoring script.
RING_SEGMENTS = 64

# Painted bands rectified from the front arc and tiled around the hidden sides.
STRIP_BANDS = (
    (FOOT_TOP, BAND_FOOT_TOP, 6),
    (MEANDER_FOOT, MEANDER_TOP, 12),
)
RIM_EDGE_LINE = 0.006
# Floral motif crops (trim coords) pasted, never mirrored, onto the body glaze.
MOTIFS = (
    (math.radians(115.0), (48, 46, 76, 78)),
    (math.radians(-140.0), (48, 46, 76, 78)),
    (math.radians(150.0), (4, 46, 26, 78)),
    (math.radians(-110.0), (4, 46, 26, 78)),
    (math.radians(180.0), (48, 46, 76, 78)),
)


def _load_parts():
    groups, current, verts, normals = {}, None, [], []
    for line in PARTS_FILE.read_text().splitlines():
        if line.startswith("v "):
            verts.append(tuple(float(value) for value in line.split()[1:4]))
        elif line.startswith("vn "):
            normals.append(tuple(float(value) for value in line.split()[1:4]))
        elif line.startswith("g "):
            current = line.split()[1]
            groups[current] = []
        elif line.startswith("f "):
            groups[current].append(
                [
                    (verts[int(token.split("/")[0]) - 1],
                     normals[int(token.split("/")[2]) - 1])
                    for token in line.split()[1:]
                ]
            )
    return groups


def _profile_radii(profile, z):
    if z <= profile[0][2]:
        return profile[0][0], profile[0][1]
    for lower, upper in zip(profile, profile[1:]):
        if z <= upper[2]:
            span = upper[2] - lower[2]
            mix = 0.0 if span <= 1e-9 else (z - lower[2]) / span
            return (
                lower[0] + (upper[0] - lower[0]) * mix,
                lower[1] + (upper[1] - lower[1]) * mix,
            )
    return profile[-1][0], profile[-1][1]


def _surface(theta, z, profile):
    rh, rv = _profile_radii(profile, z)
    c, s = math.cos(theta), math.sin(theta)
    phi = math.atan2(rh * (c + s), rv * (c - s))
    d = rh * math.cos(phi)
    q = rv * math.sin(phi)
    return ((d + q) / ROOT2, (q - d) / ROOT2, z)


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _trim_uv(point, values, size):
    sx, sy = _project(point)
    u = (sx - values[4] + 0.5) / (size[0] + 1)
    v = (sy - values[5] + 0.5) / (size[1] + 1)
    return u, v


def _sample(trim, u, v):
    if not (0.0 <= u < 1.0 and 0.0 <= v < 1.0):
        return None
    pixel = trim.getpixel(
        (
            min(trim.width - 1, int(u * trim.width)),
            min(trim.height - 1, int(v * trim.height)),
        )
    )
    return pixel if pixel[3] >= 200 else None


def _rectify(trim, values, theta, z):
    """Supersampled source sample at one surface point, None off the sprite."""
    size = (trim.width, trim.height)
    dtheta = math.tau / (PANEL_W * 2)
    dz = Z_TOP / PANEL_ROWS / 2
    total = [0.0, 0.0, 0.0]
    hits = 0
    for off_a in (-0.25, 0.25):
        for off_b in (-0.25, 0.25):
            point = _surface(theta + off_a * dtheta, z + off_b * dz, OUTER_PROFILE)
            sample = _sample(trim, *_trim_uv(point, values, size))
            if sample is not None:
                hits += 1
                for index in range(3):
                    total[index] += sample[index]
    if not hits:
        return None
    return tuple(round(channel / hits) for channel in total)


def _opaque_source(image):
    base = (224, 224, 212)
    rgba = image.convert("RGBA")
    pixels = []
    for red, green, blue, alpha in rgba.getdata():
        a = alpha / 255
        pixels.append(
            (
                round(red * a + base[0] * (1 - a)),
                round(green * a + base[1] * (1 - a)),
                round(blue * a + base[2] * (1 - a)),
                255,
            )
        )
    opaque = Image.new("RGBA", rgba.size)
    opaque.putdata(pixels)
    padded = Image.new("RGBA", (opaque.width + 2, opaque.height + 2))
    padded.paste(opaque, (1, 1))
    for x in range(opaque.width):
        padded.putpixel((x + 1, 0), opaque.getpixel((x, 0)))
        padded.putpixel((x + 1, opaque.height + 1), opaque.getpixel((x, opaque.height - 1)))
    for y in range(opaque.height):
        padded.putpixel((0, y + 1), opaque.getpixel((0, y)))
        padded.putpixel((opaque.width + 1, y + 1), opaque.getpixel((opaque.width - 1, y)))
    return padded


def _glaze_base(trim):
    # Clean glaze is the light near-neutral gap paint; shadows and cobalt are excluded.
    pixels = [
        trim.getpixel((x, y))
        for x in range(4, trim.width - 4)
        for y in range(44, 80)
    ]
    pixels = [
        pixel
        for pixel in pixels
        if pixel[3] >= 200 and min(pixel[:3]) >= 185 and max(pixel[:3]) - min(pixel[:3]) <= 18
    ]
    if not pixels:
        return (222, 221, 214)
    count = len(pixels)
    return tuple(round(sum(pixel[i] for pixel in pixels) / count) for i in range(3))


def _foot_color(trim):
    pixels = [
        trim.getpixel((x, y))
        for x in range(20, trim.width - 20)
        for y in range(84, 92)
    ]
    pixels = [
        pixel
        for pixel in pixels
        if pixel[3] >= 200 and pixel[0] - pixel[2] >= 20 and 120 <= sum(pixel[:3]) / 3 <= 200
    ]
    if not pixels:
        return (166, 140, 100)
    count = len(pixels)
    return tuple(round(sum(pixel[i] for pixel in pixels) / count) for i in range(3))


def _wrap_noise(seed, base):
    wobble = 0.985 + 0.03 * (((seed * 7 + 13) % 17) / 17.0)
    return tuple(min(255, round(channel * wobble)) for channel in base)


def _band_strip(trim, values, z0, z1, rows):
    """Rectified front-arc strip of one painted band, for periodic tiling."""
    strip = Image.new("RGBA", (STRIP_COLS, rows), (0, 0, 0, 0))
    pixels = strip.load()
    for row in range(rows):
        z = z1 - (z1 - z0) * (row + 0.5) / rows
        for col in range(STRIP_COLS):
            theta = THETA_SOUTH - RECT_HALF + 2 * RECT_HALF * (col + 0.5) / STRIP_COLS
            sample = _rectify(trim, values, theta, z)
            if sample is not None:
                pixels[col, row] = tuple(sample) + (255,)
    return strip


def _fill_strip_holes(strip):
    """Replace transparent strip columns with the nearest painted column per row."""
    pixels = strip.load()
    for row in range(strip.height):
        runs = []
        current = []
        for col in range(strip.width):
            if pixels[col, row][3] >= 200:
                current.append(col)
            elif current:
                runs.append(current)
                current = []
        if current:
            runs.append(current)
        if len(runs) >= 2:
            continue
        for col in range(strip.width):
            if pixels[col, row][3] >= 200:
                continue
            source = None
            for run in runs:
                if run[0] > col:
                    source = run[0]
                    break
            if source is None and runs:
                source = runs[0][-1]
            if source is not None:
                pixels[col, row] = pixels[source, row]


def _strip_period(strip):
    """Angular period of the band pattern in strip columns."""
    rows = [[strip.getpixel((x, y)) for x in range(strip.width)] for y in range(strip.height)]
    best = (0, 0.0)
    for lag in range(6, strip.width // 2):
        total = 0
        count = 0
        for row in rows:
            for x in range(strip.width - lag):
                a, b = row[x], row[x + lag]
                total += sum(abs(a[i] - b[i]) for i in range(3))
                count += 1
        score = total / max(1, count)
        if score < 60.0 and (best[1] == 0.0 or lag < best[0]):
            best = (lag, score)
    return best[0] or strip.width


def _tileable(strip, period):
    """Soften the tile boundary so repeated tiling shows no column jump."""
    tile = strip.crop((0, 0, period, strip.height))
    pixels = tile.load()
    for row in range(tile.height):
        left = pixels[0, row]
        right = pixels[period - 1, row]
        if sum(abs(left[i] - right[i]) for i in range(3)) > 40:
            mid = tuple(round((left[i] + right[i]) / 2) for i in range(3))
            pixels[0, row] = mid + (255,)
            pixels[period - 1, row] = mid + (255,)
    return tile


def _row_for(z):
    return (Z_TOP - z) / Z_TOP * (PANEL_ROWS - 1)


def _make_tiles(trim, values):
    tiles = []
    for z0, z1, rows in STRIP_BANDS:
        strip = _band_strip(trim, values, z0, z1, rows)
        _fill_strip_holes(strip)
        period = _strip_period(strip)
        tiles.append((z0, z1, rows, _tileable(strip, period), period))
    return tiles


def _continue_pixel(offset, z, tiles, glaze, foot):
    if z < FOOT_TOP:
        return _wrap_noise(int(offset * 40) & 255, foot)
    for z0, z1, rows, tile, period in tiles:
        if z0 <= z < z1:
            col = int(offset * COLS_PER_RAD) % period
            row = min(rows - 1, int((z1 - z) / (z1 - z0) * rows))
            sample = tile.getpixel((col, row))
            return sample[:3] if sample[3] >= 200 else None
    if z < MEANDER_FOOT:
        return _wrap_noise(int(offset * 60) & 255, glaze)
    if z >= Z_TOP - RIM_EDGE_LINE:
        return tuple(round(channel * 0.55) for channel in glaze)
    return _wrap_noise(int(offset * 60) & 255, glaze)


def _paste_motifs(canvas, trim, glaze):
    for angle, crop in MOTIFS:
        region = trim.crop(crop)
        data = []
        for pixel in region.getdata():
            alpha = pixel[3] / 255
            data.append(
                tuple(round(pixel[i] * alpha + glaze[i] * (1 - alpha)) for i in range(3)) + (255,)
            )
        region = Image.new("RGBA", region.size)
        region.putdata(data)
        # Source art is 0.55 px/deg across the rectified arc; the wrap is 0.71
        # col/deg, so widen crops by that ratio and keep source height 1:1.
        width = round(region.width * PANEL_W * (2 * RECT_HALF) / (math.tau * trim.width))
        height = region.height
        region = region.resize((width, height), Image.Resampling.LANCZOS)
        mask = Image.new("L", (width, height), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            (1, 1, width - 2, height - 2), radius=4, fill=255
        )
        mask = mask.filter(ImageFilter.GaussianBlur(1))
        column = PANEL_X + int((angle % math.tau) / math.tau * PANEL_W) - width // 2
        row = int(_row_for((MEANDER_FOOT + BAND_FOOT_TOP) / 2)) - height // 2
        canvas.paste(region.convert("RGB"), (column, row), mask)


def _wrap_canvas(trim, values):
    """Source canvas plus the full-360 cylindrical wrap for every outer angle."""
    padded = _opaque_source(trim)
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    canvas.paste(padded, (CANVAS_MARGIN, CANVAS_MARGIN))
    glaze = _glaze_base(trim)
    foot = _foot_color(trim)
    border = canvas.load()
    for x in range(CANVAS_MARGIN, CANVAS_MARGIN + padded.width):
        border[x, CANVAS_MARGIN] = glaze + (255,)
        border[x, CANVAS_MARGIN + padded.height - 1] = glaze + (255,)
    for y in range(CANVAS_MARGIN, CANVAS_MARGIN + padded.height):
        border[CANVAS_MARGIN, y] = glaze + (255,)
        border[CANVAS_MARGIN + padded.width - 1, y] = glaze + (255,)
    tiles = _make_tiles(trim, values)
    pixels = canvas.load()
    for col in range(PANEL_W):
        theta = THETA_SOUTH + math.tau * (col + 0.5) / PANEL_W
        offset = (theta - THETA_SOUTH) % math.tau
        delta = math.atan2(math.sin(theta - THETA_SOUTH), math.cos(theta - THETA_SOUTH))
        weight = min(1.0, max(0.0, (abs(delta) - RECT_HALF) / FEATHER))
        weight = weight * weight * (3 - 2 * weight)
        for row in range(PANEL_ROWS):
            z = Z_TOP * (1 - row / (PANEL_ROWS - 1))
            rect = _rectify(trim, values, theta, z)
            cont = _continue_pixel(offset, z, tiles, glaze, foot)
            if cont is None:
                cont = foot if z < FOOT_TOP else glaze
            if rect is None:
                content = cont
            elif cont is None:
                content = rect
            else:
                content = tuple(
                    round(a * (1 - weight) + b * weight) for a, b in zip(rect, cont)
                )
            pixels[PANEL_X + col, row] = tuple(content) + (255,)
    _paste_motifs(canvas, trim, glaze)
    # Wrap guard: bilinear filtering at the panel's left edge would otherwise
    # bleed the transparent gutter column into the seam texel.
    for row in range(PANEL_ROWS):
        pixels[PANEL_X - 1, row] = pixels[PANEL_X, row]
    return canvas


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != NAME:
        return None
    trim = image.convert("RGBA")
    groups = _load_parts()
    images[SOURCE_KEY] = _wrap_canvas(trim, values)
    images[BASE_KEY] = Image.new("RGBA", (4, 4), (91, 83, 67, 255))
    mesh = Mesh()

    def uv_for(point):
        # Limb points project just outside the authored trim; clamp them into
        # the padded border instead of leaving transparent canvas behind.
        sx, sy = _project(point)
        col = min(
            max(sx - values[4] + CANVAS_MARGIN + 1, CANVAS_MARGIN + 1),
            CANVAS_MARGIN + 1 + trim.width - 2,
        )
        row = min(
            max(sy - values[5] + CANVAS_MARGIN + 1, CANVAS_MARGIN + 1),
            CANVAS_MARGIN + 1 + trim.height - 2,
        )
        return (col / CANVAS_W, row / CANVAS_H)

    def panel_uv(points):
        # Unwrapped along the face: the wrap seam sits on a ring vertex, so a
        # face never straddles it and clamping at u=1.0 lands on real content.
        theta0 = math.atan2(points[0][1], points[0][0])
        step = round((theta0 - THETA_SOUTH) / (math.tau / RING_SEGMENTS)) % RING_SEGMENTS
        base = step * PANEL_W / RING_SEGMENTS
        uvs = []
        for point in points:
            theta = math.atan2(point[1], point[0])
            delta = math.atan2(math.sin(theta - theta0), math.cos(theta - theta0))
            u = (PANEL_X + base + delta / math.tau * PANEL_W) / CANVAS_W
            v = _row_for(point[2]) / CANVAS_H
            # Keep bilinear taps inside written texels; atlas gutters are empty.
            u = min(max(u, PANEL_X / CANVAS_W), (PANEL_X + PANEL_W - 1) / CANVAS_W)
            v = min(max(v, 0.5 / CANVAS_H), (PANEL_ROWS - 1) / CANVAS_H)
            uvs.append((u, v))
        return uvs

    for group in ("vessel_outer", "vessel_rim"):
        for corners in groups[group]:
            points = [position for position, _ in corners]
            mesh.face(
                points,
                SOURCE_KEY,
                panel_uv(points),
                normals=[normal for _, normal in corners],
            )
    for group in ("vessel_inner", "vessel_cavity"):
        for corners in groups[group]:
            points = [position for position, _ in corners]
            mesh.face(
                points,
                SOURCE_KEY,
                [uv_for(point) for point in points],
                normals=[normal for _, normal in corners],
            )
    for corners in groups["vessel_underside"]:
        points = [position for position, _ in corners]
        mesh.face(points, BASE_KEY, [(0.5, 0.5)] * len(points))
    return mesh, (
        "One finite closed porcelain vessel authored in Blender by spinning "
        "sprite-measured lathe profiles: asymmetric elliptical bulb, creased "
        "waist, grounded foot and rolled annular mouth with angle-split "
        "normals. The finish is a single cylindrical wrap: the authored "
        "south-facing art rectified onto the front arc, painted bands "
        "continued by periodic tiling and the floral body continued with "
        "translated source motifs on clean worn glaze, so every viewing "
        "angle keeps one mapping and the flanks carry no mirrored fold."
    )
