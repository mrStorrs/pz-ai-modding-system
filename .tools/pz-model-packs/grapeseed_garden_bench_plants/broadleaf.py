"""Variegated nursery rosette traced from the placed Grapeseed tile."""

from math import cos, sin
import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, source_canvas, project
from .nursery_pots import pot, position

LEAVES = [((46,196),(34.2,185.5),(35.7,194.0),(42.6,188.8),-1),
 ((48.3,196.5),(56.2,183.1),(45.7,188.9),(51.1,193.3),-4),
 ((58,187.2),(67.1,177.2),(55.8,181.5),(64.3,185.4),-6),
 ((56,189.7),(73,181.1),(60,184.1),(69.1,189.2),-4),
 ((51.5,195.6),(63.4,187.3),(55.0,188.8),(60.2,193.5),.5),
 ((65.3,193.6),(80.1,185.5),(69.3,185.2),(76.1,192.1),-3),
 ((64.5,197.6),(83.1,196.4),(72.5,191.8),(76.8,199.8),2),
 ((66.6,196.1),(76.0,206.5),(66.4,203.2),(77.2,198.8),7),
 ((64.9,196.4),(54.6,205.2),(54.9,199.5),(62.3,204.8),7),
 ((48.3,196.0),(36.0,202.3),(40.9,197.5),(44.6,203.4),5)]


def point(u,v,z):
    return np.array((*position(u,v,z),z))


def make(name,values,image,materials):
    mesh,cu,cv,soil = pot(33,(39,157),materials)
    soil /= K
    canvas = source_canvas(values,image)
    red,green,blue,alpha = canvas.transpose(2,0,1)
    mask = (alpha>160)&(green>red*1.03)&(green>blue*1.1)&(green>45)
    mask[208:] = False
    key = name+"_variegation"
    materials[key] = finish(filled_field(canvas[174:210,31:88],mask[174:210,31:88]))
    cx,cy = position(cu,cv,0)
    hidden = {7:1.7,8:1.1,0:4.3,5:4.85}
    for j,(base,tip,left,right,depth) in enumerate(LEAVES):
        base,tip,left,right = map(np.array,(base,tip,left,right))
        z0 = max(soil+.095,(cv+.25*depth-base[1])/K)
        z1 = max(soil+.101,(cv+depth-tip[1])/K)
        root = np.array([cx+.042*cos(j*2.4),cy+.042*sin(j*2.4),soil-.012])
        low,end = point(*base,z0),point(*tip,z1)
        mid = (left+right)/2
        bands = []
        for t,width,bend in ((.22,.67,.017),(.52,1.,.036),(.79,.67,.024)):
            uv = (1-t)*base+t*tip+4*t*(1-t)*(mid-.5*(base+tip))
            z = (1-t)*z0+t*z1+bend+.020
            offset = .5*(right-left)*width
            bands.append([point(*(uv-offset),z),point(*uv,z+.011),point(*(uv+offset),z),point(*uv,z-.012)])
        if np.dot(np.cross(bands[0][1]-bands[0][0],bands[0][2]-bands[0][0]),end-low)<0:
            bands = [band[::-1] for band in bands]
        joint = np.mean(bands[0],axis=0)
        axis = joint-root
        axis /= np.linalg.norm(axis)
        side = np.cross(axis,(1,0,0))
        side /= np.linalg.norm(side)
        up = np.cross(axis,side)
        offsets = (side,up,-side,-up)
        foot = [root+.009*d for d in offsets]
        collar = [joint+.003*d for d in offsets]
        faces = [foot[::-1],collar]
        for i in range(4):
            k = (i+1)%4
            faces.extend(((foot[i],foot[k],collar[k]),(foot[i],collar[k],collar[i]),
                          (low,bands[0][k],bands[0][i])))
        for a,b in zip(bands,bands[1:]):
            for i in range(4):
                k = (i+1)%4
                faces.extend(((a[i],a[k],b[k]),(a[i],b[k],b[i])))
        faces.extend((bands[-1][i],bands[-1][(i+1)%4],end) for i in range(4))
        for points in faces:
            uv = [np.clip(((u-31)/57,(v-174)/36),.001,.999) for u,v in map(project,points)]
            mesh.face(points,key,uv)
            if j in hidden:
                angle = hidden[j]
                rear = [(cx+.73*((x-cx)*cos(angle)-(y-cy)*sin(angle)),
                         cy+.73*((x-cx)*sin(angle)+(y-cy)*cos(angle)),soil+.76*(z-soil)) for x,y,z in points]
                mesh.face(rear,key,uv)
    return mesh,"Variegated rosette with folded broad leaves and continuous petioles in a fluted green pot"
