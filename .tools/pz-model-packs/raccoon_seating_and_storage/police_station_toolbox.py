"""Low dark-metal toolbox cart with four source-matched drawer pulls."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient

OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd6_108", "shisan_rpd6_109"}
PREFIX = "police_station_toolbox_"
PATCHES = {
    "body": ("shisan_rpd6_108", (72, 190, 80, 204)),
    "drawer": ("shisan_rpd6_108", (47, 196, 55, 203)),
    "top": ("shisan_rpd6_108", (57, 164, 70, 171)),
    "pull": ("shisan_rpd6_108", (40, 188, 45, 190)),
    "wheel": ("shisan_rpd6_108", (79, 216, 85, 220)),
}


def sample(images, source_art, name):
    key = PREFIX + name
    if key not in images:
        source_name, bounds = PATCHES[name]
        values, art = source_art[source_name]
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(art, (values[4], values[5]))
        patch = canvas.crop(bounds).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError(
                f"Toolbox finish sample includes transparent pixels: {name}"
            )
        patch.putalpha(255)
        if name in ("pull", "wheel"):
            patch = patch.resize((1, 1), Image.Resampling.BOX)
        images[key] = patch
    return key


def uv_for(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda i: spans[i], reverse=True)[:2]
    bounds = [(min(p[i] for p in points), max(p[i] for p in points)) for i in axes]
    return [
        tuple(
            (p[a] - lo) / (hi - lo) if hi > lo else 0.5
            for a, (lo, hi) in zip(axes, bounds)
        )
        for p in points
    ]


def box(mesh, x0, x1, y0, y1, z0, z1, key, by_face=None):
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(mesh.faces)):
        points, _, _ = mesh.faces[i]
        axis = next(
            j
            for j in range(3)
            if max(p[j] for p in points) - min(p[j] for p in points) < 1e-9
        )
        side = (
            "max"
            if points[0][axis]
            > (
                (x0, x1, y0, y1, z0, z1)[2 * axis]
                + (x0, x1, y0, y1, z0, z1)[2 * axis + 1]
            )
            / 2
            else "min"
        )
        face_key = (by_face or {}).get((axis, side), key)
        mesh.faces[i] = (points, face_key, uv_for(points))


def chamfered_top(mesh, key, x0, x1, y0, y1, z0, z1, bevel):
    ring = [
        (x0 + bevel, y0),
        (x1 - bevel, y0),
        (x1, y0 + bevel),
        (x1, y1 - bevel),
        (x1 - bevel, y1),
        (x0 + bevel, y1),
        (x0, y1 - bevel),
        (x0, y0 + bevel),
    ]
    bottom = [(x, y, z0) for x, y in ring]
    top = [(x, y, z1) for x, y in ring]
    mesh.face(bottom[::-1], key, uv_for(bottom)[::-1])
    mesh.face(top, key, uv_for(top))
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        mesh.face(
            [bottom[i], bottom[j], top[j], top[i]],
            key,
            uv_for([bottom[i], bottom[j], top[j], top[i]]),
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Both toolbox source facings are required")
    if props.get("Facing") not in ("S", "E"):
        raise ValueError(f"Unexpected toolbox facing: {props.get('Facing')}")
    body = sample(images, source_art, "body")
    drawer = sample(images, source_art, "drawer")
    top = sample(images, source_art, "top")
    pull = sample(images, source_art, "pull")
    wheel = sample(images, source_art, "wheel")
    shadow = body
    m = Mesh()
    # Closed sheet-metal cabinet shell with a shallow rounded top.
    box(
        m,
        -0.30,
        0.30,
        -0.265,
        0.265,
        0.085,
        0.59,
        body,
        {
            (0, "min"): body,
            (0, "max"): body,
            (1, "min"): body,
            (1, "max"): drawer,
            (2, "min"): shadow,
            (2, "max"): body,
        },
    )
    chamfered_top(m, top, -0.315, 0.315, -0.285, 0.285, 0.585, 0.635, 0.025)
    # Four fitted drawer fronts sit over a dark recessed interior; the source
    # shows narrow horizontal pulls rather than large handles.
    for row, z in enumerate((0.19, 0.285, 0.38, 0.475)):
        box(m, -0.258, 0.258, 0.262, 0.279, z, z + 0.088, drawer)
        box(m, -0.225, 0.225, 0.276, 0.282, z + 0.075, z + 0.081, pull)
        for x in (-0.205, 0.205):
            box(m, x - 0.008, x + 0.008, 0.278, 0.286, z + 0.071, z + 0.085, pull)
    # Four short supports and finite rounded caster/wheel bodies meet the floor.
    for x in (-0.235, 0.235):
        for y in (-0.20, 0.20):
            box(m, x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.045, 0.105, body)
            box(m, x - 0.018, x + 0.018, y - 0.017, y + 0.017, 0, 0.019, wheel)
            m.ellipsoid(x, y, 0.040, 0.034, 0.034, 0.040, wheel, sides=10, rings=4)
    # Small lower shadow strip is part of the metal chassis, not a painted floor shadow.
    box(m, -0.285, 0.285, -0.25, 0.25, 0.075, 0.115, shadow)
    dx, dy = (0.125, 0.141) if props["Facing"] == "S" else (-0.125, 0.141)
    m.faces = [
        ([(x * 1.05 + dx, y * 1.05 + dy, z * 1.24) for x, y, z in points], key, uv)
        for points, key, uv in m.faces
    ]
    return (
        orient(m, props),
        "Low closed dark-metal tool cabinet with four narrow drawer pulls, chamfered top and four grounded casters",
    )
