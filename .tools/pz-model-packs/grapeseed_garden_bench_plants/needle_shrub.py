"""Upright red-brown twigs and paired green leaflets from the Grapeseed nursery tile."""

from math import cos, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project, source_canvas
from .nursery_pots import pot, position


# Traced axes in the original placed canopy crop. Depth offsets keep the seven stems distinct.
PATHS = (
    ((29,52,1),(16,41,-1),(9,31,-2),(6,19,-3)),
    ((31,53,0),(24,36,-4),(23,19,-7),(23,5,-8)),
    ((31,53,1),(29,39,2),(30,25,3),(28,14,4)),
    ((34,53,-1),(37,38,-4),(39,25,-6),(39,15,-7)),
    ((36,54,0),(43,39,1),(45,24,0),(45,8,-2)),
    ((36,54,3),(47,41,5),(49,25,5),(50,14,4)),
    ((38,54,4),(51,42,7),(58,27,7),(61,13,6)),
)


def make(name, values, image, materials):
    mesh,cu,cv,soil = pot(37,(40,179),materials)
    crop = source_canvas(values,image)[145:205,27:99]
    red,green,blue,alpha = crop.astype(float).transpose(2,0,1)
    leaves = (alpha>145)&(green>red)&(green>blue*1.15)
    wood = (alpha>160)&(red>green*1.10)&(green>blue*1.2)
    for key,mask in (("leaves",leaves),("twigs",wood)):
        materials[name+key] = finish(filled_field(crop,mask))

    def world(u,v,z):
        return np.array((*position(27+u,145+v,z),z))

    def surface(pts,key):
        uv = [np.clip(((u-27)/72,(v-145)/60),.005,.995) for u,v in map(project,pts)]
        mesh.face(pts,name+key,uv)

    ys,xs = np.where(leaves)
    for branch,path in enumerate(PATHS):
        centers = [world(u,v,(cv+1.8*d-145-v)/K) for u,v,d in path]
        centers[0] = np.array((*position(cu+.45*(27+path[0][0]-cu),cv+.3*path[0][2],0),soil/K-.013))
        rings = []
        for i,p in enumerate(centers):
            axis = centers[min(i+1,3)]-centers[max(0,i-1)]
            axis /= np.linalg.norm(axis)
            side = np.cross(axis,[1,0,0])
            side /= np.linalg.norm(side)
            normal = np.cross(axis,side)
            rings.append([p+(.014-i*.0016)*(side*cos(j*tau/4)+normal*sin(j*tau/4)) for j in range(4)])
        surface(rings[0][::-1],"twigs")
        surface(rings[-1],"twigs")
        for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for j in range(4):
                k = (j+1)%4
                surface((lo[j],lo[k],hi[k],hi[j]),"twigs")
            for leaf_index,t in enumerate((.15,.42,.68,.96)):
                base = centers[i]*(1-t)+centers[i+1]*t
                x,y = np.array(project(base))-(27,145)
                for sign in (-1,1):
                    tip = np.array([x+sign*(4+.8*sin(branch+i+t)),y-3.8])
                    n = np.argmin((xs-tip[0])**2+(ys-tip[1])**2)
                    if (xs[n]-tip[0])**2+(ys[n]-tip[1])**2>9:
                        continue
                    delta = np.array((xs[n]-x,ys[n]-y))
                    length = np.linalg.norm(delta)
                    if length<1.5:
                        continue
                    cross = np.array((-delta[1],delta[0]))/length
                    z = base[2]+(-delta[1]+4.0*sin(branch+leaf_index+sign))/K
                    mid = np.array((x,y))+.55*delta
                    mz = .45*base[2]+.55*z
                    pts = (base,world(*(mid+2.0*cross),mz+.009),world(*(mid-2.0*cross),mz-.006),world(xs[n],ys[n],z))
                    volume = np.dot(pts[1]-base,np.cross(pts[2]-base,pts[3]-base))
                    for order in ((0,1,2),(1,3,2),(0,2,3),(0,3,1)):
                        surface([pts[k] for k in (order[::-1] if volume>=0 else order)],"leaves")
    return mesh,"Seven red-brown stems with paired green leaflets in a maroon terracotta nursery pot"
