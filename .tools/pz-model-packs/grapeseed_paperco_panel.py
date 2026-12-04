"""Small black panel with projecting upper and lower mounts from the Paper Co. sheet."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K,project,source_canvas

NAMES = ("location_gas_paperco_01_63",)


def make(owner,name,props,values,image,materials,source_art):
    canvas = source_canvas(values,image)
    mask = canvas[:,:,3]>135
    y,x = np.where(mask)
    left,top = x.min(),y.min()
    field = canvas[top:y.max()+1,left:x.max()+1]
    materials[name] = finish(filled_field(field,field[:,:,3]>135))
    mesh = Mesh()
    front = .47
    y0,y1 = front-(99.5-64)/64,front-(89.5-64)/64
    low = (224+32*(front+y0)-132.5)/K
    mesh.box(front-.083,front,y0,y1,low,low+35.5/K,name)
    yy,xx = np.indices(field.shape[:2])
    for height,offset in ((low+.006,-.060),(low+35.5/K-.006,.043)):
        base = (front-.036,y0+.087,height)
        bend = (base[0],base[1],height+offset)
        tip = (base[0],base[1]-.154,bend[2])
        hardware = name+("-upper" if offset>0 else "-lower")
        exposed = (yy<9) if offset>0 else ((yy>43)&(xx>10)&(yy>50-.48*(xx-10)))
        materials[hardware] = finish(filled_field(field,exposed&(field[:,:,3]>135)))
        mesh.segment(base,bend,.017,hardware,sides=6)
        mesh.segment(bend,tip,.015,hardware,sides=6)
        mesh.box(tip[0]-.017,tip[0]+.017,tip[1]-.016,tip[1]+.016,tip[2]-.021,tip[2]+.021,hardware)
    dark = name+"-back"
    edge = name+"-edge"
    materials[dark] = finish(field[18:43,7:14,:3])
    materials[edge] = finish(field[18:43,1:5,:3])
    for i,(pts,key,_) in enumerate(mesh.faces):
        ps = np.array(pts)
        painted = ps.copy()
        if i in (0,2,4):
            axes = (0,1) if i==0 else (0,2) if i==2 else (1,2)
            coords = ps[:,axes]
            uv = .05+.9*(coords-coords.min(axis=0))/np.ptp(coords,axis=0)
            mesh.faces[i] = pts,edge if i==2 else dark,uv
            continue
        uv = [tuple(np.clip(((u-left)/field.shape[1],(v-top)/field.shape[0]),.003,.997)) for u,v in map(project,painted)]
        mesh.faces[i] = pts,key,uv
    return mesh,"Black rectangular panel with a light worn edge and two projecting dark mounts"
