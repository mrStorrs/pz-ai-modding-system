"""Pale nursery grass with twelve seed heads traced on the original Grapeseed tile."""

from math import cos, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project, source_canvas
from .nursery_pots import position, pot

HEADS = ((49.2,147.3,3.9),(54.6,143.4,4.2),(58.7,144.,4.6),(63.5,138.7,4.9),
         (65.9,146.5,4.),(68.2,145.3,3.8),(72.3,143.6,3.7),(74.4,149.5,2.7),
         (56.8,149.9,3.1),(60.5,152.5,4.4),(70.2,153.1,4.4),(62.7,161.2,4.9))


def point(u,v,z):
    return np.array((*position(u,v,z),z))


def make(name,values,image,materials):
    mesh,cu,cv,soil = pot(35,(41,98),materials)
    soil /= K
    source = source_canvas(values,image)
    red,green,blue,alpha = source.transpose(2,0,1)
    yy = np.indices(alpha.shape)[0]
    region = (yy>131)&(yy<198)&(alpha>160)
    foliage = region&(green>red*1.03)&(green>blue*1.13)
    cream = region&(red>green*.97)&(red>65)&(yy<167)
    for key,mask in (("leaf",foliage),("seed",cream)):
        materials[name+key] = finish(filled_field(source[132:203,39:89],mask[132:203,39:89]))

    def face(points,key):
        uv = [np.clip(((x-39)/50,(y-132)/71),.001,.999) for x,y in map(project,points)]
        mesh.face(points,name+key,uv)

    def blade(base,left,right,tip):
        pts = (base,left,right,tip)
        volume = np.dot(left-base,np.cross(right-base,tip-base))
        for order in ((0,1,2),(1,3,2),(0,2,3),(0,3,1)):
            face([pts[i] for i in (order[::-1] if volume>=0 else order)],"leaf")

    cx,cy = position(cu,cv,0)
    stems = []
    for j,(u,v,half_height) in enumerate(HEADS):
        angle = j*2.399
        z = (cv+7.4*sin(angle)-v)/K
        center = point(u,v,z)
        tip = point(u+.45*sin(j),v-half_height,z+half_height/K)
        neck = point(u+.55*cos(j),v+half_height,z-half_height/K)
        root = np.array((cx+.09*cos(angle),cy+.09*sin(angle),soil-.009))
        bend = root+.49*(neck-root)+[.015*cos(angle),.015*sin(angle),0]
        stems.append((root,bend,neck))
        axis = neck-root
        axis /= np.linalg.norm(axis)
        east = np.cross(axis,[1,0,0])
        east /= np.linalg.norm(east)
        north = np.cross(axis,east)
        rings = [[p+rx*east*cos(k*tau/4)+ry*north*sin(k*tau/4) for k in range(4)]
                 for p,rx,ry in ((root,.010,.010),(bend,.009,.009),(neck,.008,.008),
                                 (center,.020+half_height*.002,.025))]
        for level,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for k in range(4):
                q = (k+1)%4
                face((lo[k],lo[q],hi[q],hi[k]),"seed" if level==2 else "leaf")
        for k in range(4):
            face((rings[-1][k],rings[-1][(k+1)%4],tip),"seed")

        for k,t in enumerate((.18,.33,.48,.63,.78,.88)):
            base = root+(bend-root)*t*2 if t<.5 else bend+(neck-bend)*(t-.5)*2
            bx,by = project(base)
            sign = 1 if (j+k)%2 else -1
            endx = bx+sign*(8.9+3*cos(angle+k))*(1.2-.38*t)
            endy = by-2.6
            y0,x0 = max(132,round(endy)-3),max(40,round(endx)-3)
            ys,xs = np.where(foliage[y0:min(199,round(endy)+4),x0:min(88,round(endx)+4)])
            if len(xs):
                best = np.argmax(green[ys+y0,xs+x0])
                endx,endy = xs[best]+x0+.5,ys[best]+y0+.5
            z_tip = base[2]+(3.5+3*sin(angle+k))/K
            leaf_tip = point(endx,endy,z_tip+1.7*cos(angle+k)/K)
            mx,my = bx+.57*(endx-bx),min(endy,by)-3.4
            mz = .57*z_tip+.43*base[2]+.041
            blade(base,point(mx,my-1.6,mz+.004),point(mx,my+1.6,mz-.004),leaf_tip)

    landmarks = []
    for row in range(154,196,3):
        ys,xs = np.where(foliage[row:row+3])
        if len(xs):
            for k in (xs.argmin(),xs.argmax()):
                u,v = xs[k]+.5,row+ys[k]+.5
                if all((x-u)**2+(y-v)**2>=6 for x,y in landmarks):
                    landmarks.append((u,v))
    anchors = np.array([p+t*(q-p) for path in stems for p,q in zip(path,path[1:]) for t in (.12,.35,.60,.85)])
    xy = np.array([project(p) for p in anchors])
    for j,(u,v) in enumerate(landmarks):
        delta = xy-[u,v]
        rank = abs(np.linalg.norm(delta,axis=1)-7)+.7*abs(delta[:,1]-2)
        rank += (.4 if j%2 else -.4)*anchors[:,2]
        overhang = j in (16,19,22)
        if overhang:
            rank[anchors[:,2]<soil+.10] = np.inf
        k = np.argmin(rank)
        base = anchors[k]
        mx,my = xy[k]-.60*delta[k]
        z = base[2]+(xy[k,1]-v+4.7*sin(j*2.2))/K
        if overhang:
            z = max(z,soil+.10)
        mz = .6*z+.4*base[2]+.035
        blade(base,point(mx,my-3.85,mz+.007),point(mx,my-.15,mz-.007),point(u,v,z))
    return mesh,"Twelve rooted seed plumes with arching grass blades and a worn ochre nursery pot"
