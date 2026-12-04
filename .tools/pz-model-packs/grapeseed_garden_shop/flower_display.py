"""Nine independently seated flowerpots, reconstructed from repeated source stamps."""

from math import cos, sin, sqrt, tau

import numpy as np
from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from source_fit import K, source_canvas

POSITIONS = {
    10: ((66,181),(42,172),(85,172),(22,163),(61,163),(106,162),(41,154),(82,153),(62,144)),
    11: ((65,180),(44,171),(82,172),(26,162),(61,163),(102,163),(43,154),(81,154),(63,145)),
    12: ((61,182),(38,173),(82,172),(16,163),(59,163),(102,162),(37,153),(79,153),(57,143)),
}
# Screen radius and vertical rise, in source pixels, including the recessed soil.
PROFILES = {
    10: ((6,0),(7.1,9.2),(9,10.0),(9,13),(6.7,10.4)),
    11: ((6,0),(7.2,9.0),(9,10.0),(9,12.5),(6.8,10.1)),
    12: ((8.5,0),(11.6,9.8),(6.8,17.1),(8.8,20.4),(6.4,18.5)),
}
# Flower centres and radii on the reconstructed stamp, plus their depth in pixels.
HEADS = {
    10: ((11,32.25,4,-2),(17,31,3,-6),(23.5,30,3.3,-4),(27.5,35,3,0),
         (11.5,37,3.6,3),(16.5,36.5,3.6,6),(22,37,2.7,4)),
    11: ((11,21.5,3,-3),(18.5,19.5,3.7,-5),(26.5,25,3.6,-3),(9,29,4,1),
         (19,28,4.48,1),(25.5,29,4,3),(16.5,33,3,6)),
    12: ((11,18.75,4.3,-3),(15,14.8,5.15,-4),(23,13.75,4.5,-6),(30.5,23,3.7,0),
         (9,27.4,4,3),(20,26.3,4.8,6),(27.5,29.2,4.25,4)),
}
SIDE = 64 * sqrt(2)
BASE_ROW = 55.1
AXIS = 18.8


def single_stamp(canvas, positions):
    padded = np.pad(canvas, ((0, 0), (19, 19), (0, 0)))
    copies = np.array([padded[y-57:y+2, x:x+39] for x, y in positions])
    # Repeated pixels isolate the casting even where another plant obscures a pot.
    difference = np.abs(copies[:, None, :, :, :3] - copies[None, :, :, :, :3]).mean(-1)
    votes = np.exp(-difference / 12).sum(1)
    best = (votes + np.linspace(.25, 0, len(copies))[:, None, None]).argmax(0)
    yy, xx = np.indices(best.shape)
    stamp = copies[best, yy, xx].copy()
    stamp[:, :, 3] = copies[:, :, :, 3].min(0)
    return stamp


def finishes(name, idx, stamp, materials):
    r, g, b, a = stamp.transpose(2, 0, 1)
    yy, xx = np.indices(r.shape)
    green = (g > r * 1.03) & (g > b * 1.06)
    bloom = ((r > g * 1.18) & (b > g * 1.06) if idx == 11 else
             (r > g * 1.05) & (g > b * 1.32))
    soil = (r > g * 1.04) & (g >= b) & (r < 108)
    if idx == 12:
        soil = (r < 82) & (g < 98) & (b < 76) & green
    if idx == 11:
        ceramic = (r > g * 1.18) & (g > b * 1.08)
    elif idx == 12:
        ceramic = (b >= r * .9) & (b >= g * .93)
    else:
        ceramic = (np.maximum.reduce([r,g,b]) - np.minimum.reduce([r,g,b]) < 36) & (r > 90)
    lip = 34 if idx == 12 else 41
    for key, mask in (("pot", ceramic & (yy >= lip)),
                      ("leaf", green & (yy < lip + 4)),
                      ("flower", bloom & (yy < lip)),
                      ("shoot", (green | bloom) & (yy < lip)),
                      ("soil", soil & (yy >= lip - 4) & (yy <= lip + 4) & (abs(xx - AXIS) < 7))):
        y, x = np.where(mask & (a > 160))
        near = np.array(nearest_pixels(list(zip(x, y)), 39, 59)).reshape(59, 39, 2)
        pixels = stamp[near[:, :, 1], near[:, :, 0], :3] * 1.09
        materials[name + "_" + key] = Image.fromarray(np.uint8(np.clip(pixels, 0, 255))).convert("RGBA")

    petals = np.asarray(materials[name + "_flower"])
    for j, (u, v, radius, _) in enumerate(HEADS[idx]):
        # Preserve the individual dark eye or coloured floret at the centre
        # of the cup as it turns away from the source camera.
        local = (abs(xx - u) <= 2) & (abs(yy - v) <= 2) & bloom & (a > 160)
        choices = np.argwhere(local)
        if len(choices):
            cy, cx = min(choices, key=lambda p: r[tuple(p)] + 9*np.hypot(p[1]-u,p[0]-v))
        else:
            cy, cx = round(v), round(u)
        samples = np.linspace(-radius, radius, 13)
        y, x = np.meshgrid(samples, samples, indexing="ij")
        patch = petals[np.rint(cy + y).astype(int), np.rint(cx + x).astype(int)]
        materials[f"{name}_heart{j}"] = Image.fromarray(patch)


