"""Weathered timber trough registered to the original farm accessory artwork."""

from functools import cache
from hashlib import sha256
from pathlib import Path

import numpy as np

from grapeseed_garden_shop.nursery_pallet import position
from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_assets import texturepack
from source_fit import K, project


def pigment(source, mask):
    return finish(filled_field(source, mask)[165:252,10:114])


def uv(point):
    u,v = project(point)
    return np.clip(((u-10)/104,(v-165)/87),.001,.999)


@cache
def timber(mirrored):
    pack = Path("/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid/media/texturepacks/Tiles2x.pack")
    name = "location_farm_accesories_01_15" if mirrored else "location_farm_accesories_01_14"
    _,image = texturepack(pack,{name})[name]
    digest = ("f53b9539f994bdce1c38b713a4048db89162c2c00d7d36b29fec92ccd342c311" if mirrored else
              "ae9620eaee278cf77b10fd385d5d5188c37eaa223ce4ba53426dea73c4fc7db8")
    if sha256(image.tobytes()).hexdigest() != digest:
        raise ValueError("Source nursery trough artwork changed")
    canvas = np.zeros((256,128,4),int)
    u,v = (14,177) if mirrored else (13,179)
    canvas[v:v+image.height,u:u+image.width] = image
    red,green,blue,alpha = canvas.transpose(2,0,1)
    return pigment(canvas,(red>green*1.06)&(green>blue*1.04)&(alpha>170))


def world(length, width, rise, mirrored=False):
    u = 76.3-60*length+28*width
    v = 202.5+30*length+14*width-rise
    x,y = position(121.8-u if mirrored else u,v-2 if mirrored else v,rise/K)
    return x,y,rise/K


def ring(left,right,back,front,rise):
    return [(left,back,rise),(right,back,rise),(right,front,rise),(left,front,rise)]


def frame(name, source, materials, mirrored=False, olive_soil=False, placement=world):
    mesh = Mesh()
    wood = "nursery_trough_15_wood" if mirrored else "nursery_trough_14_wood"
    earth = name+"_soil"
    materials[wood] = timber(mirrored)
    red,green,blue,alpha = source.transpose(2,0,1)
    y,x = np.indices(alpha.shape)
    if mirrored:
        x,y = 121.8-x,y+2
    length = (2*(y-181.5)-(x-76.3))/120
    width = (2*(y-181.5)+(x-76.3))/56
    soil = ((length>.055)&(length<.945)&(width>.12)&(width<.88)&
            (red>green*1.08)&(green>blue*1.12)&(alpha>180))
    if mirrored or olive_soil:
        soil &= green<blue*2
    materials[earth] = pigment(source,soil)

    def face(vertices, key, side=None):
        if not mirrored:
            vertices = vertices[::-1]
        coords = [uv(placement(1-s if side==3 else s,1-t if side==0 else t,h,mirrored)) for s,t,h in vertices]
        mesh.face([placement(*p,mirrored) for p in vertices],key,coords)

    def join(low, high, inside=False):
        for i in range(4):
            j = (i+1)%4
            quad = [low[i],low[j],high[j],high[i]]
            face(quad[::-1] if inside else quad,wood,i)

    bottom = ring(.026,.974,.024,.976,7.2)
    apron = ring(.014,.986,.018,.982,16.4)
    edge = ring(0,1,0,1,16.6)
    rim = ring(0,1,0,1,23)
    inside = ring(.026,.974,.065,.935,23)
    bed = ring(.026,.974,.065,.935,21)
    face(bottom[::-1],wood)
    for low,high in ((bottom,apron),(apron,edge),(edge,rim)):
        join(low,high)
    for i in range(4):
        j = (i+1)%4
        face([rim[i],rim[j],inside[j],inside[i]],wood)
    join(bed,inside,True)
    face(bed,earth)
    for s in (.048,.952):
        for t in (.09,.91):
            toe_s = s+(-.022 if s<.5 else .022)
            toe_t = t+(-.11 if t<.5 else .11)
            if s>.5 and t>.5:
                toe_t += .080
                toe_s -= .010
            low = ring(toe_s-.033,toe_s+.033,toe_t-.068,toe_t+.068,0)
            high = ring(s-.029,s+.029,t-.057,t+.057,16.5)
            face(low[::-1],wood)
            join(low,high)
            face(high,wood)
    return mesh
