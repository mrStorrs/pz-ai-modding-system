"""Hall Table2: single office desk and open laptop reconstructed from its tile art."""

import hashlib
from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAME = "shisan_rpd2_103"
VALUES = (115, 395, 110, 99, 0, 146, 128, 256)
PIXEL_HASH = "35c4ed349d09723f77818179ba1fa44357a51937385db74fad41b2236c7a82c5"
P = "hall_table2_"
K = 78.383666


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def closed_poly_prism(mesh, lower, upper, material, top_uv=None):
    center = tuple(sum(p[i] for p in lower + upper) / 8 for i in range(3))
    faces = [(list(reversed(lower)), None), (list(upper), top_uv)]
    faces.extend(
        ([lower[i], lower[(i + 1) % 4], upper[(i + 1) % 4], upper[i]], None)
        for i in range(4)
    )
    for pts, uv in faces:
        n = cross(
            tuple(pts[1][j] - pts[0][j] for j in range(3)),
            tuple(pts[2][j] - pts[0][j] for j in range(3)),
        )
        mid = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
        if dot(n, tuple(mid[i] - center[i] for i in range(3))) < 0:
            pts.reverse()
            uv = list(reversed(uv)) if uv else None
        mesh.face(pts, material, uv)


def quad_top(mesh, xy, z0, z1, material):
    top = [(x, y, z1) for x, y in xy]
    bot = [(x, y, z0) for x, y in xy]
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    closed_poly_prism(mesh, bot, top, material, uvs)


def rect_prism(mesh, x0, x1, y0, y1, z0, z1, material):
    quad_top(mesh, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, material)


def source_texture(source, key, box, size=(128, 128), mask_poly=None):
    """Rectify a bounded source surface patch and fill foreground cutouts locally."""
    x0, y0, x1, y1 = box
    crop = source.crop(box).convert("RGBA").resize(size, Image.Resampling.BICUBIC)
    valid = Image.new("L", size, 255)
    pixels = crop.load()
    v = valid.load()
    for y in range(size[1]):
        for x in range(size[0]):
            if pixels[x, y][3] < 32:
                v[x, y] = 0
    if mask_poly:
        d = ImageDraw.Draw(valid)
        pts = [
            ((x - x0) * size[0] / (x1 - x0), (y - y0) * size[1] / (y1 - y0))
            for x, y in mask_poly
        ]
        d.polygon(pts, fill=0)
    v = valid.load()
    queue = deque()
    for y in range(size[1]):
        for x in range(size[0]):
            if v[x, y] and pixels[x, y][3]:
                queue.append((x, y))
    if not queue:
        raise ValueError("surface crop has no source pixels")
    # Flood valid surface texels into the excluded laptop shadow/foreground footprint.
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < size[0] and 0 <= yy < size[1] and not v[xx, yy]:
                pixels[xx, yy] = pixels[x, y]
                v[xx, yy] = 255
                queue.append((xx, yy))
    crop.info.update(source_surface=True, source_box=box)
    return crop