def point(u, v, d):
    return ((u - AXIS + d) / 128, (d - u + AXIS) / 128, (BASE_ROW + d/2 - v) / K)


def face(mesh, points, key, depth=0):
    uv = []
    for x, y, z in points:
        d = 64 * (x + y)
        u = AXIS + 64 * (x - y)
        v = BASE_ROW + (depth + abs(d - depth))/2 - K * z
        uv.append((np.clip(u / 39, 0, 1), np.clip(v / 59, 0, 1)))
    mesh.face(points, key, uv)


def ceramic_wrap(name, idx, materials):
    field = np.asarray(materials[name + "_pot"])
    width, strip = 96, 8
    rows = []
    profiles = PROFILES[idx]
    for (r0, h0), (r1, h1) in zip(profiles, profiles[1:]):
        for f in np.linspace(0, 1, strip):
            radius = r0 + (r1 - r0) * f
            height = h0 + (h1 - h0) * f
            row = []
            for t in np.linspace(0, tau, width):
                # Transfer the clear front quarter around the pot. This avoids
                # wrapping a silhouette shadow or a neighbouring blossom onto its back.
                side = .74 * cos(2*t - tau/4)
                x = AXIS + radius * side
                y = BASE_ROW - height + .5 * radius * sqrt(1-side*side)
                row.append(field[min(round(y), field.shape[0]-1), round(x)])
            rows.append(row)
    materials[name + "_glaze"] = Image.fromarray(np.uint8(rows))


def pot(mesh, name, idx):
    sides = 8 if idx == 12 else 6
    rings = []
    for radius, rise in PROFILES[idx]:
        ring = []
        for i in range(sides):
            angle = i * tau / sides
            u, d = radius * cos(angle), radius * sin(angle)
            ring.append(point(AXIS + u, BASE_ROW + d/2 - rise, d))
        rings.append(ring)
    key = name + "_pot"
    face(mesh, rings[0][::-1], key)
    strips = len(rings)-1
    for band, (low, high) in enumerate(zip(rings, rings[1:])):
        for j in range(sides):
            k = (j + 1) % sides
            v0 = (band*8 + .5) / (strips*8)
            v1 = ((band+1)*8 - .5) / (strips*8)
            mesh.face((low[j], low[k], high[k], high[j]), name + "_glaze",
                      [(j/sides,v0),((j+1)/sides,v0),((j+1)/sides,v1),(j/sides,v1)])
    face(mesh, rings[-1], name + "_soil")
    return PROFILES[idx][-1][1]


