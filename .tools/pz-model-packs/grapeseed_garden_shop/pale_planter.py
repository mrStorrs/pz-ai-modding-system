"""Recessed pale timber planters with original side grain, rim and potting soil."""

import numpy as np
from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from source_fit import project, source_canvas

# Local origin of the unshifted box on the 2x canvas.
CENTER = (61., 223.)
HEIGHT = .676
SOIL = .580
OFFSETS = {13: (0, 0), 14: (-1, 2), 15: (0, 2)}


def filled_field(canvas, mask):
    y, x = np.where(mask)
    h, w = mask.shape
    near = np.array(nearest_pixels(list(zip(x, y)), w, h)).reshape(h, w, 2)
    return canvas[near[:, :, 1], near[:, :, 0], :3]


def finish(field):
    return Image.fromarray(np.uint8(np.clip(field * 1.08, 0, 255))).convert("RGBA")


def center(idx):
    du, dv = OFFSETS[idx]
    side = (CENTER[0] + du - 64) / 128
    depth = (CENTER[1] + dv - 224) / 64
    return depth + side, depth - side


def square(cx, cy, a, b, z):
    return [(cx-a, cy-b, z), (cx+a, cy-b, z), (cx+a, cy+b, z), (cx-a, cy+b, z)]


def shell(name, idx, canvas, soil_canvas, materials):
    cx, cy = center(idx)
    bottom = square(cx, cy, .430, .400, 0)
    rim = square(cx, cy, .430, .400, HEIGHT)
    opening = square(cx, cy, .357, .327, HEIGHT)
    soil = square(cx, cy, .357, .327, SOIL)
    mesh = Mesh()
    # Source 13..15 have identical box faces at their measured offsets. Sample
    # each original's broad front faces and carry the grain to the opposite faces.
    rgb = canvas[:, :, :3]
    r, g, b = rgb.transpose(2, 0, 1)
    y, x = np.indices(r.shape)
    wood = (r > 136) & (r > g*1.07) & (g > b*1.12) & (canvas[:,:,3] > 180) & (y > 140)
    grain = filled_field(canvas, wood)
    for i in (1, 2):
        j = (i+1)%4
        start, end = np.array(bottom[i]), np.array(bottom[j])
        samples = []
        for z in np.linspace(.008, HEIGHT-.008, 52):
            row = []
            for f in np.linspace(.005, .995, 58):
                px, py, _ = start*(1-f) + end*f
                u, v = project((px, py, z))
                row.append(grain[int(v), int(u)])
            samples.append(row)
        materials[f"{name}_grain{i}"] = finish(np.array(samples))
    base = name + "_grain1"
    quad_uv = [(0,0),(1,0),(1,1),(0,1)]
    mesh.face(bottom[::-1], base, quad_uv)
    for i in range(4):
        j = (i+1)%4
        key = f"{name}_grain{1 if i%2 else 2}"
        mesh.face((bottom[i],bottom[j],rim[j],rim[i]),key,quad_uv)
        strip = []
        for t in np.linspace(.03,.97,7):
            start = np.array(rim[i])*(1-t) + np.array(opening[i])*t
            end = np.array(rim[j])*(1-t) + np.array(opening[j])*t
            row = []
            for f in np.linspace(.01,.99,46):
                u,v = project(start*(1-f) + end*f)
                row.append(grain[int(v),int(u)])
            strip.append(row)
        lip = f"{name}_rim{i}"
        materials[lip] = finish(np.array(strip))
        mesh.face((rim[i],rim[j],opening[j],opening[i]),lip,quad_uv)
        mesh.face((opening[i],opening[j],soil[j],soil[i]),key,[(0,.16),(1,.16),(1,.02),(0,.02)])
    depth_mask = (abs(x-(CENTER[0]+OFFSETS[idx][0]))/43 +
                  abs(y-(CENTER[1]+OFFSETS[idx][1]-45.5))/20.7 < .92)
    r,g,b,a = soil_canvas.transpose(2,0,1)
    dirt = (r > g*1.07) & (g > b*1.035) & (r < 145) & (a > 180)
    soil_face(mesh, soil, soil_canvas, dirt & depth_mask, name + "_soil", materials)
    return mesh


def soil_face(mesh, corners, canvas, mask, name, materials):
    field = filled_field(canvas, mask)
    first, right, _, far = np.array(corners)
    rows = []
    for t in np.linspace(.01,.99,36):
        row = []
        for s in np.linspace(.01,.99,36):
            u,v = project(first + s*(right-first) + t*(far-first))
            row.append(field[int(v),int(u)])
        rows.append(row)
    materials[name] = finish(np.array(rows))
    mesh.face(corners,name,[(0,0),(1,0),(1,1),(0,1)])


def make(name, values, image, art, materials):
    from . import conifer, planter_foliage

    idx = int(name.rsplit("_",1)[1])
    canvas = source_canvas(values,image)
    soil_canvas=canvas
    if idx==15:
        # The dense conifer hides the earth. The broadleaf box exposes the same bed.
        du,dv=OFFSETS[idx]
        soil_canvas=np.roll(source_canvas(*art["location_garden_goods_01_13"]),(dv,du),axis=(0,1))
    mesh=shell(name,idx,canvas,soil_canvas,materials)
    if idx==15:
        crown=conifer.make(name,canvas,materials)
    else:
        crown=planter_foliage.broad() if idx==13 else planter_foliage.grass()
        planter_foliage.paint(crown,name,canvas,materials)
    mesh.add(crown)
    species={13:"variegated broadleaf plant",14:"tall narrow-leaved canes",15:"trimmed evergreen"}
    return mesh, f"Pale grain-wrapped timber planter with recessed earth and a rooted {species[idx]}"
