"""Source-fitted round yellow bollard with a rounded crown."""

from statistics import median
import math
from PIL import Image
from model_geometry import Mesh
from cathaya_radioactive_barrel import sample, padded, field_uv
from nearest_pixels import nearest_pixels

OWNER = "UnofficialMappersCommunityTilePack"
NAME = "city_deco_tk_01_8"
PREFIX = "community_yellow_bollard_post_"
VALUES = (865, 904, 29, 84, 49, 126, 128, 256)
PROPS = {
    "CanScrap": "",
    "CustomName": "Post",
    "Facing": "E",
    "GroupName": "Yellow Bollard",
    "IsLow": "",
    "IsMoveAble": "",
    "Material": "Stone",
    "PickUpTool": "Shovel",
    "PickUpWeight": "10",
    "StopCar": "",
}

CENTER_X = -0.37491
CENTER_Y = -0.36709
BODY_RADIUS = 0.083
BODY_TOP = 0.864
TOP_Z = 0.947
RING_SEGMENTS = 24


def _face_normal(points):
    a = tuple(points[1][k] - points[0][k] for k in range(3))
    b = tuple(points[2][k] - points[0][k] for k in range(3))
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    size = math.sqrt(sum(x * x for x in normal))
    return tuple(x / size for x in normal)


