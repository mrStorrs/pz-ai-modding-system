"""Two full-size rose sprays in a weathered nursery trough."""

from hashlib import sha256
from math import cos, sin, sqrt, tau
from pathlib import Path

import numpy as np
from PIL import Image

from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_garden_shop.rose_rack import HEADS, SPRAYS
from source_assets import texturepack
from source_fit import K, source_canvas
from .nursery_trough import frame, position, world


STEM_UV = ((.5,.01),(.98,.99),(.02,.99))
LEAVES = "trough_rose_leaves"
BUD = "trough_rose_white"
STALK = "trough_rose_stalk"


def paint(materials):
    pack = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid/media/texturepacks/Tiles2x.pack")
    name = "vegetation_indoor_01_5"
    _,image = texturepack(pack,{name})[name]
    if sha256(image.tobytes()).hexdigest() != "7ffd144851463fff706c9ab8f85d6f6f60f210a68958aab21bcd989f1b3bfbd0":
        raise ValueError("Native rose spray artwork changed")
    stamp = np.asarray(image).astype(int)
    red,green,blue,alpha = stamp.transpose(2,0,1)
    yy,xx = np.indices(alpha.shape)
    leaves = finish(filled_field(stamp,(green>red*.98)&(green>blue*1.09)&(alpha>150)&(red<165)))
    materials[LEAVES] = leaves.crop((14,17,34,34))
    white = (alpha>155)&(abs(red-green)<25)&(abs(green-blue)<24)&(red>125)&(green>130)
    materials[BUD] = finish(filled_field(stamp,white))
    stalk = np.array(leaves.resize((16,16)))
    stalk[10:] = np.asarray(materials[BUD].resize((16,16)))[10:]
    materials[STALK] = Image.fromarray(stalk)
    for i,(u,v,radius,_,pink) in enumerate(HEADS):
        x = 58-u
        mask = (alpha>160)&(red>green*1.26)&(blue>green*1.10)&(abs(xx-x)<=radius+1)&(abs(yy-v)<=radius+1)
        if pink:
            mask &= green>50
        field = filled_field(stamp,mask)
        dy,dx = np.mgrid[-1:1:17j,-1:1:17j]
        key = f"trough_rose_{i}"
        materials[key] = finish(field[np.rint(v+dy*radius).astype(int),np.rint(x+dx*radius).astype(int)])
        calyx = np.array(leaves.resize((17,17)))
        calyx[10:] = np.asarray(materials[key])[:7]
        materials[key+"_calyx"] = Image.fromarray(calyx)


def point(offset,u,v,rise):
    # The indoor #5 spray mirrors the #4 landmarks measured on the florist rack.
    z = rise/K
    return np.array((*position(offset[0]+58-u,offset[1]+v,z),z))


def root_at(point):
    low = world(.06,.12,21,True)[:2]
    high = world(.94,.88,21,True)[:2]
    return np.array((*np.clip(point[:2],low,high),20.9/K))


def bloom(mesh,offset,i,head):
    u,v,rad,h,_ = head
    center = point(offset,u,v,21+h)
    target_y = (.012 if offset[0]==47 else -.01)+.14*cos(i*2.4+.4)
    # Vary depth along the source viewing ray while keeping roots inside the rim.
    shift = np.clip((target_y-center[1])*32,-3.5,3.5)
    low = max((world(.025,.065,21,True)[:2]-center[:2])*32)
    high = min((world(.975,.935,21,True)[:2]-center[:2])*32)
    shift = np.clip(shift,low,high) if low<high else .5*(low+high)
    center = point(offset,u,v,max(25.4,21+h+shift))
    if (offset[0],i) in ((16,7),(47,0)):
        # The outer blooms lean over the rim. Raise the cups and seat their stems inside the timber.
        center[2] += 3.2/K
    root = root_at(center)
    if (offset[0],i) in ((16,7),(47,0)):
        root[:2] = np.clip(root[:2],world(.12,.22,21,True)[:2],world(.88,.78,21,True)[:2])
    # Separate overlapping petals in depth without moving their stamped centers on screen.
    clearance = {(16,7):2.,(47,1):-1.,(47,6):1.,(47,7):8.}.get((offset[0],i),0.)
    center += clearance*np.array([1/64,1/64,1/K])
    normal = np.array([.27+.64*sin(i*2.4),.30+.66*cos(i*2.4),1.0])
    normal /= np.linalg.norm(normal)
    east = np.cross((0,0,1),normal)
    east /= np.linalg.norm(east)
    north = np.cross(normal,east)
    radius = rad*1.17/(64*sqrt(2))
    key = f"trough_rose_{i}"
    sides = 4 if rad<=4 else 5
    rings,coords = [],[]
    for scale,height,turn in ((.83,-.49,0),(1,.35,.22)):
        ring,uv = [],[]
        for j in range(sides):
            theta = tau*j/sides+.45*i+turn
            rim = scale*(east*cos(theta)+north*sin(theta))+normal*(height+.13*cos(3*theta+i))
            ring.append(center+radius*rim)
            uv.append((.5+.47*cos(theta),.5+.47*sin(theta)))
        rings.append(ring)
        coords.append(uv)
    low,lip = rings
    outer,inner = coords
    for j in range(sides):
        q = (j+1)%sides
        mesh.face((root,low[q],low[j]),key+"_calyx",STEM_UV)
        mesh.face((low[j],low[q],lip[q],lip[j]),key,(outer[j],outer[q],inner[q],inner[j]))
        mesh.face((lip[j],lip[q],center-normal*.15*radius),key,(inner[j],inner[q],(.5,.5)))
    return root


def undergrowth(mesh,length):
    mid = np.array(world(length,.50,21,True))
    edge,peak = [],[]
    for j in range(10):
        theta = tau*j/10
        delta = np.array([.263*cos(theta),.198*sin(theta),0])*(1+.09*cos(5*theta))
        edge.append(root_at(mid+delta))
        peak.append(root_at(mid+delta*.92)+[0,0,(5.3+1.65*sin(3*theta))/K])
    for j in range(10):
        q = (j+1)%10
        mesh.face((edge[j],edge[q],peak[q],peak[j]),LEAVES,((.05,.95),(.95,.95),(.95,.05),(.05,.05)))
        mesh.face((peak[j],peak[q],mid+[0,0,9/K]),LEAVES,((.02,.95),(.98,.95),(.45,.05)))


def fillers(mesh,offset,roots):
    for parent,buds in SPRAYS:
        last = roots[parent]
        for u,v,h in buds:
            center = point(offset,u,v,22.2+h)
            # A tilted bud cap faces away from the preceding stem even on drooping sprays.
            axis = center-last
            axis /= np.linalg.norm(axis)
            side = np.cross(axis,(1,0,0))
            side /= np.linalg.norm(side)
            across = np.cross(axis,side)
            ring = [center+.019*(side*cos(tau*j/3)+across*sin(tau*j/3)) for j in range(3)]
            for j in range(3):
                mesh.face((last,ring[(j+1)%3],ring[j]),STALK,STEM_UV)
            mesh.face(ring,BUD,((.25,.25),(.75,.25),(.5,.75)))
            last = center-.004*axis


def make(name,values,image,materials):
    mesh = frame(name,source_canvas(values,image),materials,mirrored=True)
    paint(materials)
    for offset,length in (((16,169),.26),((47,178),.74)):
        roots = [bloom(mesh,offset,i,head) for i,head in enumerate(HEADS)]
        undergrowth(mesh,length)
        fillers(mesh,offset,roots)
    return mesh,"Two planted sprays with sixteen wrapped rose cups, cream filler buds and a weathered timber trough"
