"""Source-fitted fingered leaf fans and recessed weathered planter."""

import math

import numpy as np
from PIL import Image

from nearest_pixels import nearest_pixels
from source_fit import K, project, render

# fmt: off
# Hub, offset from the stem along the viewing axis, and the traced shoulders and tip of each blade.
FANS = (
    ((38, 10), -0.05, (
        ((34, 6), (32, 6), (35, 10)),
        ((33, 9), (28, 9), (30, 11)),
        ((32, 13), (30, 16), (35, 13)),
        ((37, 12), (36, 15), (37, 13)),
        ((38, 13), (41, 18), (39, 12)),
        ((40, 12), (45, 12), (39, 6)),
    )),
    ((45, 10), 0.04, (
        ((46, 6), (44, 2), (43, 7)),
        ((48, 7), (48, 6), (47, 5)),
        ((52, 9), (54, 5), (50, 5)),
        ((52, 12), (58, 12), (54, 9)),
        ((50, 14), (52, 14), (50, 11)),
        ((44, 15), (49, 14), (48, 12)),
    )),
    ((37, 23), -0.065, (
        ((26, 18), (17, 17), (28, 22)),
        ((28, 23), (19, 27), (27, 27)),
        ((30, 27), (24, 31), (31, 27)),
        ((30, 28), (31, 34), (34, 29)),
        ((35, 27), (38, 32), (38, 29)),
        ((38, 26), (41, 27), (41, 19)),
    )),
    ((52, 26), 0.08, (
        ((54, 24), (55, 18), (48, 24)),
        ((61, 24), (67, 22), (57, 22)),
        ((60, 25), (67, 23), (61, 24)),
        ((61, 30), (71, 32), (62, 26)),
        ((56, 28), (61, 30), (58, 28)),
        ((55, 32), (62, 39), (58, 32)),
        ((46, 30), (53, 33), (54, 30)),
    )),
    ((36, 37), -0.11, (
        ((33, 30), (24, 31), (28, 34)),
        ((25, 37), (19, 40), (28, 40)),
        ((31, 39), (29, 40), (31, 41)),
        ((30, 42), (24, 50), (32, 46)),
        ((34, 43), (36, 49), (38, 43)),
        ((36, 41), (41, 44), (41, 32)),
    )),
    ((53, 37), -0.1, (
        ((50, 33), (44, 31), (51, 37)),
        ((53, 32), (50, 26), (51, 33)),
        ((58, 34), (59, 33), (57, 34)),
        ((58, 40), (59, 40), (57, 37)),
        ((53, 41), (56, 46), (57, 41)),
        ((51, 40), (49, 45), (53, 43)),
    )),
    ((36, 56), 0.107, (
        ((25, 51), (21, 51), (27, 58)),
        ((29, 52), (24, 50), (29, 53)),
        ((33, 52), (30, 50), (31, 52)),
        ((32, 49), (27, 46), (27, 50)),
        ((36, 50), (34, 47), (34, 52)),
        ((41, 52), (38, 45), (37, 50)),
        ((37, 56), (41, 53), (39, 54)),
    )),
    ((60, 53), -0.108, (
        ((57, 47), (54, 46), (55, 48)),
        ((65, 50), (66, 41), (61, 46)),
        ((68, 55), (75, 49), (67, 49)),
        ((72, 60), (80, 64), (72, 55)),
        ((64, 62), (75, 68), (70, 61)),
        ((48, 54), (61, 66), (62, 59)),
    )),
    ((22, 73), 0.135, (
        ((17, 66), (6, 63), (13, 70)),
        ((11, 70), (-1, 74), (11, 77)),
        ((12, 77), (6, 86), (16, 81)),
        ((20, 80), (20, 86), (23, 81)),
        ((23, 77), (30, 86), (31, 75)),
        ((26, 74), (31, 69), (23, 68)),
    )),
    ((34, 67), -0.14, (
        ((29, 60), (26, 58), (22, 67)),
        ((32, 63), (30, 61), (31, 63)),
        ((37, 58), (33, 55), (31, 61)),
        ((35, 63), (35, 60), (34, 64)),
        ((41, 62), (41, 55), (35, 62)),
        ((35, 70), (40, 74), (37, 67)),
        ((28, 73), (38, 82), (37, 75)),
    )),
    ((62, 77), 0.12, (
        ((58, 71), (48, 67), (52, 76)),
        ((62, 72), (61, 69), (61, 72)),
        ((68, 72), (71, 67), (65, 70)),
        ((72, 78), (79, 78), (71, 74)),
        ((70, 80), (79, 79), (71, 78)),
        ((71, 86), (79, 91), (74, 82)),
        ((68, 89), (73, 96), (70, 87)),
        ((58, 82), (63, 87), (63, 82)),
    )),
    ((52, 86), -0.13, (
        ((49, 82), (44, 76), (44, 86)),
        ((55, 77), (46, 70), (47, 81)),
        ((57, 85), (60, 76), (54, 79)),
        ((53, 90), (55, 93), (56, 90)),
        ((46, 89), (48, 96), (53, 92)),
    )),
    ((27, 98), 0.12, (
        ((21, 88), (11, 85), (18, 93)),
        ((30, 92), (28, 86), (24, 92)),
        ((34, 98), (34, 87), (30, 92)),
        ((25, 103), (27, 107), (29, 101)),
        ((15, 102), (11, 111), (20, 106)),
        ((13, 95), (4, 102), (15, 101)),
        ((19, 94), (13, 95), (20, 97)),
    )),
    ((42, 97), -0.14, (
        ((40, 87), (34, 80), (35, 97)),
        ((46, 89), (45, 84), (41, 88)),
        ((46, 92), (48, 87), (45, 91)),
        ((46, 104), (52, 100), (49, 96)),
        ((39, 106), (44, 119), (45, 106)),
        ((31, 99), (30, 112), (36, 105)),
    )),
    ((61, 103), 0.08, (
        ((59, 99), (54, 100), (57, 104)),
        ((63, 100), (64, 93), (60, 96)),
        ((67, 103), (72, 98), (65, 98)),
        ((69, 106), (70, 106), (67, 104)),
        ((65, 109), (76, 116), (71, 107)),
        ((60, 112), (64, 118), (64, 111)),
        ((55, 105), (55, 110), (56, 109)),
    )),
)
# fmt: on


