"""Source-projected wooden cargo stacks and an open slatted crate."""

from functools import partial
from hashlib import sha256
import math

from PIL import Image

from model_geometry import Mesh


OWNER = "HavenFall"
NAMES = {"HavenFall-Storage-02_52": "S", "HavenFall-Storage-02_54": "E"}
PREFIX = "havenfall_storage02_52_"
K = 78.383666
SOURCE = {
    "HavenFall-Storage-02_52": (
        (703, 325, 99, 101, 17, 136, 128, 256),
        "2360eb8deb802915533f2ed1328e79f8fc9f045eeee691a54ff1ebd6ad63e1d4",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "S",
            "GroupName": "ESHF_milwooden03",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "Surface": "30",
            "container": "crate",
        },
    ),
    "HavenFall-Storage-02_54": (
        (500, 645, 86, 103, 14, 143, 128, 256),
        "73bbb7399ad78a2cd6323fec2311c33698b3fd0577afab25288bd14b13348190",
        {
            "BlocksPlacement": "",
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "box",
            "Facing": "E",
            "GroupName": "ESHF_milwooden03",
            "IsLow": "",
            "IsMoveAble": "",
            "IsSurfaceOffset": "",
            "IsTableTop": "",
            "PickUpWeight": "20",
            "Surface": "28",
            "container": "crate",
        },
    ),
}
BOUNDS = {
    "HavenFall-Storage-02_52": {
        "dark": (-0.4427, -0.0169, -0.4273, -0.0267, 0.7869),
        "tan": (-0.0152, 0.3924, -0.4274, 0.0264, 0.6215),
        "open": (-0.3729, -0.0169, -0.0291, 0.3533, 0.2166),
    },
    "HavenFall-Storage-02_54": {
        "dark": (-0.2918, 0.1340, -0.4609, -0.0603, 0.7499),
        "tan": (-0.3966, -0.0030, -0.0599, 0.3687, 0.6415),
        "open": (-0.0040, 0.3296, -0.0655, 0.3017, 0.2166),
    },
}


def _project(point, zbase):
    x, y, z = point
    z -= zbase
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    if length < 1e-10:
        raise ValueError("degenerate crate face")
    return tuple(q / length for q in n)


def _finish(source, name, normal, images, role):
    light = (0.3, 0.4, 0.8660254)
    shade = 0.65 + 0.35 * max(0.0, sum(normal[i] * light[i] for i in range(3)))
    shade_key = round(shade * 1000)
    source_view = sum(normal[i] * light[i] for i in range(3)) >= 0.20
    finish = "projected" if source_view else role
    key = f"{PREFIX}{name}_{finish}_{shade_key}"
    if key not in images:
        opaque = [p[:3] for p in source.getdata() if p[3] >= 220]
        if not opaque:
            raise ValueError("source sprite contains no opaque wood samples")
        # Transparent trim pixels are not model surfaces; fill them with the source's
        # own weathered wood average so tiny UV clamps never sample the canvas bg.
        wood = [
            p
            for p in opaque
            if p[0] > p[1] * 1.12 and p[1] > p[2] * 1.05 and p[0] < 190
        ]
        if len(wood) < 20:
            wood = opaque
        wood.sort(key=lambda p: sum(p))
        fallback = tuple(round(sum(p[i] for p in wood) / len(wood)) for i in range(3))
        if source_view:
            tex = source.copy()
            pixels = tex.load()
            for y in range(tex.height):
                for x in range(tex.width):
                    r, g, b, a = pixels[x, y]
                    if a < 220:
                        r, g, b = fallback
                    pixels[x, y] = (
                        min(255, round(r / shade)),
                        min(255, round(g / shade)),
                        min(255, round(b / shade)),
                        255,
                    )
        else:
            tint = {
                "dark_wood": (0.78, 0.83, 0.88),
                "tan_wood": (1.04, 1.01, 0.96),
                "slat": (1.04, 1.01, 1.03),
                "band": (1.14, 1.08, 0.94),
            }[role]
            tex = Image.new("RGBA", (24, 24))
            paint = []
            for y in range(24):
                for x in range(24):
                    grain = ((x * 17 + y * 7 + (x * y) % 19) % 13 - 6) * 0.011
                    groove = (
                        0.79 if role.endswith("wood") and x in (0, 8, 16, 23) else 1.0
                    )
                    edge = 0.90 if y in (0, 23) else 1.0
                    weight = groove * edge + grain
                    paint.append(
                        tuple(
                            min(255, round(c * t * weight / shade))
                            for c, t in zip(fallback, tint)
                        )
                        + (255,)
                    )
            tex.putdata(paint)
        images[key] = tex
    return key, source_view


def _projected_box(mesh, bounds, material_for, zbase, source_record):
    _, _, source_w, source_h, source_ox, source_oy, _, _ = source_record
    start = len(mesh.faces)
    mesh.box(*bounds, "temporary")
    for i in range(start, len(mesh.faces)):
        points, _, _ = mesh.faces[i]
        normal = _normal(points)
        key, source_view = material_for(normal)
        uv = []
        if source_view:
            for point in points:
                px, py = _project(point, zbase)
                uv.append(
                    (
                        min(1.0, max(0.0, (px - source_ox) / max(1, source_w - 1))),
                        min(1.0, max(0.0, (py - source_oy) / max(1, source_h - 1))),
                    )
                )
        else:
            axis = 1 if abs(normal[0]) > 0.5 else 0
            vertical = 1 if abs(normal[2]) > 0.5 else 2
            u0, u1 = bounds[axis * 2 : axis * 2 + 2]
            v0, v1 = bounds[vertical * 2 : vertical * 2 + 2]
            uv = [
                ((point[axis] - u0) / (u1 - u0), 1 - (point[vertical] - v0) / (v1 - v0))
                for point in points
            ]
        mesh.faces[i] = (points, key, uv)


