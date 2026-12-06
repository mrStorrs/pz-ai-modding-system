"""Build and preview the Raccoon City skull heap as a standalone Viewpoint asset."""
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
import json
from math import cos, exp, pi, sin, sqrt
import os
from pathlib import Path
from random import Random
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
os.chdir(ROOT)
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Atlas, Mesh
import source_fit

NAME = "shisan_resident_20"
SHARED = ROOT / ".runtime/all-model-family-review"
PACK = "cjsRaccoonCity3DModels"
ASSETS = HERE / "assets"
VALUES = (0, 0, 88, 74, 20, 171, 128, 256)
SOURCE = SHARED / "refs" / PACK / f"{NAME}.png"

# Horizontal/depth axes are orthonormal and align with the reference camera.
SKULLS = (
    (-0.118, -0.083, 0.446, 1.20, -31, -19, "ivory", True),
    (0.115, -0.112, 0.377, 1.10, 148, 17, "ochre", False),
    (0.284, -0.081, 0.319, 0.74, -137, -14, "ivory", False),
    (-0.361, 0.091, 0.230, 1.06, -106, 27, "ochre", True),
    (-0.019, 0.065, 0.351, 0.99, -143, -9, "ivory", False),
    (0.153, 0.148, 0.289, 1.17, 158, -5, "ochre", False),
    (-0.075, 0.262, 0.180, 1.03, -28, 14, "chalk", True),
    (0.361, 0.128, 0.218, 0.94, -63, -15, "ochre", True),
)

BONES = (
    ((-0.44, 0.03, 0.071), (-0.14, 0.30, 0.032), 0.025, "ochre_bone"),
    ((-0.36, 0.16, 0.047), (0.01, 0.40, 0.025), 0.021, "ivory_bone"),
    ((-0.24, 0.31, 0.063), (0.29, 0.31, 0.049), 0.028, "ochre_bone"),
    ((0.02, 0.39, 0.038), (0.36, 0.23, 0.059), 0.023, "chalk_bone"),
    ((0.07, 0.26, 0.094), (0.37, 0.04, 0.089), 0.019, "ivory_bone"),
    ((-0.13, -0.34, 0.027), (-0.39, 0.05, 0.109), 0.031, "ochre_bone"),
    ((-0.27, -0.22, 0.077), (0.29, -0.25, 0.062), 0.027, "ivory_bone"),
    ((0.24, -0.28, 0.034), (0.43, 0.06, 0.065), 0.023, "ochre_bone"),
    ((-0.33, -0.05, 0.081), (0.21, 0.14, 0.133), 0.027, "ochre_bone"),
    ((-0.19, -0.17, 0.218), (0.15, 0.06, 0.193), 0.035, "ochre_bone"),
    ((0.26, 0.20, 0.056), (0.35, 0.15, 0.090), 0.020, "ivory_bone"),
    ((-0.16, -0.10, 0.494), (-0.12, -0.09, 0.665), 0.021, "ivory_bone"),
    ((-0.22, -.23, .044), (.17, -.18, .055), .040, "dark_bone"),
    ((-.03, -.28, .046), (.21, -.05, .078), .033, "ivory_bone"),
    ((.23, -.19, .042), (.03, .01, .054), .031, "ochre_bone"),
)

PALETTE = {
    "ivory": (214, 195, 157),
    "ochre": (179, 151, 111),
    "chalk": (221, 206, 177),
    "dark": (127, 105, 77),
}
GRID_X = (-1, -.72, -.45, -.21, 0, .21, .45, .72, 1)
GRID_Z = (-1, -.68, -.42, -.17, .08, .33, .62, 1)


def gaussian(x, z, cx, cz, width, height):
    return exp(-((x - cx) / width) ** 2 - ((z - cz) / height) ** 2)


def sockets(x, z):
    return max(gaussian(x, z, -.43, .08, .22, .20), gaussian(x, z, .43, .08, .22, .20))


def nasal(x, z):
    return gaussian(x, z, 0, -.23, .115 + .12 * max(0, -z), .235)


