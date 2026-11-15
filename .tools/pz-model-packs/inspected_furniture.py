"""Low-poly furniture profiles; generated approximations require visual review."""

import math, re
from model_geometry import Mesh
from furniture_templates import sampled_material
from furniture_templates import make as furniture_template
from authored_models import project_front
from grid_layout import canonical_grid


def bounds(values, image):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    mask = image.getchannel("A").point(lambda a: 255 if a > 180 else 0)
    box = mask.getbbox()
    if box is None:
        return None
    a, b, c, d = box
    bottom = [x for x in range(a, c) if mask.getpixel((x, d - 1))]
    u = (ox + sum(bottom) / len(bottom) - ow / 2) / (32 * scale)
    v = (oy + d - (oh - 16 * scale)) / (16 * scale)
    x1 = (u + v) / 2
    y1 = (v - u) / 2
    x0 = (ox + a - ow / 2) / (32 * scale) + y1
    y0 = x1 - (ox + c - ow / 2) / (32 * scale)
    z = (oh - 16 * scale + 16 * scale * (x0 + y0) - oy - b) / (39.191833 * scale)
    if not (0.1 < x1 - x0 < 2 and 0.1 < y1 - y0 < 2 and 0.1 < z < 3):
        return None
    return x0, x1, y0, y1, z


