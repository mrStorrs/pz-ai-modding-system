"""Red David on a moulded lawn flamingo, including the tilted display stake."""

from math import cos, sin, tau

import numpy as np
from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from source_fit import K, project, source_canvas
from . import bert, gnome_stock


def point(u, v, depth):
    side = (u - 64) / 128
    return depth + side, depth - side, (224 - v) / K


def profile(mesh, sections, axial, key, mirrored, sides, depth=0):
    rings = []
    for u, v, radius, thickness in sections:
        ring = []
        for j in range(sides):
            angle = j * tau / sides
            offset = radius * cos(angle)
            col = u if axial else u + offset
            row = v + offset if axial else v
            ring.append(point(127 - col if mirrored else col, row,
                              depth + thickness * sin(angle)))
        rings.append(ring)
    reverse = mirrored == axial
    faces = [rings[0][::-1], rings[-1]]
    for lower, upper in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            faces.append([lower[j], lower[k], upper[k], upper[j]])
    for face in faces:
        mesh.face(face[::-1] if reverse else face, key)


def plumage(mesh, name, canvas, mirrored, materials):
    left = 28 if not mirrored else 31
    patch = canvas[119:186, left:left + 69]
    r, g, b, a = patch.transpose(2, 0, 1)
    pink = (r > g * 1.27) & (b > g * 1.2) & (b > r * .60) & (a > 160)
    yy, xx = np.where(pink)
    near = np.array(nearest_pixels(list(zip(xx, yy)), 69, 67)).reshape(67, 69, 2)
    colors = patch[near[:, :, 1], near[:, :, 0], :3]
    feather = name + "_feather"
    materials[feather] = Image.fromarray(np.uint8(np.clip(colors * 1.1, 0, 255))).convert("RGBA")
    swatches = {"bill": (32, 138), "tip": (33, 149), "eye": (38, 132), "stake": (65, 209)}
    for key, (u, v) in swatches.items():
        if mirrored:
            u = 127 - u
        sample = canvas[v:v + 2, u:u + 1, :3]
        materials[name + "_" + key] = Image.fromarray(sample.astype("uint8")).convert("RGBA")
    for i, (points, key, uv) in enumerate(mesh.faces):
        if key == "pink":
            uv = []
            for x, y, z in points:
                # Both mould halves carry the wing relief, including the worn tail.
                u, v = project((x, y, z))
                v += 64 * (abs(x + y) - (x + y)) / 2
                uv.append((np.clip((u - left) / 69, 0, 1), np.clip((v - 119) / 67, 0, 1)))
            mesh.faces[i] = points, feather, uv
        else:
            mesh.faces[i] = points, name + "_" + key, uv


def make(name, values, image, art, materials):
    mirrored = name.endswith("_6")
    mesh = Mesh()
    body = [(37.1,162,6,.035),(41,165,11.5,.078),(48,167,14,.12),
            (59,166.5,15.5,.133),(69,162.3,15.3,.116),(78,160.6,13,.081),(95,168.5,1.3,.013)]
    neck = [(39,124,1.5,.012),(38.5,128,7.8,.056),(42.2,135,5.8,.052),
            (45,142,4,.045),(42.5,156,5.7,.052),(44,169,6,.08)]
    profile(mesh, body, True, "pink", mirrored, 6)
    neck_start = len(mesh.faces)
    profile(mesh, neck, False, "pink", mirrored, 6)
    neck_end = len(mesh.faces)
    for sign in (-1, 1):
        wing = [(61,161,.8,.01),(69,154,6,.046),(78,154.5,6.3,.036),
                (92,165.5,.6,.009)]
        profile(mesh, wing, True, "pink", mirrored, 4, sign * .068)
    bill_start = len(mesh.faces)
    profile(mesh, [(34.5,132,2.7,.034),(32.7,136,4.1,.044),
                   (32,141,3.7,.034),(32.4,148,2.1,.022)], False, "bill", mirrored, 5)
    profile(mesh, [(32.4,147.6,2.1,.023),(33.1,150.4,1.6,.016),(34.8,153,.45,.004)],
            False, "tip", mirrored, 4)
    for sign in (-1, 1):
        mesh.ellipsoid(*point(89 if mirrored else 38,128.8,.050 * sign),
                       .019,.019,.025,"eye",5,2)
    head_end = len(mesh.faces)
    foot = point(61 if mirrored else 66, 224, -.033)
    head = point(64 if mirrored else 63, 173, -.033)
    mesh.segment(foot, head, .0138, "stake", 5)
    canvas = source_canvas(values, image)
    plumage(mesh, name, canvas, mirrored, materials)
    # The flamingo curves in front of the rider; its neck stays joined at the breast.
    for i in (*range(neck_start, neck_end), *range(bill_start, head_end)):
        points, key, uv = mesh.faces[i]
        curved = []
        for x, y, z in points:
            bend = (.16 if mirrored else .20) * np.clip((z - .68) / .36, 0, 1)
            curved.append((x + bend, y + bend, z + 64 * bend / K))
        mesh.faces[i] = curved, key, uv
    mesh.smooth({name + "_" + key for key in ("feather", "eye", "bill")})

    idx = 19 if mirrored else 18
    ref, original = art[f"location_garden_goods_01_{9 if mirrored else 8}"]
    rider = source_canvas(ref, original)
    stock = source_canvas(*art[f"location_garden_goods_01_{idx}"])
    u, v = gnome_stock.STAMPS[idx][0]
    ox = 35 if mirrored else 39
    rider[:, :, :3] = np.roll(stock, (141 - v, ox - u), axis=(0, 1))[:, :, :3]
    dx, dy = (15, -59) if mirrored else (-2, -55)
    observed = np.roll(canvas, (-dy, -dx), axis=(0, 1))
    delta = np.abs(observed[:, :, :3] - rider[:, :, :3]).mean(axis=2)
    matched = (delta < 26) & (observed[:, :, 3] > 180)
    rider[matched] = observed[matched]
    figure = bert.cast(name + "_rider", mirrored, ref, rider, materials,
                       stock=True, pigment_test=gnome_stock.red_pigment)
    height = .756 + (64 / K) * (.08 if mirrored else .04)
    depth = (dy + K * height) / 64
    mesh.add(figure.transformed(dx=depth + dx / 128, dy=depth - dx / 128, dz=height))
    return mesh, "Weathered red garden gnome riding a feathered pink flamingo on a slender iron stake"
