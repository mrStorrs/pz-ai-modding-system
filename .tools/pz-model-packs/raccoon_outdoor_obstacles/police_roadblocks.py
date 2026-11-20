"""Source-matched two-board police roadblock sections."""

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
PREFIX = "police_roadblocks_"
NAMES = {f"shisan_rpd7_{i}" for i in range(116, 120)}
K = 78.383666


def _rgb(art, test, default):
    values = []
    for _, im in art.values():
        for r, g, b, a in im.convert("RGBA").getdata():
            if a > 120 and test(r, g, b):
                values.append((r, g, b))
    if not values:
        return default
    return tuple(sorted(q[i] for q in values)[len(values) // 2] for i in range(3))


def _materials(art, images):
    keys = {
        n: PREFIX + n
        for n in ("blue", "blueedge", "reflect", "steel", "yellow", "black")
    }
    if all(k in images for k in keys.values()):
        return keys
    colors = {
        "blue": _rgb(
            art, lambda r, g, b: b > r * 1.25 and b > g * 1.03 and b > 50, (31, 53, 104)
        ),
        "blueedge": _rgb(
            art,
            lambda r, g, b: b > r * 1.18 and b > g * 1.08 and b > 35 and b < 125,
            (20, 36, 72),
        ),
        "reflect": _rgb(
            art,
            lambda r, g, b: r > 150
            and g > 150
            and b > 145
            and max(r, g, b) - min(r, g, b) < 35,
            (178, 185, 190),
        ),
        "steel": _rgb(
            art,
            lambda r, g, b: 35 < r < 110 and abs(r - g) < 24 and abs(g - b) < 28,
            (54, 64, 76),
        ),
        "yellow": _rgb(
            art,
            lambda r, g, b: r > 120 and g > 65 and g < r * 0.9 and b < g * 0.8,
            (225, 170, 22),
        ),
        "black": _rgb(art, lambda r, g, b: r < 40 and g < 45 and b < 55, (19, 24, 34)),
    }
    for n, c in colors.items():
        k = keys[n]
        if k not in images:
            images[k] = Image.new("RGBA", (8, 8), c + (255,))
    return keys


def _box(a, b, c, d, z0, z1, mat):
    m = Mesh()
    m.box(a, b, c, d, z0, z1, mat)
    return m


def _beam(a, b, r, mat):
    m = Mesh()
    m.segment(a, b, r, mat, sides=8)
    return m


def _screen_uv(p, axis, plane):
    x, y, z = p
    if axis == "y":
        y = plane
    else:
        x = plane
    u = (64 + 64 * (x - y)) / 128
    v = (224 + 32 * (x + y) - K * z) / 256
    return (u, v)


def _plank(axis, a, b, z0, z1, face, thickness, solid, print_key, facing):
    if axis == "x":
        m = _box(a, b, face, face + thickness, z0, z1, solid)
        front = (1, face)
        back = (1, face + thickness)
    else:
        m = _box(face - thickness, face, a, b, z0, z1, solid)
        front = (0, face)
        back = (0, face - thickness)
    out = Mesh()
    for points, material, uv in m.faces:
        is_front = all(abs(p[front[0]] - front[1]) < 1e-8 for p in points)
        is_back = all(abs(p[back[0]] - back[1]) < 1e-8 for p in points)
        if is_front or is_back:
            visible = is_back if facing == "S" else is_front
            if visible:
                material = print_key
                plane_axis = "y" if axis == "x" else "x"
                plane = front[1] if is_front else back[1]
                uv = [_screen_uv(p, plane_axis, plane) for p in points]
        out.face(points, material, uv)
    return out


def _source_texture(name, values, image, images):
    key = PREFIX + name + "_sourceprint"
    if key not in images:
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        images[key] = canvas
    return key


def _support(axis, center, face, M):
    m = Mesh()
    if axis == "x":
        # A-frame cross-section runs through the roadblock's depth.
        apex = (center, face + 0.07, 0.53)
        m.add(
            _box(
                center - 0.035,
                center + 0.035,
                face + 0.054,
                face + 0.12,
                0.30,
                1.48,
                M["blueedge"],
            )
        )
        foot_a = (center, face - 0.62, 0.036)
        foot_b = (center, face + 0.70, 0.036)
        m.add(_beam(apex, foot_a, 0.036, M["blueedge"]))
        m.add(_beam(apex, foot_b, 0.036, M["blueedge"]))
        m.add(
            _beam(
                (center, face - 0.62, 0.025),
                (center, face + 0.70, 0.025),
                0.025,
                M["steel"],
            )
        )
        m.add(
            _beam(
                (center, face - 0.04, 0.046),
                (center, face + 0.19, 0.046),
                0.025,
                M["blue"],
            )
        )
        m.add(
            _box(
                center - 0.11,
                center + 0.11,
                face - 0.57,
                face - 0.45,
                0,
                0.05,
                M["yellow"],
            )
        )
    else:
        # E-facing sections use the same A-frame rotated around the floor normal.
        apex = (face - 0.07, center, 0.53)
        m.add(
            _box(
                face - 0.12,
                face - 0.054,
                center - 0.035,
                center + 0.035,
                0.30,
                1.48,
                M["blueedge"],
            )
        )
        foot_a = (face + 0.62, center, 0.036)
        foot_b = (face - 0.70, center, 0.036)
        m.add(_beam(apex, foot_a, 0.036, M["blueedge"]))
        m.add(_beam(apex, foot_b, 0.036, M["blueedge"]))
        m.add(
            _beam(
                (face + 0.62, center, 0.025),
                (face - 0.70, center, 0.025),
                0.025,
                M["steel"],
            )
        )
        m.add(
            _beam(
                (face + 0.04, center, 0.046),
                (face - 0.19, center, 0.046),
                0.025,
                M["blue"],
            )
        )
        m.add(
            _box(
                face + 0.45,
                face + 0.57,
                center - 0.11,
                center + 0.11,
                0,
                0.05,
                M["yellow"],
            )
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    art = source_art or {name: (values, image)}
    M = _materials(art, images)
    facing = props.get("Facing", "S")
    print_key = _source_texture(name, values, image, images)
    mesh = Mesh()
    if facing == "S":
        axis = "x"
        a, b = 0.004, 0.996
        face = 0.90
    elif facing == "E":
        axis = "y"
        a, b = 0.004, 0.996
        face = 0.90
    else:
        raise ValueError(f"Unexpected roadblock facing {facing!r} for {name}")
    # The two source panels remain separate, leaving the real opening between them.
    for z0, z1 in ((0.90, 1.45), (0.42, 0.82)):
        mesh.add(_plank(axis, a, b, z0, z1, face, 0.08, M["blue"], print_key, facing))
    # These two source sections carry the visible stand; the adjoining sections
    # own continuous planks and meet the stand through the shared panel edges.
    if name in ("shisan_rpd7_117", "shisan_rpd7_118"):
        mesh.add(_support(axis, 0.95, face, M))
        # Two shallow rear straps bridge the source sections without crossing the printed face.
        for h in (0.62, 1.18):
            if axis == "x":
                mesh.add(
                    _box(
                        -0.025,
                        0.035,
                        face + 0.041,
                        face + 0.081,
                        h - 0.026,
                        h + 0.026,
                        M["blueedge"],
                    )
                )
            else:
                mesh.add(
                    _box(
                        face - 0.081,
                        face - 0.039,
                        -0.025,
                        0.036,
                        h - 0.026,
                        h + 0.025,
                        M["blueedge"],
                    )
                )

    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds triangle budget: {mesh.triangles()}")
    return (
        mesh,
        "Two stacked source-printed POLICE barrier planks with rear spine, A-frame steel feet and yellow reflective foot hardware",
    )
