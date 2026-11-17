"""Two-column empty wooden media display with curved sides and real shelf bays."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient

NAMES = {f"shisan_furniture_4_{i}" for i in range(72, 80)}


def solid(images, key, rgb):
    key = "video_shelves1_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def box(m, bounds, key):
    start = len(m.faces)
    m.box(*bounds, key)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        axes = [
            a for a in range(3) if max(p[a] for p in ps) - min(p[a] for p in ps) > 1e-8
        ]
        a, b = axes
        lo = [min(p[j] for p in ps) for j in axes]
        span = [max(p[j] for p in ps) - lo[t] for t, j in enumerate(axes)]
        m.faces[i] = (
            ps,
            k,
            [((p[a] - lo[0]) / span[0], 1 - (p[b] - lo[1]) / span[1]) for p in ps],
        )


def textures(images, art):
    wood = "video_shelves1_wood"
    top = "video_shelves1_horizontal"
    if wood not in images:
        canvases = {}
        for facing, indices in (("N", (76, 77)), ("S", (72, 73))):
            canvas = Image.new("RGBA", (512, 512))
            for index, gx in zip(indices, (0, 1)):
                v, im = art[f"shisan_furniture_4_{index}"]
                canvas.alpha_composite(im, (180 + 64 * gx + v[4], 20 + 32 * gx + v[5]))
            canvases[facing] = canvas
        rear = canvases["N"].crop(canvases["N"].getbbox())
        images[wood] = rear.transform(
            (128, 192),
            Image.Transform.QUAD,
            (8, 20, 8, 175, 119, 230, 119, 75),
            Image.Resampling.BICUBIC,
        )
        front = canvases["S"]
        images[top] = front.transform(
            (128, 32),
            Image.Transform.QUAD,
            (225, 57, 240, 50, 362, 111, 348, 118),
            Image.Resampling.BICUBIC,
        )
        for key, factor in ((wood, 1.23), (top, 1.12)):
            if images[key].getchannel("A").getextrema()[0] < 240:
                raise ValueError("Wood finish crosses source alpha: " + key)
            images[key] = (
                images[key]
                .convert("RGB")
                .point(lambda v: min(255, round(v * factor)))
                .convert("RGBA")
            )
    return wood, top


def front(z):
    return 0.27 if z <= 0.48 else 0.27 - 0.43 * ((min(z, 2.12) - 0.48) / 1.64) ** 0.55


def panel(m, x0, x1, wood):
    ring = (
        [(-0.41, 0), (0.27, 0), (0.27, 0.48)]
        + [(front(z), z) for z in (0.70, 0.94, 1.18, 1.42, 1.66, 1.90, 2.12)]
        + [(-0.41, 2.12)]
    )
    # The polygon is star-shaped from its rear lower corner; explicit cap triangles avoid a concave OBJ fan.
    for i in range(1, len(ring) - 1):
        tri = [ring[0], ring[i], ring[i + 1]]
        for x, reverse in ((x0, True), (x1, False)):
            points = [(x, y, z) for y, z in tri]
            uv = [((y + 0.41) / 0.68, 1 - z / 2.12) for y, z in tri]
            m.face(
                points[::-1] if reverse else points, wood, uv[::-1] if reverse else uv
            )
    for i, (y, z) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face(
            [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
            wood,
            [(0, 1), (0, 0), (1, 0), (1, 1)],
        )


def whole(images, art):
    wood, top = textures(images, art)
    inside = "video_shelves1_inside"
    if inside not in images:
        images[inside] = (
            images[wood].convert("RGB").point(lambda v: round(v * 0.70)).convert("RGBA")
        )
    shadow = solid(images, "drawer_gaps", (53, 26, 11))
    metal = solid(images, "pull_metal", (149, 174, 175))
    darkmetal = solid(images, "pull_shadow", (69, 84, 80))
    m = Mesh()
    box(m, (-0.50, 1.50, -0.41, 0.27, 0, 0.04), wood)
    box(m, (-0.50, 1.50, -0.41, -0.375, 0.04, 2.12), wood)
    for x0, x1 in ((-0.50, -0.46), (0.481, 0.519), (1.46, 1.50)):
        panel(m, x0, x1, wood)
    levels = [0.48, 0.70, 0.94, 1.18, 1.42, 1.66, 1.90, 2.12]
    for z0, z1 in zip(levels, levels[1:]):
        y0, y1 = front(z0) - 0.135, front(z1) - 0.135
        ring = [(y0 - 0.025, z0), (y0, z0), (y1, z1), (y1 - 0.025, z1)]
        for x, reverse in ((-0.46, True), (1.46, False)):
            ps = [(x, y, z) for y, z in ring]
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
            m.face(ps[::-1] if reverse else ps, inside, uv[::-1] if reverse else uv)
        for i, (y, z) in enumerate(ring):
            a, b = ring[(i + 1) % 4]
            m.face(
                [(-0.46, y, z), (-0.46, a, b), (1.46, a, b), (1.46, y, z)],
                inside,
                [(0, 1), (0, 0), (1, 0), (1, 1)],
            )
    for j in range(7):
        z = 0.48 + j * 0.23
        yf = front(z)
        box(m, (-0.46, 1.46, yf - 0.135, yf, z, z + 0.025), top)
        box(m, (-0.46, 1.46, yf - 0.010, yf + 0.009, z, z + 0.039), wood)
    box(m, (-0.50, 1.50, -0.41, front(2.12), 2.09, 2.12), top)
    box(m, (-0.46, 1.46, 0.246, 0.264, 0.04, 0.477), shadow)
    for left, right in ((-0.455, 0.475), (0.525, 1.455)):
        for z0, z1 in ((0.045, 0.249), (0.257, 0.473)):
            box(m, (left, right, 0.247, 0.273, z0, z1), wood)
            x = (left + right) / 2
            z = (z0 + z1) / 2
            box(
                m, (x - 0.025, x + 0.025, 0.273, 0.286, z - 0.009, z + 0.009), darkmetal
            )
            m.ellipsoid(x, 0.294, z, 0.052, 0.023, 0.019, metal, 10, 4)
    for j, (ps, key, uv) in enumerate(m.faces):
        if key not in (wood, inside):
            continue
        a, b, c = ps[:3]
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        normal = [
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        ]
        axis = max(range(3), key=lambda i: abs(normal[i]))
        if axis == 2:
            if key == wood:
                key = top
            uv = [((x + 0.5) / 2, 1 - (y + 0.41) / 0.70) for x, y, z in ps]
        elif axis == 1:
            uv = [((x + 0.5) / 2, 1 - z / 2.12) for x, y, z in ps]
        else:
            uv = [((y + 0.41) / 2, 1 - z / 2.12) for x, y, z in ps]
        m.faces[j] = (ps, key, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Video Shelves1 requires complete source_art")
    p = dict(props)
    p["_GridCells"] = (
        ((0, 0), (1, 0)) if p["Facing"] in ("S", "N") else ((0, 0), (0, 1))
    )
    return (
        orient(whole(images, source_art), p),
        "Empty two-column wooden media rack with seven real shelf bays per column, curved sides and four lower drawers",
    )
