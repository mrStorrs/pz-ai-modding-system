"""Paper Co packing carton, blue crate, labelled parcel and metal canister."""

import math
import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project
from .source import crop_sampled_materials


def make(name,values,image,images,tabletop):
    mesh=Mesh()
    ox,oy=values[4:6]
    pixels=np.asarray(image,dtype=int)
    r,g,b,a=pixels.transpose(2,0,1)
    yy,xx=np.indices(a.shape)
    masks={"crate":(xx>19)&(xx<74)&(b>r*1.22)&(g>r*1.13),
           "card":(xx<61)&(yy>28)&(r>g+7)&(g>b+5),
           "binder":(xx>23)&(xx<47)&(yy>39)&(yy<52)&(b>r*1.4)&(b>g*1.28)&(r>60),
           "parcel":(xx>68)&(yy>14)&((b>=r-7)&(r>115)|(xx>94)&(r>g+12)),
           "metal":(xx>58)&(xx<75)&(yy>38)&(yy<66)&(abs(r-g)<18)&(r>45)}
    for key,mask in masks.items():
        images[name+key]=finish(filled_field(pixels,mask&(a>160)))

    images[name+"plain"]=finish(pixels[36:43,78:84,:3])

    def position(u,v,z):
        d=(ox+u-64)/64
        total=(oy+v-224+K*z)/32
        return (total+d)/2,(total-d)/2,z

    def paint(pts,key,src=None):
        uv=[]
        for point in pts if src is None else src:
            u,v=project(point)
            uv.append((np.clip((u-ox-.5)/(image.width-1),0,1),np.clip((v-oy-.5)/(image.height-1),0,1)))
        mesh.face(pts,name+key,uv)

    def shell(u,v,width,depth,profile,role,base=tabletop):
        x1,y1,_=position(u,v,base)
        x0,y0=x1-width/64,y1-depth/64
        rings=[]
        for inset,rise in profile:
            z=base+rise/K
            rings.append([(x0+inset,y0+inset,z),(x1-inset,y0+inset,z),
                          (x1-inset,y1-inset,z),(x0+inset,y1-inset,z)])
        paint(rings[0][::-1],role,rings[1][::-1])
        for band,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for i in range(4):
                j=(i+1)%4
                face=[lo[i],lo[j],hi[j],hi[i]]
                samples=[]
                for x,y,z in face:
                    if i==0:
                        y=y1+y0-y
                    if i==3:
                        x=x1+x0-x
                    samples.append((x,y,z))
                if role=="crate" and band in (0,4):
                    uv=[((x-x0)/(x1-x0) if i in (0,2) else (y1-y)/(y1-y0),
                         np.clip((z-base)*K/20,0,1)) for x,y,z in face]
                    mesh.face(face,name+"lattice",uv)
                elif role=="parcel" and i in (0,3):
                    mesh.face(face,name+"plain",[(0,0),(1,0),(1,1),(0,1)])
                else:
                    paint(face,role,samples)
        if role=="crate":
            mesh.face(rings[-1],name+"lattice",[(0,0),(1,0),(1,1),(0,1)])
        else:
            paint(rings[-1],role)
        return rings

    y,x=np.indices((16,20))
    u=53+x*.71
    v=49-(u-51)/2-y*.72
    source_x=np.rint(u).astype(int)
    source_y=np.rint(v).astype(int)
    clean=masks["crate"][source_y,source_x] & (a[source_y,source_x]>200)
    donor_y=np.rint(32+(y%6)-(u-51)/2).astype(int)
    lattice=np.where(clean[...,None],pixels[source_y,source_x,:3],pixels[donor_y,source_x,:3])
    images[name+"lattice"]=finish(lattice)
    shell(51,52,30,22.2,[(.012,0),(.012,20),(0,20),(0,25.5),(.028,25.5),(.028,2)],"crate")
    shell(94,57.5,24,9.0,[(0,0),(0,25)],"parcel")
    carton=shell(39,73.3,23.8,15.5,[(0,0),(0,22.4),(.012,22.4),(.012,1.2)],"card")

    def flap(a,b,dx,dy,dz):
        ea,eb=[(x+dx,y+dy,z+dz) for x,y,z in (a,b)]
        upper=[a,b,eb,ea]
        lower=[(x,y,z-.006) for x,y,z in upper]
        if np.cross(np.subtract(b,a),np.subtract(eb,a))[2]<0:
            upper.reverse()
            lower.reverse()
        paint(upper,"card")
        paint(lower[::-1],"card")
        for i in range(4):
            j=(i+1)%4
            paint([upper[j],upper[i],lower[i],lower[j]],"card")

    rear,right,near,left=carton[1]
    flap(near,left,0,.078,-.052)
    flap(rear,right,0,-.090,-.021)
    shell(38.5,68.0,15.2,10.6,[(0,0),(0,18.1)],"binder",base=tabletop+1.2/K)
    first=len(mesh.faces)
    shell(15.7,59.5,15.2,20.7,[(0,0),(0,10.2)],"card")
    y,x=np.indices((6,10))
    images[name+"flat_top"]=finish(pixels[39+y//3-x//4,6+x,:3])
    images[name+"flat_side"]=finish(pixels[46+y//2+x//4,2+x,:3])
    for index,(points,_,_) in enumerate(mesh.faces[first:]):
        role="flat_top" if index==5 else "flat_side"
        mesh.faces[first+index]=points,name+role,[(0,0),(1,0),(1,1),(0,1)]
    cx,cy,_=position(67,60.5,tabletop)
    rings=[]
    for radius,height in ((6.2,0),(6.7,1.1),(6.6,16.5),(7.1,17.0),(7.1,18.6),(5.9,19.1)):
        rings.append([(cx+radius/90.5*math.cos(i*math.tau/12),
                       cy+radius/90.5*math.sin(i*math.tau/12),tabletop+height/K) for i in range(12)])
    paint(rings[0][::-1],"metal",rings[-1][::-1])
    for lo,hi in zip(rings,rings[1:]):
        for i in range(12):
            j=(i+1)%12
            face=[lo[i],lo[j],hi[j],hi[i]]
            mid=(i+.5)*math.tau/12
            rotation=math.pi if math.cos(mid-math.pi/4)<0 else 0
            if abs(math.cos(mid-math.pi/4))<.01:
                rotation=math.pi/4-mid+.63
            samples=[(cx+(x-cx)*math.cos(rotation)-(y-cy)*math.sin(rotation),
                      cy+(x-cx)*math.sin(rotation)+(y-cy)*math.cos(rotation),z) for x,y,z in face]
            paint(face,"metal",samples)
    paint(rings[-1],"metal")
    crop_sampled_materials(mesh,images)
    return mesh,"Open packing carton with folding flaps, blue binder, lattice crate, labelled parcel and rolled metal canister"