def bone_art(base, seed, front=False):
    rng = Random(seed)
    blotches = [(rng.uniform(-1, 1), rng.uniform(-1, 1),
                 rng.uniform(.08, .40), rng.uniform(.09, .51), rng.uniform(4, 42))
                for _ in range(20)]
    image = Image.new("RGBA", (48, 48))
    for py in range(48):
        for px in range(48):
            x, z = 2 * px / 47 - 1, 1 - 2 * py / 47
            mark = sum(power * gaussian(x, z, cx, cz, w, h)
                       for cx, cz, w, h, power in blotches)
            tint = 12 * z - mark + rng.uniform(-10, 10)
            if front:
                tint -= 137 * sockets(x, z) + 133 * nasal(x, z)
                tint -= 45 * gaussian(x, z, 0, -.82, .57, .11)
                tint += 20 * (sockets(x, z + .22) - sockets(x, z - .05))
            image.putpixel((px, py), tuple(round(max(10, min(255, c + tint)))
                                          for c in base) + (255,))
    return image


def triangle(mesh, a, b, c, material, uv=None):
    mesh.face((a, b, c), material, uv)


def quad(mesh, a, b, c, d, material, uv=None):
    if uv is None:
        uv = ((.07, .07), (.93, .07), (.93, .93), (.07, .93))
    triangle(mesh, a, b, c, material, uv[:3])
    triangle(mesh, a, c, d, material, (uv[0], uv[2], uv[3]))


def tube(mesh, profiles, material, flatten=.85, sides=6):
    centers = np.array([point for point, radius in profiles])
    rings = []
    for index, (point, radius) in enumerate(profiles):
        axis = centers[min(index + 1, len(centers) - 1)] - centers[max(0, index - 1)]
        axis /= np.linalg.norm(axis)
        ref = (0, 0, 1) if abs(axis[2]) < .8 else (1, 0, 0)
        u = np.cross(ref, axis)
        u /= np.linalg.norm(u)
        v = np.cross(axis, u) * flatten
        rings.append([point + radius * (u * cos(i * 2*pi/sides) + v * sin(i * 2*pi/sides))
                      for i in range(sides)])
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        v0, v1 = index / (len(rings) - 1), (index + 1) / (len(rings) - 1)
        for i in range(sides):
            j = (i + 1) % sides
            u0, u1 = i / sides, (i + 1) / sides
            quad(mesh, a[i], a[j], b[j], b[i], material,
                 ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)


def long_bone(mesh, a, b, radius, material):
    start, end = np.array(a), np.array(b)
    piece = Mesh()
    tube(piece, [(start + t * (end - start), radius * width) for t, width in
                 ((0, .85), (.12, 1.26), (.47, .62), (.89, 1.16), (1, .76))],
         material, sides=5)
    floor = min(p[2] for points, _, _ in piece.faces for p in points)
    mesh.add(piece.transformed(dz=max(0, -floor)))


