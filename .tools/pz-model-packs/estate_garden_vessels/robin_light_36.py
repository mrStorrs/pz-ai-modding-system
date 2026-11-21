"""Source-fitted geometry for the two Track Light M wall fixtures."""

import hashlib
import random
from collections import Counter

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_robin_light36_"
SOURCE_HASHES = {
    "robin_light_36": "98bbcc2b7aa4e3df36ce84967cf62791161830312c058979a54f7b9cf05119d0",
    "robin_light_37": "dbdba9d309c7335b265a2a606562a3bd05734d35dcc92d44a127012fdbe04133",
}


def sampled_material(images, image, name, fallback, region=None):
    key = PREFIX + name
    if key in images:
        return key
    pixels = image.convert("RGBA")
    palette = [p[:3] for p in pixels.getdata() if p[3] > 0]
    counts = Counter(palette)
    if not counts:
        palette = [fallback]
    else:
        palette = [rgb for rgb, _ in counts.most_common()]
        palette.sort(key=lambda rgb: sum((rgb[i] - fallback[i]) ** 2 for i in range(3)))
        palette = palette[:8]
    # Small source-derived fields retain the observed grayscale finish without
    # copying transparent trim or a neighboring surface into the atlas.
    field = Image.new("RGBA", (8, 8), (*fallback, 255))
    rng = random.Random(PREFIX + name)
    for y in range(8):
        for x in range(8):
            rgb = palette[rng.randrange(min(len(palette), 8))]
            field.putpixel((x, y), (*rgb, 255))
    images[key] = field
    return key


def add_ellipsoid(mesh, center, radii, material, smooth=False):
    part = Mesh()
    part.ellipsoid(*center, *radii, material, sides=12, rings=5)
    if smooth:
        part.smooth({material})
    mesh.add(part)


def rounded_prism_x(
    mesh, x0, x1, yc, zc, hy, hz, cut, material, front_material=None, patch=None
):
    z0, z1 = zc - hz, zc + hz
    y0, y1 = yc - hy, yc + hy
    ring = [
        (y0 + cut, z0),
        (y1 - cut, z0),
        (y1, z0 + cut),
        (y1, z1 - cut),
        (y1 - cut, z1),
        (y0 + cut, z1),
        (y0, z1 - cut),
        (y0, z0 + cut),
    ]
    mesh.face([(x0, y, z) for y, z in reversed(ring)], material)
    uv = (
        None
        if patch is None
        else [
            ((y - (yc - hy)) / (2 * hy), 1 - (z - (zc - hz)) / (2 * hz))
            for y, z in ring
        ]
    )
    mesh.face([(x1, y, z) for y, z in ring], front_material or material, uv)
    for i, (y, z) in enumerate(ring):
        yy, zz = ring[(i + 1) % len(ring)]
        mesh.face([(x0, y, z), (x0, yy, zz), (x1, yy, zz), (x1, y, z)], material)


def rounded_prism_y(
    mesh, y0, y1, xc, zc, hx, hz, cut, material, front_material=None, patch=None
):
    z0, z1 = zc - hz, zc + hz
    x0, x1 = xc - hx, xc + hx
    ring = [
        (x0, z0 + cut),
        (x0, z1 - cut),
        (x0 + cut, z1),
        (x1 - cut, z1),
        (x1, z1 - cut),
        (x1, z0 + cut),
        (x1 - cut, z0),
        (x0 + cut, z0),
    ]
    mesh.face([(x, y0, z) for x, z in reversed(ring)], material)
    uv = (
        None
        if patch is None
        else [
            ((x - (xc - hx)) / (2 * hx), 1 - (z - (zc - hz)) / (2 * hz))
            for x, z in ring
        ]
    )
    mesh.face([(x, y1, z) for x, z in ring], front_material or material, uv)
    for i, (x, z) in enumerate(ring):
        xx, zz = ring[(i + 1) % len(ring)]
        mesh.face([(x, y0, z), (xx, y0, zz), (xx, y1, zz), (x, y1, z)], material)


