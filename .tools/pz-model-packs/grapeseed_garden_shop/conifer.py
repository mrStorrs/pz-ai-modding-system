"""Dense clipped evergreen with a shaded skirt and stippled outer shoots."""

import math
import numpy as np

from model_geometry import Mesh
from source_fit import K, project
from .pale_planter import filled_field, finish


def make(name, canvas, materials):
    r,g,b,a = canvas.transpose(2,0,1)
    yy,xx = np.indices(r.shape)
    leaves=(g>=r*.97)&(g>b*1.13)&(a>150)&(yy>=110)&(yy<=186)&(xx>=29)&(xx<=99)
    field=filled_field(canvas,leaves)
    cx,cy = .022,.026
    floor_v = project((cx,cy,0))[1]
    # Radius and centreline height were fitted in the game's fixed projection.
    levels=((.145,.567),(.295,.64),(.351,.78),(.364,.92),(.310,1.07),
            (.245,1.21),(.166,1.33),(.087,1.405),(.014,1.440))
    sides=18
    rings=[]
    for row,(radius,height) in enumerate(levels):
        ring=[]
        for j in range(sides):
            angle=(j+(row%2)*.21)*math.tau/sides
            rad=radius*(1+.035*math.sin(j*4.13+row*2.24))
            z=height if row in (0,len(levels)-1) else height+.015*math.sin(j*5.17+row*1.65)
            ring.append((cx+rad*math.cos(angle),cy+rad*math.sin(angle),z))
        rings.append(ring)
    mesh=Mesh()
    key=name+"_crown"
    mesh.face(rings[0][::-1],key,[(.5,.01)]*sides)
    mesh.face(rings[-1],key,[(.5,.99)]*sides)
    for i,(lower,upper) in enumerate(zip(rings,rings[1:])):
        for j in range(sides):
            k=(j+1)%sides
            points=(lower[j],lower[k],upper[k],upper[j])
            uv = []
            for index, level in ((j,i),(j+1,i),(j+1,i+1),(j,i+1)):
                uv.append(((index + (level%2)*.21)/(sides+1), level/(len(rings)-1)))
            mesh.face(points,key,uv)
    mesh.smooth({key})
    mesh.face_normals.pop(0,None)
    mesh.face_normals.pop(1,None)

    width,height = 165,89
    rows=[]
    for t in np.linspace(0,len(levels)-1,height):
        low=min(int(t),len(levels)-2)
        f=t-low
        rad,z=np.array(levels[low])*(1-f)+np.array(levels[low+1])*f
        pixels=[]
        for col in range(width):
            angle=col/(width-1)*(sides+1)/sides*math.tau
            # Sample the clear front quarter repeatedly around the crown. Each
            # meridian carries full-scale needle detail without a stretched edge.
            phi=math.asin(math.sin(2*(angle-math.pi/4)))/2
            u=project((cx,cy,0))[0]-90.51*rad*math.sin(phi)
            v=floor_v+45.25*rad*math.cos(phi)-z*K
            pixels.append(field[round(v),round(u)])
        rows.append(pixels)
    materials[key]=finish(np.array(rows))
    for i in (3,4,5,6,7):
        radius,z=levels[i]
        count=10 if i<6 else 7
        for j in range(count):
            angle=(j+i*.37)*math.tau/count
            size=.035+.009*math.sin(j*2.3+i)
            x=cx+(radius-.018)*math.cos(angle)
            y=cy+(radius-.018)*math.sin(angle)
            tuft=Mesh()
            tuft.ellipsoid(x,y,z,size*1.1,size,size*.91,key,5,2)
            for j,(points,_,_) in enumerate(tuft.faces):
                uv=[]
                for px,py,pz in points:
                    theta=math.atan2(py-cy,px-cx)/math.tau%1
                    u=theta*sides/(sides+1)
                    v=np.interp(pz,[h for _,h in levels],np.linspace(0,1,len(levels)))
                    uv.append((u,v))
                # Keep tiny tufts crossing the azimuth seam within its periodic gutter.
                if max(u for u,v in uv)-min(u for u,v in uv)>.5:
                    uv=[(u+sides/(sides+1) if u<.25 else u,v) for u,v in uv]
                tuft.faces[j]=points,key,uv
            mesh.add(tuft)
    return mesh
