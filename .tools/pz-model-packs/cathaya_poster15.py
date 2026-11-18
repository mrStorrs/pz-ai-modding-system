"""Flat four-cell paper print for Cathaya's Poster15 artwork."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {f"cathaya_furniture_02_{i}" for i in range(40, 48)}
PREFIX = "cathaya_poster15_"
WALL = -0.5
SURFACE = -0.499
BACKING_RGB = (224, 216, 190)
PRINT_GAIN = 1.12
EXPECTED = {
    40: ([742, 1695, 64, 222, 6, 3, 128, 256], "attachedW", (0, 3)),
    41: ([876, 1339, 65, 223, 5, 2, 128, 256], "attachedW", (0, 2)),
    42: ([1984, 1130, 61, 222, 6, 3, 128, 256], "attachedW", (0, 1)),
    43: ([447, 1671, 65, 224, 1, 3, 128, 256], "attachedW", (0, 0)),
    44: ([874, 1752, 63, 222, 60, 3, 128, 256], "attachedN", (0, 0)),
    45: ([1171, 997, 65, 224, 59, 2, 128, 256], "attachedN", (1, 0)),
    46: ([1236, 1370, 63, 224, 60, 2, 128, 256], "attachedN", (2, 0)),
    47: ([967, 1268, 65, 224, 58, 1, 128, 256], "attachedN", (3, 0)),
}
SEAMS = {
    "E": [-186.0, -122.5, -58.0, 2.0, 66.0],
    "S": [60.0, 123.5, 188.0, 250.5, 315.0],
}
QUADS = {
    "E": [(-186, 129), (66, 3), (66, 194), (-186, 321)],
    "S": [(60, 3), (315, 130), (315, 321), (60, 194)],
}


def padded_texture(image):
    padded = Image.new("RGBA", (image.width + 6, image.height + 6))
    padded.paste(image, (3, 3))
    if PRINT_GAIN != 1:
        rgb = padded.convert("RGB").point(lambda c: min(255, round(c * PRINT_GAIN)))
        rgb.putalpha(padded.getchannel("A"))
        padded = rgb
    return padded


def clip_u(polygon, bound, greater):
    out = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        ina = a[0] >= bound - 1e-9 if greater else a[0] <= bound + 1e-9
        inb = b[0] >= bound - 1e-9 if greater else b[0] <= bound + 1e-9
        if ina:
            out.append(a)
        if ina != inb:
            t = (bound - a[0]) / (b[0] - a[0])
            out.append((bound, a[1] + t * (b[1] - a[1])))
    return out


def world_point(global_uv, grid, facing):
    u, v = global_uv
    gx, gy = grid
    if facing == "E":
        uloc = u + 64 * gy
        vloc = v - 32 * gy
        x = SURFACE
        y = x - (uloc - 64) / 64
    else:
        uloc = u - 64 * gx
        vloc = v - 32 * gx
        y = SURFACE
        x = y + (uloc - 64) / 64
    z = (224 + 32 * (x + y) - vloc) / 78.383666
    return (x, y, z)


def local_pixel(global_uv, values, grid, facing):
    u, v = global_uv
    gx, gy = grid
    if facing == "E":
        uloc = u + 64 * gy
        vloc = v - 32 * gy
    else:
        uloc = u - 64 * gx
        vloc = v - 32 * gx
    return (uloc - values[4], vloc - values[5])


def local_uv(pixel, image):
    return ((pixel[0] + 2.5) / (image.width + 5), (pixel[1] + 2.5) / (image.height + 5))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    index = int(name.rsplit("_", 1)[1])
    expected, attachment, grid = EXPECTED[index]
    if list(values) != expected or attachment not in props:
        raise ValueError(f"Source packing or attachment changed for {name}")
    if tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))) != grid:
        raise ValueError(f"Sprite grid changed for {name}")
    facing = "E" if attachment == "attachedW" else "S"
    seams = SEAMS[facing]
    cell = index - 40 if facing == "E" else index - 44
    polygon = clip_u(QUADS[facing], seams[cell], True)
    polygon = clip_u(polygon, seams[cell + 1], False)
    if len(polygon) < 3:
        raise ValueError(f"Empty source sheet section for {name}")
    key = PREFIX + name + "_print"
    backkey = PREFIX + name + "_paper"
    images.setdefault(key, padded_texture(image))
    images.setdefault(backkey, Image.new("RGBA", (8, 8), BACKING_RGB + (255,)))
    front = [world_point(p, grid, facing) for p in polygon]
    back = [(WALL, p[1], p[2]) if facing == "E" else (p[0], WALL, p[2]) for p in front]
    uv = [local_uv(local_pixel(p, values, grid, facing), image) for p in polygon]
    mesh = Mesh()
    for i in range(1, len(polygon) - 1):
        mesh.face([front[0], front[i], front[i + 1]], key, [uv[0], uv[i], uv[i + 1]])
        mesh.face([back[i + 1], back[i], back[0]], backkey, [uv[i + 1], uv[i], uv[0]])
    for i in range(len(polygon)):
        j = (i + 1) % len(polygon)
        if abs(polygon[i][0] - polygon[j][0]) < 1e-7:
            if any(abs(polygon[i][0] - s) < 1e-7 for s in seams[1:-1]):
                continue
        mesh.face(
            [front[j], front[i], back[i], back[j]],
            backkey,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return mesh, (
        f"Exclusive source-clipped section of the four-cell flat poster; "
        f"{len(polygon)} corners, 0.001-unit thickness, exact wall back {WALL}, "
        f"source print gain {PRINT_GAIN:.2f}, opaque inferred reverse {BACKING_RGB}, "
        f"{mesh.triangles()} triangles"
    )
