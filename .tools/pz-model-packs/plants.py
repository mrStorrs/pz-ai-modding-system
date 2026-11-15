"""Bounded, deterministic solid foliage and planters for custom furniture."""

import hashlib, math, random
from model_geometry import Mesh
from furniture_templates import sampled_material


def make(name, props, values, image, solid):
    label = (props.get("GroupName", "") + " " + props.get("CustomName", "")).lower()
    if not any(
        word in label
        for word in (
            "plant",
            "flowerbed",
            "flower chest",
            "garden pot",
            "dragon tree",
            "decorate plant",
            "bamboo",
            "eshf_flower bad",
            "flowers container",
            "wild plant",
            "flowerpot",
        )
    ):
        return None
    if props.get("MoveType") == "WallObject" or any(
        k.startswith("attached") for k in props
    ):
        return None
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    height = max(0.4, min(2.5, (oh - 16 * scale - oy) / (39.191833 * scale) - 0.25))
    alpha_max = image.getchannel("A").getextrema()[1]
    threshold = min(200, alpha_max * 0.5)
    opaque = (
        image.getchannel("A").point(lambda a: 255 if a > threshold else 0).getbbox()
    )
    if opaque is None:
        return None
    crop = image.crop(
        (
            opaque[0],
            opaque[1] + int((opaque[3] - opaque[1]) * 0.7),
            opaque[2],
            opaque[3],
        )
    )
    body = sampled_material(crop, solid)
    rng = random.Random(
        int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "little")
    )
    m = Mesh()
    box = any(
        word in label
        for word in ("planter", "flowerbed", "chest", "container", "eshf_flower bad")
    )
    loose_bamboo = name.startswith("LiuDing_Tiles_coffee_02_") and "bamboo" in label
    if loose_bamboo:
        base = 0
        centers = [(-0.13, 0), (0.13, 0.05), (0, -0.1)]
    elif "wild plant" in label:
        base = 0
        centers = [(0, 0)]
    elif box:
        base = min(0.6, height * 0.55)
        m.box(-0.46, 0.46, -0.42, 0.42, 0, base, body)
        m.box(-0.43, 0.43, -0.39, 0.39, base, base + 0.015, "soil")
        centers = [(-0.27, -0.18), (0.25, -0.15), (-0.22, 0.20), (0.25, 0.20)]
    else:
        base = min(0.42, height * 0.35)
        m.frustum(0, 0, 0, 0.16, 0.23, base, body, 10)
        m.frustum(0, 0, base - 0.01, 0.20, 0.20, 0.02, "soil", 10)
        centers = [(0, 0)]
    if any(
        word in label
        for word in (
            "empty",
            "tainted water",
            "water container",
            "coffin",
            "broken",
            "straw",
        )
    ):
        return m, "planter/container"
    flowering = any(word in label for word in ("flower", "rose"))
    upper = image.crop((0, 0, w, max(1, h // 2)))
    greens = sum(
        a > min(150, alpha_max * 0.5) and g > r * 1.15 and g > b * 1.1 and g > 35
        for r, g, b, a in upper.getdata()
    )
    if greens < 5 and not flowering and "wild plant" not in label:
        return m, "empty planter/container"
    for cx, cy in centers:
        stem = max(0.12, height - base)
        m.segment(
            (cx, cy, base),
            (cx, cy, base + stem * 0.8),
            0.015,
            "green" if loose_bamboo else "wood",
            6,
        )
        leaves = 6 if flowering else 12
        for j in range(leaves):
            angle = j * math.tau / 6 + rng.uniform(-0.2, 0.2)
            z = base + stem * (0.3 + 0.5 * j / (leaves - 1))
            x = cx + math.cos(angle) * 0.19
            y = cy + math.sin(angle) * 0.19
            side = (-math.sin(angle) * 0.065, math.cos(angle) * 0.065)
            tip = (cx + math.cos(angle) * 0.34, cy + math.sin(angle) * 0.34, z + 0.05)
            ps = [
                (cx, cy, z - 0.05),
                (x + side[0], y + side[1], z + 0.06),
                tip,
                (x - side[0], y - side[1], z + 0.06),
            ]
            color = "leaf" if j % 2 else "green"
            m.face(ps, color)
            m.face(ps[::-1], color)
            if flowering:
                color = "pink" if "red" not in label else "red"
                m.ellipsoid(x, y, z + 0.06, 0.055, 0.055, 0.035, color, 6, 2)
    return m, "solid planter and foliage"