def skull(mesh, u, depth, z, size, yaw, roll, finish, jaw):
    part = Mesh()
    front, bone = finish + "_front", finish + "_bone"

    def face_point(a, b):
        x = a * sqrt(1 - b*b/2)
        h = b * sqrt(1 - a*a/2)
        radial = max(0, 1 - x*x - h*h)
        width = 1 - .27 * max(0, -h) + .06 * h
        cavity = .075 * sockets(x, h) + .056 * nasal(x, h)
        muzzle = .026 * gaussian(x, h, 0, -.58, .49, .23)
        return (.117 * x * width, .018 + .092 * sqrt(radial) - cavity + muzzle,
                .123 * h + .017 * h*h), ((x + 1)/2, (1 - h)/2)

    grid = [[face_point(a, b) for a in GRID_X] for b in GRID_Z]
    for lower, upper in zip(grid, grid[1:]):
        for i in range(len(GRID_X) - 1):
            points, uv = zip(lower[i], upper[i], upper[i+1], lower[i+1])
            quad(part, *points, front, uv)

    # The front grid's boundary forms the seam of the closed cranial dome.
    perimeter = ([p for p, _ in grid[0]]
                 + [row[-1][0] for row in grid[1:]]
                 + [p for p, _ in grid[-1][-2::-1]]
                 + [row[0][0] for row in grid[-2:0:-1]])
    for scale, back in ((.84, -.070), (.47, -.120)):
        ring = [(x * scale, back + .10 * h, .026 + (h - .026) * scale)
                for x, _, h in perimeter]
        for i, p in enumerate(perimeter):
            j = (i + 1) % len(perimeter)
            a, b, c, d = ring[j], ring[i], p, perimeter[j]
            uv = tuple((.5 + q[0] / .25, .51 - q[2] / .30) for q in (a, b, c, d))
            quad(part, a, b, c, d, bone, uv)
        perimeter = ring
    for i, point in enumerate(perimeter):
        nxt = perimeter[(i + 1) % len(perimeter)]
        cap = (0, -.139, .039)
        uv = tuple((.5 + q[0] / .25, .51 - q[2] / .30) for q in (point, nxt, cap))
        triangle(part, point, nxt, cap, bone, uv)

    if jaw:
        tube(part, [(p, radius) for p, radius in
                    (((-.080, .000, -.052), .014), ((-.072, .033, -.132), .013),
                     ((-.048, .081, -.153), .013), ((0, .104, -.158), .013),
                     ((.046, .086, -.151), .012), ((.073, .036, -.130), .013),
                     ((.079, -.001, -.051), .014))], bone, flatten=.72, sides=5)
        for i in range(-2, 3):
            x, y = i * .018, .103 - abs(i) * .007
            part.box(x - .007, x + .007, y - .010, y + .006, -.155,
                     -.119 - abs(i) * .002, "chalk_bone")

    xc, yc = (u + depth) / sqrt(2), (depth - u) / sqrt(2)
    mesh_local = Mesh()
    c, s = cos(roll*pi/180), sin(roll*pi/180)
    for points, material, uv in part.faces:
        mesh_part = [(x*c + h*s, y, h*c - x*s) for x, y, h in points]
        mesh_local.face(mesh_part, material, uv)
    mesh.add(mesh_local.transformed(yaw, xc, yc, z, size))


def build():
    mesh = Mesh()
    for placement in SKULLS:
        skull(mesh, *placement)
    for a, b, radius, finish in BONES:
        start, end = [((u + d)/sqrt(2), (d - u)/sqrt(2), z) for u, d, z in (a, b)]
        long_bone(mesh, start, end, radius, finish)
    # Overlapping compact fragments support the upper tiers and fill the underside.
    for u, d, z, rx, ry, rz, finish in (
        (-.28, .09, .072, .116, .080, .072, "ochre"),
        (-.16, -.12, .104, .128, .106, .104, "ochre"),
        (.01, -.17, .126, .144, .117, .117, "dark"),
        (.16, -.05, .145, .143, .108, .123, "dark"),
        (.29, .056, .115, .112, .106, .096, "ivory"),
        (.11, .19, .083, .150, .091, .083, "dark"),
        (-.06, .30, .053, .121, .086, .053, "ivory"),
        (-.33, .20, .072, .091, .071, .064, "ivory"),
    ):
        x, y = (u + d)/sqrt(2), (d - u)/sqrt(2)
        fragment = Mesh()
        fragment.ellipsoid(x, y, z, rx, ry, rz, finish + "_bone", sides=7, rings=3)
        for points, material, _ in fragment.faces:
            uv = [(.5 + .29 * ((px - x) / rx + .40 * (py - y) / ry),
                   .5 - .34 * ((pz - z) / rz + .31 * (py - y) / ry))
                  for px, py, pz in points]
            mesh.face(points, material, uv)
    mesh = mesh.transformed(dx=.068, dy=.057)
    points = [p for face, _, _ in mesh.faces for p in face]
    floor = min(p[2] for p in points)
    return mesh.transformed(dz=-floor)


