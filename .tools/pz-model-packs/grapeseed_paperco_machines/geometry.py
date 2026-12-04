"""Tube frames, housings and rotating-machine covers in the Paper Co. sprite sheet."""

import math

from grapeseed_station_fixtures import tube
from model_geometry import Mesh


def generator():
    mesh = Mesh()
    width, length = 0.157, 0.300
    for y in (-length, length):
        path = [(-width, y, 0.019)]
        for center, angles in ((-width + 0.069, (180, 157.5, 135, 112.5, 90)),
                               (width - 0.069, (90, 67.5, 45, 22.5, 0))):
            for degrees in angles:
                angle = math.radians(degrees)
                path.append((center + 0.069 * math.cos(angle), y, 0.425 + 0.060 * math.sin(angle)))
        path.append((width, y, 0.019))
        tube(mesh, path, 0.021, "rim")
        mesh.segment((-width, y, 0.020), (width, y, 0.020), 0.020, "rim", 6)
    for x in (-width, width):
        mesh.segment((x, -length, 0.019), (x, length, 0.019), 0.019, "rim", 6)
    mesh.box(-0.145, 0.145, -0.289, 0.289, 0.027, 0.322, "body")
    mesh.box(-0.149, 0.149, -0.282, 0.282, 0.322, 0.373, "end_enamel")
    for i in range(len(mesh.faces) - 6, len(mesh.faces)):
        points, _, uv = mesh.faces[i]
        if len({x for x, _, _ in points}) == 1:
            mesh.faces[i] = points, "belting", uv
    mesh.box(-0.142, 0.142, -0.276, 0.276, 0.373, 0.449, "tank")
    mesh.frustum(-0.022, 0.121, 0.449, 0.036, 0.034, 0.022, "cap", 10)
    for y in (-0.289, 0.289):
        for z in (0.108, 0.157, 0.207):
            mesh.box(-0.118, 0.118, y - 0.004, y + 0.004, z, z + 0.013, "vent")
    return mesh


def flywheel_machine(high_outlet):
    mesh = Mesh()
    width, depth = 0.367, 0.258
    for x, height in ((-width, 0.369), (width, 0.221)):
        upper = depth - (0.040 if x > 0 else 0.007)
        path = [(x, -depth, 0.022), (x, -upper, height - 0.035),
                (x, -upper + 0.012, height - 0.012), (x, -upper + 0.036, height),
                (x, upper - 0.036, height), (x, upper - 0.012, height - 0.012),
                (x, upper, height - 0.035), (x, depth, 0.022)]
        tube(mesh, path, 0.023, "rim")
        mesh.segment((x, -depth, 0.022), (x, depth, 0.022), 0.022, "rim", 6)
    for y in (-depth, depth):
        mesh.segment((-width, y, 0.022), (width, y, 0.022), 0.022, "rim", 6)
    mesh.box(-0.313, 0.184, -0.188, 0.188, 0.028, 0.164, "base")
    mesh.box(-0.235, 0.133, -0.220, 0.095, 0.164, 0.394, "block")
    mesh.box(-0.219, 0.128, -0.187, 0.063, 0.394, 0.577, "head")
    mesh.box(-0.220, 0.128, -0.219, -0.161, 0.574, 0.601, "head")
    for i in range(7):
        x = -0.212 + i * 0.055
        mesh.box(x - 0.007, x + 0.007, -0.223, 0.093, 0.420, 0.600, "fin")
    x_center, z_center, root, tip = ((-0.012, 0.508, 0.060, 0.392) if high_outlet
                                     else (-0.070, 0.392, 0.085, 0.305))
    pipe_rings = [
        [(x_center + radius * math.cos(j * math.tau / 12), y,
          z_center - radius * math.sin(j * math.tau / 12)) for j in range(12)]
        for y, radius in ((root, 0.057), (tip, 0.057), (tip, 0.041), (tip - 0.046, 0.041))
    ]
    mesh.face(pipe_rings[0][::-1], "pipe")
    for left, right, coating in zip(pipe_rings, pipe_rings[1:], ("pipe", "pipe", "bore")):
        for j in range(12):
            k = (j + 1) % 12
            mesh.face([left[j], left[k], right[k], right[j]], coating)
    mesh.face(pipe_rings[-1], "bore")
    # The cast cover has a deep bell, a rolled rim and a recessed printed face.
    rings = [(0.086, 0.282), (0.159, 0.310), (0.232, 0.310),
             (0.260, 0.280), (0.279, 0.223)]
    sides = 28
    contours = [
        [(x, radius * math.cos(j * math.tau / sides), 0.322 + radius * math.sin(j * math.tau / sides))
         for j in range(sides)]
        for x, radius in rings
    ]
    mesh.face(contours[0][::-1], "wheel_back")
    for left, right in zip(contours, contours[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face([left[j], left[k], right[k], right[j]], "wheel_rim")
    mesh.face(contours[-1], "wheel_face")
    return mesh
