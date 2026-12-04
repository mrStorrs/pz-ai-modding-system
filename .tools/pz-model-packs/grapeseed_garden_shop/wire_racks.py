"""Tabletop wire plant racks reconstructed from the feet, rails and stock in the source."""

import numpy as np
from PIL import Image

from model_geometry import Mesh
from source_fit import K, source_canvas
from . import bonsai_rack, cactus_rack, flower_display, patterned_vases, rose_rack
from .nursery_pallet import position
from .pale_planter import filled_field, finish


# Near foot is the common origin of the long and short edges.
FRAMES = {32: ((63.5,183.5), False), 33: ((42.5,173.5), True), 34: ((85.5,172.5), False), 35: ((60.5,182.5), True), 36: ((62.5,183.5), False), 37: ((41.5,173.5), True)}
# Distances along and across the deck from the near foot.
FLOWERS = {
    32: (((.565,.120),(.331,.118),(.099,.132)), ((.568,.125),(.334,.125),(.099,.151))),
    33: (((.301,.152),(.548,.152)), ((.128,.154),(.361,.115),(.598,.130))),
}


def wire_material(canvas, x, foot):
    # The unobstructed length of a front leg supplies the dark painted finish.
    sample=canvas[foot-38:foot+1,x-1:x+2,:]
    r,g,b,a=sample.transpose(2,0,1)
    metal=(a>160)&(r<90)&(abs(r-g)<12)&(abs(g-b)<12)
    strip=[]
    for row,mask in zip(sample,metal):
        if mask.any():
            strip.append(np.median(row[mask,:3],axis=0))
    pixels=np.repeat(np.array(strip)[:,None,:],4,axis=1)
    return Image.fromarray(np.uint8(np.clip(pixels*1.09,0,255))).convert("RGBA")


def frame(idx,z,material):
    (u,v),west=FRAMES[idx]
    direction=1 if west else -1
    mesh=Mesh()
    def point(length,width,h):
        col=u+direction*64*(length-width)
        row=v-64*(22*length/46+11*width/21)
        x,y=position(col,row,z)
        return x,y,z+h/K
    def wire(start,end,radius):
        mesh.segment(point(*start),point(*end),radius,material,4 if idx in (34,35,37) else 5)
    length,width=46/64,21/64
    for end in (0,length):
        for side in (0,width):
            inset=.026 if side==0 else -.026
            wire((end,side,0),(end,side,43),.012)
            wire((end,side,43),(end,side+inset,45.5),.012)
        wire((end,.026,45.5),(end,width-.026,45.5),.012)
    for level in (7.,27.):
        for side in (0,width):
            for height in (level,level+5):
                wire((0,side,height),(length,side,height),.013)
        first_slat=len(mesh.faces)
        for offset in (0,4.5,8.5,12.5,17,21,25,29,33,37.5,41.5,46):
            along=offset/64
            wire((along,0,level),(along,width,level),.011)
    slat_top = max(p[2] for corners,_,_ in mesh.faces[first_slat:] for p in corners)
    return mesh,point,slat_top - z - 27/K


def rack_flowers(art,materials):
    ref="location_garden_goods_01_10"
    key="wire_rack_flowers"
    values,image=art[ref]
    unit=flower_display.flower_unit(10,key,values,image,materials)
    stamp=flower_display.single_stamp(source_canvas(values,image),flower_display.POSITIONS[10])
    r,g,b,a=stamp.transpose(2,0,1)
    yy,xx=np.indices(r.shape)
    foliage=(g>b*1.22)&(a>170)&(yy<=41)&(yy>=26)&(xx>=6)&(xx<=31)
    field=filled_field(stamp,foliage)
    materials[key+"_flower"]=finish(field)
    for j,(u,v,radius,_) in enumerate(flower_display.HEADS[10]):
        # The green sepals and shadows around the yellow florets remain
        # visible on both the side of the flower and the rim of its cup.
        axis=np.linspace(-radius,radius,13)
        x,y=np.meshgrid(axis,axis)
        materials[f"{key}_heart{j}"]=finish(field[np.rint(v+y).astype(int),np.rint(u+x).astype(int)])
    return unit


def make(idx,props,values,image,art,materials):
    z=int(props["Surface"])*2.4494896/96
    near,_=FRAMES[idx]
    key=f"garden_wire_{idx}"
    canvas=source_canvas(values,image)
    materials[key]=wire_material(canvas,int(near[0]),int(near[1]))
    mesh,point,slat_rise=frame(idx,z,key)
    if idx==34:
        for unit,along,across in ((rack_flowers(art,materials),.587,.18),
                                  (bonsai_rack.make(canvas,materials),.233,.194)):
            x,y,h=point(along,across,27+slat_rise*K)
            mesh.add(unit.transformed(dx=x,dy=y,dz=h))
        return mesh,"A branched bonsai in its shallow tray beside a white nursery pot of yellow flowers"
    if idx==35:
        cactus_rack.stock(mesh,canvas,materials,point,slat_rise)
        return mesh,"Six cream nursery pots with individual branching cacti on a two-tier wire rack"
    if idx==37:
        rose_rack.stock(mesh,canvas,materials,point,slat_rise)
        return mesh,"Eight pink and crimson roses with five white sprays on a dark wire rack"
    if idx==36:
        unit=patterned_vases.make(canvas,materials)
        for along,across in ((.5532,.1673),(.1463,.1510)):
            x,y,h=point(along,across,27+slat_rise*K)
            mesh.add(unit.transformed(dx=x,dy=y,dz=h))
        return mesh,"Painted wire rack with two blue-banded ceramic vases of orange flowers"
    unit=rack_flowers(art,materials)
    # Shorter stems on the lower tier leave room under the upper deck.
    unit.faces=[([(x*.93,y*.93,h) for x,y,h in vertices],mat,uv)
                for vertices,mat,uv in unit.faces]
    lower=unit.transformed()
    lower.faces=[([(x,y,.86*h-.34*max(0,h-13/K)) for x,y,h in vertices],mat,uv)
                 for vertices,mat,uv in lower.faces]
    for level,stock,pots in zip((7.,27.),FLOWERS[idx],(lower,unit)):
        for along,across in stock:
            x,y,h=point(along,across,level+slat_rise*K)
            mesh.add(pots.transformed(dx=x,dy=y,dz=h))
    return mesh,"Two-tier painted wire tabletop rack with yellow flowers in individual white nursery pots"
