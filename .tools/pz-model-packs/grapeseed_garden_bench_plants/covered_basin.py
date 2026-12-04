"""Garden basin with a weathered domed cover, lift grip and two side ears."""

import math
import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import K, project
from grapeseed_store_furniture.source import crop_sampled_materials


def make(name,values,image,materials):
    mesh=Mesh()
    ox,oy=values[4:6]
    pixels=np.asarray(image,dtype=int)
    red,green,blue,alpha=pixels.transpose(2,0,1)
    yy,xx=np.indices(alpha.shape)
    masks={"side":(yy>20)&(abs(red-blue)<13)&(red>60),
           "lid":(yy<30)&(red<103)&(abs(red-blue)<12)&~((xx>25)&(xx<38)&(yy>3)&(yy<9)),
           "ear":(abs(red-blue)<15)&(red>56)&(red<145)}
    for key,mask in masks.items():
        materials[name+key]=finish(filled_field(pixels,mask&(alpha>145)))
    ty,tx=np.indices((13,96))
    theta=tx/95*math.tau-math.pi/4
    u=32-23*np.sin(theta)
    edge=np.sqrt(1-((u-32)/27)**2)
    v=20+13.1*edge+(ty/12)*(11.5-1.7*edge)
    materials[name+"collar"]=finish(pixels[np.rint(v).astype(int),np.rint(u).astype(int),:3])
    ty,tx=np.indices((5,13))
    materials[name+"block"]=finish(pixels[np.rint(43+ty*.75+tx*.43).astype(int),10+tx,:3])
    center_u,center_v=32,42.3
    lateral=(ox+center_u-64)/64
    depth=(oy+center_v-224)/32
    cx,cy=(depth+lateral)/2,(depth-lateral)/2
    def paint(points,key,samples=None):
        uv=[]
        for p in points if samples is None else samples:
            u,v=project(p)
            uv.append((np.clip((u-ox-.5)/(image.width-1),0,1),np.clip((v-oy-.5)/(image.height-1),0,1)))
        if key=="ear" and max(u for u,v in uv)-min(u for u,v in uv)<1e-6:
            # The outer bend extends past the sprite crop at this angle.
            u0,v0=uv[0]
            inward=1 if u0<.5 else -1
            uv=[(u0+inward*(1+x)/(image.width-1),v0+y/(image.height-1))
                for x,y in ((0,0),(1,0),(1,1),(0,1))]
        mesh.face(points,name+key,uv)

    # The four paving blocks form a square around the centre with staggered exposed joints.
    for index in range(4):
        angle=index*math.pi/2+.24
        ca,sa=math.cos(angle),math.sin(angle)
        local=Mesh()
        local.box(-.22,.08,.088,.220,0,.094,"stone")
        for points,_,_ in local.faces:
            rotated=[(cx+x*ca-y*sa,cy+x*sa+y*ca,z) for x,y,z in points]
            mesh.face(rotated,name+"block",[(0,1),(1,1),(1,0),(0,0)])

    profile=((.094,.239,"side"),(.111,.266,"side"),(.283,.277,"side"),
             (.290,.292,"side"),(.305,.296,"lid"),(.311,.280,"lid"),
             (.348,.264,"lid"),(.397,.232,"lid"),(.447,.171,"lid"),
             (.478,.105,"lid"),(.484,.031,"lid"))
    rows=[]
    for height,radius,key in profile:
        rows.append([(cx+radius*math.cos(i*math.tau/16),cy+radius*math.sin(i*math.tau/16),height) for i in range(16)])
    paint(rows[0][::-1],"side",rows[0][::-1])
    for level,(bottom,top) in enumerate(zip(rows,rows[1:])):
        key=profile[level][2]
        for i in range(16):
            j=(i+1)%16
            face=[bottom[i],bottom[j],top[j],top[i]]
            if level<3:
                # Put the wrap at a sector boundary to keep each face in the atlas.
                t0=i/16
                t1=(i+1)/16
                uv=[(t0,1-(profile[level][0]-.094)/.196),(t1,1-(profile[level][0]-.094)/.196),(t1,1-(profile[level+1][0]-.094)/.196),(t0,1-(profile[level+1][0]-.094)/.196)]
                mesh.face(face,name+"collar",uv)
                continue
            mid=(i+.5)*math.tau/16
            facing=math.cos(mid-math.pi/4)
            # Reflect hidden facets across the view plane to retain the same
            # left/right pigment at both silhouettes of the round lid.
            samples = [(cx-(y-cy),cy-(x-cx),z) for x,y,z in face] if facing<0 else face
            paint(face,key,samples)
    paint(rows[-1],"lid")

    def tube(path,radius,key,ref):
        rings=[]
        for i,center in enumerate(path):
            d=path[min(i+1,len(path)-1)]-path[max(i-1,0)]
            d/=np.linalg.norm(d)
            side=np.cross(d,ref)
            side/=np.linalg.norm(side)
            vertical=np.cross(d,side)
            rings.append([center+radius*(side*math.cos(j*math.tau/5)+vertical*math.sin(j*math.tau/5)) for j in range(5)])
        paint(rings[0][::-1],key)
        paint(rings[-1],key)
        for lo,hi in zip(rings,rings[1:]):
            for j in range(5):
                k=(j+1)%5
                paint([lo[j],lo[k],hi[k],hi[j]],key)
    axis=np.array((.466,-.885,0))
    tangent=np.array((.885,.466,0))
    for sign in (-1,1):
        path=[]
        for i in range(7):
            angle=i*math.pi/6
            p=np.array((cx,cy,.278))+sign*axis*(.245+.109*math.sin(angle))+tangent*.086*math.cos(angle)
            p[2]+=.024*math.sin(angle)
            path.append(p)
        tube(path,.013,"ear",(0,0,1))
    path=[]
    for t,z in ((-.057,.461),(-.048,.493),(-.027,.506),(.032,.506),(.053,.491),(.059,.463)):
        p=np.array((cx,cy,z))+axis*t
        path.append(p)
    tube(path,.011,"lid",tangent)
    crop_sampled_materials(mesh,materials)
    return mesh,"Domed dark metal lid with a raised grip, weathered round basin, two loop handles and a paving-block base"