def _lathe(mesh, cx, cy, source, paint):
    profiles = [
        (BODY_RADIUS, 0.000),
        (BODY_RADIUS, BODY_TOP),
    ]
    rings = []
    for radius, z in profiles:
        points = [
            (
                cx + radius * math.cos(i * math.tau / RING_SEGMENTS),
                cy + radius * math.sin(i * math.tau / RING_SEGMENTS),
                z,
            )
            for i in range(RING_SEGMENTS)
        ]
        rings.append(points)

    mesh.face(list(reversed(rings[0])), paint)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(RING_SEGMENTS):
            j = (i + 1) % RING_SEGMENTS
            points = [lower[i], lower[j], upper[j], upper[i]]
            mesh.face(points, source)

    dome_steps = 6
    previous = rings[-1]
    for step in range(1, dome_steps):
        phi = (math.pi / 2) * step / dome_steps
        dome_fraction = math.sin(phi)
        radius = BODY_RADIUS * math.cos(phi) * (1 - 0.3 * dome_fraction * dome_fraction)
        z = BODY_TOP + BODY_RADIUS * math.sin(phi)
        current = [
            (
                cx + radius * math.cos(i * math.tau / RING_SEGMENTS),
                cy + radius * math.sin(i * math.tau / RING_SEGMENTS),
                z,
            )
            for i in range(RING_SEGMENTS)
        ]
        for i in range(RING_SEGMENTS):
            j = (i + 1) % RING_SEGMENTS
            points = [previous[i], previous[j], current[j], current[i]]
            mesh.face(points, source)
        previous = current
    tip = (cx, cy, TOP_Z)
    for i in range(RING_SEGMENTS):
        j = (i + 1) % RING_SEGMENTS
        points = [previous[i], previous[j], tip]
        mesh.face(points, source)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    source_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if tuple(values) != VALUES or image.size != VALUES[2:4] or source_props != PROPS:
        raise ValueError(
            "Unexpected bollard source values, canvas or audited properties"
        )
    if source_art is None or NAME not in source_art:
        raise ValueError("Exact audited bollard source is required")

    source_material = PREFIX + "body"
    paint_material = PREFIX + "bottom"
    mesh = Mesh()
    _lathe(mesh, CENTER_X, CENTER_Y, source_material, source_material)
    ps, key, uv = mesh.faces[0]
    mesh.faces[0] = (ps, paint_material, [(0.5, 0.5)] * len(ps))
    mesh.smooth({source_material})
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    width, height = 128, 128
    field = Image.new("RGBA", (width, height))
    seam = -3 * math.pi / 4
    light = (0.3, 0.4, 0.8660254)
    camera = (0.6123724357, 0.6123724357, 0.5)
    yellow = [p for p in image.getdata() if p[3] >= 192 and p[0] > p[1] > p[2]]
    base = tuple(median([p[c] for p in yellow]) for c in range(3))
    base_albedo = tuple(
        min(255, round(c / (0.65 + 0.35 * 0.7 / math.sqrt(2)))) for c in base
    )
    images[paint_material] = Image.new(
        "RGBA", (1, 1), tuple(min(255, round(c / 0.65)) for c in base) + (255,)
    )
    samples = []
    mapped = []
    for fi, (points, key, old_uv) in enumerate(mesh.faces):
        if fi == 0:
            mapped.append((points, key, old_uv))
            continue
        uv = []
        for x, y, z in points:
            theta = (math.atan2(y - CENTER_Y, x - CENTER_X) - seam) % math.tau
            uv.append(
                [
                    0.0 if abs(theta - math.tau) < 1e-9 else theta / math.tau,
                    1 - z / TOP_Z,
                ]
            )
        edge = [uv[i][0] for i, p in enumerate(points) if p[2] < TOP_Z - 1e-7]
        if max(edge) - min(edge) > 0.5:
            for i, p in enumerate(points):
                if p[2] < TOP_Z - 1e-7 and uv[i][0] < 0.5:
                    uv[i][0] += 1
        for i, p in enumerate(points):
            if p[2] >= TOP_Z - 1e-7:
                uv[i][0] = sum(
                    uv[j][0] for j, q in enumerate(points) if q[2] < TOP_Z - 1e-7
                ) / (len(points) - 1)
        normals = mesh.face_normals[fi]
        face_normal = _face_normal(points)
        for j in range(1, len(points) - 1):
            ids = (0, j, j + 1)
            tex = [(uv[i][0] * width, uv[i][1] * height) for i in ids]
            a, b, c = tex
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-10:
                continue
            for yy in range(
                max(0, math.floor(min(t[1] for t in tex))),
                min(height, math.ceil(max(t[1] for t in tex))),
            ):
                for xx in range(
                    max(0, math.floor(min(t[0] for t in tex))),
                    min(width, math.ceil(max(t[0] for t in tex))),
                ):
                    wa = (
                        (b[1] - c[1]) * (xx + 0.5 - c[0])
                        + (c[0] - b[0]) * (yy + 0.5 - c[1])
                    ) / den
                    wb = (
                        (c[1] - a[1]) * (xx + 0.5 - c[0])
                        + (a[0] - c[0]) * (yy + 0.5 - c[1])
                    ) / den
                    weights = (wa, wb, 1 - wa - wb)
                    if min(weights) < -1e-8:
                        continue
                    xyz = [
                        sum(w * points[i][k] for w, i in zip(weights, ids))
                        for k in range(3)
                    ]
                    shade = sum(
                        w
                        * (
                            0.65
                            + 0.35
                            * max(0, sum(normals[i][k] * light[k] for k in range(3)))
                        )
                        for w, i in zip(weights, ids)
                    )
                    u = 64 + 64 * (xyz[0] - xyz[1])
                    v = 224 + 32 * (xyz[0] + xyz[1]) - 78.383666 * xyz[2]
                    rgb, alpha = sample(canvas, u, v)
                    visible = (
                        sum(face_normal[k] * camera[k] for k in range(3)) > 0
                        and alpha >= 0.5
                        and rgb
                        and rgb[0] > rgb[1] > rgb[2]
                    )
                    color = (
                        tuple(min(255, max(0, round(c / shade))) for c in rgb)
                        if visible
                        else base_albedo
                    )
                    field.putpixel((xx, yy), color + (255,))
                    samples.append((xx, yy))
        mapped.append((points, key, [field_uv(u, v, width, height) for u, v in uv]))
    nearest = nearest_pixels(samples, width, height)
    for yy in range(height):
        for xx in range(width):
            if field.getpixel((xx, yy))[3] == 0:
                field.putpixel((xx, yy), field.getpixel(nearest[yy * width + xx]))
    images[source_material] = padded(field, True)
    mesh.faces = mapped
    return (
        mesh,
        "Source-shaped grounded yellow bollard with a rounded crown, smooth physical normals and source-derived painted finish.",
    )
