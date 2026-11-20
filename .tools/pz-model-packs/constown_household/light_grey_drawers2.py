"""Four-facing two-drawer light-grey wooden side table."""

from pathlib import Path
import math
import sys
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"))
from model_geometry import Mesh
from havenfall_storage01_furniture.paint import paint_observed_faces

OWNER = "Constown42"
NAMES = {f"pineville_tiles_02_{i}" for i in range(44, 48)}
ROTATIONS = {"E": 0, "S": 90, "W": 180, "N": 270}
CAMERA = (0.6123724357, 0.6123724357, 0.5)
K = 78.383666


def _uv(p):
    x, y, z = p
    return ((64 + 64 * (x - y) - 0.5) / 127, (224 + 32 * (x + y) - K * z - 0.5) / 255)


def _base_boxes():
    x0, x1 = -0.4294, 0.1346
    y0, y1 = -0.4627, 0.4469
    h = 0.8669
    t = 0.038
    boxes = []

    def b(a, c, d, e, f, g, key="wood"):
        boxes.append((a, c, d, e, f, g, key))

    # Outer case: two full-height end panels, a rear board, and supported top/base.
    b(x0, x1, y0, y0 + t, 0, h)
    b(x0, x1, y1 - t, y1, 0, h)
    b(x0, x0 + t, y0 + t, y1 - t, 0, h)
    b(x0 + t - 0.002, x1 - t + 0.002, y0 + t, y1 - t, 0.025, 0.075)
    b(x0, x1, y0, y1, h - 0.045, h)
    # Two fitted drawers sit above and below a real open central cubby.
    drawer_y0, drawer_y1 = y0 + t + 0.038, y1 - t - 0.038
    for z0, z1 in ((0.105, 0.303), (0.589, 0.787)):
        # Closed drawer carcasses are set behind the fascia; their fronts stay flush to the frame.
        b(x0 + t + 0.035, x1 - t + 0.002, drawer_y0, drawer_y1, z0, z1)
        b(x1 - t - 0.004, x1 + 0.002, drawer_y0, drawer_y1, z0, z1)
        # Runners meet both case ends and drawer sides with a positive overlap.
        rz0 = z0 + 0.035
        rz1 = rz0 + 0.022
        b(x0 + t + 0.03, x1 - t - 0.015, y0 + t - 0.002, drawer_y0 + 0.002, rz0, rz1)
        b(x0 + t + 0.03, x1 - t - 0.015, drawer_y1 - 0.002, y1 - t + 0.002, rz0, rz1)
    # Front frame and central cubby shelf edges surround the source-visible opening.
    b(x1 - t, x1, y0 + t, y0 + t + 0.035, 0.075, h - 0.045)
    b(x1 - t, x1, y1 - t - 0.035, y1 - t, 0.075, h - 0.045)
    b(x1 - t, x1, y0 + t + 0.035, y1 - t - 0.035, 0.303, 0.337)
    b(x1 - t, x1, y0 + t + 0.035, y1 - t - 0.035, 0.555, 0.589)
    # The cubby has real interior side walls, floor, ceiling and a recessed back surface.
    b(x0 + t - 0.002, x1 - t + 0.002, y0 + t + 0.004, y0 + t + 0.040, 0.337, 0.555)
    b(x0 + t - 0.002, x1 - t + 0.002, y1 - t - 0.040, y1 - t - 0.004, 0.337, 0.555)
    b(x0 + t - 0.002, x1 - t + 0.002, y0 + t + 0.038, y1 - t - 0.038, 0.337, 0.369)
    b(x0 + t - 0.002, x1 - t + 0.002, y0 + t + 0.038, y1 - t - 0.038, 0.523, 0.555)
    # Fine front edges and base/top lips remain part of the furniture volume.
    b(x0 - 0.012, x1 + 0.012, y0 - 0.012, y1 + 0.012, h - 0.035, h + 0.002)
    b(x0 - 0.008, x1 + 0.006, y0 - 0.008, y1 + 0.008, 0, 0.028)
    return boxes


