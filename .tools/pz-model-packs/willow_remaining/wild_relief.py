"""Construct finite, curved leaf surfaces from the observed outline and color."""

from math import pi, sin
from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import profiles_for_print
from model_geometry import Mesh
from willow_wall_prints import closed_profile, store

K = 78.383666


def wild_relief(name, values, image, mats, images):
    profiles = []
    for cutoff in (68, 94, 116, 42):
        groups = _components(closed_profile(image, cutoff, bridge=False))
        profiles = [
            item for group in groups for item in profiles_for_print(group, name, False)
        ]
        if (
            profiles
            and sum(2 * len(edges) + 2 * len(tris) for edges, _, tris in profiles)
            < 4250
        ):
            break
    else:
        return None
    w, h = image.size
    bottom = max(v for _, points, _ in profiles for u, v in points)
    px, py = values[4:6]
    pixels = Image.new("RGBA", image.size)
    pixels.putdata(
        [
            tuple(min(255, round(c * 1.19)) for c in pixel[:3]) + (pixel[3],)
            for pixel in image.getdata()
        ]
    )
    ink = store(images, "willow_wild_leaf", pixels)

    # Curvature travels along the projection ray. It gives individual fronds depth
    # while preserving measured tip positions and the shape of the lobes.
    def point(p, front=False):
        u, v = p
        horizontal = (px + u - 64) / 64
        layer = max(0, (bottom - v) / max(1, bottom))
        height = max(0, (bottom - v) / K) + 0.17 * layer * sin(
            pi * u / max(1, w) * 2 + layer
        )
        level = height + (0.024 if front else 0)
        y = (v + py - 224 - 32 * horizontal + K * level) / 64
        return horizontal + y, y, level

    def uv(p):
        u, v = p
        return max(0, min(1, (u - 0.5) / max(1, w - 1))), max(
            0, min(1, (v - 0.5) / max(1, h - 1))
        )

    mesh = Mesh()
    solids = []
    for edges, ps, tris in profiles:
        for ids in tris:
            mesh.face([point(ps[i], True) for i in ids], ink, [uv(ps[i]) for i in ids])
            mesh.face(
                [point(ps[i]) for i in reversed(ids)],
                ink,
                [uv(ps[i]) for i in reversed(ids)],
            )
        for a, b in edges:
            mesh.face([point(b, True), point(a, True), point(a), point(b)], mats["l2"])
        solids.append(ps)
    if not solids or mesh.triangles() > 4300:
        return None
    main = max(solids, key=len)
    foot = max(main, key=lambda p: p[1])
    fx, fy, fz = point(foot, True)
    radius = 0.012 if w <= 38 else 0.017
    mesh.frustum(fx, fy, 0, radius, radius, fz + 0.012, mats["stem"], 8)
    for leaf in solids:
        if leaf is main:
            continue
        a, b = min(
            ((a, b) for a in main for b in leaf),
            key=lambda pair: sum((x - y) ** 2 for x, y in zip(*pair)),
        )
        left, right = point(a, True), point(b, True)
        if sum((p - q) ** 2 for p, q in zip(left, right)) > 1e-8:
            mesh.segment(left, right, 0.0055, mats["stem"], 6)
    return (
        mesh,
        "Grounded Willowbrook wild plant with curved fronds, finite leaf edges and original leaf coloration",
    )
