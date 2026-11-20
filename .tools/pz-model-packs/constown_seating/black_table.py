"""Single Constown dark pedestal table with source-projected tabletop finish."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAME = "pineville_tiles_02_3"
PREFIX = "constown_black_table_"
K = 78.383666
SURFACE_Z = (25.0 / 96.0) * 2.4494896
CENTER_X = -0.1015625
CENTER_Y = -0.0234375
HALF = 0.453125
THICKNESS = 0.052


def _projection_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return (u / 127.0, v / 255.0)


def _box(mesh, bounds, material, uv=(0, 0, 1, 1), top_material=None, top_uv=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    if not hasattr(mesh, "authored_parts"):
        mesh.authored_parts = []
    mesh.authored_parts.append(
        (f"box_{len(mesh.authored_parts)}", start, len(mesh.faces))
    )
    u0, v0, u1, v1 = uv
    for i in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        if i == start + 1 and top_material:
            mesh.faces[i] = (points, top_material, [top_uv(p) for p in points])
        else:
            mesh.faces[i] = (points, key, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def _turn_box(mesh, center, size, degrees, z0, z1, material):
    cx, cy = center
    w, d = size
    tmp = Mesh()
    _box(tmp, (-w / 2, w / 2, -d / 2, d / 2, z0, z1), material)
    offset = len(mesh.faces)
    mesh.add(tmp.transformed(degrees, dx=cx, dy=cy))
    if not hasattr(mesh, "authored_parts"):
        mesh.authored_parts = []
    mesh.authored_parts.append(
        (f"rotated_foot_{len(mesh.authored_parts)}", offset, len(mesh.faces))
    )


def _tapered_segment(mesh, a, b, r0, r1, material, label, sides=8):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    mag = math.sqrt(sum(v * v for v in u))
    u = tuple(v / mag for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for center, radius in ((a, r0), (b, r1)):
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    start = len(mesh.faces)
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[1], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], material)
    if not hasattr(mesh, "authored_parts"):
        mesh.authored_parts = []
    mesh.authored_parts.append((label, start, len(mesh.faces)))


def _source_canvas(image, values):
    key = PREFIX + "source_canvas"
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    # Match the neutral textured check without allowing alpha to hide solid geometry.
    sample = []
    px = full.load()
    for y in range(145, 194):
        for x in range(13, 115):
            r, g, b, a = px[x, y]
            if a >= 230 and max(r, g, b) - min(r, g, b) < 50 and r > 60:
                sample.append((r, g, b))
    if sample:
        sample.sort(key=lambda c: sum(c))
        rgb = sample[len(sample) // 2]
    else:
        rgb = (119, 119, 108)
    matte = Image.new("RGBA", full.size, (*rgb, 255))
    matte.alpha_composite(full)
    return key, matte


def _materials(images, image, values):
    key, canvas = _source_canvas(image, values)
    if key not in images:
        images[key] = canvas
    dark_key = PREFIX + "pedestal_finish"
    if dark_key not in images:
        px = image.convert("RGBA")
        colors = [p[:3] for p in px.getdata() if p[3] > 200 and max(p[:3]) < 75]
        colors.sort(key=lambda c: sum(c))
        rgb = colors[len(colors) // 2] if colors else (36, 35, 34)
        images[dark_key] = Image.new("RGBA", (12, 12), (*rgb, 255))
    return key, dark_key


def build(image, values, images):
    top_key, dark = _materials(images, image, values)
    m = Mesh()
    cx, cy = CENTER_X, CENTER_Y
    x0, x1 = cx - HALF, cx + HALF
    y0, y1 = cy - HALF, cy + HALF
    z_top = SURFACE_Z
    z_under = z_top - THICKNESS
    # The source top is almost square and slightly clipped at the four corners.
    # A four-corner slab retains the measured projected corners and finite dark edge.
    _box(
        m,
        (x0, x1, y0, y1, z_under, z_top),
        dark,
        top_material=top_key,
        top_uv=_projection_uv,
    )

    # Central dark square pedestal joins the underside and the low radial foot hub.
    _box(
        m,
        (cx - 0.048, cx + 0.048, cy - 0.048, cy + 0.048, 0.185, z_under + 0.008),
        dark,
    )
    # Low square hub merges visibly with the stem and four splayed structural feet.
    _box(m, (cx - 0.075, cx + 0.075, cy - 0.075, cy + 0.075, 0.105, 0.170), dark)
    # Four long tapered-ish rectangular arms; their inner ends penetrate the hub and
    # their outer ends terminate in grounded broad pads, producing real overlaps.
    for leg_index, angle in enumerate((0, 90, 180, 270)):
        # Arms radiate along the cardinal axes in plan. Source shows three arms; the
        # fourth is the expected occluded rear support of the symmetric pedestal.
        radians = math.radians(angle)
        ux, uy = math.cos(radians), math.sin(radians)
        root = (cx + ux * 0.045, cy + uy * 0.045, 0.145)
        elbow = (cx + ux * 0.160, cy + uy * 0.160, 0.087)
        tip = (cx + ux * 0.255, cy + uy * 0.255, 0.025)
        _tapered_segment(
            m, root, elbow, 0.030, 0.023, dark, f"leg_{leg_index}_upper", 8
        )
        _tapered_segment(m, elbow, tip, 0.023, 0.017, dark, f"leg_{leg_index}_lower", 8)
        # Rounded, finite terminal pads carry the diagonal arms directly to the floor.
        fx, fy = cx + 0.275 * ux, cy + 0.275 * uy
        start = len(m.faces)
        m.frustum(fx, fy, 0.0, 0.034, 0.031, 0.045, dark, 10)
        m.authored_parts.append((f"foot_pad_{leg_index}", start, len(m.faces)))
    # Small collar at the stem/hub transition corresponds to the visible shoulder.
    _box(m, (cx - 0.055, cx + 0.055, cy - 0.055, cy + 0.055, 0.145, 0.195), dark)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("Surface") != "25" or props.get("Material") != "Wood":
        raise ValueError("Unexpected source properties for Constown black table")
    if source_art is not None and name not in source_art:
        raise ValueError("Missing exact original source art")
    return (
        build(image, values, images),
        "single square dark pedestal table with a source-projected pale tabletop, central stem, four splayed floor supports; unseen opposite surfaces inferred symmetrically",
    )
