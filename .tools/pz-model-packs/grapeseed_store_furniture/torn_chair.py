"""Scuffed armchair with exposed stuffing, a green can and crushed floor litter."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import project, source_canvas
from .source import crop_sampled_materials


def make(name,values,image,textures,mesh):
    for i,(pts,role,uv) in enumerate(mesh.faces):
        mesh.faces[i]=[(x*1.115-.031,y*1.065-.013,z*.984) for x,y,z in pts],role,uv
    def can(start,end,radius,role):
        count=len(mesh.faces)
        mesh.segment(start,end,radius,role,sides=10)
        for i in range(count,len(mesh.faces)):
            pts,key,uv=mesh.faces[i]
            if i==count+1:
                angles=np.arange(10)*2*np.pi/10
                uv=[((5.5+3.1*np.sin(t))/11,(5.5-1.55*np.sin(t)-3.75*np.cos(t))/11) for t in angles]
                mesh.faces[i]=pts,"open_end",uv
            elif i==count:
                mesh.faces[i]=pts,"metal",uv
            else:
                u=(i-count-2)/10
                mesh.faces[i]=pts,role,[(u,.04),(u+.10,.04),(u+.10,.96),(u,.96)]
    can((-.139,-.291,.860736),(.036,-.291,.860736),.045,"green")
    can((.245,.478,.034),(.254,.382,.034),.034,"yellow")
    can((.343,.196,.030),(.402,.231,.030),.030,"green")
    c=source_canvas(values,image)
    r,g,b,a=c.transpose(2,0,1)
    yy,xx=np.indices(a.shape)
    solid=a>175
    green=solid&(g>r*1.07)&(yy<157)&(xx>65)&(xx<91)
    cans=(xx>=68)&(xx<=89)&(yy<=156)
    floor_litter=(yy>232)&(xx>46)&(xx<82)
    fabric=solid&~cans&~floor_litter&(r>g*1.03)&(r>b*1.15)
    textures[name+"observed"]=finish(filled_field(c,fabric))
    textures[name+"cloth"]=finish(c[193:202,94:104,:3])
    textures[name+"wood"]=finish(c[239:242,64:67,:3])
    textures[name+"open_end"]=finish(c[146:158,78:90,:3])
    for key,mask in {
        "green":green,
        "yellow":solid&floor_litter&(r>95)&(g>b*1.4)&(r>g*1.12),
        "metal":solid&cans&(abs(r-g)<10)&(abs(g-b)<14)&(g>79),
    }.items():
        y,x=np.where(mask)
        rect=np.s_[y.min():y.max()+1,x.min():x.max()+1]
        textures[name+key]=finish(filled_field(c[rect],mask[rect]))
    for i,(pts,role,old_uv) in enumerate(mesh.faces):
        pts=[(1.05*x-.01,.9175*y,.955*z) for x,y,z in pts]
        p=np.asarray(pts)
        normal=np.cross(p[1]-p[0],p[2]-p[0])
        if role in ("green","yellow","metal","open_end"):
            key=role
            uv=old_uv
        elif role.endswith("wood"):
            key="wood"
            uv=old_uv
        elif np.dot(normal,(1,1,.8165))>0:
            key="observed"
            uv=[(u/128,v/256) for u,v in map(project,pts)]
        else:
            key="cloth"
            axes=[j for j in range(3) if j!=np.argmax(abs(normal))]
            field=p[:,axes]
            uv=(.04+.92*(field-field.min(axis=0))/np.maximum(np.ptp(field,axis=0),.001)).tolist()
        mesh.faces[i]=pts,name+key,uv
    crop_sampled_materials(mesh,textures)
    return mesh,"Torn orange armchair with exposed upholstery stuffing and three separate cans"
