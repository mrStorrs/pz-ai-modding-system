"""Author the ESHF_rice01 porcelain vessel shell from scratch in headless Blender.

The lathe profile is re-derived from the source sprite silhouette. In the game
tile projection a surface-of-revolution silhouette edge point satisfies
x + y = 0, so screenY = 224 - K*Z and the sprite half-width equals
64*sqrt(2)*rh; measuring opaque half-widths per sprite row gives rh(z)
directly, with the ellipse depth axis held at rh/ASPECT. Each profile chain is
revolved with a Blender spin operator and welded, then exported with
angle-split vertex normals so the rim roll and waist crease stay crisp while
the walls shade smoothly.
"""

import math
import sys

import bpy
import bmesh

ASPECT = 1.215
SEGMENTS = 64
SHARP_ANGLE = math.radians(50.0)
ROOT2 = math.sqrt(2.0)

# (z, rh) rows measured from the sprite silhouette; rv = rh / ASPECT.
OUTER_ROWS = (
    (0.000, 0.2740),
    (0.064, 0.3260),
    (0.166, 0.3920),
    (0.268, 0.4250),
    (0.370, 0.4475),
    (0.421, 0.4590),
    (0.574, 0.4360),
    (0.625, 0.4140),
    (0.676, 0.4475),
    (0.753, 0.4586),
    (0.765, 0.4600),
)
RIM_ROWS = (
    (0.765, 0.4600),
    (0.779, 0.4520),
    (0.782, 0.4260),
    (0.765, 0.3800),
)
INNER_ROWS = (
    (0.700, 0.1550),
    (0.706, 0.2400),
    (0.726, 0.3100),
    (0.765, 0.3800),
)
OUTPUT = (
    sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "porcelain_urn_parts.obj"
)


def ring_point(rows, band, step):
    z, rh = rows[band]
    rv = rh / ASPECT
    angle = step * math.tau / SEGMENTS
    d, q = rh * math.cos(angle), rv * math.sin(angle)
    return ((d + q) / ROOT2, (q - d) / ROOT2, z)


