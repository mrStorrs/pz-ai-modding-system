"""Six individually placed cactus pots on the upper wire shelf."""

from math import cos, pi, sin, sqrt, tau

import numpy as np

from model_geometry import Mesh
from source_fit import K
from .nursery_pallet import position
from .pale_planter import filled_field, finish


# Original stamp origins and fitted pot centers along/across the upper deck.
STOCK = ((71,85,.422,.083), (52,94,.1559,.092), (84,80,.6356,.085),
         (45,84,.234,.244), (58,79,.4388,.248), (72,75,.603,.247))
PROFILE = ((5.7,0), (7.4,10.6), (8.5,13.3), (6.75,13.3), (6.3,11.0))
# Each station records source column, row, depth and radius in pixels.
BRANCHES = (
    ((12,43,0,1.6),(11.5,32,.4,2.3),(10,4,-1,1.9),(10.8,0,-1,.45)),
    ((11.5,35,0,1.6),(6.4,29,2.4,1.75),(3,17,4,.95),(3.6,14,4,.28)),
    ((10.7,24,-.3,1.1),(7.5,19,-3,1.35),(6,8,-4,.46)),
    ((12.2,38,0,1.6),(16.6,30,1.7,1.85),(17.3,7,2.9,1.45),(16.9,4,2.9,.4)),
    ((17.5,24,2.2,.9),(15.1,21,5.6,1.45),(14.2,17.6,6,.48)),
)
SIDE = 64*sqrt(2)


def recovered_stamp(canvas):
    copies = np.stack([canvas[v:v+57,u:u+24] for u,v,_,_ in STOCK])
    # Different pots obscure different pixels. Agreement between copies
    # recovers the original stem stripes and the worn lip of the cream pot.
    votes = (np.abs(copies[:,None]-copies[None,:]).max(axis=4)<=3).sum(axis=1)
    y,x = np.indices(votes.shape[1:])
    return copies[votes.argmax(axis=0),y,x]


def ring(center,radius,sides):
    return [(center[0]+radius*cos(tau*j/sides)/SIDE,
             center[1]+radius*sin(tau*j/sides)/SIDE,center[2]) for j in range(sides)]


def textured_shell(mesh,rings,key,rows,base_material,top_material):
    sides = len(rings[0])
    mesh.face(rings[0][::-1],base_material,[(.5,0)]*sides)
    height = rows*(len(rings)-1)
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        start,end = (rows*i+.5)/height,(rows*(i+1)-.5)/height
        for j in range(sides):
            k = (j+1)%sides
            mesh.face((lo[j],lo[k],hi[k],hi[j]),key,
                      [(j/sides,start),((j+1)/sides,start),((j+1)/sides,end),(j/sides,end)])
    mesh.face(rings[-1],top_material)


def plant(canvas,materials):
    stamp = recovered_stamp(canvas)
    red,green,blue,alpha = stamp.transpose(2,0,1)
    y,x = np.indices(alpha.shape)
    ceramic = ((red>112)&(abs(red-green)<23)&(green>blue)&(red-blue<55)&
               (alpha>155)&(x>=5)&(x<=20)&(y>=39)&(y<56))
    soil = ((red>green*1.05)&(red<125)&(green>blue*1.12)&
            (y>=39)&(y<43)&(x>=7)&(x<=18))
    materials['rack_cactus_earth'] = finish(filled_field(stamp,soil)[38:43,7:19])
    clay = filled_field(stamp,ceramic)
    mesh = Mesh()
    rings = [ring((0,0,h/K),radius,6) for radius,h in PROFILE]
    side = .75*np.cos(np.linspace(0,tau,90)+pi/4)
    skin = []
    for start,end in zip(PROFILE,PROFILE[1:]):
        for radius,h in np.linspace(start,end,7):
            row = np.rint(52.5-h+radius*.5*np.sqrt(1-side**2)).astype(int)
            col = np.rint(12.7+side*radius).astype(int)
            skin.append(clay[row,col])
    materials['rack_cactus_cream'] = finish(np.array(skin))
    textured_shell(mesh,rings,'rack_cactus_cream',7,'rack_cactus_cream','rack_cactus_earth')
    plant_field = filled_field(stamp,(green>red*1.02)&(green>blue*1.35)&(y<43)&(alpha>170)&(x<20))
    side = .85*np.sin(np.linspace(0,2*tau,42))
    for i,stations in enumerate(BRANCHES):
        rings = []
        skin = []
        key = f'rack_cactus_stem_{i}'
        for u,v,d,radius in stations:
            center = ((u-12.7+d)/128,(d-u+12.7)/128,(53.+d*.5-v)/K)
            rings.append(ring(center,1.18*radius,3 if i in (1,2,4) else 4))
        for start,end in zip(stations,stations[1:]):
            for u,v,_,radius in np.linspace(start,end,10):
                row = np.rint(v+.48*radius*np.sqrt(1-side**2)).astype(int)
                col = np.rint(u+side*radius).astype(int)
                skin.append(plant_field[row,col])
        materials[key] = finish(np.array(skin))
        textured_shell(mesh,rings,key,10,key,key)
    return mesh


def stock(mesh,canvas,materials,point,slat_rise):
    unit = plant(canvas,materials)
    for u,v,along,across in STOCK:
        x,y,h = point(along,across,27+slat_rise*K)
        top_x,top_y = position(u+12.7,v+53,h)
        # Seat the pot between the wires while keeping its crown aligned to the sprite.
        for verts,key,uv in unit.faces:
            points = []
            for px,py,pz in verts:
                lean = min(1,max(0,(pz*K-13)/20))
                points.append((x+.94*px+(top_x-x)*lean,y+.94*py+(top_y-y)*lean,h+pz))
            mesh.face(points,key,uv)