def add_track(mesh, facing, material, highlight, dark):
    # The back of the rail sits directly on the declared west/north wall plane.
    # Its thin octagonal section follows the source's metallic bevel rather than
    # the original depth-proxy box.
    if facing == "E":
        x0, x1 = -0.5, -0.445
        u0, u1 = 11.0, 67.0
        y0 = (64.0 + 64.0 * x1 - u0) / 64.0
        y1 = (64.0 + 64.0 * x1 - u1) / 64.0
        zoff = 0.067
        mesh.box(x0, x1, min(y0, y1), max(y0, y1), 2.246 + zoff, 2.286 + zoff, material)
        # Narrow exposed upper lip and dark lower seam are sampled rail edges.
        mesh.box(
            x0 + 0.006,
            x1 + 0.004,
            min(y0, y1),
            max(y0, y1),
            2.281 + zoff,
            2.292 + zoff,
            highlight,
        )
        mesh.box(
            x0 + 0.008,
            x1 + 0.003,
            min(y0, y1),
            max(y0, y1),
            2.246 + zoff,
            2.251 + zoff,
            dark,
        )
        for y in (y0, y1):
            mesh.box(
                x0,
                x1 + 0.001,
                y - 0.012,
                y + 0.012,
                2.244 + zoff,
                2.288 + zoff,
                highlight,
            )
    else:
        y0, y1 = -0.5, -0.445
        u0, u1 = 61.0, 117.0
        x0 = (u0 - 64.0) / 64.0 + y0
        x1 = (u1 - 64.0) / 64.0 + y0
        zoff = 0.044
        mesh.box(min(x0, x1), max(x0, x1), y0, y1, 2.246 + zoff, 2.286 + zoff, material)
        mesh.box(
            min(x0, x1),
            max(x0, x1),
            y0 + 0.006,
            y1 + 0.004,
            2.281 + zoff,
            2.292 + zoff,
            highlight,
        )
        mesh.box(
            min(x0, x1),
            max(x0, x1),
            y0 + 0.008,
            y1 + 0.003,
            2.246 + zoff,
            2.251 + zoff,
            dark,
        )
        for x in (x0, x1):
            mesh.box(
                x - 0.012,
                x + 0.012,
                y0,
                y1 + 0.001,
                2.244 + zoff,
                2.288 + zoff,
                highlight,
            )


def lamp_centers(name):
    if name == "robin_light_36":
        return [(28.5, 41.5), (46.5, 32.5), (64.5, 23.5)]
    return [(61.5, 23.5), (79.5, 32.5), (97.5, 41.5)]


def mount_centers(name):
    if name == "robin_light_36":
        return [(16.5, 35.5), (34.5, 26.5), (52.5, 17.5)]
    return [(73.5, 17.5), (91.5, 26.5), (109.5, 35.5)]


def lens_patch(images, image, name, index, pixel_center):
    key = PREFIX + "lens_art_" + name + "_" + str(index)
    if key in images:
        return key, images[key]
    px, py = pixel_center
    left, top = int(round(px - 2)), int(round(py - 4))
    patch = image.convert("RGBA").crop((left, top, left + 4, top + 8))
    base = (190, 190, 184, 255)
    opaque = Image.new("RGBA", patch.size, base)
    opaque.putdata([
        (min(255, round(r * 1.17)), min(255, round(g * 1.17)), min(255, round(b * 1.17)), 255)
        if a >= 128 and min(r, g, b) >= 128 else base
        for r, g, b, a in patch.getdata()
    ])
    images[key] = opaque
    return key, opaque