def _closed_crate(mesh, box, finish, band, bounds, band_count):
    x0, x1, y0, y1, z0, z1 = bounds
    box(mesh, bounds, finish)
    for index in range(band_count):
        x = x0 + (index + 0.5) * (x1 - x0) / band_count
        xa, xb = x - 0.010, x + 0.010
        # The low shell seats flush on the floor, while the external strips
        # wrap around the visible vertical faces and top without sharing caps.
        for ya, yb in ((y0 - 0.003, y0 + 0.002), (y1 - 0.002, y1 + 0.003)):
            box(mesh, (xa, xb, ya, yb, z0 + 0.001, z1 - 0.001), band)
        box(mesh, (xa, xb, y0 - 0.002, y1 + 0.002, z1 - 0.003, z1 + 0.002), band)


def _open_crate(mesh, box, material_for, bounds, zbase):
    x0, x1, y0, y1, height = bounds
    z0 = zbase
    post = min(0.038, (x1 - x0) * 0.105, (y1 - y0) * 0.13)
    floor_t = 0.025
    # Separate base planks leave real seams; the perimeter and four posts support
    # the upper slats while leaving the top open to a visible interior floor.
    plank_count = 4
    for i in range(plank_count):
        xa = x0 + post - 0.002 + i * (x1 - x0 - 2 * post) / plank_count
        xb = x0 + post - 0.002 + (i + 1) * (x1 - x0 - 2 * post) / plank_count - 0.004
        box(
            mesh,
            (xa, xb, y0 + post - 0.002, y1 - post + 0.002, z0, z0 + floor_t),
            material_for,
        )
    for x in (x0, x1 - post):
        for y in (y0, y1 - post):
            box(mesh, (x, x + post, y, y + post, z0, z0 + height), material_for)
    # Three separated courses form real walls around the open cavity; each course
    # penetrates its corner posts slightly so the joint is physical and watertight.
    course_h = min(0.034, (height - floor_t - 0.025) / 3.8)
    gap = 0.012
    for row in range(3):
        low = z0 + floor_t + 0.012 + row * (course_h + gap)
        high = low + course_h
        box(
            mesh,
            (x0 + post - 0.002, x1 - post + 0.002, y0, y0 + post, low, high),
            material_for,
        )
        box(
            mesh,
            (x0 + post - 0.002, x1 - post + 0.002, y1 - post, y1, low, high),
            material_for,
        )
        box(
            mesh,
            (x0, x0 + post, y0 + post - 0.002, y1 - post + 0.002, low, high),
            material_for,
        )
        box(
            mesh,
            (x1 - post, x1, y0 + post - 0.002, y1 - post + 0.002, low, high),
            material_for,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if not source_art or name not in source_art:
        raise ValueError(f"Exact HavenFall crate artwork is required: {name}")
    metadata, digest, expected_properties = SOURCE[name]
    known = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if known != expected_properties:
        raise ValueError(f"Audited HavenFall crate properties changed: {name}")
    for record, crop in ((values, image), source_art[name]):
        if (
            tuple(record) != metadata
            or crop.mode != "RGBA"
            or crop.size != metadata[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall crate artwork changed: {name}")
    source = image
    surface = float(props["Surface"]) * 2.4494896 / 96.0
    bounds = BOUNDS[name]
    finish = partial(_finish, source, name, images=images)
    dark = partial(finish, role="dark_wood")
    tan = partial(finish, role="tan_wood")
    slat = partial(finish, role="slat")
    band = partial(finish, role="band")
    box = partial(_projected_box, zbase=surface, source_record=metadata)
    mesh = Mesh()
    x0, x1, y0, y1, top = bounds["dark"]
    zmid = surface + top * 0.66
    # One tall lower strapped case and two smaller lidded cases atop it.
    _closed_crate(mesh, box, dark, band, (x0, x1, y0, y1, surface, zmid), 2)
    midx = (x0 + x1) * 0.5
    upper_base = zmid - 0.006
    for xa, xb in ((x0, midx - 0.006), (midx + 0.006, x1)):
        _closed_crate(
            mesh,
            box,
            dark,
            band,
            (xa, xb, y0 + 0.025, y1 - 0.025, upper_base, surface + top),
            1,
        )
    x0, x1, y0, y1, top = bounds["tan"]
    zmid = surface + top * 0.5
    _closed_crate(mesh, box, tan, band, (x0, x1, y0, y1, surface, zmid), 2)
    _closed_crate(
        mesh,
        box,
        tan,
        band,
        (x0 + 0.008, x1 - 0.008, y0 + 0.006, y1 - 0.006, zmid - 0.003, surface + top),
        2,
    )
    _open_crate(mesh, box, slat, bounds["open"], surface)
    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"triangle budget exceeded: {triangles}")
    return (
        mesh,
        "three source-measured crate envelopes; stacked closed timber cases with facing-projected sampled wood and bands, plus a four-post slatted open crate",
    )
