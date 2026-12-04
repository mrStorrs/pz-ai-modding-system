"""Rimmed nursery vessels with the fluting, glaze and soil of the original empty pots."""

from functools import cache
from hashlib import sha256
from math import cos, sin, tau
from pathlib import Path

import numpy as np

from grapeseed_garden_shop.nursery_pallet import position
from grapeseed_garden_shop.pale_planter import finish, filled_field
from model_geometry import Mesh
from source_assets import texturepack
from source_fit import K


DIGESTS = {
    "d_plants_1_64":"ae7b25fbd13bf44c0c6a69b3d1a90afca509216bb86d4f10f2744e848ba087e0",
    "vegetation_indoor_01_33":"1cb43fefbec5a70fb11d00ad9fda7358dce0e3abf917fd4da5e7c881f49c9011",
    "vegetation_indoor_01_34":"6e12a52ddac643d3227d27d005a8849f15d16ef0ff9d4691f60d9664f0060e82",
    "vegetation_indoor_01_35":"0b04c8813b0848b2f418a7ffcb5624df9ee5f9e30cb5f47cd216bafa5281fdfd",
    "vegetation_indoor_01_36":"b2e5c949ddcadfef198798dc721a9d7b46aedf0e9d1b5ec98a56e849a119bb91",
    "vegetation_indoor_01_37":"a57d2d427aa46d0992b54cad288430dd46dc4349598acdc482f53dee45378f63",
    "vegetation_foliage_01_13":"0a9dd56a987840b0a82d2af460f57fa4a4d96031a27f960cddaa4624dd93a7cf",
    "vegetation_foliage_01_1":"300ee9ac8319c212b33803dc20c389840b35da480f8c068eea8b3c9c991082ec",
}


@cache
def native(name):
    path = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid/media/texturepacks/Tiles2x.pack")
    _,image = texturepack(path,{name})[name]
    if sha256(image.tobytes()).hexdigest()!=DIGESTS[name]:
        raise ValueError(f"Nursery source artwork changed: {name}")
    return np.asarray(image).astype(int)


def pot(kind,origin,materials,sides=14):
    stamp = native(f"vegetation_indoor_01_{kind}")
    y,x = np.where(stamp[:,:,3]>170)
    source = stamp[y.min():y.max()+1,x.min():x.max()+1]
    h,w = source.shape[:2]
    cx = (w-1)/2
    if kind in (33,35,36):
        width,depth,du,dv,height = 1.,1.08,.64,-.45,1.084
        cv = 43.9
        levels = ((13.9,0),(15.4,2.3),(18.6,25.8),(19.8,28.1),(19.8,30.1),(17.3,30.1),(16.5,25.7))
        if kind==36:
            levels = ((13.9,0),(15.4,2.3),(17.1,22.5),(19.7,23.8),(19.8,30.1),(17.3,30.1),(16.5,25.7))
    elif kind==37:
        width,depth,du,dv,height = 1.,1.272,.55,1.28,1.
        cv = 43.9
        levels = ((15.12,0),(16.63,2.4),(18.57,23.99),(19.85,26.29),(19.85,32.29),(17.4,32.29),(16.4,26.4))
    else:
        width,depth,du,dv,height = 1.045,1.075,.72,1.44,1.147
        cv = 40.6
        levels = ((14.6,0),(15.7,2.0),(18.7,26.5),(18.7,28.0),(16.6,28.0),(16.1,23.6))
    uc,vc = origin[0]+x.min()+cx+du,origin[1]+y.min()+cv+dv
    red,green,blue,alpha = source.transpose(2,0,1)
    earth = (red>green*1.06)&(green>blue*1.08)&(alpha>165)
    if kind in (35,37):
        yy,xx = np.indices(red.shape)
        earth &= (((xx-cx)/16.5)**2+((yy-16.4)/10.1)**2<1)&(red<green*1.28)
    pigment = (alpha>175)&(~earth)
    wall = filled_field(source,pigment)
    dirt = filled_field(source,earth)
    mesh = Mesh()
    rings = []
    angles = np.arange(sides)*tau/sides
    for radius,rise in levels:
        z = height*rise/K
        rings.append([(*position(uc+width*radius*cos(a),vc-height*rise+.50*depth*radius*sin(a),z),z) for a in angles])
    key = f"nursery_{kind}_shell"
    pixels = []
    for i,((r0,z0),(r1,z1)) in enumerate(zip(levels,levels[1:])):
        for t in np.linspace(0,1,9):
            radius = (1-t)*r0+t*r1
            rise = (1-t)*z0+t*z1
            row = []
            for a in np.linspace(0,tau,97):
                depth = sin(a)
                if i<len(levels)-3:
                    depth = abs(depth)
                elif i==len(levels)-2:
                    depth = -abs(depth)
                u = int(np.clip(round(cx+radius*cos(a)),0,w-1))
                v = int(np.clip(round(cv-rise+.69*radius*depth),0,h-1))
                row.append(wall[v,u])
            pixels.append(row)
        v0,v1 = (i*9+.5)/(9*(len(levels)-1)),(i*9+8.5)/(9*(len(levels)-1))
        if sides<8 and i in (0,len(levels)-4):
            continue
        start=i-1 if sides<8 and i in (1,len(levels)-3) else i
        if start<i:
            v0=(start*9+.5)/(9*(len(levels)-1))
        for j in range(sides):
            k = (j+1)%sides
            mesh.face((rings[start][j],rings[start][k],rings[i+1][k],rings[i+1][j]),key,
                      ((j/sides,v0),((j+1)/sides,v0),((j+1)/sides,v1),(j/sides,v1)))
    materials[key] = finish(np.array(pixels))
    mesh.face(rings[0][::-1],key,[(.5,.01)]*sides)
    rad,rise = levels[-1]
    a,b = np.meshgrid(np.linspace(-1,1,35),np.linspace(-1,1,27))
    soil = dirt[np.clip(np.rint(cv-rise+.69*rad*b).astype(int),0,h-1),
                np.clip(np.rint(cx+rad*a).astype(int),0,w-1)]
    materials[key+"_soil"] = finish(soil)
    mesh.face(rings[-1],key+"_soil",[(.5+.49*cos(a),.5+.49*sin(a)) for a in angles])
    return mesh,uc,vc,height*rise
