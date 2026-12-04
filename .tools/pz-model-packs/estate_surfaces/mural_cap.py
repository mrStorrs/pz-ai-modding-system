"""Close a mural tile where its neighbor can be removed independently."""

import numpy as np


def cap_section(mesh, front_a, front_b, back_a, back_b, outward, material):
    # A subpixel bevel keeps adjacent side faces from occupying the same plane.
    normal = np.asarray(outward)
    inset = {tuple(p): tuple(np.asarray(p) - 0.0005 * normal) for p in (back_a, back_b)}
    for index, (points, finish, uv) in enumerate(mesh.faces):
        mesh.faces[index] = ([inset.get(tuple(p), p) for p in points], finish, uv)
    cap = [front_a, front_b, inset[tuple(back_b)], inset[tuple(back_a)]]
    a, b, c = map(np.asarray, cap[:3])
    if np.dot(np.cross(b - a, c - a), normal) < 0:
        cap.reverse()
    mesh.face(cap, material)
