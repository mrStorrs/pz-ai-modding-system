"""Printed topsoil sacks stacked in alternating courses on a nailed wooden pallet."""

from functools import cache
from hashlib import sha256
from pathlib import Path

import numpy as np

from model_geometry import Mesh
from source_assets import texturepack
from source_fit import K, project, source_canvas
from .nursery_pallet import position
from .pale_planter import filled_field, finish

STACKS = {42: (132., 6), 43: (115.7, 8), 44: (164.5, 2), 45: (100., 10)}
DECK = 12.8 / K
CORNERS = ((0, 0), (1, 0), (1, 1), (0, 1))
PACKETS = ((0, .604, 0, .396), (.604, 1, 0, .604),
           (.396, 1, .604, 1), (0, .396, .396, 1))


@cache
def deck_texture():
    media = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid/media")
    _, image = texturepack(media / "texturepacks/Tiles2x.pack", {"construction_01_5"})["construction_01_5"]
    if sha256(image.tobytes()).hexdigest() != "58d343f00bee940cb992c63843824a2f52dfb426d93b3fe45cfa45bec685c33f":
        raise ValueError("The source pallet artwork has changed")
    # The native plank stamp registers at (3,179) on all four Grapeseed sprites.
    pixels = np.zeros((256, 128, 4), dtype=float)
    pixels[179:, 3:125] = image
    red, green, blue, alpha = pixels.transpose(2, 0, 1)
    y = np.indices(alpha.shape)[0]
    wood = (red > green*1.03) & (green > blue*1.03) & (alpha > 170)
    return finish(filled_field(pixels, wood & (y <= 246))[176:251])


def pallet(mesh, name, source, materials):
    deck_key, skid_key = "topsoil_pallet_deck", name + "_skid"
    materials[deck_key] = deck_texture()
    red, green, blue, alpha = source.transpose(2, 0, 1)
    y = np.indices(alpha.shape)[0]
    worn = (red > green*1.10) & (green >= blue) & (alpha > 160) & (y >= 212)
    materials[skid_key] = finish(filled_field(source, worn)[210:256])
    x0, y0 = position(63, 180, DECK)
    x1, y1 = position(63.5, 241.6, DECK)

    def ring(left, right, back, front, rise):
        return [np.array((x0+(x1-x0)*s, y0+(y1-y0)*t, rise/K))
                for s, t in ((left, back), (right, back), (right, front), (left, front))]

    def paint(verts, key, side=None):
        origin, count = (176, 75) if key == deck_key else (210, 46)
        uv = []
        for x, y, z in verts:
            x = x1+x0-x if side == 3 else x
            y = y1+y0-y if side == 0 else y
            u, v = project((x, y, z))
            uv.append(np.clip((u/128, (v-origin)/count), .001, .999))
        mesh.face(verts, key, uv)

    for board in range(4):
        lo, hi = [ring(board/4+.001, (board+1)/4-.001, 0, 1, rise) for rise in (5.2, 12.8)]
        paint(hi, deck_key)
        paint(lo[::-1], skid_key)
        for j in range(4):
            k = (j+1) % 4
            face = np.array((lo[j], lo[k], hi[k], hi[j]))
            if j in (1, 3):
                paint(face, skid_key, j)
                continue
            center = face.mean(axis=0)
            rim = (face-center)*(.79, 1, .55)+center
            inset = rim.copy()
            inset[:, 1] += .018 if j == 0 else -.018
            for outer, inner in ((face, rim), (rim, inset)):
                for a in range(4):
                    b = (a+1) % 4
                    paint((outer[a], outer[b], inner[b], inner[a]), skid_key, j)
            paint(inset, skid_key, j)
    for back, front in ((0, .151), (.846, 1)):
        lo, hi = [ring(.015, .985, back, front, rise) for rise in (0, 5.2)]
        paint(lo[::-1], skid_key)
        paint(hi, skid_key)
        for j in range(4):
            k = (j+1) % 4
            paint((lo[j], lo[k], hi[k], hi[j]), skid_key, j)


def wrapper_textures(name, source, top, layers, materials):
    y, x = np.indices((layers*16, 124))
    along = (x+.5)/124
    for axis in (0, 1):
        u = 64 + (-62+62*along if axis == 0 else 62-62*along)
        v = top+31*(1+along)+(y+.5)/2
        sample = source[v.astype(int), u.astype(int)]
        red, green, blue, alpha = sample.transpose(2, 0, 1)
        wrapper = (alpha > 175) & (red > 64) & (blue > 68) & (red < green*1.14)
        materials[name+"_side"+str(axis)] = finish(filled_field(sample, wrapper))
    y, x = np.indices((128, 128))
    u = (64+.485*(x-y)).astype(int).clip(0, 127)
    v = (top+.245*(x+y)).astype(int)
    materials[name+"_top"] = finish(source[v, u, :3])
    materials[name+"_bottom"] = finish(source[229:232, 35:40, :3])


