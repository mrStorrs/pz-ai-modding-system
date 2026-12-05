"""Finite source-fitted microscope and supported sample rack for Estate 39."""

import hashlib

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_furniture04_48": "N", "robin_furniture04_49": "W"}
VALUES = {
    "robin_furniture04_48": (802, 485, 92, 180, 12, 0, 128, 256),
    "robin_furniture04_49": (585, 697, 92, 180, 22, 0, 128, 256),
}
HASHES = {
    "robin_furniture04_48": "4efc1ac477fa3360fab0b879d6035946fdec9323d69e5317e6359fe0dc06f87c",
    "robin_furniture04_49": "99ca8be94fa39c05f0639a048d5735c761d98ad7ea626cdce48c7760e76944d1",
}
PREFIX = "estate_vaxm_dec_"
TABLE_Z = 70 / 78.383666


def _source(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _median(source, predicate, fallback):
    colors = [
        pixel[:3]
        for pixel in source.getdata()
        if pixel[3] >= 180 and predicate(*pixel[:3])
    ]
    if not colors:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*colors))


def _materials(source, name, images):
    gray = lambda r, g, b: max(r, g, b) - min(r, g, b) <= 18
    palette = {
        "body": _median(
            source, lambda r, g, b: gray(r, g, b) and 165 <= r <= 200, (181, 178, 178)
        ),
        "body_light": _median(
            source, lambda r, g, b: gray(r, g, b) and r >= 200, (213, 211, 211)
        ),
        "body_shadow": _median(
            source, lambda r, g, b: gray(r, g, b) and 65 <= r <= 150, (98, 97, 96)
        ),
        "teal": _median(
            source, lambda r, g, b: g > 120 and b > 110 and g - r > 55, (50, 149, 144)
        ),
        "blue": _median(
            source, lambda r, g, b: b > r + 20 and b > g - 10 and r > 55, (91, 139, 153)
        ),
        "dark": _median(source, lambda r, g, b: max(r, g, b) < 55, (32, 30, 30)),
        "glass": _median(
            source, lambda r, g, b: g > 100 and b > 100 and r < 80, (50, 149, 144)
        ),
        "rack": _median(
            source, lambda r, g, b: gray(r, g, b) and 175 <= r <= 205, (181, 178, 178)
        ),
    }
    result = {}
    for label, color in palette.items():
        key = PREFIX + name + "_" + label
        if key not in images:
            # Keep the enamel shading from a contiguous patch of the original housing.
            opaque=source.getchannel("A").getbbox()
            best_score=-1
            best=None
            for y in range(max(90,opaque[1]),opaque[3]-3):
                for x in range(opaque[0],opaque[2]-3):
                    crop=source.crop((x,y,x+4,y+4))
                    pixels=list(crop.getdata())
                    score=sum(1 for p in pixels if p[3]>180 and max(abs(p[k]-color[k]) for k in range(3))<20)
                    if score>best_score:
                        best_score,best=score,pixels
                    if score==16:break
                if best_score==16:break
            tex=Image.new("RGBA",(4,4),color+(255,))
            if best:
                tex.putdata([(*p[:3],255) if p[3]>180 and max(abs(p[k]-color[k]) for k in range(3))<20 else color+(255,) for p in best])
            images[key]=tex
        result[label] = key
    return result


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _tube(mesh, a, b, radius, material, sides=10):
    mesh.segment(a, b, radius, material, sides)


def _rounded_housing(mesh, bounds, radius, material):
    x0, x1, y0, y1, z0, z1 = bounds
    ring = (
        (x0 + radius, y0),
        (x1 - radius, y0),
        (x1, y0 + radius),
        (x1, y1 - radius),
        (x1 - radius, y1),
        (x0 + radius, y1),
        (x0, y1 - radius),
        (x0, y0 + radius),
    )
    lower = [(x, y, z0) for x, y in ring]
    upper = [(x, y, z1) for x, y in ring]
    mesh.face(lower[::-1], material)
    mesh.face(upper, material)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        mesh.face((lower[i], lower[j], upper[j], upper[i]), material)