def make(owner, name, props, values, image, solid):
    label = (props.get("GroupName", "") + " " + props.get("CustomName", "")).lower()
    kind = None
    if re.search(r"\b(chair\d*|bed\d*|couch\d*|sofa\d*|table\d*|desk\d*)\b", label):
        height = 0.85 if "couch" in label else 0.55 if "bed" in label else 0.78
        if "chair" in label:
            height = 0.65 if "stacked hay" in label else 1.0
        data = []
        half = 0.26 if "chair" in label else 0.45
        for x in (-half, half):
            for y in (-half, half):
                for z in (0, height):
                    data.extend((x, z, y, 0, 0, 0, 1, 0))
        replacement = furniture_template(data, name, values, image, props, solid)
        if replacement:
            return (
                project_front(replacement[0], name, values, image, solid),
                replacement[1] + " catalogue profile",
            )
    if any(x in label for x in ("shelve", "bookshelf", "bookcase", "shelving")):
        kind = "shelves"
    elif any(
        x in label
        for x in (
            "locker",
            "safe",
            "fridge",
            "freezer",
            "drawer",
            "tool box",
            "military chest",
            "wooden box",
            "groceries box",
            "command block",
            "military crate",
            "wardrobe",
            "cabinet",
            "vending",
            "stove",
            "oven",
            "counter",
        )
    ):
        kind = "cabinet"
    elif "barrel" in label:
        kind = "barrel"
    elif " bin" in label:
        kind = "bin"
    elif "floor lamp" in label:
        kind = "lamp"
    elif label.strip() == "portable barrier":
        kind = "barrier"
    elif "rack" in label:
        kind = "rack"
    elif "bathtub" in label or props.get("CustomName", "").lower() == "bath":
        kind = "tub"
    elif "toilet" in label:
        kind = "urinal" if props.get("CustomName") == "toilet1" else "toilet"
    elif label.startswith("well "):
        kind = "well"
    elif "umbrella bucket" in label:
        kind = "bucket"
    elif "ladder" in label:
        kind = "ladder"
    else:
        return None
    extent = bounds(values, image)
    if extent is None:
        if kind in ("cabinet", "shelves", "bin"):
            _, _, w, h, ox, oy, ow, oh = values
            scale = 1 if (ow, oh) == (64, 128) else 2
            height = max(
                0.3, min(2.5, (oh - 16 * scale - oy) / (39.191833 * scale) - 0.2)
            )
            extent = (-0.44, 0.44, -0.35, 0.35, height)
        elif kind == "barrier":
            extent = (-0.45, 0.45, -0.3, 0.3, 0.9)
        elif kind == "rack":
            extent = (-0.45, 0.45, -0.3, 0.3, 1.5)
        elif kind in ("tub", "toilet", "urinal", "well", "bucket"):
            extent = (-0.45, 0.45, -0.45, 0.45, 0.6)
        else:
            return None
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    x0, x1, y0, y1, z = extent
    c, s = math.cos(math.radians(-degrees)), math.sin(math.radians(-degrees))
    ps = [
        (x * c - y * s, x * s + y * c)
        for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1))
    ]
    x0, x1 = min(p[0] for p in ps), max(p[0] for p in ps)
    y0, y1 = min(p[1] for p in ps), max(p[1] for p in ps)
    if kind in ("barrier", "rack"):
        # The feet set sprite extents; their diagonal pixels do not describe the frame width.
        x0, x1, y0, y1 = -0.45, 0.45, -0.30, 0.30
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    m = Mesh()
    body = sampled_material(image, solid)
    frame = sampled_material(image, solid, 0.5)
    if kind in ("tub", "toilet", "urinal", "well", "bucket"):
        cx = cy = 0
    if kind in ("cabinet", "bin"):
        m.box(x0, x1, y0, y1, 0, z, body)
        if kind == "bin":
            m.box(
                x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, z - 0.04, z + 0.015, frame
            )
    elif kind == "shelves":
        for height in (0.02, z * 0.36, z * 0.69, z - 0.035):
            m.box(x0, x1, y0, y1, height, height + 0.035, body)
        # Rotate the back and uprights with the actual source Facing.
        for x in (x0, x1 - 0.035):
            for y in (y0, y1 - 0.035):
                m.box(x, x + 0.035, y, y + 0.035, 0, z, frame)
        if (
            "large vhs" in label
            or "old shelves" in label
            or "bookshelf" in label
            or owner == "Erikas_Tiles"
        ):
            m.box(x0, x1, y0, y0 + 0.025, 0, z, body)
            for x in (x0, x1 - 0.025):
                m.box(x, x + 0.025, y0, y1, 0, z, body)
    elif kind == "barrel":
        m.frustum(
            cx, cy, 0, min(x1 - x0, y1 - y0) / 2, min(x1 - x0, y1 - y0) / 2, z, body, 12
        )
    elif kind == "lamp":
        r = min(x1 - x0, y1 - y0) / 2
        m.frustum(cx, cy, 0, r * 0.65, r * 0.65, 0.035, frame, 12)
        m.frustum(cx, cy, 0.03, 0.018, 0.018, z * 0.77, frame, 8)
        m.frustum(cx, cy, z * 0.72, r, r * 0.60, z * 0.28, body, 12)
    elif kind == "barrier":
        for x in (x0, x1 - 0.04):
            m.box(x, x + 0.035, y0, y1, 0, 0.035, frame)
            m.box(x, x + 0.035, cy - 0.017, cy + 0.017, 0, z, frame)
        for height in (0.12, z - 0.04):
            m.box(x0, x1, cy - 0.017, cy + 0.017, height, height + 0.03, body)
        for i in range(1, 8):
            x = x0 + (x1 - x0) * i / 8
            m.box(x, x + 0.02, cy - 0.01, cy + 0.01, 0.12, z - 0.02, body)
    elif kind == "rack":
        for x in (x0, x1 - 0.035):
            m.box(x, x + 0.035, y0, y1, 0, 0.04, frame)
            m.box(x, x + 0.035, cy - 0.017, cy + 0.017, 0, z, frame)
        m.box(x0, x1, cy - 0.017, cy + 0.017, z - 0.035, z, body)
        if "kitchenrack" in label or "wine" in label:
            for h in (0.04, z * 0.25, z * 0.5, z * 0.75, z - 0.035):
                m.box(x0, x1, y0, y1, h, h + 0.03, body)
        if "containers" in label:
            m.box(x0 + 0.06, x1 - 0.06, y0 + 0.04, y1 - 0.04, 0.1, z * 0.28, body)
    elif kind == "tub":
        (gx, gy), cells = canonical_grid(props)
        lo_y, hi_y = min(y for x, y in cells), max(y for x, y in cells)
        m.box(-0.44, 0.44, -0.5, 0.5, 0.07, 0.14, body)
        for x in (-0.47, 0.39):
            m.box(x, x + 0.08, -0.5, 0.5, 0.10, 0.58, body)
        if gy == lo_y:
            m.box(-0.45, 0.45, -0.5, -0.42, 0.1, 0.58, body)
        if gy == hi_y:
            m.box(-0.45, 0.45, 0.42, 0.5, 0.1, 0.58, body)
    elif kind == "toilet":
        m.ellipsoid(0, 0.03, 0.23, 0.17, 0.24, 0.22, body, 12, 4)
        m.torus(0, 0.08, 0.45, 0.235, 0.05, body, 12, 4)
        m.box(-0.24, 0.24, -0.34, -0.19, 0.4, 0.91, body)
        m.box(-0.26, 0.26, -0.35, -0.18, 0.90, 0.94, body)
    elif kind == "urinal":
        m.box(-0.19, 0.19, -0.47, -0.39, 0.48, 1.35, body)
        m.ellipsoid(0, -0.27, 0.56, 0.20, 0.23, 0.16, body, 12, 4)
        m.torus(0, -0.24, 0.65, 0.17, 0.035, body, 12, 4)
        m.segment((0, -0.43, 1.35), (0, -0.43, 1.58), 0.018, frame)
    elif kind == "well":
        for level in range(4):
            m.torus(0, 0, 0.12 + level * 0.15, 0.36, 0.09, body, 12, 4)
        m.frustum(0, 0, 0.1, 0.27, 0.27, 0.02, frame, 12)
        for x in (-0.38, 0.38):
            m.box(x - 0.04, x + 0.04, -0.04, 0.04, 0.55, 1.15, frame)
        m.segment((-0.44, 0, 1.02), (0.44, 0, 1.02), 0.04, frame)
        m.segment((0, 0, 1.02), (0, 0, 0.3), 0.01, frame)
    elif kind == "bucket":
        m.frustum(0, 0, 0, 0.16, 0.19, 0.48, body, 12)
        m.torus(0, 0, 0.48, 0.18, 0.018, frame, 12, 4)
    elif kind == "ladder":
        for x in (x0, x1):
            m.segment((x, y1, 0.02), (x, y0, z), 0.022, frame)
        steps = max(2, min(9, round(z / 0.22)))
        for i in range(1, steps):
            t = i / steps
            y = y1 + (y0 - y1) * t
            m.segment((x0, y, z * t), (x1, y, z * t), 0.017, body)
        if "step" in label or "fold" in label:
            for x in (x0, x1):
                m.segment((x, y0, z), (x, y0 - (y1 - y0), 0.02), 0.022, frame)
    return (
        project_front(m.transformed(degrees), name, values, image, solid),
        kind + " inspected profile",
    )
