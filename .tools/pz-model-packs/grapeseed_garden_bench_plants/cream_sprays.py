"""Cream nursery sprays and their companion broadleaf shrub, from registered half-scale stamps."""

from functools import cache
from hashlib import sha256
from math import cos, sin, tau
from pathlib import Path

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_assets import texturepack
from source_fit import K, project, source_canvas
from .nursery_trough import frame, position, world

FLOWERS = ((11,12.67),(27,18),(18.33,4.67),(30.33,4.67),(23.67,7.67),(15,9.5),
           (16.5,16.5),(8,18),(11,3.5),(31,9),(21.5,16.5),(13,8))
DARK_LEAVES = ((5,4,-7),(12,1,-6),(22,1,-5),(28,4,-5),(32,2,-5),(41,8,-3),(45,9,-3),
               (48,15,-1),(37,15,1),(31,12,0),(24,14,0),(16,13,0),(8,13,-1),(2,20,0),
               (10,21,2),(19,20,3),(27,21,4),(35,23,4),(43,24,5),(17,30,7),(24,32,8))
SPRAY_LEAVES = ((6,3,-4),(20,0,-3),(25,3,-2),(35,11,0),(40,20,2),(9,21,3))
DIGESTS = {9:"6fe4ff4b4b917348c93811ebaf775f35323ba7ced1b9a0cc2f3f5c467a6e93ac",
           11:"8a16e8d06515b18dd0954081644aa5b038fc59c1349f2392cfba60a1a18d57bc",
           12:"2e0fd92c4e7576f42b478f9aca446840e99fb5cfaf768018be048127d546d042"}


@cache
def stamp(number):
    pack = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid/media/texturepacks/Tiles2x.pack")
    name = f"vegetation_foliage_01_{number}"
    _,image = texturepack(pack,{name})[name]
    if sha256(image.tobytes()).hexdigest() != DIGESTS[number]:
        raise ValueError(f"Source nursery foliage changed: {name}")
    return np.asarray(image)[::2,::2].astype(int)


def plant(mesh, materials, number, offset, mirrored, core_sides=None):
    source = stamp(number)
    red,green,blue,alpha = source.transpose(2,0,1)
    rows,cols = red.shape
    key = f"nursery_foliage_{number}"
    materials[key] = finish(filled_field(source,(alpha>160)&(green>red*.90)&(green>blue*1.1)&(red<180)))
    flowering = number==11
    rx,ry,height = (.24,.16,9.) if flowering else (.27,.21,23.)
    uc,vc = (22,25) if flowering else (25,31)
    ox,oy = offset
    cx,cy = position(ox+uc,oy+vc,21/K)
    root = np.array((cx,cy,20.7/K))
    corners = np.array([world(.027,.067,0,mirrored)[:2],world(.973,.933,0,mirrored)[:2]])
    lower,upper = corners.min(0)+.003,corners.max(0)-.003

    def face(points, material=key):
        coords = []
        for point in points:
            u,v = project(point)
            coords.append(np.clip(((u-ox)/cols,(v-oy)/rows),.001,.999))
        mesh.face(points,material,coords)

    def wrapped(points):
        coords = []
        for x,y,z in points:
            dx,dy = (x-cx)/rx,(y-cy)/ry
            angle = np.arctan2(dy,dx)-tau/8
            radius = np.hypot(dx,dy)
            u = uc-cols*.46*radius*(2/np.pi)*np.arcsin(np.sin(angle))
            v = vc-(z*K-21)+rows*.17*radius*abs(cos(angle))
            coords.append(np.clip((u/cols,v/rows),.001,.999))
        mesh.face(points,key,coords)

    sides = core_sides or (9 if flowering else 12)
    rings = []
    for scale,h in ((.48,20.7),(1.,24.5),(.40,21+height*.92)):
        ring = []
        for j in range(sides):
            angle = j*tau/sides
            radius = scale*(1+.054*cos(3*angle)+.045*sin(5*angle))
            z = h+(1.2*cos(3*angle)+.8*sin(5*angle) if h>25 else 0.)
            xy = np.array([cx+rx*radius*cos(angle),cy+ry*radius*sin(angle)])
            if h<=24.5:
                xy = xy.clip(lower,upper)
            ring.append((*xy,z/K))
        rings.append(ring)
    base_center = np.mean(rings[0],axis=0)
    for j in range(sides):
        k = (j+1)%sides
        face((rings[0][k],rings[0][j],base_center))
        for low,high in zip(rings,rings[1:]):
            wrapped((low[j],low[k],high[k],high[j]))
        wrapped((rings[-1][j],rings[-1][k],(cx,cy,(22+height)/K)))

    for u,v,depth in SPRAY_LEAVES if flowering else DARK_LEAVES:
        rise = 21+vc-v+depth
        x,y = position(ox+u,oy+v,rise/K)
        tip = np.array((x,y,rise/K))
        delta = tip-root
        anchor = root+delta*.28
        anchor[:2] = anchor[:2].clip(lower,upper)
        direction = np.array((delta[0],delta[1],0))
        direction /= max(.01,np.linalg.norm(direction))
        across = np.array((-direction[1],direction[0],0))*(.020 if flowering else .038)
        shoulder = anchor+(tip-anchor)*.60+(0,0,.013)
        left,right = shoulder-across,shoulder+across
        for points in ((anchor,left,right),(left,tip,right),(anchor,right,tip),(anchor,tip,left)):
            face(points)
    if not flowering:
        return
    petals = key+"_petals"
    materials[petals] = finish(filled_field(source,(alpha>160)&(red>180)))
    for j,(u,v) in enumerate(FLOWERS):
        h = 21+(vc-v)*.90+3.6
        x,y = position(ox+u,oy+v,h/K)
        tip = np.array((x,y,h/K))
        base = root+(tip-root)*.22
        base[:2] = base[:2].clip(lower,upper)
        base[2] = 22/K
        axis = tip-base
        axis /= np.linalg.norm(axis)
        normal = np.cross(axis,(1,0,0))
        normal /= np.linalg.norm(normal)
        across = np.cross(axis,normal)
        collar = tip-axis*.016
        radius = .014 if j in (5,6,9,11) else .022
        rim = [collar+radius*(normal*cos(q*tau/3)+across*sin(q*tau/3)) for q in range(3)]
        for q in range(3):
            k = (q+1)%3
            face((base,rim[k],rim[q]))
            face((rim[q],rim[k],tip+.016*axis),petals)


def make(name,values,image,materials):
    source = source_canvas(values,image)
    mesh = frame(name,source,materials,mirrored=True)
    for number,offset in ((11,(21,170)),(12,(39,176)),(11,(62,189))):
        plant(mesh,materials,number,offset,True)
    return mesh,"Two cream flowering sprays around a broadleaf shrub in a worn timber trough"