def validate(obj):
    mesh = source_fit.ObjMesh(obj)
    edges, directed = Counter(), Counter()
    faces_by_vertex = defaultdict(set)
    volumes = []
    points = np.array([p for face, _ in mesh.faces for p in face])
    assert np.isfinite(points).all()
    assert points[:, 2].min() == 0
    assert np.abs(points[:, :2]).max() < .66 and points[:, 2].max() < .8
    for index, (face, _) in enumerate(mesh.faces):
        for vertex in face:
            faces_by_vertex[vertex].add(index)
            x, y = source_fit.project(vertex, VALUES)
            assert 0 <= x <= VALUES[6] and 0 <= y <= VALUES[7], "clipped projection"
        volumes.append(sum(np.dot(face[0], np.cross(b, c)) / 6
                           for b, c in zip(face[1:], face[2:])))
        for b, c in zip(face[1:], face[2:]):
            assert np.linalg.norm(np.cross(np.subtract(b, face[0]), np.subtract(c, face[0]))) > 1e-8
        for a, b in zip(face, face[1:] + face[:1]):
            edges[tuple(sorted((a, b)))] += 1
            directed[(a, b)] += 1
    assert set(edges.values()) == {2}, Counter(edges.values())
    assert all(directed[(a, b)] == directed[(b, a)] == 1 for a, b in edges)
    remaining = set(range(len(mesh.faces)))
    shells = 0
    while remaining:
        stack = [remaining.pop()]
        volume = 0
        while stack:
            index = stack.pop()
            volume += volumes[index]
            for vertex in mesh.faces[index][0]:
                neighbors = faces_by_vertex[vertex] & remaining
                remaining.difference_update(neighbors)
                stack.extend(neighbors)
        assert volume > 0, "inward shell"
        shells += 1
    source = Image.open(SOURCE).convert("RGBA")
    old = source_fit.ObjMesh(ROOT / "cjsRaccoonCity3DModels/42.22/media/models" / obj.name)
    source_fit.overlay(mesh, VALUES, source, HERE / "fit.png")
    print(json.dumps({"old_fit": source_fit.score(old, VALUES, source),
                      "new_fit": source_fit.score(mesh, VALUES, source),
                      "min": points.min(axis=0).tolist(), "max": points.max(axis=0).tolist(),
                      "closed_edges": len(edges), "outward_shells": shells}, indent=2))


def preview(obj):
    spec = spec_from_file_location("family_previews", SHARED / "previews.py")
    renderer = module_from_spec(spec)
    spec.loader.exec_module(renderer)
    job = next(j for j in json.loads((SHARED / "jobs.json").read_text())
               if j[-2:] == [PACK, NAME])
    job[0] = str(obj)
    # Use the shared renderer without writing into its campaign directories.
    renderer.R = HERE
    renderer.run(job)
    candidate = HERE / "images" / PACK / (NAME + ".webp")
    (HERE / "new").mkdir(exist_ok=True)
    candidate.replace(HERE / "new" / candidate.name)
    candidate.parent.rmdir()
    candidate.parent.parent.rmdir()

    before = Image.open(SHARED / "images" / PACK / (NAME + ".webp"))
    after = Image.open(HERE / "new" / candidate.name)
    comp = Image.new("RGB", (1350, 674), "#2b3137")
    draw = ImageDraw.Draw(comp)
    for index, label in enumerate(("Source", "0°", "90°", "180°", "270°")):
        draw.text((index * 270 + 14, 8), label, fill="white")
    for label, y, strip in (("Current", 29, before), ("Rebuilt", 350, after)):
        comp.paste(strip.resize((1350, 300), Image.Resampling.NEAREST), (0, y))
        draw.text((14, y + 4), label, fill="white")
    comp.save(HERE / "comparison.png")


def main():
    ASSETS.mkdir(exist_ok=True)
    mesh = build()
    materials = {finish + suffix: bone_art(base, 19 + index * 11 + seed, front)
                 for index, (finish, base) in enumerate(PALETTE.items())
                 for suffix, seed, front in (("_front", 0, True), ("_bone", 8, False))}
    atlas = Atlas(materials, width=512, gutter=8)
    atlas.image.save(ASSETS / "skull-heap.png")
    obj = ASSETS / (NAME + ".obj")
    mesh.write(obj, atlas)
    (ASSETS / "placeables.mtl").write_text("newmtl atlas\nKd 1 1 1\nmap_Kd skull-heap.png\n")
    (ASSETS / "package.properties").write_text(
        f"id=family-05-preview\nname=Family 05 Preview\nformat=1\n"
        f"model.{NAME}={NAME}.obj\nbind.{NAME}={NAME},0,0,0,0,1\n")
    validate(obj)
    print(f"{mesh.triangles()} triangles; {atlas.image.size} atlas")
    preview(obj)


if __name__ == "__main__":
    main()