def texture_field(materials, name, rgba, mask):
    ys, xs = np.where(mask)
    left, top, right, bottom = xs.min(), ys.min(), xs.max(), ys.max()
    w, h = right - left + 1, bottom - top + 1
    nearest = np.asarray(nearest_pixels(list(zip(xs - left, ys - top)), w, h)).reshape(
        h, w, 2
    )
    rgb = rgba[nearest[:, :, 1] + top, nearest[:, :, 0] + left, :3]
    materials[name] = Image.fromarray(np.clip(rgb * 1.11, 0, 255).astype("uint8"))

    def uv(u, v):
        return (
            np.clip((u - left - 0.5) / max(1, w - 1), 0, 1),
            np.clip((v - top - 0.5) / max(1, h - 1), 0, 1),
        )

    return uv


def finish_pot(mesh, root, values, image, materials):
    x, y, soil, *_ = root
    rgba = np.asarray(image).astype(int)
    ox, oy = values[4:6]
    top = max(p[2] for pts, _, _ in mesh.faces for p in pts)
    for i, (points, _, uv) in enumerate(mesh.faces):
        # Give the oval mouth its source depth. The straight foot stays narrower.
        enlarged = []
        for a, b, z in points:
            delta = (a - x + b - y) * 0.19 * (0.5 + 0.5 * z / top)
            enlarged.append((a + delta, b + delta, z))
        zs = [p[2] for p in enlarged]
        surface = (
            "soil"
            if max(zs) - min(zs) < 1e-7 and abs(zs[0] - soil) < 1e-7
            else (
                "rim"
                if min(zs) > top - 0.031
                else "inside"
                if min(zs) >= soil - 0.001 and max(zs) > top - 0.009
                else "wall"
            )
        )
        mesh.faces[i] = enlarged, surface, uv
    groups = ("wall", "rim", "inside", "soil")
    _, owners = render(mesh, values, labels=groups.index)
    owners = owners[oy : oy + image.height, ox : ox + image.width]
    brown = (rgba[:, :, 3] > 195) & (rgba[:, :, 0] > rgba[:, :, 1] * 1.12)
    # Rectify the visible clay into level rings before wrapping the unseen half.
    turns = np.linspace(0, 2 * np.pi, 129)
    cols = np.rint(43 + 13 * np.cos(turns + np.pi / 3)).astype(int)
    rim_y = np.rint(120 + 14 * np.sqrt(1 - ((cols - 43) / 19) ** 2)).astype(int)
    rim_y += np.array(
        [rgba[y - 2 : y + 3, col, 0].argmax() - 2 for y, col in zip(rim_y, cols)]
    )
    foot_y = np.rint(158 - 5 * ((cols - 43) / 13) ** 2).astype(int)
    levels = np.linspace(0, top, 48)
    rows = np.stack(
        [
            np.interp(
                levels,
                [0, top - 0.079, top - 0.030, top],
                [foot, lip + 6, lip + 2, lip],
            )
            for lip, foot in zip(rim_y, foot_y)
        ],
        axis=1,
    )
    wall = rgba[np.rint(rows).astype(int), cols, :3]
    materials["strange_pot_wall"] = Image.fromarray(
        np.clip(1.11 * wall, 0, 255).astype("uint8")
    )
    rim = rgba[rim_y[None, :] - np.arange(4)[:, None], cols, :3]
    materials["strange_pot_rim"] = Image.fromarray(
        np.clip(1.11 * rim, 0, 255).astype("uint8")
    )
    for index, group in enumerate(groups):
        material = "strange_pot_" + group
        if group in ("inside", "soil"):
            uv_for = texture_field(materials, material, rgba, brown & (owners == index))
        for i, (points, kind, _) in enumerate(mesh.faces):
            if kind != group:
                continue
            material = "strange_pot_" + group
            if group in ("wall", "rim"):
                rolled_top = group == "rim" and min(p[2] for p in points) > top - 0.006
                if not rolled_top:
                    material = "strange_pot_wall"
                coords = []
                for a, b, z in points:
                    dx, dy = a - x, b - y
                    stretch = 1 + 0.38 * (0.5 + 0.5 * z / top)
                    offset = (dx + dy) * (1 - 1 / stretch) / 2
                    dx -= offset
                    dy -= offset
                    angle = (
                        (math.atan2(dy, dx) - np.pi / 12) / (2 * np.pi) + 1.000000001
                    ) % 1
                    height = (
                        np.clip((1 - math.hypot(dx, dy) / root[3]) / 0.15, 0, 1)
                        if rolled_top
                        else z / top
                    )
                    coords.append((angle, height))
                angles = [q[0] for q in coords]
                if max(angles) - min(angles) > 0.5:
                    coords = [(1 if u < 1e-6 else u, v) for u, v in coords]
            else:
                center = np.mean(points, axis=0)
                flip = group == "inside" and center[0] - x + center[1] - y > 0
                coords = []
                for a, b, z in points:
                    if flip:
                        a, b = x - (b - y), y - (a - x)
                    u, v = project((a, b, z))
                    coords.append(uv_for(u - ox, v - oy))
            mesh.faces[i] = points, material, coords


