"""Four foliage pads and a crooked trunk in the garden rack's rectangular planter."""

from math import cos, sin, tau

import numpy as np

from model_geometry import Mesh
from source_fit import K
from .pale_planter import filled_field, finish


def point(u,v,depth):
    return np.array(((u-18+depth)/128,(depth-u+18)/128,(33.+depth*.5-v)/K))


def uv(vertex,reverse=False):
    x,y,z = vertex
    if reverse:
        x,y = -x,-y
    return tuple(np.clip(((18+64*(x-y))/37,(33+32*(x+y)-K*z)/42),.001,.999))


def face(mesh,vertices,key,reverse=False):
    mesh.face(vertices,key,[uv(p,reverse) for p in vertices])


def rectangle(length,width,height):
    return [(sx*length,sy*width,height/K) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]


def planter(mesh,sample,materials):
    red,green,blue,alpha=sample.transpose(2,0,1)
    yy,xx=np.indices(red.shape)
    soil=(red>green*1.4)&(green>blue*1.2)&(yy>23)&(yy<30)&(xx>=12)&(xx<26)
    rim=(red>green)&(red>blue*1.12)&(green>45)&(alpha>170)&(yy>=24)&(yy<35)
    materials['bonsai_soil']=finish(filled_field(sample,soil))
    materials['bonsai_rim']=finish(filled_field(sample,rim))
    # Rectify each exposed face of the tray so its rim and dark end grain
    # stay off the side walls as the rack turns.
    region=(yy>=24)&(yy<=39)&(alpha>180)
    long_face=region&(red>=63)&(red<=87)&(green>=52)&(green<=77)&(red-green>=6)&(green-blue>=4)
    end_face=region&(red>=36)&(red<=50)&(green>=32)&(green<=44)&(red-green>=2)&(green-blue>=7)
    for key,mask,start,end in (('bonsai_end',end_face,(22.2,33.),(31.,28.9)),
                               ('bonsai_side',long_face,(4.6,25.),(21.6,33.5))):
        field=filled_field(sample,mask)
        col,row=np.linspace(start,end,56).T
        strips=[field[np.rint(row+dy).astype(int),np.rint(col).astype(int)] for dy in np.linspace(5,1,12)]
        materials[key]=finish(np.stack(strips))
    rings=[rectangle(*dims) for dims in ((.133,.064,0),(.144,.073,5.8),(.124,.055,5.8),(.121,.052,4.7))]
    face(mesh,rings[0][::-1],'bonsai_side')
    for band,(low,high) in enumerate(zip(rings,rings[1:])):
        for j in range(4):
            k=(j+1)%4
            vertices=(low[j],low[k],high[k],high[j])
            if band==0:
                key='bonsai_end' if j in (1,3) else 'bonsai_side'
                mesh.face(vertices,key,[(0,0),(1,0),(1,1),(0,1)])
            else:
                face(mesh,vertices,'bonsai_rim',j in (0,3))
    face(mesh,rings[-1],'bonsai_soil')


def trunk(mesh,sample,materials):
    red,green,blue,alpha=sample.transpose(2,0,1)
    yy,xx=np.indices(alpha.shape)
    bark=(red>green*1.22)&(green>blue*1.2)&(red<140)&(yy>=12)&(yy<30)&(xx>=9)&(xx<31)&(alpha>150)
    materials['bonsai_bark']=finish(filled_field(sample,bark))
    nodes=((19,29.6,0),(16.5,23.3,-.5),(16,19.1,-1),(12,14,-3),(8,9,-4),
           (18,16,1),(21,10,2),(21,24,4),(26,22,6),(29,18,6),(12,18,4))
    joints=[point(*node) for node in nodes]
    for i,j,radius in ((0,1,.026),(1,2,.023),(2,3,.019),(3,4,.013),(2,5,.015),
                       (5,6,.012),(1,7,.019),(7,8,.015),(8,9,.012),(2,10,.013)):
        axis=joints[j]-joints[i]
        overlap=.005*axis/np.linalg.norm(axis)
        first=len(mesh.faces)
        mesh.segment(joints[i]-overlap,joints[j]+overlap,radius,'bonsai_bark',5)
        for n in range(first,len(mesh.faces)):
            vertices,key,_=mesh.faces[n]
            mesh.faces[n]=vertices,key,[uv(p) for p in vertices]


def foliage(mesh,sample,materials):
    red,green,blue,alpha=sample.transpose(2,0,1)
    yy,xx=np.indices(red.shape)
    leaf=(green>red*1.09)&(green>blue*1.25)&(alpha>150)&(yy<24)
    side=np.array([1.,-1.,0])/128
    back=np.array([1.,1.,0])/128
    for i,(u,v,d,width,depth) in enumerate(((7.9,8,-4,8.1,6.7),(20.8,10.4,2,7.2,6.2),
                                            (12,17.5,4,4.5,3.),(28.7,18.5,6,7.1,5.4))):
        center=point(u,v,d)
        key=f'bonsai_pad_{i}'
        local=leaf&(((xx-u)/(width*1.05))**2+((yy-v)/(depth*.72+1.5))**2<1)
        materials[key]=finish(filled_field(sample,local))
        rings=[]
        for scale,h in ((.68,-2.3),(1.,0),(.67,2.4)):
            ring=[]
            for j in range(12):
                angle=tau*j/12+i*.4
                spread=scale*(1+.10*cos(3*angle+i)+.10*sin(5*angle+i*.7))
                offset=spread*(side*width*cos(angle)+back*depth*sin(angle))
                ring.append(center+offset+[0,0,(h+.6*sin(angle*3))/K])
            rings.append(ring)
        for j in range(12):
            k=(j+1)%12
            for low,high in zip(rings,rings[1:]):
                face(mesh,(low[j],low[k],high[k],high[j]),key)
            face(mesh,(rings[0][k],rings[0][j],center-[0,0,3.2/K]),key)
            face(mesh,(rings[-1][j],rings[-1][k],center+[0,0,3.7/K]),key)


def make(canvas,materials):
    sample=canvas[98:140,65:102]
    mesh=Mesh()
    planter(mesh,sample,materials)
    trunk(mesh,sample,materials)
    foliage(mesh,sample,materials)
    return mesh
