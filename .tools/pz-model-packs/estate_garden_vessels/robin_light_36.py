"""Source-fitted geometry for the two Track Light M wall fixtures."""

from math import cos, sin, pi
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


def lamp_head(mesh, cx, cy, cz, edge, lens, metal, dark):
    # A single closed shell carries the cap, metal rim and luminous cylindrical body.
    profile = ((-0.090, .030, edge), (-.083, .045, edge), (-.068, .049, metal),
               (-.062, .045, lens), (.038, .045, lens), (.047, .050, dark),
               (.071, .048, metal), (.083, .028, metal))
    rings = [[(cx + radius*cos(i*pi/6), cy + radius*sin(i*pi/6), cz + z)
              for i in range(12)] for z, radius, _ in profile]
    mesh.face(rings[0][::-1], edge)
    for i, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for j in range(12):
            k = (j+1)%12
            material = profile[i+1][2]
            mesh.face([lower[j], lower[k], upper[k], upper[j]], material,
                      [(j/12, 1), ((j+1)/12, 1), ((j+1)/12, 0), (j/12, 0)])
    mesh.face(rings[-1], metal)


def add_lamps(mesh, name, facing, metal, edge, dark, image, images, values):
    for i, ((u, v), (mount_u, mount_v)) in enumerate(zip(lamp_centers(name), mount_centers(name))):
        lens = PREFIX + name + "_diffuser_" + str(i)
        # Wrap the photographed light field around the frosted cylinder.
        patch = Image.new("RGBA", (24, 8))
        for col in range(24):
            sx = round(u - values[4] + 2.1*cos(2*pi*col/24))
            for row in range(8):
                sy = round(v - values[5] + row - 4)
                rgb = image.getpixel((sx, sy))
                patch.putpixel((col,row), rgb[:3]+(255,) if rgb[3] >= 180 and min(rgb[:3]) >= 125 else (164,163,159,255))
        images[lens] = patch
        direction = 1 if facing == "E" else -1

        def anchor(across, px, py):
            along = across + direction * (64-px)/64
            x,y = (across,along) if facing == "E" else (along,across)
            return x,y,(224+32*(x+y)-py)/78.383666

        x,y,z = anchor(-0.34,u,v)
        mx,my,mz = anchor(-0.466,mount_u,mount_v)
        if facing == "E":
            mesh.box(-.5,-.431,my-.016,my+.016,mz-.044,mz+.040,edge)
        else:
            mesh.box(mx-.016,mx+.016,-.5,-.431,mz-.044,mz+.040,edge)
        mesh.segment((mx,my,mz+.012),(x,y,z+.070),.015,metal,sides=8)
        lamp_head(mesh,x,y,z,edge,lens,metal,dark)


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
    mesh = Mesh()
    add_track(mesh, facing, rail, edge, dark)
    add_lamps(mesh, name, facing, rail, edge, dark, image, images, values)
    return (
        mesh,
        "Wall-supported 1 m metal track with three closed adjustable spot heads, source-matched lens centers and sampled gray/silver finish",
    )