def projected_laminate(source):
    """Map the original camera's tabletop pixels onto the fitted XY surface."""
    size = 128
    corners = ((65, 147), (107, 168), (42, 202), (0, 181))
    mask = ((34, 168), (70, 168), (75, 207), (32, 207))
    image = Image.new("RGBA", (size, size))
    pixels = image.load()
    valid = Image.new("L", (size, size), 255)
    vp = valid.load()
    for y in range(size):
        # Atlas OBJ V increases upward, so source-front pixels occupy image row 0.
        v = 1 - (y + 0.5) / size
        for x in range(size):
            u = (x + 0.5) / size
            weights = ((1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v)
            sx = sum(corners[i][0] * weights[i] for i in range(4))
            sy = sum(corners[i][1] * weights[i] for i in range(4))
            ix = max(0, min(source.width - 1, int(sx)))
            iy = max(0, min(source.height - 1, int(sy)))
            pixels[x, y] = source.getpixel((ix, iy))
            if (
                min(p[0] for p in mask) <= sx <= max(p[0] for p in mask)
                and min(p[1] for p in mask) <= sy <= max(p[1] for p in mask)
            ) or pixels[x, y][3] < 32:
                vp[x, y] = 0
    queue = deque(
        (x, y)
        for y in range(size)
        for x in range(size)
        if vp[x, y] and pixels[x, y][3] >= 32
    )
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < size and 0 <= yy < size and not vp[xx, yy]:
                pixels[xx, yy] = pixels[x, y]
                vp[xx, yy] = 255
                queue.append((xx, yy))
    image.info.update(
        source_surface=True,
        projection="U=64+64(X-Y); V=224+32(X+Y)-78.383666Z",
        pixel_centers=True,
    )
    return image


def make_materials(source, images):
    if P + "laminate" in images:
        return
    # Tabletop is sampled from source-only laminate pixels; mask laptop, bevel and cabinet edge.
    images[P + "laminate"] = projected_laminate(source)
    # Drawer face texture samples only the visible front panel; no silhouette or cast shadow included.
    images[P + "cabinet"] = source_texture(
        source,
        P + "cabinet",
        (73, 211, 102, 241),
        mask_poly=[(79, 215), (94, 215), (94, 239), (79, 239)],
    )
    metal_patch = source.crop((5, 219, 17, 251)).convert("RGBA")
    metal_pixels = [p[:3] for p in metal_patch.getdata() if p[3] >= 64]
    metal_rgb = tuple(
        round(sum(p[i] for p in metal_pixels) / len(metal_pixels)) for i in range(3)
    )
    images[P + "metal"] = Image.new("RGBA", (16, 16), (*metal_rgb, 255))
    colors = {
        "edge": (105, 112, 114),
        "drawer": (119, 124, 123),
        "laptop": (192, 190, 174),
        "screen": (27, 29, 26),
        "keyboard": (142, 141, 132),
        "paper": (198, 197, 178),
    }
    for key, c in colors.items():
        images[P + key] = Image.new("RGBA", (32, 32), (*c, 255))


def geometry(source, images):
    make_materials(source, images)
    m = Mesh()
    # Isometric source corner fit at a common tabletop height; measured from the 128x256 canvas.
    corners = [(-0.228, -0.244), (0.428, -0.243), (0.452, 0.796), (-0.204, 0.796)]
    # Slight source-edge bevel is a shallow closed rim below the fitted planar surface.
    quad_top(m, corners, 0.735, 0.79, P + "laminate")
    # Cabinet: two drawers and a structural side carcass, ends exactly against tabletop underside.
    rect_prism(m, 0.10, 0.45, -0.20, 0.48, 0, 0.741, P + "drawer")
    # Recovered front panel finish from the original drawer face.
    rect_prism(m, 0.115, 0.435, 0.479, 0.506, 0.055, 0.718, P + "cabinet")
    for z in (0.08, 0.385):
        rect_prism(m, 0.125, 0.425, 0.479, 0.516, z, z + 0.278, P + "drawer")
        # Recessed pull backing and a metal bowed handle joined at both posts.
        m.segment(
            (0.23, 0.517, z + 0.147), (0.32, 0.517, z + 0.147), 0.012, P + "metal", 8
        )
        m.segment(
            (0.23, 0.517, z + 0.147), (0.23, 0.535, z + 0.147), 0.009, P + "metal", 8
        )
        m.segment(
            (0.32, 0.517, z + 0.147), (0.32, 0.535, z + 0.147), 0.009, P + "metal", 8
        )
    # Opposite open tubular support frame, closed capped tubes with actual rail joints.
    for x in (-0.18, 0.25):
        for y in (0.57, 0.80):
            m.segment((x, y, 0), (x, y, 0.746), 0.018, P + "metal", 10)
    for y in (0.57, 0.80):
        m.segment((-0.193, y, 0.11), (0.264, y, 0.11), 0.014, P + "metal", 10)
    m.segment((-0.18, 0.561, 0.11), (-0.18, 0.809, 0.11), 0.014, P + "metal", 10)
    m.segment((0.25, 0.561, 0.11), (0.25, 0.809, 0.11), 0.014, P + "metal", 10)
    # Open laptop, with finite base, upright hinged lid, dark inset, keyboard and touchpad.
    laptop = Mesh()
    rect_prism(laptop, 0.32, 0.52, 0.27, 0.46, 0.786, 0.82, P + "laptop")
    rect_prism(laptop, 0.33, 0.51, 0.29, 0.445, 0.82, 0.825, P + "keyboard")
    rect_prism(laptop, 0.39, 0.45, 0.315, 0.405, 0.825, 0.828, P + "edge")
    # Screen back shell plus readable inset plane on its room-facing side.
    closed_poly_prism(
        laptop,
        [
            (0.305, 0.445, 0.82),
            (0.545, 0.445, 0.82),
            (0.545, 0.493, 1.095),
            (0.305, 0.493, 1.095),
        ],
        [
            (0.305, 0.455, 0.83),
            (0.545, 0.455, 0.83),
            (0.545, 0.503, 1.105),
            (0.305, 0.503, 1.105),
        ],
        P + "laptop",
    )
    screen = [
        (0.317, 0.443, 0.839),
        (0.533, 0.443, 0.839),
        (0.533, 0.486, 1.096),
        (0.317, 0.486, 1.096),
    ]
    inside = [(x, y + 0.015, z) for x, y, z in screen]
    closed_poly_prism(
        laptop, inside, screen, P + "screen", [(0, 1), (1, 1), (1, 0), (0, 0)]
    )
    # Small hinge cylinder and feet/pads close real support joints.
    laptop.segment((0.335, 0.45, 0.821), (0.505, 0.45, 0.821), 0.009, P + "metal", 10)
    m.add(laptop.transformed(180, dx=0.75, dy=0.69))
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if (
        tuple(values) != VALUES
        or hashlib.sha256(image.tobytes()).hexdigest() != PIXEL_HASH
    ):
        raise ValueError("Hall table2 source identity changed")
    if props.get("CustomName") != "Hall table2" or props.get("Surface") != "22":
        raise ValueError("Unexpected tile properties")
    source_canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    source_canvas.alpha_composite(image, (values[4], values[5]))
    mesh = geometry(source_canvas, images)
    if mesh.triangles() > 5000:
        raise ValueError("triangle budget exceeded")
    return (
        mesh,
        "Single gray-blue hall office table with two-drawer pedestal, open tubular opposite frame and open laptop",
    )