def _erase_source_knobs(canvas, name):
    centers = {
        "pineville_tiles_02_46": (
            (58.5, 216.5),
            (83.5, 204.5),
            (58.5, 180.5),
            (83.5, 168.5),
        ),
        "pineville_tiles_02_47": (
            (66.5, 218.0),
            (41.5, 206.0),
            (66.5, 182.0),
            (41.5, 170.0),
        ),
    }.get(name, ())
    px = canvas.load()
    for cx, cy in centers:
        for y in range(max(0, int(cy - 3)), min(canvas.height, int(cy + 4))):
            if abs(y - cy) > 2.8:
                continue
            for x in range(max(0, int(cx - 4)), min(canvas.width, int(cx + 5))):
                if ((x - cx) / 3.0) ** 2 + ((y - cy) / 2.8) ** 2 > 1:
                    continue
                samples = []
                for xx in (int(cx) - 6, int(cx) - 5, int(cx) + 5, int(cx) + 6):
                    if 0 <= xx < canvas.width:
                        c = px[xx, y]
                        if c[3] and max(c[:3]) > 90:
                            samples.append(c[:3])
                if samples:
                    px[x, y] = tuple(
                        sorted(c[i] for c in samples)[len(samples) // 2]
                        for i in range(3)
                    ) + (255,)


def _knob_boxes(facing, rotation, dx, dy, source_centers):
    if not source_centers:
        return []
    cx, cy = -0.1474, -0.0079
    angle = math.radians(rotation)
    cs = round(math.cos(angle))
    sn = round(math.sin(angle))
    front_x = 0.1346 + 0.018
    front_y = cy + sn * (front_x - cx) + dy
    front_x = cx + cs * (front_x - cx) + dx
    boxes = []
    ry = 0.0355
    rz = 0.0295
    steps = 10
    for u, v in source_centers:
        if facing == "E":
            x = front_x
            y = x + 1 - u / 64
            z = (224 + 32 * (x + y) - v) / K
            for i in range(steps):
                ya = y - ry + 2 * ry * i / steps
                yb = y - ry + 2 * ry * (i + 1) / steps
                ym = (ya + yb) * 0.5
                half = rz * math.sqrt(max(0, 1 - ((ym - y) / ry) ** 2))
                boxes.append((x - 0.017, x, ya, yb, z - half, z + half, "dark"))
        elif facing == "S":
            y = front_y
            x = y - 1 + u / 64
            z = (224 + 32 * (x + y) - v) / K
            for i in range(steps):
                xa = x - ry + 2 * ry * i / steps
                xb = x - ry + 2 * ry * (i + 1) / steps
                xm = (xa + xb) * 0.5
                half = rz * math.sqrt(max(0, 1 - ((xm - x) / ry) ** 2))
                boxes.append((xa, xb, y - 0.017, y, z - half, z + half, "dark"))
    return boxes


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("drawer family needs all four source canvases")
    prefix = "constown_light_grey_drawers2_"
    photo = prefix + name + "_source"
    body = prefix + "paint"
    dark = prefix + "knob"
    if body not in images:
        vals = []
        for n in NAMES:
            im = source_art[n][1].convert("RGBA")
            vals.extend(
                [p[:3] for p in im.getdata() if p[3] > 200 and 70 < sum(p[:3]) < 690]
            )
        median = (
            tuple(sorted(c[i] for c in vals)[len(vals) // 2] for i in range(3))
            if vals
            else (151, 153, 140)
        )
        images[body] = Image.new("RGBA", (8, 8), median + (255,))
        images[dark] = Image.new("RGBA", (8, 8), (48, 49, 44, 255))
    if photo not in images:
        v, src = source_art[name]
        canvas = Image.new(
            "RGBA", (v[6], v[7]), (*images[body].getpixel((0, 0))[:3], 255)
        )
        canvas.alpha_composite(src.convert("RGBA"), (v[4], v[5]))
        _erase_source_knobs(canvas, name)
        canvas.putalpha(255)
        images[photo] = canvas
    boxes = _base_boxes()
    facing = props.get("Facing")
    rotation = ROTATIONS.get(facing)
    if rotation is None:
        raise ValueError("unexpected Facing " + str(facing))
    cx, cy = (-0.1474, -0.0079)
    rad = math.radians(rotation)
    cs = round(math.cos(rad))
    sn = round(math.sin(rad))
    rotated = []
    for box in boxes:
        a, b, c, d, e, f, key = box
        points = [(x, y, z) for x in (a, b) for y in (c, d) for z in (e, f)]
        points = [
            (cx + cs * (x - cx) - sn * (y - cy), cy + sn * (x - cx) + cs * (y - cy), z)
            for x, y, z in points
        ]
        rotated.append(
            (
                min(p[0] for p in points),
                max(p[0] for p in points),
                min(p[1] for p in points),
                max(p[1] for p in points),
                e,
                f,
                key,
            )
        )
    full = Image.new("RGBA", (values[6], values[7]))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    srcbox = full.getchannel("A").getbbox()
    if srcbox is None:
        raise ValueError("empty source art")
    projected = [
        _project((x, y, z))
        for box in rotated
        for x in (box[0], box[1])
        for y in (box[2], box[3])
        for z in (box[4], box[5])
    ]
    model_top = min(p[1] for p in projected)
    model_center = (min(p[0] for p in projected) + max(p[0] for p in projected)) * 0.5
    source_center = (srcbox[0] + srcbox[2]) * 0.5
    source_top = srcbox[1]
    du = (source_center - model_center) / 64
    ds = (source_top - model_top) / 32
    dx = (du + ds) * 0.5
    dy = (ds - du) * 0.5
    fitted = [
        (a + dx, b + dx, c + dy, d + dy, e, f, key) for a, b, c, d, e, f, key in rotated
    ]
    knob_sources = {
        "pineville_tiles_02_46": (
            (58.5, 216.5),
            (83.5, 204.5),
            (58.5, 180.5),
            (83.5, 168.5),
        ),
        "pineville_tiles_02_47": (
            (66.5, 218.0),
            (41.5, 206.0),
            (66.5, 182.0),
            (41.5, 170.0),
        ),
    }.get(name, ())
    fitted.extend(_knob_boxes(facing, rotation, dx, dy, knob_sources))
    mesh = Mesh()
    for i, (a, b, c, d, e, f, tag) in enumerate(fitted):
        drift = 0.00032 * i
        finish = dark if tag == "knob" else body
        mesh.box(
            a - drift,
            b + drift,
            c - drift,
            d + drift,
            max(0, e - 0.003),
            f + drift,
            finish,
        )
    paint_observed_faces(mesh, name, values, image, images, {body})
    if min(p[2] for ps, _, _ in mesh.faces for p in ps) < -1e-9:
        raise ValueError("drawer cabinet fell below floor")
    desc = "Two closed front drawers with paired round-profile knobs, structural side/back/top/bottom panels, support rails, and an opaque source-sampled finish"
    return mesh, desc
