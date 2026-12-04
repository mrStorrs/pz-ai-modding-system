"""Flaking outdoor refuse container with a dark ribbed lid and one arched handle."""

import numpy as np
from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_store_furniture.source import crop_sampled_materials
from model_geometry import Mesh
from source_fit import project, source_canvas


def make(name,values,image,textures):
    n=int(name.rsplit("_",1)[1])
    east=n%2==0
    green=n>=42
    mesh=Mesh()
    cx,cy=-.010,.010
    def ring(z,rx,ry):
        return [(cx+x*rx,cy+y*ry,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    profile=[(0,.455,.465),(.012,.466,.474),(.425,.474,.478),(.435,.459,.466),
             (.447,.466,.474),(.815,.474,.478),(.826,.455,.463),(.840,.466,.474),
             (1.18,.466,.474),(1.18,.485,.492),(1.292,.485,.492),(1.307,.479,.486)]
    rings=[ring(*p) for p in profile]
    mesh.face(rings[0][::-1],"body")
    for lo,hi in zip(rings,rings[1:]):
        for j in range(4):
            k=(j+1)%4
            mesh.face([lo[j],lo[k],hi[k],hi[j]],"body" if j in (1,2) else "back")
    mesh.face(rings[-1],"rim")
    mesh.box(cx+.466,cx+.482,cy-.443,cy+.431,.55,.814,"body")
    mesh.box(cx-.435,cx+.435,cy-.438,cy+.438,1.307,1.337,"lid")
    for j in range(3):
        x=cx-.397+j*.268
        mesh.box(x,x+.258,cy-.406,cy+.397,1.337,1.348,"lid")
    for x in (-.209,-.023):
        mesh.box(x-.014,x+.014,.343,.375,1.348,1.407,"grip")
    mesh.box(-.223,-.009,.343,.375,1.407,1.429,"grip")

    def world(pts):
        dx=(.0078125 if green else 0)
        pts=[(x,y,z-.21*y*np.clip((z-.83)/.36,0,1)) for x,y,z in pts]
        return [(y-.03125+dx,x-.03125-dx,z) if east else (x+dx,y-dx,z) for x,y,z in pts]
    c=source_canvas(values,image)
    yy,xx=np.indices(c.shape[:2]);r,g,b,a=c.transpose(2,0,1);solid=a>180
    lid=solid&(abs(r-g)<14)&(abs(g-b)<13)&(yy<157)
    # Native grip bounds are mirrored between the two source facings.
    u=(128-xx if east else xx)-(1 if green else 0)
    v=yy+(2 if east else 0)
    grip_region=(u>=24)&(u<=44)&(v>=117+.48*(u-25))&(v<=130+.48*(u-25))
    hardware=grip_region&(r<68)&(abs(r-g)<12)
    cleaned=c.copy()
    donor_x=np.clip(xx+(-23 if east else 23),0,127)
    donor_y=np.clip(yy-(15 if n==43 else 16),0,255)
    cleaned[grip_region]=c[donor_y[grip_region],donor_x[grip_region]]
    chroma=(g>b+7)&(g>r-18)
    masks={"body":solid,"lid":lid|grip_region,
           "rim":solid&chroma&(v<164),"grip":solid&hardware}
    images={}
    for key,mask in masks.items():
        ys,xs=np.where(mask);l,t=xs.min(),ys.min();right,bottom=xs.max()+1,ys.max()+1
        field=cleaned if key=="lid" else c
        textures[name+key]=finish(filled_field(field[t:bottom,l:right],mask[t:bottom,l:right]))
        images[key]=(l,t,right-l,bottom-t)
    # Sample the visible side at native scale, bridging the raised side rail on the return.
    py,px=np.indices((112,60))
    heights=py/111*1.307
    side_y=cy-.418+.836*px/59
    def side_sample(z):
        x=cx+.467
        u=64+64*(x-side_y)
        v=224+32*(x+side_y)-78.383666*(z-.21*side_y*np.clip((z-.83)/.36,0,1))
        if east:
            u=128-u
            v=v-2
        return c[np.clip(np.rint(v).astype(int),0,255),np.clip(np.rint(u+green).astype(int),0,127),:3]
    visible=side_sample(heights)
    blend=np.clip((heights-.48)/.42,0,1)[:,:,None]
    patched=side_sample(.27+.18*blend[:,:,0])*(1-blend)+side_sample(.91+.14*blend[:,:,0])*blend
    visible=np.where(((heights>.48)&(heights<.90))[:,:,None],patched,visible)
    rim_sample=side_sample(1.21+.035*(heights-1.18)/.127)
    visible=np.where((heights>=1.18)[:,:,None],rim_sample,visible)
    textures[name+"back"]=finish(visible)
    for i,(pts,role,_) in enumerate(mesh.faces):
        p=np.asarray(pts)
        norm=np.cross(p[1]-p[0],p[2]-p[0])
        samples=pts
        if role=="back":
            axis=0 if abs(norm[1])>abs(norm[0]) else 1
            uv=[(.035+.93*(p[axis]-(cx if axis==0 else cy)+.495)/.99,
                 .015+.97*z/1.307) for p in pts for z in (p[2],)]
            wp=world(pts)
            mesh.faces[i]=(wp[::-1],name+role,uv[::-1]) if east else (wp,name+role,uv)
            continue
        if role=="body" and norm[2]<-0.95*np.linalg.norm(norm):
            samples=[(cx+.466,cy-.29+.46*(x-cx+.48)/.96,.09+.24*(y-cy+.49)/.98) for x,y,z in pts]
        if role=="rim":
            samples=[(cx+.477,cy-.30+.60*(x-cx+.48)/.96,1.197+.06*(y-cy+.49)/.98) for x,y,z in pts]
        l,t,w,h=images[role]
        uv=[(np.clip((u-l)/w,.003,.997),np.clip((v-t)/h,.003,.997)) for u,v in map(project,world(samples))]
        wp=world(pts)
        mesh.faces[i]=(wp[::-1],name+role,uv[::-1]) if east else (wp,name+role,uv)
    crop_sampled_materials(mesh,textures)
    return mesh,"Weathered refuse container with peeling upper panel, raised side rail and three-rib lid"
