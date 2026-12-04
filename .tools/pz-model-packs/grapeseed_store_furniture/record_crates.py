"""Paper Co countertop record crates, upright sleeve and boxed recording."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project
from .source import crop_sampled_materials


def make(name,values,image,images,tabletop):
    mesh=Mesh()
    ox,oy=values[4:6]
    pixels=np.asarray(image,dtype=int)
    r,g,b,alpha=pixels.transpose(2,0,1)
    yy,xx=np.indices(alpha.shape)
    masks={"brown":(xx<52)&(r>g*1.09)&(g>b*1.12)&(r<155),
           "blue":(xx>24)&(xx<80)&(b>=g)&(g>r*1.05),
           "cover":(xx>5)&(xx<46)&(yy>17)&(yy<38),
           "disc":(xx>42)&(xx<63)&(yy>32),
           "rear":(xx>31)&(xx<54)&(yy<25),
           "case":(xx>=64)&(yy>=31)}
    for key,mask in masks.items():
        images[name+key]=finish(filled_field(pixels,mask&(alpha>145)))

    py,px=np.indices((19,27))
    u=3+.86*px
    v=49+(u-3)/2-.87*py
    grain=pixels[np.rint(v).astype(int),np.rint(u).astype(int),:3]
    images[name+"brown_side"]=finish(grain)
    # The unobstructed brown crate shows the same lattice mould hidden behind the sleeves.
    blue_samples=pixels[(b>r*1.16)&(g>r*1.12)&(xx>59)&(xx<73)&(yy>25)&(yy<40)&(alpha>220),:3]
    scale=np.median(blue_samples,axis=0)/np.maximum(np.median(grain,axis=(0,1)),1)
    images[name+"blue_side"]=finish(grain*scale)
    images[name+"brown_inner"]=finish(grain*.79)
    images[name+"blue_inner"]=finish(grain*scale*.79)

    def point(u,v,z):
        d=(ox+u-64)/64
        s=(oy+v-224+K*z)/32
        return (s+d)/2,(s-d)/2,z

    def surface(points,key,samples):
        uv=[]
        for pt in samples:
            u,v=project(pt)
            uv.append((np.clip((u-ox-.5)/(image.width-1),0,1),
                       np.clip((v-oy-.5)/(image.height-1),0,1)))
        mesh.face(points,name+key,uv)

    def object_at(u,v,width,depth,height,key,basket=False,raised=0):
        z=tabletop+raised/K
        x1,y1,_=point(u,v,z)
        x0,y0=x1-width/64,y1-depth/64
        def ring(inset,rise):
            return [(x0+inset,y0+inset,z+rise/K),(x1-inset,y0+inset,z+rise/K),
                    (x1-inset,y1-inset,z+rise/K),(x0+inset,y1-inset,z+rise/K)]
        profile=((.011,0),(.011,height-5),(0,height-5),(0,height),(.029,height),(.029,2)) if basket else ((0,0),(0,height))
        rings=[ring(a,h) for a,h in profile]
        surface(rings[0][::-1],key,ring(.03 if basket else 0,height)[::-1])
        for band,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for i in range(4):
                j=(i+1)%4
                face=[lo[i],lo[j],hi[j],hi[i]]
                samples=[]
                for x,y,z2 in face:
                    if i==0:
                        y=y1+y0-y
                    if i==3:
                        x=x0+x1-x
                    samples.append((x,y,z2))
                if basket and band in (0,4):
                    uv=[((x-x0)/(x1-x0) if i in (0,2) else (y1-y)/(y1-y0),
                         np.clip((sz-z)*K/(height-5),0,1)) for x,y,sz in face]
                    mesh.face(face,name+key+("_side" if band==0 else "_inner"),uv)
                else:
                    surface(face,key,samples)
        if basket:
            mesh.face(rings[-1],name+key+"_inner",[(0,0),(1,0),(1,1),(0,1)])
        else:
            surface(rings[-1],key,rings[-1])
        return x1,y1

    object_at(29.3,65,29,22.4,26,"brown",True)
    object_at(57.5,52.6,30,21.5,25.9,"blue",True)
    # Its top cover is visible just beneath the brown crate's lip.
    object_at(29.5,60.3,24,17.5,22,"cover",raised=2)
    object_at(37.5,38.1,3.4,15.8,23.5,"rear",raised=2)
    first=len(mesh.faces)
    object_at(46,65.2,3.4,15.6,26.4,"disc")
    # Lean the sleeve onto the brown rim along the source viewing ray.
    sleeve_near_y=max(pt[1] for f in mesh.faces[first:] for pt in f[0])
    for i in range(first,len(mesh.faces)):
        face,key,uv=mesh.faces[i]
        positions=[]
        for x,y,z in face:
            shift=.08047*(z-tabletop)*K/26.4
            y=sleeve_near_y+(y-sleeve_near_y)*13.0/15.6
            positions.append((x-shift,y-shift,z-64*shift/K))
        mesh.faces[i]=positions,key,uv
    object_at(93.4,64.4,28.3,13,8.4,"case")
    crop_sampled_materials(mesh,images)
    return mesh, "Brown and blue record crates with printed sleeves and a boxed recording"