def spin_chain(rows):
    """Revolve one profile chain with Blender and weld the seam; return bmesh."""
    bm = bmesh.new()
    chain = [bm.verts.new((rh, 0.0, z)) for z, rh in rows]
    edges = [
        bm.edges.new((chain[index], chain[index + 1]))
        for index in range(len(chain) - 1)
    ]
    bmesh.ops.spin(
        bm,
        geom=chain + edges,
        cent=(0.0, 0.0, 0.0),
        axis=(0.0, 0.0, 1.0),
        angle=math.tau,
        steps=SEGMENTS,
        use_merge=True,
    )
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    expected = (len(rows) - 1) * SEGMENTS
    if len(bm.faces) != expected:
        raise ValueError(f"spin produced {len(bm.faces)} faces, expected {expected}")
    # Snap the spun circle onto the fitted ellipse at each profile row.
    for vertex in bm.verts:
        band = min(range(len(rows)), key=lambda i: abs(rows[i][0] - vertex.co.z))
        z, rh = rows[band]
        angle = math.atan2(vertex.co.y, vertex.co.x)
        d, q = rh * math.cos(angle), (rh / ASPECT) * math.sin(angle)
        vertex.co = ((d + q) / ROOT2, (q - d) / ROOT2, z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def orient(bm, probe):
    """Flip the whole chain until the probe face points the expected way."""
    face = bm.faces[len(bm.faces) // 2]
    centre = face.calc_center_median()
    if probe(face.normal, centre) < 0.0:
        for candidate in bm.faces:
            candidate.normal_flip()
        bm.normal_update()


def chain_normals(rows):
    """Analytic quad normals per (band, step), oriented outward-ish."""
    normals = []
    for band in range(len(rows) - 1):
        segment = []
        for step in range(SEGMENTS):
            nxt = (step + 1) % SEGMENTS
            a = ring_point(rows, band, step)
            b = ring_point(rows, band, nxt)
            c = ring_point(rows, band + 1, step)
            normal = (
                (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
                (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
                (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]),
            )
            length = math.sqrt(sum(value * value for value in normal))
            segment.append(tuple(value / length for value in normal))
        normals.append(segment)
    return normals


def fix_normal_sign(normals, rows, probe):
    band = len(rows) // 2
    step = 0
    z, rh = rows[band]
    centre = ring_point(rows, band, step)
    if probe(normals[band][step], centre) < 0.0:
        return [[tuple(-value for value in normal) for normal in segment] for segment in normals]
    return normals


def sharp_rows(normals, rows):
    splits = set()
    for band in range(1, len(rows) - 1):
        if any(
            sum(a * b for a, b in zip(normals[band - 1][step], normals[band][step]))
            < math.cos(SHARP_ANGLE)
            for step in range(SEGMENTS)
        ):
            splits.add(band)
    return splits


class Emitter:
    def __init__(self):
        self.vertices = []
        self.faces = []

    def vertex(self, position, normal):
        self.vertices.append((position, normal))
        return len(self.vertices) - 1

    def face(self, indices):
        self.faces.append(indices)


def emit_chain(rows, probe, cap):
    """Emit one revolved chain: split-normal vertices plus an optional cap fan."""
    bm = spin_chain(rows)
    orient(bm, probe)
    bm.free()
    normals = fix_normal_sign(chain_normals(rows), rows, probe)
    splits = sharp_rows(normals, rows)
    emitter = Emitter()
    slots = {}

    def slot(row, step, side):
        key = (row, step, side)
        index = slots.get(key)
        if index is None:
            position = ring_point(rows, row, step)
            if side is None:
                normal = normals[min(row, len(rows) - 2)][step]
                if 0 < row < len(rows) - 1:
                    partner = normals[row - 1][step]
                    blended = tuple(a + b for a, b in zip(partner, normal))
                    length = math.sqrt(sum(value * value for value in blended))
                    normal = tuple(value / length for value in blended)
            else:
                normal = side
            index = emitter.vertex(position, normal)
            slots[key] = index
        return index

    # Wind quads so the right-hand rule matches the authored corner normals.
    probe_a = ring_point(rows, 0, 0)
    probe_b = ring_point(rows, 0, 1)
    probe_d = ring_point(rows, 1, 0)
    edge_b = tuple(probe_b[j] - probe_a[j] for j in range(3))
    edge_d = tuple(probe_d[j] - probe_a[j] for j in range(3))
    cross = (
        edge_b[1] * edge_d[2] - edge_b[2] * edge_d[1],
        edge_b[2] * edge_d[0] - edge_b[0] * edge_d[2],
        edge_b[0] * edge_d[1] - edge_b[1] * edge_d[0],
    )
    flip = sum(a * b for a, b in zip(cross, normals[0][0])) < 0.0
    for band in range(len(rows) - 1):
        for step in range(SEGMENTS):
            nxt = (step + 1) % SEGMENTS
            low = (band, None) if band not in splits else (band, normals[band - 1][step])
            low_next = (band, None) if band not in splits else (band, normals[band - 1][nxt])
            high = (band + 1, None) if (band + 1) not in splits else (band + 1, normals[band][step])
            high_next = (
                (band + 1, None)
                if (band + 1) not in splits
                else (band + 1, normals[band][nxt])
            )
            quad = [
                slot(band, step, low[1]),
                slot(band, nxt, low_next[1]),
                slot(band + 1, nxt, high_next[1]),
                slot(band + 1, step, high[1]),
            ]
            emitter.face(quad[::-1] if flip else quad)
    if cap is not None:
        normal, row = cap
        centre = emitter.vertex((0.0, 0.0, rows[row][0]), normal)
        ring = [
            emitter.vertex(ring_point(rows, row, step), normal)
            for step in range(SEGMENTS)
        ]
        centre_point = (0.0, 0.0, rows[row][0])
        ring_a = ring_point(rows, row, 0)
        ring_b = ring_point(rows, row, 1)
        edge_a = tuple(ring_a[j] - centre_point[j] for j in range(3))
        edge_b = tuple(ring_b[j] - centre_point[j] for j in range(3))
        cross = (
            edge_a[1] * edge_b[2] - edge_a[2] * edge_b[1],
            edge_a[2] * edge_b[0] - edge_a[0] * edge_b[2],
            edge_a[0] * edge_b[1] - edge_a[1] * edge_b[0],
        )
        cap_flip = sum(a * b for a, b in zip(cross, normal)) < 0.0
        for step in range(SEGMENTS):
            nxt = (step + 1) % SEGMENTS
            fan = [centre, ring[step], ring[nxt]]
            emitter.face(fan[::-1] if cap_flip else fan)
    return emitter, (len(rows) - 1) * SEGMENTS


def main():
    outer, outer_bands = emit_chain(
        OUTER_ROWS,
        lambda n, c: n[0] * c[0] + n[1] * c[1],
        ((0.0, 0.0, -1.0), 0),
    )
    rim, rim_bands = emit_chain(RIM_ROWS, lambda n, c: n[2], None)
    inner, inner_bands = emit_chain(
        INNER_ROWS,
        lambda n, c: -(n[0] * c[0] + n[1] * c[1]),
        ((0.0, 0.0, 1.0), len(INNER_ROWS) - 1),
    )
    chains = (
        ("vessel_outer", outer, outer_bands, "vessel_underside"),
        ("vessel_rim", rim, rim_bands, None),
        ("vessel_inner", inner, inner_bands, "vessel_cavity"),
    )
    triangles = sum(len(face) - 2 for _, emitter, _, _ in chains for face in emitter.faces)
    if triangles > 2400:
        raise ValueError(f"triangle budget exceeded: {triangles}")
    with open(OUTPUT, "w", encoding="utf-8") as handle:
        handle.write("# Blender-authored ESHF_rice01 vessel shell (spin + split normals)\n")
        offset = 0
        for name, emitter, bands, cap_name in chains:
            for position, normal in emitter.vertices:
                handle.write("v %.7f %.7f %.7f\n" % position)
            for position, normal in emitter.vertices:
                handle.write("vn %.6f %.6f %.6f\n" % normal)
            handle.write("g %s\n" % name)
            for face in emitter.faces[:bands]:
                handle.write(
                    "f " + " ".join(f"{index + offset + 1}//{index + offset + 1}" for index in face) + "\n"
                )
            if cap_name:
                handle.write("g %s\n" % cap_name)
                for face in emitter.faces[bands:]:
                    handle.write(
                        "f " + " ".join(f"{index + offset + 1}//{index + offset + 1}" for index in face) + "\n"
                    )
            offset += len(emitter.vertices)
    print("wrote", OUTPUT, "triangles", triangles)


bpy.ops.wm.read_factory_settings(use_empty=True)
main()