def _microscope(m):
    mesh = Mesh()
    z = TABLE_Z

    # Three overlapping, closed stages carry the upright optical assembly.
    _rounded_housing(mesh, (-0.08, 0.28, 0.12, 0.28, z, z + 0.031), 0.022, m["dark"])
    _rounded_housing(mesh, (-0.08, 0.28, 0.12, 0.28, z + .031, z + 0.076), 0.022, m["teal"])
    _rounded_housing(
        mesh, (-0.07, 0.28, 0.121, 0.279, z + 0.076, z + 0.181), 0.020, m["body"]
    )
    _box(mesh, (-0.045, 0.25, 0.14, 0.26, z + 0.156, z + 0.184), m["body_light"])

    # Column and arm connect the head to the base with a broad rear support.
    _rounded_housing(
        mesh, (0.015, 0.169, 0.150, 0.285, z + 0.18, z + 0.455), 0.028, m["body"]
    )
    _box(mesh, (0.015, 0.225, 0.15, 0.29, z + 0.417, z + 0.425), m["body_light"])
    _rounded_housing(mesh, (0.008, 0.245, 0.135, 0.309, z + 0.425, z + 0.446), 0.030, m["teal"])
    _rounded_housing(
        mesh, (0.008, 0.245, 0.135, 0.309, z + 0.446, z + 0.557), 0.030, m["body"]
    )
    _rounded_housing(
        mesh, (0.016, 0.236, 0.146, 0.294, z + 0.550, z + 0.578), 0.024, m["body_light"]
    )

    # Eyepiece pair: real capped tubes rise from the optical housing.
    for y0, y1 in ((0.172, 0.208), (0.252, 0.295)):
        _tube(
            mesh,
            (0.092, y0, z + 0.558),
            (0.169, y1, z + 0.706),
            0.029,
            m["body_light"],
            10,
        )
        _tube(
            mesh,
            (0.165, y1 - 0.002, z + 0.695),
            (0.199, y1 + 0.014, z + 0.748),
            0.029,
            m["dark"],
            10,
        )

    # The lens barrel is mounted to the right-facing optical face, with a dark
    # aperture and a smaller teal glass core.
    _tube(
        mesh,
        (0.205, 0.275, z + 0.510),
        (0.258, 0.275, z + 0.510),
        0.047,
        m["dark"],
        16,
    )
    _tube(
        mesh,
        (0.256, 0.275, z + 0.510),
        (0.263, 0.275, z + 0.510),
        0.029,
        m["glass"],
        16,
    )
    _tube(
        mesh,
        (0.262, 0.275, z + 0.510),
        (0.265, 0.275, z + 0.510),
        0.014,
        m["dark"],
        12,
    )

    # Stage and slide extend from the body; their overlap forms an actual joint.
    _box(mesh, (0.08, 0.265, 0.105, 0.205, z + 0.315, z + 0.355), m["body_shadow"])
    _box(mesh, (0.09, 0.275, 0.105, 0.195, z + 0.345, z + 0.380), m["blue"])
    _box(mesh, (0.12, 0.235, 0.125, 0.175, z + 0.377, z + 0.385), m["dark"])
    _tube(
        mesh, (0.199, 0.179, z + 0.446), (0.199, 0.179, z + 0.403), 0.030, m["dark"], 10
    )
    _tube(
        mesh,
        (0.196, 0.179, z + 0.414),
        (0.196, 0.179, z + 0.387),
        0.014,
        m["body_light"],
        8,
    )

    # A finite tray to the left holds sixteen individual narrow sample tubes.
    _box(mesh, (-0.345, -0.155, 0.20, 0.37, z, z + 0.035), m["body_shadow"])
    _box(mesh, (-0.34, -0.16, 0.205, 0.365, z + 0.025, z + 0.060), m["body_light"])
    for column in range(4):
        x = -0.326 + column * 0.046
        for row in range(4):
            y = 0.215 + row * 0.040
            _tube(mesh, (x, y, z + 0.050), (x, y, z + 0.280), 0.011, m["rack"], 8)
            points,_,uv=mesh.faces[-9]
            mesh.faces[-9]=(points,m["dark"],uv)
            rim=Mesh()
            rim.torus(x,y,z+.282,.010,.003,m["body_light"],8,4)
            mesh.add(rim)
    for i in range(5):
        y=.195+i*.040
        _box(mesh,(-.347,-.156,y-.004,y+.004,z+.111,z+.121),m["body_shadow"])
    for i in range(5):
        x=-.349+i*.046
        _box(mesh,(x-.003,x+.003,.193,.359,z+.112,z+.119),m["body_light"])
    # Retaining lips keep the sample tubes supported in the tray.
    _box(mesh, (-0.348, -0.153, 0.198, 0.207, z + 0.035, z + 0.125), m["body"])
    _box(mesh, (-0.348, -0.153, 0.363, 0.372, z + 0.035, z + 0.125), m["body"])
    return mesh


def _rotate_n_to_w(mesh):
    turned = Mesh()
    for points, material, uv in mesh.faces:
        turned.face(
            [(y + 0.032, x - 0.047, z) for x, y, z in reversed(points)],
            material,
            uv[::-1],
        )
    return turned


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values) != VALUES[name] or props.get("Facing") != NAMES[name]:
        raise ValueError(f"Unexpected VAX-M metadata for {name}")
    if props.get("CustomName") != "Dec" or props.get("GroupName") != "Ro-Miku VAX-M":
        raise ValueError(f"Unexpected VAX-M source properties for {name}")
    source = _source(values, image)
    actual_hash = hashlib.sha256(source.tobytes()).hexdigest()
    if actual_hash != HASHES[name]:
        raise ValueError(f"VAX-M source image drift for {name}")
    materials = _materials(source, name, images)
    mesh = _microscope(materials)
    if NAMES[name] == "W":
        mesh = _rotate_n_to_w(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"VAX-M exceeds triangle budget: {name} {mesh.triangles()}")
    mesh = mesh.transformed(dz=-2.4494896 / 96)
    return (
        mesh,
        "Teal-trimmed microscope with paired eyepieces, supported stage, lens and sixteen sample tubes",
    )
