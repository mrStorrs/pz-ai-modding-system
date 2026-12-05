"""Stock overlays for the two service-side views of Estate 39's pub counter."""

import math

from PIL import Image
from model_geometry import Mesh
from estate_counters.pub_middle_counter import FACING, SCREEN_ANCHOR_PX


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ("robin_cooking01_30","robin_cooking01_31"):
        return None
    east = name.endswith("_30")
    facing = "E" if east else "S"
    mesh = Mesh()
    def material(label, rgb):
        key = name + "_" + label
        images[key] = Image.new("RGBA",(3,3),rgb+(255,))
        return key

    metal = material("tin",(119,119,105))
    paper = material("carton",(153,132,102))
    def item(x,y,z,w,h,style,rect):
        patch=image.crop(rect).convert("RGBA")
        colors=[p for p in patch.getdata() if p[3]>=180]
        rgb=tuple(sorted(p[i] for p in colors)[len(colors)//2] for i in range(3))
        body=material(f"body_{rect[0]}_{rect[1]}",rgb)
        key=body+"_label"
        patch.putdata([(*p[:3],255) if p[3]>=180 else (*rgb,255) for p in patch.getdata()])
        finish=Image.new("RGBA",(32,32),rgb+(255,))
        finish.paste(patch.resize((28,22),Image.Resampling.NEAREST),(2,5))
        images[key]=finish
        d=w*0.75
        start=len(mesh.faces)
        if style=="bottle":
            mesh.frustum(x,y,z,w*0.46,w*0.50,h*0.70,body,10)
            mesh.frustum(x,y,z+h*0.70,w*0.50,w*0.20,h*0.13,body,10)
            mesh.frustum(x,y,z+h*0.83,w*0.20,w*0.20,h*0.10,body,8)
            mesh.frustum(x,y,z+h*0.93,w*0.23,w*0.23,h*0.07,metal,8)
        elif style=="tin":
            mesh.frustum(x,y,z,w*0.46,w*0.46,h,body,12)
            mesh.frustum(x,y,z+h-0.008,w*0.48,w*0.48,0.010,metal,12)
        else:
            mesh.box(x-w/2,x+w/2,y-d/2,y+d/2,z,z+h,body)
            mesh.box(x-w/2,x+w/2,y-d/2,y+d/2,z+h,z+h+0.004,paper)
        if style=="box":
            for i in range(start,start+6):
                points,_,_=mesh.faces[i]
                if all(abs(p[1]-y-d/2)<1e-8 for p in points):
                    uv=[((p[0]-x)/w+0.5,1-(p[2]-z)/h) for p in points]
                    mesh.faces[i]=(points,key,uv)
        else:
            sides=10 if style=="bottle" else 12
            selected=[j for j in range(sides) if 0.45 < (j+0.5)*math.tau/sides < 2.69]
            for k,j in enumerate(selected):
                i=start+2+j
                points,_,_=mesh.faces[i]
                right,left=1-k/len(selected),1-(k+1)/len(selected)
                mesh.faces[i]=(points,key,[(right,1),(left,1),(left,0),(right,0)])
    if east:
        upper=[(-.29,.10,.18,.245,"bottle",(7,25,16,37)),(-.058,.11,.18,.246,"bottle",(25,18,33,29)),
               (.19,.07,.16,.242,"bottle",(32,10,37,20)),(-.18,-.10,.14,.23,"box",(16,11,21,18)),
               (.055,-.10,.15,.24,"box",(24,7,28,13))]
        lower=[(-.23,.12,.28,.17,"box",(4,45,19,54)),(.045,.10,.165,.171,"tin",(23,38,31,44)),
               (.252,.10,.165,.17,"tin",(34,34,41,39))]
    else:
        upper=[(-.285,.11,.18,.24,"bottle",(3,15,12,25)),(-.065,.08,.15,.225,"box",(19,13,25,23)),
               (.11,.10,.16,.24,"box",(28,15,34,24)),(.309,.08,.14,.228,"bottle",(39,29,45,39))]
        lower=[(-.29,.105,.143,.17,"tin",(6,33,12,42)),(-.115,.11,.14,.17,"tin",(17,32,22,40)),
               (.103,.12,.19,.115,"tin",(25,46,34,51)),(.302,.10,.159,.13,"box",(39,51,45,57))]
    for level, items in ((.512,upper),(.297,lower)):
        for x,y,w,h,style,rect in items:
            item(x,y,level,w,h,style,rect)
    du,dv=SCREEN_ANCHOR_PX[facing]
    return mesh.transformed(FACING[facing],(du/64+dv/32)/2,(dv/32-du/64)/2), "Labeled bottles, cartons and tins supported by both shelves of the pub service counter."