def stem(mesh, name, root_height, head, j):
    u, v, radius, depth = head
    depth *= 1.36
    root = point(AXIS + (u - AXIS)*.26, BASE_ROW - root_height + .75 + depth*.10, depth*.20)
    center = np.array(point(u, v + .3, depth))
    rim = []
    cupped = j in (0, 5)
    sides = (4,3,4,4,3,4,3)[j] + (0 if cupped else 1)
    for k in range(sides):
        angle = k * tau / sides + j * .63
        lobe = (1.45 if k % 2 == 0 else 1.30) * radius
        x, y = lobe * cos(angle)/SIDE, lobe * sin(angle)/SIDE
        rise = (.48 if not cupped or k % 2 == 0 else .26) * radius/K
        tilt = -.67 * ((x-y)/sqrt(2) * (u-AXIS)/12 + (x+y)/sqrt(2) * (.55 + depth/16))
        rim.append(tuple(center + (x, y, tilt + rise)))
    heart = tuple(center + (0, 0, -.09 * radius/K))
    calyx = tuple(center - (0, 0, radius * 1.02 / K))
    uv = [(.5 + .47*cos(k*tau/sides + j*.63), .5 + .47*sin(k*tau/sides + j*.63))
          for k in range(sides)]
    for k in range(sides):
        n = (k + 1) % sides
        face(mesh, (calyx, rim[n], rim[k]), name + "_flower", depth)
        if cupped:
            mesh.face((rim[k], rim[n], heart), f"{name}_heart{j}", [uv[k],uv[n],(.5,.5)])
    if not cupped:
        mesh.face(rim, f"{name}_heart{j}", uv)

    # A separate tapered green shoot ends inside each short flower head.
    tip = center - (0, 0, radius * .64 / K)
    mid = np.array(root) * .45 + tip * .55
    angle = j * 2.399
    breadth = np.array((cos(angle), sin(angle), 0)) * .048
    ridge = np.array((-sin(angle), cos(angle), 0)) * .009
    a, b = mid + breadth + ridge, mid - breadth + ridge
    shell = [(root,a,b),(tip,b,a),(root,tip,a),(root,b,tip)]
    if np.dot(np.cross(a-root,b-root), tip-root) > 0:
        shell = [points[::-1] for points in shell]
    for points in shell:
        face(mesh, points, name + "_leaf", depth/2)


def leaf(mesh, name, soil_rise, u, v, depth):
    root = point(AXIS, BASE_ROW-soil_rise+.7, 0)
    end = point(u, v, depth)
    center = np.array(root) * .28 + np.array(end) * .72
    center[2] += .068
    axis = np.array(end) - root
    lateral = np.array([-axis[1], axis[0], 0])
    lateral *= .054 / np.linalg.norm(lateral)
    ridge = center + [0, 0, .045]
    ring = [center + lateral, ridge, center - lateral]
    for k in range(3):
        n = (k+1)%3
        face(mesh, (root, ring[n], ring[k]), name + "_leaf", depth/2)
        face(mesh, (ring[k], ring[n], end), name + "_shoot", depth/2)


def flower_unit(idx, name, values, image, materials):
    stamp = single_stamp(source_canvas(values, image), POSITIONS[idx])
    finishes(name, idx, stamp, materials)
    ceramic_wrap(name, idx, materials)
    unit = Mesh()
    rise = pot(unit, name, idx)
    for j, head in enumerate(HEADS[idx]):
        stem(unit, name, rise, head, j)
    if idx == 11:
        for u,v,d in ((2.6,29.0,-3),(6.8,42.5,3),(30.8,40.3,4)):
            leaf(unit, name, rise, u, v, d)
    unit.smooth({name + "_glaze"})
    return unit


def make(name, props, values, image, materials):
    idx = int(name.rsplit("_", 1)[1])
    unit = flower_unit(idx,name,values,image,materials)
    mesh = Mesh()
    z = int(props["Surface"]) * 2.4494896 / 96
    for col, row in POSITIONS[idx]:
        u = col - 19 + AXIS
        v = row - 57 + BASE_ROW
        depth = (v - 224 + K*z) / 64
        side = (u - 64) / 128
        mesh.add(unit.transformed(dx=depth+side, dy=depth-side, dz=z))
    return mesh, "Nine individually seated flowerpots with recessed soil, flower clusters and original ceramic finishes"
