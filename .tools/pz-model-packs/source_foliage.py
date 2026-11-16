"""Bounded three-dimensional foliage clusters using the source's actual leaf cutouts."""

import hashlib
import math
import random
from collections import deque
from PIL import Image, ImageFilter
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon


def subtract_container(values, image, reference):
    base_values, base_image = reference
    canvas = Image.new("RGBA", tuple(values[-2:]))
    canvas.alpha_composite(base_image, (base_values[4], base_values[5]))
    cutout = image.copy()
    for y in range(image.height):
        for x in range(image.width):
            color = image.getpixel((x, y))
            base = canvas.getpixel((x + values[4], y + values[5]))
            if color[3] <= 100 or max(abs(a - b) for a, b in zip(color, base)) <= 15:
                cutout.putpixel((x, y), (0, 0, 0, 0))
    return cutout


def leaf_patches(mask, occupied, limit=96, spacing=8):
    w, h = mask.size
    inside = set(occupied)
    distance = {}
    queue = deque()
    for x, y in occupied:
        if any(
            (x + dx, y + dy) not in inside
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        ):
            distance[(x, y)] = 1
            queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = x + dx, y + dy
            if p in inside and p not in distance:
                distance[p] = distance[(x, y)] + 1
                queue.append(p)
    # Thin stems must not split a broad leaf into dozens of unrelated fragments.
    interior = {p for p in occupied if distance[p] >= 2}
    components = []
    while interior:
        seed = min(interior)
        interior.remove(seed)
        component = [seed]
        queue = deque([seed])
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = x + dx, y + dy
                if p in interior:
                    interior.remove(p)
                    component.append(p)
                    queue.append(p)
        if len(component) >= 3:
            components.append(component)
    components.sort(key=lambda pts: (-len(pts), min(pts)))
    seeds = []
    for component in components:
        if len(seeds) == limit:
            break
        if len(component) < 180:
            cx = sum(x for x, y in component) / len(component)
            cy = sum(y for x, y in component) / len(component)
            if all(
                (cx - sum(x for x, y in g) / len(g)) ** 2
                + (cy - sum(y for x, y in g) / len(g)) ** 2
                >= spacing**2
                for g in seeds
            ):
                seeds.append(component)
        else:
            centers = []
            for x, y in sorted(component, key=lambda p: (-distance[p], p)):
                if all((x - a) ** 2 + (y - b) ** 2 >= spacing**2 for a, b in centers):
                    centers.append((x, y))
                if len(seeds) + len(centers) == limit:
                    break
            seeds.extend([[p] for p in centers])
    for x, y in occupied:
        if len(seeds) == limit:
            break
        if all(
            min((x - a) ** 2 + (y - b) ** 2 for a, b in group) >= spacing**2
            for group in seeds
        ):
            seeds.append([(x, y)])
    labels = [-1] * (w * h)
    queue = deque()
    for i, group in enumerate(seeds):
        for x, y in group:
            labels[y * w + x] = i
            queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < w and 0 <= b < h and labels[b * w + a] < 0:
                labels[b * w + a] = labels[y * w + x]
                queue.append((a, b))
    groups = [[] for seed in seeds]
    for x, y in occupied:
        groups[labels[y * w + x]].extend(
            ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
        )
    result = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    for points in groups:
        points = sorted(set(points))
        lower = []
        upper = []
        for p in points:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
                lower.pop()
            lower.append(p)
        for p in reversed(points):
            while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
                upper.pop()
            upper.append(p)
        hull = lower[:-1] + upper[:-1]
        if len(hull) > 8:
            hull = [hull[i * len(hull) // 8] for i in range(8)]
        if len(hull) >= 3:
            result.append(hull)
    return result


def make(
    name,
    values,
    image,
    images,
    base_z,
    roots=((0, 0),),
    stem="green",
    dry=False,
    flowers=True,
    white_flowers=True,
    spacing=8,
    depth_center=0,
    trailing=False,
    plant_axis=None,
    plant_plane=0,
    depth_spread=0.12,
    pre_masked=False,
    min_leaf_z=None,
    axis_spread=0.06,
    root_specs=(),
    dark_centers=False,
    warm_regions=(),
    stem_radius=0.007,
):
    """root_specs contain (x, y, soil_z, crown_z, crown_width) for each pot."""
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    texture = name + "_foliage"
    mask = Image.new("RGBA", image.size)
    foreground_depth = max(((s[0] + s[1]) / 2 for s in root_specs), default=0)
    occupied = []
    for y in range(h):
        z = (oh - 16 * scale - oy - y) / (39.191833 * scale)
        for x in range(w):
            r, g, b, a = image.getpixel((x, y))
            # Foreground plants can fall below the source's nominal ground line.
            sample_z = z
            if root_specs:
                sample_z += 0.8164966 * foreground_depth
            elif pre_masked and plant_axis is not None:
                screen = (ox + x - ow / 2) / (32 * scale)
                sample_z += 0.4082483 * (
                    (screen if plant_axis == "y" else -screen) + 2 * plant_plane
                )
            green = (g > r * 1.08 and g > b * 1.12 and g > 35) or (
                g > r * 0.98 and g - b > 28 and g > 70
            )
            colorful = (
                b > g * 1.12
                and b > 75
                or r > g * 1.5
                and r > b * 1.15
                or r > 165
                and g > 85
                and b < g * 0.7
            )
            pale = min(r, g, b) > 135 and max(r, g, b) - min(r, g, b) < 35
            if (
                a > 100
                and sample_z > -0.02
                and (
                    pre_masked
                    or r > g * 0.98
                    and g > b * 1.15
                    and any(
                        x0 <= ox + x < x1 and y0 <= oy + y < y1
                        for x0, y0, x1, y1 in warm_regions
                    )
                    or green
                    or flowers
                    and sample_z > base_z + 0.08
                    and (colorful or pale and white_flowers)
                    or dry
                    and sample_z > base_z + 0.08
                )
            ):
                mask.putpixel((x, y), (r, g, b, a))
                occupied.append((x, y))
    if dark_centers and occupied:
        grown = mask.getchannel("A").filter(ImageFilter.MaxFilter(11))
        for y in range(h):
            z = (oh - 16 * scale - oy - y) / (
                39.191833 * scale
            ) + 0.8164966 * foreground_depth
            if z <= base_z + 0.08:
                continue
            for x in range(w):
                color = image.getpixel((x, y))
                if grown.getpixel((x, y)) > 100 and color[3] > 100:
                    mask.putpixel((x, y), color)
        occupied = [
            (x, y) for y in range(h) for x in range(w) if mask.getpixel((x, y))[3] > 100
        ]
    if not occupied:
        return Mesh()
    patches = leaf_patches(mask, occupied, spacing=spacing)
    bbox = mask.getbbox()
    bx, by = bbox[:2]
    bw, bh = bbox[2] - bx, bbox[3] - by
    images[texture] = mask.crop(bbox)
    rng = random.Random(
        int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "little")
    )
    m = Mesh()
    centers = []
    center_roots = []
    for pixels in patches:
        centerpx = sum(x for x, y in pixels) / len(pixels)
        centerpy = sum(y for x, y in pixels) / len(pixels)
        angle = math.pi / 4 + rng.uniform(-0.12, 0.12)
        nx, ny = math.cos(angle), math.sin(angle)
        depth = depth_center + rng.uniform(-depth_spread, depth_spread)
        apparent = (oh - 16 * scale - oy - centerpy) / (39.191833 * scale)
        if not trailing:
            depth = max(depth, min(0.42, (base_z + 0.03 - apparent) / 0.8164966))
        a = ((ox + centerpx) - ow / 2) / (32 * scale)
        assigned = None
        floor_z = min_leaf_z
        if root_specs:

            def cost(spec):
                rx, ry, soil, crown, spread = spec
                d = (rx + ry) / 2
                height = apparent + 0.8164966 * d
                return (
                    ((a - rx + ry) / spread) ** 2
                    + ((height - crown) / 0.50) ** 2
                    + (20 if height < soil else 0)
                )

            rx, ry, soil, crown, spread = min(root_specs, key=cost)
            assigned = (rx, ry)
            depth = (rx + ry) / 2 + rng.uniform(-0.04, 0.04)
            floor_z = soil - 0.04
        centerx, centery = a / 2 + depth, -a / 2 + depth
        if plant_axis == "y":
            centery = plant_plane + rng.uniform(-axis_spread, axis_spread)
            centerx = a + centery
        elif plant_axis == "x":
            centerx = plant_plane + rng.uniform(-axis_spread, axis_spread)
            centery = centerx - a
        plane = nx * centerx + ny * centery

        def point(px, py):
            screen = (ox + px - ow / 2) / (32 * scale)
            y = (plane - nx * screen) / (nx + ny)
            x = y + screen
            z = (oh - 16 * scale + 16 * scale * (x + y) - oy - py) / (39.191833 * scale)
            return x, y, z

        points = [point(x, y) for x, y in pixels]
        uv = [((x - bx) / bw, (y - by) / bh) for x, y in pixels]
        if floor_z is not None:
            clipped = clean_polygon(
                clip_polygon(list(zip(points, uv)), 0, 0, -floor_z, -1)
            )
            if len(clipped) < 3:
                continue
            points = [p for p, u in clipped]
            uv = [u for p, u in clipped]
        a = [points[1][i] - points[0][i] for i in range(3)]
        b = [points[2][i] - points[0][i] for i in range(3)]
        if (a[1] * b[2] - a[2] * b[1]) * nx + (a[2] * b[0] - a[0] * b[2]) * ny < 0:
            points.reverse()
            uv.reverse()
        m.face(points, texture, uv)
        m.face(points[::-1], texture, uv[::-1])
        center = (
            tuple(sum(p[k] for p in points) / len(points) for k in range(3))
            if floor_z is not None
            else point(centerpx, centerpy)
        )
        crossed = [
            (center[0] - (y - center[1]), center[1] + (x - center[0]), z)
            for x, y, z in points
        ]
        m.face(crossed, texture, uv)
        m.face(crossed[::-1], texture, uv[::-1])
        centers.append(center)
        center_roots.append(assigned)
    for rootx, rooty in roots:
        canopy = [
            p
            for p, assigned in zip(centers, center_roots)
            if (
                assigned
                or min(roots, key=lambda r: (r[0] - p[0]) ** 2 + (r[1] - p[1]) ** 2)
            )
            == (rootx, rooty)
        ]
        if not canopy:
            continue
        root_base = next((s[2] for s in root_specs if s[:2] == (rootx, rooty)), base_z)
        height = max(root_base + 0.08, max(p[2] for p in canopy) * 0.70)
        height = min(height, max(root_base + 0.02, max(p[2] for p in canopy) - 0.02))
        m.segment(
            (rootx, rooty, root_base), (rootx, rooty, height), stem_radius, stem, 6
        )
        for x, y, z in canopy:
            start = (rootx, rooty, max(root_base + 0.02, min(height, z - 0.10)))
            if math.dist(start, (x, y, z)) > 0.02:
                m.segment(
                    start,
                    (x, y, z),
                    0.0025 if stem_radius == 0.007 else stem_radius * 0.35,
                    stem,
                    4,
                )
    return m