def add_lamps(mesh, name, facing, image, images, metal, edge, dark, lens, lens_glint):
    trimx, trimy = (7, 9) if name.endswith("36") else (56, 9)
    mounts = mount_centers(name)
    for index, ((px, py), (mx, my)) in enumerate(zip(lamp_centers(name), mounts)):
        patch_key, patch = lens_patch(
            images, image, name, index, (px - trimx, py - trimy)
        )
        if facing == "E":
            # The forward rectangular lens is the measured pixel-center anchor.
            lens_x = -0.422
            y = 1.0 + lens_x - px / 64.0
            zcenter = (224.0 + 32.0 * (lens_x + y) - py) / 78.383666
            mount_x = -0.472
            mount_y = 1.0 + mount_x - mx / 64.0
            mount_z = (224.0 + 32.0 * (mount_x + mount_y) - my) / 78.383666
            mount = Mesh()
            mount.box(
                -0.492,
                -0.452,
                mount_y - 0.020,
                mount_y + 0.020,
                mount_z - 0.020,
                mount_z + 0.020,
                edge,
            )
            mesh.add(mount)
            mesh.segment(
                (mount_x, mount_y, mount_z),
                (-0.478, y, zcenter + 0.072),
                0.010,
                metal,
                sides=6,
            )
            rounded_prism_x(
                mesh, -0.495, -0.433, y, zcenter, 0.036, 0.080, 0.010, metal
            )
            rounded_prism_x(mesh, -0.437, -0.420, y, zcenter, 0.030, 0.056, 0.008, edge)
            rounded_prism_x(
                mesh,
                -0.426,
                -0.418,
                y,
                zcenter,
                0.025,
                0.052,
                0.006,
                lens,
                patch_key,
                patch,
            )
            mesh.box(
                -0.420,
                -0.414,
                y - 0.011,
                y + 0.002,
                zcenter + 0.013,
                zcenter + 0.031,
                lens_glint,
            )
            mesh.box(
                -0.439,
                -0.419,
                y - 0.022,
                y + 0.022,
                zcenter + 0.054,
                zcenter + 0.067,
                dark,
            )
        else:
            lens_y = -0.422
            x = px / 64.0 - 1.0 + lens_y
            zcenter = (224.0 + 32.0 * (x + lens_y) - py) / 78.383666
            mount_y = -0.472
            mount_x = mx / 64.0 - 1.0 + mount_y
            mount_z = (224.0 + 32.0 * (mount_x + mount_y) - my) / 78.383666
            mount = Mesh()
            mount.box(
                mount_x - 0.020,
                mount_x + 0.020,
                -0.492,
                -0.452,
                mount_z - 0.020,
                mount_z + 0.020,
                edge,
            )
            mesh.add(mount)
            mesh.segment(
                (mount_x, mount_y, mount_z),
                (x, -0.478, zcenter + 0.072),
                0.010,
                metal,
                sides=6,
            )
            rounded_prism_y(
                mesh, -0.495, -0.433, x, zcenter, 0.036, 0.080, 0.010, metal
            )
            rounded_prism_y(mesh, -0.437, -0.420, x, zcenter, 0.030, 0.056, 0.008, edge)
            rounded_prism_y(
                mesh,
                -0.426,
                -0.418,
                x,
                zcenter,
                0.025,
                0.052,
                0.006,
                lens,
                patch_key,
                patch,
            )
            mesh.box(
                x - 0.011,
                x + 0.002,
                -0.420,
                -0.414,
                zcenter + 0.013,
                zcenter + 0.031,
                lens_glint,
            )
            mesh.box(
                x - 0.022,
                x + 0.022,
                -0.439,
                -0.419,
                zcenter + 0.054,
                zcenter + 0.067,
                dark,
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in SOURCE_HASHES:
        return None
    if (
        props.get("GroupName") != "Track Light M"
        or props.get("MoveType") != "WallObject"
    ):
        return None
    if props.get("Facing") not in ("E", "S"):
        return None
    if tuple(values) != (
        (842, 715, 63, 40, 7, 9, 128, 256)
        if name.endswith("36")
        else (773, 792, 63, 40, 56, 9, 128, 256)
    ):
        raise ValueError(f"Unexpected source packing for {name}: {values}")
    rgba_hash = hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest()
    if rgba_hash != SOURCE_HASHES[name]:
        raise ValueError(f"Source RGBA hash mismatch for {name}: {rgba_hash}")
    facing = props["Facing"]
    if facing != ("E" if name.endswith("36") else "S"):
        raise ValueError(f"Facing/source disagreement for {name}")

    rail = sampled_material(images, image, "rail", (103, 103, 103))
    edge = sampled_material(images, image, "silver_edge", (202, 202, 202))
    dark = sampled_material(images, image, "recess", (86, 86, 86))
    lens = sampled_material(images, image, "diffuser", (236, 236, 236))
    lens_glint = sampled_material(images, image, "lens_highlight", (248, 248, 248))
    mesh = Mesh()
    add_track(mesh, facing, rail, edge, dark)
    add_lamps(mesh, name, facing, image, images, rail, edge, dark, lens, lens_glint)
    return (
        mesh,
        "Wall-supported 1 m metal track with three closed adjustable spot heads, source-matched lens centers and sampled gray/silver finish",
    )
