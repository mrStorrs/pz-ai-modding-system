"""Source-shaped Estate 39 spa trolley with finite tabletop cosmetics."""

import math
from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {f"robin_furniture04_{i}" for i in range(36, 40)}
K = 78.383666


def sample_patch(source_art, sprite, box, key, images, brightness=1.0):
    if key in images:
        return key
    im = source_art[sprite][1].crop(box).convert("RGBA")
    opaque = [p[:3] for p in im.getdata() if p[3] >= 128]
    if not opaque:
        opaque = [
            tuple(
                (p[i] * p[3] + (36, 42, 49)[i] * (255 - p[3])) // 255 for i in range(3)
            )
            for p in im.getdata()
            if p[3] > 0
        ]
    if not opaque:
        opaque = [(180, 155, 112)]
    rgb = tuple(sorted(p[i] for p in opaque)[len(opaque) // 2] for i in range(3))
    rgb = tuple(max(0, min(255, round(c * brightness))) for c in rgb)
    tile = Image.new("RGBA", im.size)
    tile.putdata([
        tuple(max(0,min(255,round(c*brightness))) for c in p[:3])+(255,)
        if p[3]>=128 and max(abs(round(p[k]*brightness)-rgb[k]) for k in range(3))<42
        else rgb+(255,) for p in im.getdata()
    ])
    images[key] = tile
    return key


def closed_box(mesh, x0, x1, y0, y1, z0, z1, material):
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def round_solid(mesh, x, y, z, profile, material, sides=12, cap_top=True):
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z + h,
            )
            for i in range(sides)
        ]
        for r, h in profile
    ]
    mesh.face(rings[0][::-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    if cap_top:
        mesh.face(rings[-1], material)


def cylinder(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def pixel_xy(u, v, z):
    total = (v - 224 + K * z) / 32
    diff = (u - 64) / 64
    return (total + diff) / 2, (total - diff) / 2


def table(mesh, name, source_art, images):
    # The source floor diamond is measured from the four contact corners.
    centers = {
        36: (54, 220),
        37: (72, 220),
        38: (72, 229),
        39: (54, 229),
    }
    idx = int(name.rsplit("_", 1)[1])
    cu, cv = centers[idx]
    offset = 4.5 if idx in (36,38) else -4.5
    x0, y0 = pixel_xy(cu - 48, cv - 1.5 + offset, 0)
    x1, y1 = pixel_xy(cu + 48, cv - 1.5 - offset, 0)
    xmin, xmax = sorted((x0, x1))
    ymin, ymax = sorted((y0, y1))
    palette = "robin_furniture04_36"
    wood = sample_patch(
        source_art, palette, (0, 80, 8, 100), "spa_trolley_wood", images, 1.15
    )
    cream = sample_patch(
        source_art, palette, (20, 48, 31, 56), "spa_trolley_apron", images, 0.96
    )
    stone = sample_patch(
        source_art, palette, (34, 18, 43, 27), "spa_trolley_stone", images, 1.15
    )
    # Four independently closed legs leave the lower storage bay open.
    inset = 0.018
    leg = 0.032
    for x in (xmin + inset, xmax - inset - leg):
        for y in (ymin + inset, ymax - inset - leg):
            closed_box(mesh, x, x + leg, y, y + leg, 0, 0.825, wood)
    # A single continuous square stretcher frame supports the feet and legs.
    rail = 0.028
    z0, z1 = 0.075, 0.108
    for y in (ymin + inset + (leg - rail) / 2, ymax - inset - leg + (leg - rail) / 2):
        closed_box(
            mesh,
            xmin + inset + leg / 2,
            xmax - inset - leg / 2,
            y,
            y + rail,
            z0,
            z1,
            wood,
        )
    for x in (xmin + inset + (leg - rail) / 2, xmax - inset - leg + (leg - rail) / 2):
        closed_box(
            mesh,
            x,
            x + rail,
            ymin + inset + leg / 2,
            ymax - inset - leg / 2,
            z0,
            z1,
            wood,
        )
    # Solid apron band and its pale inset are visible on all four sides.
    apron_bottom, apron_top = 0.605, 0.795
    for y in (ymin + 0.012, ymax - 0.032):
        closed_box(
            mesh,
            xmin + 0.012,
            xmax - 0.012,
            y,
            y + 0.020,
            apron_bottom,
            apron_top,
            wood,
        )
        panel_y = (y - 0.009, y + 0.003) if y < ymin + 0.1 else (y + 0.017, y + 0.029)
        closed_box(
            mesh,
            xmin + 0.045,
            xmax - 0.045,
            *panel_y,
            apron_bottom + 0.035,
            apron_top - 0.035,
            cream,
        )
    for x in (xmin + 0.012, xmax - 0.032):
        closed_box(
            mesh,
            x,
            x + 0.020,
            ymin + 0.025,
            ymax - 0.025,
            apron_bottom,
            apron_top,
            wood,
        )
        panel_x = (x - 0.009, x + 0.003) if x < xmin + 0.1 else (x + 0.017, x + 0.029)
        closed_box(
            mesh,
            *panel_x,
            ymin + 0.060,
            ymax - 0.060,
            apron_bottom + 0.035,
            apron_top - 0.035,
            cream,
        )
    # Inset pale slab and narrow raised timber perimeter; no lower shelf board.
    edge = 0.026
    for y in (ymin-.004,ymax-edge):
        closed_box(mesh,xmin-.004,xmax+.004,y,y+edge+.004,.795,.825,wood)
    for x in (xmin-.004,xmax-edge):
        closed_box(mesh,x,x+edge+.004,ymin+edge,ymax-edge,.795,.825,wood)
    glass="spa_trolley_glass"
    if glass not in images:
        pane=source_art[palette][1].crop((34,17,46,28))
        pixels=[(*p[:3],p[3]) if 150<=p[3]<=170 and 150<=p[0]<190
                else (163,170,174,161) for p in pane.getdata()]
        pane.putdata(pixels)
        images[glass]=pane
    closed_box(mesh,xmin+.019,xmax-.019,ymin+.019,ymax-.019,.824,.855,glass)
    for y in (ymin + 0.014, ymax - 0.037):
        closed_box(mesh, xmin + 0.014, xmax - 0.014, y, y + 0.021, 0.847, 0.899, stone)
    for x in (xmin + 0.014, xmax - 0.037):
        closed_box(mesh, x, x + 0.022, ymin + 0.033, ymax - 0.033, 0.847, 0.898, stone)
    return xmin, xmax, ymin, ymax, (cu, cv)


def bottle(mesh, center, base_z, material, cap, scale=1.0):
    x, y = center
    p = [
        (0.040, 0),
        (0.050, 0.018),
        (0.050, 0.145),
        (0.040, 0.185),
        (0.022, 0.198),
        (0.020, 0.235),
        (0.018, 0.245),
    ]
    round_solid(mesh, x, y, base_z, [(r * scale, h * scale) for r, h in p], material)
    round_solid(
        mesh,
        x,
        y,
        base_z + 0.238 * scale,
        [(0.017 * scale, 0), (0.018 * scale, 0.032 * scale)],
        cap,
        8,
    )


def bowl(mesh, center, z, porcelain, pink):
    x, y = center
    sides = 16
    # Continuous shell turns over the lip, descends to a real cavity floor, and
    # closes underneath; the pink disk is inside the rim rather than a decal.
    ringspec = [
        (0.012, 0),
        (0.080, 0.008),
        (0.103, 0.042),
        (0.108, 0.072),
        (0.096, 0.070),
        (0.081, 0.040),
        (0.075, 0.017),
        (0.075, 0.012),
    ]
    rings = [
        [
            (
                x + r * 1.18 * math.cos(i * math.tau / sides),
                y + r * 1.18 * math.sin(i * math.tau / sides),
                z + h,
            )
            for i in range(sides)
        ]
        for r, h in ringspec
    ]
    mesh.face(rings[0][::-1], porcelain)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        material = porcelain if k < 4 else pink
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], material)
    mesh.face(rings[-1], pink)


def accessories(mesh, name, source_art, images, bounds):
    idx = int(name.rsplit("_", 1)[1])
    # The mirrored sprites swap the two ends of the spa set. These center
    # coordinates are measured from each complete 128x256 source canvas.
    placements = {
        36: {
            "diffuser": (26, 164),
            "bowl": (59, 153),
            "jar": (48, 169),
            "tools": ((53, 178), (62, 178)),
        },
        37: {
            "diffuser": (99, 164),
            "bowl": (66, 153),
            "jar": (77, 169),
            "tools": ((72, 178), (63, 178)),
        },
        38: {
            "diffuser": (44, 173),
            "bowl": (77, 162),
            "jar": (66, 178),
            "tools": ((71, 187), (80, 187)),
        },
        39: {
            "diffuser": (81, 173),
            "bowl": (48, 162),
            "jar": (59, 178),
            "tools": ((54, 187), (45, 187)),
        },
    }[idx]
    palette = "robin_furniture04_36"
    gold = sample_patch(
        source_art, palette, (16, 35, 26, 44), "spa_cosmetic_gold", images, 1.08
    )
    glass = sample_patch(
        source_art, palette, (44, 28, 52, 36), "spa_cosmetic_cream", images, 1.08
    )
    cap = sample_patch(
        source_art, palette, (75, 16, 78, 20), "spa_cosmetic_cap", images, 1.08
    )
    pink = sample_patch(
        source_art, palette, (50, 15, 59, 24), "spa_bowl_pink", images, 1.0
    )
    tan = sample_patch(
        source_art, palette, (29, 29, 38, 36), "spa_brush_tan", images, 1.12
    )
    dark = sample_patch(
        source_art, palette, (38, 38, 45, 44), "spa_tool_dark", images, 0.30
    )
    cream = sample_patch(
        source_art, palette, (17, 48, 23, 56), "spa_tool_handle", images, 1.05
    )
    top_z = 0.855
    x0, x1, y0, y1, _ = bounds

    def tabletop(u, v):
        x, y = pixel_xy(u, v, top_z)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        return (
            max(x0 + 0.116, min(x1 - 0.116, cx + (x - cx) * 0.73)),
            max(y0 + 0.116, min(y1 - 0.116, cy + (y - cy) * 0.73)),
        )

    bx, by = tabletop(*placements["diffuser"])
    round_solid(
        mesh,
        bx,
        by,
        top_z,
        [
            (0.030, 0),
            (0.061, 0.025),
            (0.064, 0.095),
            (0.048, 0.155),
            (0.024, 0.178),
            (0.020, 0.215),
        ],
        gold,
    )
    round_solid(mesh, bx, by, top_z + 0.203, [(0.018, 0), (0.020, 0.035)], cap, 8)
    for n in range(8):
        angle = n * math.tau / 8
        x, y = 0.055 * math.cos(angle), 0.055 * math.sin(angle)
        cylinder(
            mesh,
            (bx + x, by + y, top_z + 0.022),
            (bx + x * 0.84, by + y * 0.84, top_z + 0.148),
            0.005,
            cream,
            5,
        )
    # Five real reed stems meet the diffuser neck and vary in height as observed.
    for j, (dx, dy, h) in enumerate(
        (
            (-0.180, -0.055, 0.31),
            (-0.090, 0.045, 0.35),
            (0, -0.010, 0.38),
            (0.090, 0.060, 0.34),
            (0.180, -0.055, 0.30),
        )
    ):
        cylinder(
            mesh,
            (bx, by, top_z + 0.228),
            (bx + dx * 1.12, by + dy, top_z + h + 0.145),
            0.0055,
            gold,
            6,
        )
    u, v = placements["bowl"]
    bowl(mesh, tabletop(u, v), top_z, glass, pink)
    bottle_centers = {
        36: ((.0513, .0589), (.0433, -.1011)),
        37: ((.0513, .0669), (-.1168, .0669)),
        38: ((.3325, .0589), (.3245, -.1011)),
        39: ((.0513, .3481), (-.1168, .3481)),
    }
    for j, center in enumerate(bottle_centers[idx]):
        bottle(mesh, center, top_z, glass, cap, 1.0 if j == 0 else 0.89)
    u, v = placements["jar"]
    x, y = tabletop(u, v)
    round_solid(mesh,x,y,top_z,[(.076,0),(.086,.013),(.086,.071)],cream,16)
    round_solid(mesh,x,y,top_z+.071,[(.089,0),(.092,.022),(.084,.033)],tan,16)
    for u, v in placements["tools"]:
        x, y = tabletop(u, v)
        round_solid(
            mesh, x, y, top_z, [(0.010, 0), (0.013, 0.018), (0.010, 0.048)], cream, 8
        )
        round_solid(mesh, x, y, top_z + 0.043, [(0.014, 0), (0.014, 0.072), (.005, .108)], dark, 8)



def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") not in {"E", "S", "W", "N"}:
        raise ValueError("Unexpected spa trolley facing")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Unexpected spa trolley source canvas or trim")
    if source_art is None or name not in source_art:
        raise ValueError("Original source art is required for measured finishes")
    mesh = Mesh()
    bounds = table(mesh, name, source_art, images)
    accessories(mesh, name, source_art, images, bounds)
    return mesh, (
        "Rectangular bronze-frame spa service trolley with four grounded legs, "
        "lower perimeter stretchers, pale inset top and apron, five-reed diffuser, "
        "two capped cosmetic bottles, open pink bowl, lidded round jar and two tools"
    )
