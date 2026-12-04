"""Nested green market crates and orange flowers in a blue-patterned vase."""

import math
import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project
from .source import crop_sampled_materials


def make(name, values, image, images, tabletop):
    mesh = Mesh()
    ox,oy = values[4:6]
    pixels = np.asarray(image,dtype=int)
    red,green,blue,alpha = pixels.transpose(2,0,1)
    yy,xx = np.indices(alpha.shape)
    masks = {"vase": (xx<26)&(yy>43)&(blue>=red-5),
             "flower": (xx<30)&(yy<47)&(red>green+15)&(green>blue+12),
             "pollen": (xx<26)&(yy<47)&(red>green+22)&(red<170)&(green>blue+8),
             "stem": (xx<26)&(yy>25)&(yy<49)&(green>red+2)&(green>blue+3)}
    for role,mask in masks.items():
        images[name+role] = finish(filled_field(pixels,mask & (alpha>160)))

    def position(u,v,z):
        lateral = (u+ox-64)/64
        depth = (v+oy-224+z*K)/32
        return (depth+lateral)/2,(depth-lateral)/2,z

    def paint(points,role,samples=None):
        uv=[]
        for pt in points if samples is None else samples:
            u,v=project(pt)
            uv.append((np.clip((u-ox-.5)/(image.width-1),0,1),
                       np.clip((v-oy-.5)/(image.height-1),0,1)))
        mesh.face(points,name+role,uv)

    x1,y1,_=position(37.7,66.5,tabletop)
    x0,y0=x1-22/64,y1-30.5/64
    def ring(inset,height):
        return [(x+dx*inset,y+dy*inset,tabletop+height/K)
                for x,y,dx,dy in ((x0,y0,1,1),(x1,y0,-1,1),(x1,y1,-1,-1),(x0,y1,1,-1))]

    profile = ((.014,0),(.014,20),(0,20),(0,25),(.012,25),(.012,26.3),
               (0,26.3),(0,31.4),(.012,31.4),(.012,32.8),(0,32.8),
               (0,39.3),(.031,39.3),(.034,16.8))
    rings=[ring(i,h) for i,h in profile]
    py,px=np.indices((19,31))
    u=40+.83*px
    v=63-(u-38)/2-.84*py
    wall=pixels[np.rint(v).astype(int),np.rint(u).astype(int),:3]
    images[name+"lattice"]=finish(wall)
    front_u=28+px*.25
    front_v=64+(front_u-38)/2-.84*py
    front=pixels[np.rint(front_v).astype(int),np.rint(front_u).astype(int),:3]
    tint=np.median(front,axis=(0,1))/np.maximum(np.median(wall,axis=(0,1)),1)
    images[name+"front"]=finish(wall*tint)
    edge_v=66.5-(u-38)/2-(20+py*19.3/18)
    images[name+"rims"]=finish(pixels[np.rint(edge_v).astype(int),np.rint(u).astype(int),:3])
    images[name+"inside"]=finish(wall*(.66+.20*py[...,None]/18))
    images[name+"lip"]=finish(pixels[11:14,60:64,:3])
    def horizontal(points,role):
        mesh.face(points,name+role,[((x-x0)/(x1-x0),(y-y0)/(y1-y0)) for x,y,z in points])
    horizontal(rings[0][::-1],"inside")
    for band,(low,high) in enumerate(zip(rings,rings[1:])):
        for i in range(4):
            j=(i+1)%4
            face=[low[i],low[j],high[j],high[i]]
            if abs(low[i][2]-high[i][2])<1e-7:
                horizontal(face,"lip")
            elif band in (0,12):
                uv=[]
                for x,y,z in face:
                    along=(x-x0)/(x1-x0) if i in (0,2) else (y-y0)/(y1-y0)
                    rise=(z-tabletop)*K
                    vertical=rise/20 if band==0 else (rise-16.8)/22.5
                    uv.append((along if i in (0,2) else 1-along,np.clip(vertical,0,1)))
                mesh.face(face,name+("inside" if band==12 else ("front" if i in (0,2) else "lattice")),uv)
            else:
                uv=[((x-x0)/(x1-x0) if i in (0,2) else (y1-y)/(y1-y0),
                     np.clip(((z-tabletop)*K-20)/19.3,0,1)) for x,y,z in face]
                mesh.face(face,name+"rims",uv)
    horizontal(rings[-1],"inside")

    cx,cy,_=position(12.5,67.0,tabletop)
    circles=[]
    for radius,height in ((7.5,0),(10.3,2.4),(10.4,11.6),(8.2,14.3),(7.6,17.2),
                          (9.0,18.5),(8.8,20.3),(6.4,20.3),(5.3,17.4)):
        circles.append([(cx+radius/90.51*math.cos(a*math.tau/12),
                         cy+radius/90.51*math.sin(a*math.tau/12),tabletop+height/K) for a in range(12)])
    paint(circles[0][::-1],"vase")
    for low,high in zip(circles,circles[1:]):
        for i in range(12):
            j=(i+1)%12
            face=[low[i],low[j],high[j],high[i]]
            samples=[]
            mid_angle=(i+.5)*math.tau/12
            facing=math.cos(mid_angle-math.pi/4)
            rotation=math.pi if facing<0 else 0
            if abs(facing)<.01:
                rotation=math.pi/4-mid_angle+.65
            for x,y,z in face:
                dx,dy=x-cx,y-cy
                samples.append((cx+dx*math.cos(rotation)-dy*math.sin(rotation),
                                cy+dx*math.sin(rotation)+dy*math.cos(rotation),z))
            paint(face,"vase",samples)
    paint(circles[-1],"stem")

    bouquet=Mesh()
    for i,(u,v,r,d) in enumerate(((5,29,3.4,-2),(11,25,3.5,-4),(17,25,3.8,-2),
                                 (3,36,3.1,0),(12,32,3.6,0),(19,32,3.4,0),
                                 (24,36,3.6,1),(6,39,3.5,3),(14,40,3.6,3),
                                 (20,43,3.1,3),(2,43,2.9,4))):
        z=tabletop+(67+d-v)/K
        tip=np.array(position(u,v,z))
        root=np.array((cx,cy,tabletop+16.5/K))
        bouquet.segment(root,tip,.006,"stem",4)
        normal=np.array((math.cos(i*2.4),math.sin(i*2.4),.72))
        normal/=np.linalg.norm(normal)
        side=np.array((-normal[1],normal[0],0))
        side/=np.linalg.norm(side)
        up=np.cross(normal,side)
        # A lance-shaped leaf joins each stem below the flower head.
        attach=root+(tip-root)*.4
        leaf_tip=attach+side*.038+normal*.016+np.array((0,0,.073))
        mid=(attach+leaf_tip)/2
        outline=[attach,mid+.015*up,leaf_tip,mid-.015*up]
        for j in range(4):
            k=(j+1)%4
            bouquet.face([outline[k],outline[j],mid+normal*.006],"stem")
            bouquet.face([outline[j],outline[k],mid-normal*.004],"stem")
        petals=[]
        for k in range(10):
            a=k*math.tau/10
            length=r/67*(1 if k%2==0 else .81)
            petals.append(tip+length*(side*math.cos(a)+up*math.sin(a))+normal*.025)
        center=[tip+.24*(pt-tip)+normal*.008 for pt in petals[::2]]
        bouquet.face(center,"pollen")
        back=tip-normal*.025
        for k in range(10):
            j=(k+1)%10
            bouquet.face([back,petals[j],petals[k]],"flower")
        for k in range(5):
            j=(k+1)%5
            bouquet.face([center[k],petals[2*k],petals[2*k+1]],"flower")
            bouquet.face([center[k],petals[2*k+1],center[j]],"flower")
            bouquet.face([center[j],petals[2*k+1],petals[2*j]],"flower")
    for pts,role,_ in bouquet.faces:
        paint(pts,role)
    crop_sampled_materials(mesh,images)
    return mesh, "Three nested lattice crates and orange flowers in a blue-patterned ceramic vase"
