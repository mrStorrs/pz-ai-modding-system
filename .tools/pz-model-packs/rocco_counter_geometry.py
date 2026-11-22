"""Shared join dimensions for Rocco's tile-sized cupboard and shop counter runs."""

COUNTER_BACK = -0.47
COUNTER_FRONT = 0.13
COUNTER_TOP = 0.8946
TOP_THICKNESS = 0.055
WALL_BACK = -0.47
WALL_FRONT = 0.048


def corner_slab(mesh, end, back, front, low, high, material, bevel=False):
    # The front legs reach the same tile edges and depth as the straight units.
    outline = [(back, back), (end, back), (end, front)]
    if not bevel:
        outline.append((front, front))
    outline.extend(((front, end), (back, end)))
    rings = [[(x, y, z) for x, y in outline] for z in (low, high)]
    bottom, top = rings
    if bevel:
        mesh.face(bottom[::-1], material)
        mesh.face(top, material)
    else:
        for indices in ((0, 1, 2, 3), (0, 3, 4, 5)):
            mesh.face([bottom[i] for i in reversed(indices)], material)
            mesh.face([top[i] for i in indices], material)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def fit_straight_counter(mesh, old_depth, old_height):
    depth_scale = (COUNTER_FRONT - COUNTER_BACK) / (2 * old_depth)
    center = (COUNTER_FRONT + COUNTER_BACK) / 2
    old_slab = old_height - TOP_THICKNESS
    new_slab = COUNTER_TOP - TOP_THICKNESS
    for index, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[index] = (
            [
                (
                    x,
                    center + y * depth_scale,
                    z * new_slab / old_slab
                    if z <= old_slab
                    else z + COUNTER_TOP - old_height,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
