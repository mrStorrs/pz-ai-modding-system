"""Paper Co lidded cartons, lattice crates and a pair of upright hardbacks."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project
from .source import crop_sampled_materials


def make(name, values, image, images, tabletop):
    pixels=np.asarray(image,dtype=int)
    red,green,blue,alpha=pixels.transpose(2,0,1)
    yy,xx=np.indices(alpha.shape)
    masks={"green": (green>red+3)&(green>blue+3)&(xx>44),
           "brown": (red>green)&(green>blue+4)&(green>red*.59)&(xx>52)&(yy>40),
           "tan": (xx<39)&(yy>45)&(red>green+9)&(green>red*.57)&(green>blue+10),
           "orange": (xx<45)&(yy>20)&(yy<59)&(red>green+20)&(green>blue+12),
           "mauve": (xx>=40)&(xx<48)&(yy>55)&(red>blue)&(blue>green+5)&(red<140),
           "red": (xx>40)&(xx<66)&(yy>45)&(red>70)&(red>green*1.5),
           "pages": (xx>39)&(xx<65)&(yy>44)&(yy<62)&(red>130)&(blue>70)}
    for key,mask in masks.items():
        images[name+key]=finish(filled_field(pixels,mask & (alpha>150)))
    v,t=np.indices((18,26))
    for role,u0,width,near_u,near_v in (("green",71,24,69.3,52.2),("brown",81,15,79.4,78.7)):
        u=u0+t*width/25
        y=near_v-(u-near_u)/2-2-v*.86
        pigment=pixels[np.rint(y).astype(int),np.rint(u).astype(int),:3]
        images[name+role+"_side"]=finish(pigment)
        images[name+role+"_inside"]=finish(pigment*.81)
    mesh=Mesh()
    ox,oy=values[4:6]

    def outline(u,v,width,depth,base,profile,key,basket=False):
        lateral=(u+ox-64)/64
        s=(v+oy-224+K*base)/32
        x1,y1=(s+lateral)/2,(s-lateral)/2
        x0,y0=x1-width/64,y1-depth/64
        def ring(inset,height):
            z=base+height/K
            return [(x0+inset,y0+inset,z),(x1-inset,y0+inset,z),
                    (x1-inset,y1-inset,z),(x0+inset,y1-inset,z)]
        def face(pts,src,role=key):
            uv=[]
            for pos in src:
                a,b=project(pos)
                uv.append((np.clip((a-ox-.5)/(image.width-1),0,1),
                           np.clip((b-oy-.5)/(image.height-1),0,1)))
            mesh.face(pts,name+role,uv)
        rings=[ring(ins,h) for ins,h in profile]
        face(rings[0][::-1],ring(0,profile[1][1])[::-1])
        for band,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for i in range(4):
                j=(i+1)%4
                pts=[lo[i],lo[j],hi[j],hi[i]]
                samples=[]
                for x,y,z in pts:
                    if i==0:
                        y=y1+y0-y
                    if i==3:
                        x=x1+x0-x
                    samples.append((x,y,z))
                if basket and band in (0,4):
                    uv=[((px-x0)/(x1-x0) if i in (0,2) else (y1-py)/(y1-y0),
                         np.clip((pz-base)*K/(profile[1][1]),0,1)) for px,py,pz in pts]
                    mesh.face(pts,name+key+("_side" if band==0 else "_inside"),uv)
                else:
                    face(pts,samples)
        if basket:
            mesh.face(rings[-1],name+key+"_inside",[(0,0),(1,0),(1,1),(0,1)])
        else:
            face(rings[-1],rings[-1])
    outline(26,84,25,23,tabletop,[(0,0),(0,25)],"tan")
    outline(25,58.5,20.7,18.7,tabletop+25/K,[(.007,0),(.007,7.5),(0,7.5),(0,17.2)],"orange")
    def crate(u,v,w,d,base,h,key):
        outline(u,v,w,d,base,[(.009,0),(.009,h-5),(0,h-5),(0,h),(.032,h),(.032,2)],key,True)
    crate(79.4,78.7,29.2,21.5,tabletop,22.3,"brown")
    crate(69.3,52.2,22.0,30.3,tabletop+22.3/K,26.0,"green")
    def book(u,v,w,d,h,role):
        delta=(u+ox-64)/64
        total=(v+oy-224+K*tabletop)/32
        x1,y1=(total+delta)/2,(total-delta)/2
        x0,y0=x1-w/64,y1-d/64
        z0,z1=tabletop,tabletop+h/K
        cover=.005
        parts=Mesh()
        parts.box(x0,x0+cover,y0,y1,z0,z1,role)
        parts.box(x1-cover,x1,y0,y1,z0,z1,role)
        parts.box(x0+cover,x1-cover,y1-.007,y1,z0,z1,role)
        parts.box(x0+cover,x1-cover,y0+.005,y1-.007,z0+.005,z1-.005,"pages")
        for pts,material,_ in parts.faces:
            normal=np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[2],pts[0]))
            uv=[]
            for x,y,z in pts:
                if normal[0]<0:
                    x=x1+x0-x
                if normal[1]<0:
                    y=y1+y0-y
                a,b=project((x,y,z))
                uv.append((np.clip((a-ox-.5)/(image.width-1),0,1),np.clip((b-oy-.5)/(image.height-1),0,1)))
            mesh.face(pts,name+material,uv)
    book(43,83.6,2.9,16.9,26.5,"mauve")
    book(47.5,85.3,3.0,17.4,27,"red")
    crop_sampled_materials(mesh,images)
    return mesh, "Stacked lattice crates, two lidded cartons and upright hardbacks on the original table"
