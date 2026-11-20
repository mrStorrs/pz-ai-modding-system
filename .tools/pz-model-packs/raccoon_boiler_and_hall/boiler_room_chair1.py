"""Single-cell black leather swivel chair with a five-wheel star base."""

import math
from pathlib import Path

from PIL import Image

TOOLS = Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"
from model_geometry import Mesh

PREFIX = "boiler_room_chair1_"
NAME = "shisan_rpd5_18"


def sampled_tile(image, crop, key):
    source = image.crop(crop).convert("RGBA")
    samples = [pixel for pixel in source.getdata() if pixel[3] > 0]
    if not samples:
        raise ValueError(f"No opaque chair finish pixels in {crop}")

    def weighted_percentile(channel, percentile=0.7):
        ordered = sorted((pixel[channel], pixel[3]) for pixel in samples)
        target = sum(weight for _, weight in ordered) * percentile
        weight = 0
        for value, alpha in ordered:
            weight += alpha
            if weight >= target:
                return value

    color = tuple(weighted_percentile(channel) for channel in range(3))
    return Image.new("RGBA", (32, 32), color + (255,))


def source_materials(image, images):
    crops = {
        "leather_seat": (6, 27, 30, 46),
        "leather_back": (29, 10, 45, 39),
        "metal": (17, 7, 31, 22),
        "black_plastic": (18, 42, 31, 52),
        "wheel": (0, 51, 46, 66),
    }
    keys = {kind: PREFIX + kind for kind in crops}
    for kind, crop in crops.items():
        if keys[kind] not in images:
            images[keys[kind]] = sampled_tile(image, crop, kind)
    return keys


def rounded_outline(half_x, half_y, radius, z):
    outline = []
    for cx, cy, start in (
        (half_x - radius, half_y - radius, 0),
        (-half_x + radius, half_y - radius, 90),
        (-half_x + radius, -half_y + radius, 180),
        (half_x - radius, -half_y + radius, 270),
    ):
        for j in range(5):
            angle = math.radians(start + 90 * j / 4)
            outline.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle), z))
    return outline


def cushioned_seat(mesh, material):
    lower = rounded_outline(.235, .205, .065, .455)
    side = rounded_outline(.235, .205, .065, .49)
    upper = rounded_outline(.218, .188, .062, .535)
    n = len(upper)
    for ring, reverse in ((lower, True),):
        mesh.face(ring[::-1] if reverse else ring, material)
    for a, b in ((lower, side), (side, upper)):
        for i in range(n):
            j = (i + 1) % n
            mesh.face([a[i], a[j], b[j], b[i]], material)
    center = (0, 0, .542)
    for i in range(n):
        j = (i + 1) % n
        mesh.face([upper[i], upper[j], center], material)


def back_cushion(mesh, material):
    # Source projection shows a narrow back that reclines more near its crown.
    specs = (
        (.515, -.13, .33, .10),
        (.79, -.22, .30, .09),
        (.94, -.34, .24, .085),
        (1.015, -.45, .18, .07),
    )
    rings = []
    for z, cy, width, depth in specs:
        outline = rounded_outline(width / 2, depth / 2, min(.028, depth / 3), z)
        rings.append([(x, y + cy, zz) for x, y, zz in outline])
    n = len(rings[0])
    bottom_cap = len(mesh.faces)
    mesh.face(rings[0][::-1], material)
    top_cap = len(mesh.faces)
    mesh.face(rings[-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    return bottom_cap, top_cap


def rounded_box(mesh, x0, x1, y0, y1, z0, z1, material):
    e = min(.018, (x1 - x0) / 4, (y1 - y0) / 4)
    bottom = [
        (x0 + e, y0, z0), (x1 - e, y0, z0), (x1, y0 + e, z0),
        (x1, y1 - e, z0), (x1 - e, y1, z0), (x0 + e, y1, z0),
        (x0, y1 - e, z0), (x0, y0 + e, z0),
    ]
    top = [(x, y, z1) for x, y, z in bottom]
    mesh.face(bottom[::-1], material)
    mesh.face(top, material)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def armrest(mesh, x, material, metal):
    mesh.segment((x * .76, -.02, .48), (x, -.04, .68), .018, metal, 8)
    mesh.segment((x, -.04, .68), (x, .15, .67), .014, metal, 8)
    rounded_box(mesh, x - .045, x + .045, -.07, .17, .66, .69, material)


def chair(image, images):
    t = source_materials(image, images)
    mesh = Mesh()
    # Five radial supports, the central hub, and paired caster wheels.
    mesh.frustum(0, 0, .07, .075, .065, .075, t["black_plastic"], 12)
    for i in range(5):
        angle = math.tau * i / 5 + math.pi / 2
        ux, uy = math.cos(angle), math.sin(angle)
        mesh.segment((ux * .045, uy * .045, .115), (ux * .335, uy * .335, .092), .023, t["black_plastic"], 8)
        wx, wy = ux * .355, uy * .355
        tx, ty = -uy * .014, ux * .014
        mesh.segment((wx - tx, wy - ty, .04), (wx + tx, wy + ty, .04), .04, t["wheel"], 10)
        mesh.box(wx-.018,wx+.018,wy-.017,wy+.017,0,.014,t["wheel"])
        mesh.segment((wx, wy, .071), (wx, wy, .095), .018, t["metal"], 8)
    mesh.segment((0, 0, .13), (0, 0, .445), .034, t["metal"], 12)
    mesh.segment((0, 0, .132), (0, 0, .434), .048, t["black_plastic"], 12)

    # Seat shell and the rear support that joins the leaning back to its base.
    rounded_box(mesh, -.205, .205, -.17, .20, .405, .465, t["black_plastic"])
    cushioned_seat(mesh, t["leather_seat"])
    for x in (-.125, .125):
        mesh.segment((x, -.145, .43), (x, -.205, .765), .016, t["metal"], 8)
    back_cushion(mesh, t["leather_back"])
    armrest(mesh, -.235, t["black_plastic"], t["metal"])
    armrest(mesh, .235, t["black_plastic"], t["metal"])
    # The isolated source occupies a compact southeast portion of its sprite canvas.
    sx, sz, dx, dy = .64, .44, .1875, .2875
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        out_points = [(x * sx + dx, y * sx + dy, z * sz) for x, y, z in points]
        normals = mesh.face_normals.get(len(fitted.faces))
        if normals is not None:
            values = [(n[0] / sx, n[1] / sx, n[2] / sz) for n in normals]
            values = [tuple(c / math.sqrt(sum(v * v for v in n)) for c in n) for n in values]
        else:
            values = None
        fitted.face(out_points, material, uv, values)
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    return chair(image, images), "Single-cell black leather office swivel chair with leaning padded back, paired armrests, gas lift and five caster supports"