def point(s, t, height):
    x, y = position(64+62*(s-t), 180.4+31*(s+t), DECK)
    return x, y, DECK+height/K


def packet(mesh, name, footprint, layer, layers, thickness):
    left, right, back, front = footprint
    mirrored = (layers-1-layer) % 2 == 1

    def place(u, v, rise):
        if mirrored:
            s, t = back+(front-back)*u, left+(right-left)*v
        else:
            s, t = left+(right-left)*u, back+(front-back)*v
        return point(s, t, rise+layer*thickness)

    low = [place(.035+.93*u, .04+.92*v, 0) for u, v in CORNERS]
    high = [place(.018+.964*u, .025+.95*v, thickness) for u, v in CORNERS]
    # Flat, compressed lower courses keep the bulging seam without subdividing its corners.
    rounded = layer == layers-1
    belly = []
    for j, xy in enumerate(CORNERS):
        if rounded:
            for neighbor in (CORNERS[j-1], CORNERS[(j+1)%4]):
                u, v = np.array(xy)*.95+np.array(neighbor)*.05
                belly.append(place(.003+.994*u, .004+.992*v, thickness*.44))
        else:
            u, v = xy
            belly.append(place(.01+.98*u, .012+.976*v, thickness*.44))
    mesh.face(low[::-1], name+"_bottom")
    mapped = [(left+(right-left)*(.018+.964*u), back+(front-back)*(.025+.95*v))
              for u, v in ([(v,u) for u,v in CORNERS] if mirrored else CORNERS)]
    center = place(.5, .5, thickness+(.28 if layer == layers-1 else 0))
    if not rounded:
        mesh.face(high, name+"_top", mapped)
    for j in range(4):
        k = (j+1) % 4
        if rounded:
            mesh.face((high[j], high[k], center), name+"_top", [mapped[j], mapped[k], np.mean(mapped, axis=0)])
        horizontal = (right-left > front-back) != mirrored
        long_edge = (j % 2 == 0) == horizontal
        axis = int(not horizontal) if long_edge else int(horizontal)
        near_label = (axis == 0) != mirrored
        if long_edge:
            start, stop = (.412, .985) if near_label else (.012, .588)
        else:
            start, stop = (.014, .379) if near_label else (.623, .988)

        def uv(t, h):
            return (start+(stop-start)*(t if j < 2 else 1-t),
                    (layers-layer-.09-.83*h)/layers)

        key = name+"_side"+str(axis)
        a, b = (2*j+1, 2*k) if rounded else (j, k)
        mesh.face((low[j],low[k],belly[b],belly[a]), key, [uv(0,0),uv(1,0),uv(.95,.44),uv(.05,.44)])
        mesh.face((belly[a],belly[b],high[k],high[j]), key, [uv(.05,.44),uv(.95,.44),uv(1,1),uv(0,1)])
        if not rounded:
            continue
        mesh.face((low[j],belly[a],belly[2*j]), key, [uv(0,0),uv(.05,.44),uv(0,.44)])
        mesh.face((belly[2*j],belly[a],high[j]), key, [uv(0,.44),uv(.05,.44),uv(0,1)])


def center_folds(mesh, name, height):
    corners = ((.381,.381),(.619,.381),(.619,.619),(.381,.619))
    for j in range(4):
        a, b = np.array(corners[j]), np.array(corners[(j+1)%4])
        end = .5+((a+b)/2-.5)*.04
        points = (a, b, end)
        high = [point(*p, height-dz) for p, dz in zip(points, (1.,1.,3.9))]
        low = [point(*p, height-dz-.7) for p, dz in zip(points, (1.,1.,3.9))]
        uv = [np.clip(p, .396, .604) for p in points]
        mesh.face(high, name+"_top", uv)
        mesh.face(low[::-1], name+"_bottom")
        for k in range(3):
            q = (k+1)%3
            mesh.face((low[k],low[q],high[q],high[k]), name+"_top", [uv[k],uv[q],uv[q],uv[k]])


def make(name, values, image, materials):
    top, layers = STACKS[int(name.rsplit("_", 1)[1])]
    source = source_canvas(values, image)
    thickness = (180.4-top)/layers
    mesh = Mesh()
    pallet(mesh, name, source, materials)
    wrapper_textures(name, source, top, layers, materials)
    for layer in range(layers):
        for footprint in PACKETS:
            packet(mesh, name, footprint, layer, layers, thickness)
    center_folds(mesh, name, thickness*layers)
    return mesh, f"Four printed topsoil sacks per course on a recessed-end pallet, {layers} courses"
