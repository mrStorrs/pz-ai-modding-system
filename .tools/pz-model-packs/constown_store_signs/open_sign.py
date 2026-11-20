"""Source-fitted finite wall lightboxes for Constown's OPEN sign facings."""

from PIL import Image, ImageDraw

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = {"pineville_signs_01_22", "pineville_signs_01_7"}
K = 78.383666
WALL = -0.5
FRONT = -0.405

# Source pixel-edge corners of the light diffuser/lettered front, restored to
# each original 128x256 canvas using the metadata trim offset.
SHAPES = {
    "pineville_signs_01_22": {
        "facing": "S",
        "face_crop": ((0, 3), (30, 18), (30, 38), (0, 23)),
        "case_roi": (30, 0, 37, 39),
    },
    "pineville_signs_01_7": {
        "facing": "E",
        "face_crop": ((6, 19), (35, 3), (35, 23), (6, 39)),
        "case_roi": (0, 0, 7, 39),
    },
}


def _full_canvas(values, image):
    if tuple(image.size) == (128, 256):
        return image.copy()
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _palette(full, values, shape):
    ox, oy = values[4], values[5]
    x0, y0, x1, y1 = shape["case_roi"]
    case_samples = []
    face_samples = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = full.getpixel((x + ox, y + oy))
            if a > 240 and max(r, g, b) < 190:
                case_samples.append((r, g, b))
    face_mask = Image.new("L", full.size)
    ImageDraw.Draw(face_mask).polygon(
        [(x + ox, y + oy) for x, y in shape["face_crop"]], fill=255
    )
    for y in range(full.height):
        for x in range(full.width):
            if not face_mask.getpixel((x, y)):
                continue
            r, g, b, a = full.getpixel((x, y))
            if a > 240 and min(r, g, b) > 150:
                face_samples.append((r, g, b))
    if not case_samples or not face_samples:
        raise ValueError("Missing opaque source samples for sign face/casing")
    case = tuple(
        round(sum(p[i] for p in case_samples) / len(case_samples)) for i in range(3)
    )
    diffuser = tuple(
        round(sum(p[i] for p in face_samples) / len(face_samples)) for i in range(3)
    )
    return diffuser, case


def _install_materials(images, artwork):
    result = {}
    for name in sorted(NAMES):
        values, source = artwork[name]
        shape = SHAPES[name]
        full = _full_canvas(values, source)
        diffuser, case = _palette(full, values, shape)
        prefix = "constown_open_sign_" + name.rsplit("_", 1)[1] + "_"
        matte = Image.new("RGBA", full.size)
        target = matte.load()
        src = full.load()
        for y in range(full.height):
            for x in range(full.width):
                r, g, b, a = src[x, y]
                alpha = a / 255
                target[x, y] = (
                    round(r * alpha + diffuser[0] * (1 - alpha)),
                    round(g * alpha + diffuser[1] * (1 - alpha)),
                    round(b * alpha + diffuser[2] * (1 - alpha)),
                    255,
                )
        textures = {
            "face": matte,
            "case": Image.new("RGBA", (8, 8), case + (255,)),
            "back": Image.new(
                "RGBA", (8, 8), tuple(round(c * 0.74) for c in case) + (255,)
            ),
        }
        materials = {}
        for key, texture in textures.items():
            material = prefix + key
            if material not in images:
                images[material] = texture
            elif images[material].tobytes() != texture.tobytes():
                raise ValueError("Material cache collision: " + material)
            materials[key] = material
        materials["case_rgb"] = case
        materials["diffuser_rgb"] = diffuser
        result[name] = materials
    return result


def _world(facing, px, py, normal):
    if facing == "S":
        y = normal
        x = (px - 64) / 64 + y
    elif facing == "E":
        x = normal
        y = x - (px - 64) / 64
    else:
        raise ValueError("Unexpected OPEN sign facing: " + facing)
    z = (224 + 32 * (x + y) - py) / K
    return (x, y, z)


def _source_uv(px, py):
    return ((px - 0.5) / 127, (py - 0.5) / 255)


def _project_uv(point):
    x, y, z = point
    return _source_uv(64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both approved OPEN sign facings are required")
    shape = SHAPES[name]
    facing = shape["facing"]
    if props.get("Facing") != facing:
        raise ValueError("Source Facing changed for " + name)
    materials = _install_materials(images, source_art)[name]
    ox, oy = values[4], values[5]
    source_corners = tuple((x + ox, y + oy) for x, y in shape["face_crop"])
    front = [_world(facing, *p, FRONT) for p in source_corners]
    back = []
    for point in front:
        if facing == "S":
            back.append((point[0], WALL, point[2]))
        else:
            back.append((WALL, point[1], point[2]))

    mesh = Mesh()
    mesh.face(front, materials["face"], [_source_uv(*p) for p in source_corners])
    mesh.face(back[::-1], materials["back"], [_project_uv(p) for p in back[::-1]])
    for i in range(4):
        j = (i + 1) % 4
        points = (front[j], front[i], back[i], back[j])
        a, b = points[1], points[2]
        c = points[0]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        camera = (0.612372436, 0.612372436, 0.5)
        if sum(normal[k] * camera[k] for k in range(3)) > 0:
            mesh.face(points, materials["face"], [_project_uv(p) for p in points])
        else:
            mesh.face(points, materials["case"], [(0, 0), (1, 0), (1, 1), (0, 1)])

    return mesh, (
        "Finite closed wall-mounted OPEN lightbox with source-mapped cream diffuser "
        "and lettering, source-sampled dark casing, and full rear contact at the "
        "facing wall plane; original lighting properties are preserved"
    )