def finish_plant(mesh, root, values, image, materials):
    finish_pot(mesh, root, values, image, materials)
    rgba = np.asarray(image).astype(int)
    green = (
        (rgba[:, :, 3] > 150)
        & (rgba[:, :, 1] > rgba[:, :, 0] * 1.13)
        & (rgba[:, :, 1] > rgba[:, :, 2] * 1.16)
    )
    uv = texture_field(materials, "strange_leaf", rgba, green)
    ys, xs = np.where(green)
    materials["strange_leaf"].putalpha(
        Image.fromarray(
            green[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1].astype("uint8")
            * 255
        )
    )
    materials["strange_stem"] = image.crop((42, 32, 44, 72)).convert("RGB")
    x, y, soil, *_ = root
    middle = (x + y) / 2
    ox, oy = values[4:6]

    def point(u, v, depth):
        dx = (u + ox - 64) / 128
        return np.array((depth + dx, depth - dx, (224 + 64 * depth - v - oy) / K))

    mesh.segment((x, y, soil - 0.009), point(43, 3, middle), 0.011, "strange_stem", 6)
    for fan, ((u, v), offset, blades) in enumerate(FANS):
        depth = middle + offset
        hub = point(u, v, depth)
        mesh.segment(
            point(43, v + min(11, abs(43 - u) * 0.53 + 4), middle),
            hub,
            0.006,
            "strange_stem",
            4,
        )
        spread = 1 / (65 + 16 * math.cos(fan * 2.4))
        slope = 0.007 * math.sin(fan * 2.4)
        for left, tip, right in blades:
            outline = np.asarray([(u, v), left, tip, right], float) + 0.5
            mid = outline.mean(axis=0)
            for j in (1, 2, 3):
                delta = outline[j] - mid
                outline[j] += 0.45 * delta / max(0.01, np.linalg.norm(delta))
            outline[0] = (u, v)
            mid = outline.mean(axis=0)

            def on_blade(s, t, raise_by=0):
                return point(
                    s, t, depth + (t - v) * spread + (s - u) * slope + raise_by
                )

            points = [on_blade(*p) for p in outline]
            ridge = on_blade(*mid, 0.014)
            tex = [uv(*p) for p in outline]
            if np.dot(np.cross(points[1] - hub, points[2] - hub), ridge - hub) < 0:
                points.reverse()
                tex.reverse()
            for i in range(4):
                j = (i + 1) % 4
                mesh.face(
                    (points[i], points[j], ridge),
                    "strange_leaf",
                    (tex[i], tex[j], uv(*mid)),
                )
            mesh.face(points[::-1], "strange_leaf", tex[::-1])
    return (
        mesh,
        "Weathered oval planter with a recessed soil bed and raised, source-painted palmate leaf fans",
    )
