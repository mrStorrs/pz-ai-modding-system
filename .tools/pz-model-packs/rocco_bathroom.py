"""Rounded ceramic basins, actual cavities and hardware for Rocco bathroom pieces."""

import math
from model_geometry import Mesh
from begonia_furniture import material, orient
from grid_layout import canonical_grid


def superellipse(rx, ry, z, cx=0, cy=0, power=0.35, count=24):
    result = []
    for i in range(count):
        a = i * math.tau / count
        c, s = math.cos(a), math.sin(a)
        result.append(
            (
                cx + rx * math.copysign(abs(c) ** power, c),
                cy + ry * math.copysign(abs(s) ** power, s),
                z,
            )
        )
    return result


def connect(mesh, lower, upper, color, outward=True):
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        points = [lower[i], lower[j], upper[j], upper[i]]
        if not outward:
            points.reverse()
        # Separate triangles give the curved loft its actual local normals.
        for tri in (
            (points[0], points[1], points[2]),
            (points[0], points[2], points[3]),
        ):
            mesh.face(tri, color)


def make(owner, name, props, values, image, solid):
    if owner != "Roccos_Tiles" or not name.startswith("Roccos_Tiles_Bathroom_"):
        return None
    porcelain = material(solid, "porcelain", (198, 198, 184))
    rim = material(solid, "porcelain_rim", (214, 214, 201))
    inside = material(solid, "porcelain_basin", (174, 177, 163))
    steel = material(solid, "bath_chrome", (149, 158, 153))
    dark = material(solid, "bath_drain", (54, 62, 57))
    m = Mesh()
    if props.get("CustomName") == "Bathtub":
        lower = superellipse(0.82, 0.30, 0.17, cx=0.5, power=0.42)
        outer = superellipse(0.94, 0.39, 0.64, cx=0.5)
        inner = superellipse(0.85, 0.30, 0.64, cx=0.5, power=0.39)
        bottom = superellipse(0.68, 0.20, 0.30, cx=0.5, power=0.48)
        connect(m, lower, outer, porcelain)
        connect(m, outer, inner, rim)
        connect(m, bottom, inner, porcelain, False)
        m.face(lower[::-1], porcelain)
        m.face(bottom, inside)
        lip = superellipse(0.955, 0.405, 0.62, cx=0.5)
        connect(m, lip, outer, rim)
        for x in (-0.20, 1.20):
            for y in (-0.25, 0.25):
                m.segment((x, y, 0.18), (x - 0.025, y * 1.18, 0.045), 0.025, steel, 8)
                m.ellipsoid(x - 0.025, y * 1.25, 0.035, 0.05, 0.035, 0.025, steel, 8, 3)
        for y in (-0.12, 0.12):
            m.segment((-0.36, y, 0.15), (-0.36, y, 0.77), 0.013, steel, 8)
            m.frustum(-0.36, y, 0.77, 0.025, 0.025, 0.012, steel, 10)
            m.segment((-0.40, y, 0.785), (-0.32, y, 0.785), 0.007, steel, 6)
        m.segment((-0.36, -0.12, 0.73), (-0.36, 0.12, 0.73), 0.013, steel, 8)
        m.segment((-0.36, 0, 0.73), (-0.13, 0, 0.73), 0.014, steel, 8)
        m.segment((-0.13, 0, 0.73), (-0.13, 0, 0.68), 0.014, steel, 8)
        m.frustum(1.0, 0, 0.301, 0.033, 0.033, 0.005, dark, 12)
        m = m.transformed(180, dx=1)
        pos, cells = canonical_grid(props)
        if max(y for x, y in cells) - min(y for x, y in cells) > max(
            x for x, y in cells
        ) - min(x for x, y in cells):
            m = m.transformed(90)
        return orient(m, props), "Rocco reference clawfoot bathtub section"
    outer = superellipse(0.41, 0.28, 0.065, power=0.30)
    base = superellipse(0.41, 0.28, 0.012, power=0.30)
    opening = superellipse(0.245, 0.12, 0.065, power=0.65)
    bottom = superellipse(0.19, 0.08, 0.016, power=0.65)
    connect(m, base, outer, porcelain)
    connect(m, outer, opening, rim)
    connect(m, bottom, opening, porcelain, False)
    m.face(base[::-1], porcelain)
    m.face(bottom, inside)
    m.frustum(-0.12, 0, 0.017, 0.025, 0.025, 0.003, dark, 12)
    for y in (-0.21, 0.21):
        for i in range(8):
            x = -0.28 + i * 0.08
            m.box(x, x + 0.012, y - 0.035, y + 0.035, 0.066, 0.074, rim)
    return orient(m, props), "Rocco reference ceramic squat toilet"
