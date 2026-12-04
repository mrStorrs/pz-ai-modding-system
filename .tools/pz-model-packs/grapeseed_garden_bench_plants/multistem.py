"""Four-stem nursery shrub in its green and blue-green placed finishes."""

from math import cos, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import finish, filled_field
from source_fit import K, project, source_canvas
from .nursery_pots import pot, position, native
from .branching_pots import landmarks

PATHS = (
    ((28,80,-2),(21,66,-3),(15,44,-4),(11,29,-6),(7,17,-7)),
    ((28,80,2),(26,64,1),(26,43,0),(26,23,-1),(17,6,-3)),
    ((31,81,1),(30,61,1),(31,35,1),(35,19,1),(40,6,-1)),
    ((32,80,3),(37,63,3),(42,41,3),(46,24,3),(56,8,2)),
    ((15,44,-4),(8,40,-4),(2,33,-5)),
    ((26,43,0),(23,32,-1),(12,25,-2)),
    ((31,35,1),(30,22,1),(28,6,0)),
    ((46,24,3),(56,28,4),(69,26,4)),
    ((42,41,3),(52,44,5),(61,40,5)),
)
HEADS = ((55,14),(26,20),(56,29),(31,34),(15,43),(51,29))


def make(name,values,image,materials,compact=False):
    green = name.endswith("_17")
    kind,origin,offset = (34,(42,169),(35,120)) if green else (35,(38,101),(31,119))
    mesh,cu,cv,rise = pot(kind,origin,materials,sides=7 if compact else 14)
    soil = rise/K
    ox,oy = offset
    stamp = native("d_plants_1_64")
    h,w = stamp.shape[:2]
    crop = source_canvas(values,image)[oy:oy+h,ox:ox+w]
    red,g,blue,alpha = stamp.transpose(2,0,1)
    leaf = (g>red)&(g>blue)&(alpha>160)
    wood = (red>g*1.15)&(alpha>160)&(red<110)
    blossom = (red>g*1.1)&(red>98)&(alpha>160)
    for key,mask in (("wood",wood),("leaf",leaf),("bloom",blossom)):
        materials[name+key] = finish(filled_field(crop,mask))

    def point(u,v,z):
        return np.array((*position(ox+u,oy+v,z),z))

    def face(points,key):
        uv = [np.clip(((x-ox)/w,(y-oy)/h),.001,.999) for x,y in map(project,points)]
        mesh.face(points,name+key,uv)

    anchors = []
    forks={path[0] for path in PATHS[4:]}
    for path in PATHS:
        if compact and len(path)>3:
            path=tuple(point for i,point in enumerate(path)
                       if i%2==0 or i==len(path)-1 or point in forks)
        centers = []
        for u,v,d in path:
            z = max(soil-.009,(cv+2.1*d-oy-v)/K)
            p = point(u,v,z)
            if v>=80:
                p = np.array((*position(cu+.55*(ox+u-cu),cv+.45*d,0),soil-.012))
            centers.append(p)
        rings = []
        for idx,p in enumerate(centers):
            axis = centers[min(idx+1,len(centers)-1)]-centers[max(0,idx-1)]
            axis /= np.linalg.norm(axis)
            side = np.cross(axis,[1,0,0])
            side /= np.linalg.norm(side)
            normal = np.cross(axis,side)
            radius = .016 if path[idx][1]>56 else .008
            rings.append([p+radius*(side*cos(j*tau/3)+normal*sin(j*tau/3)) for j in range(3)])
        face(rings[0][::-1],"wood")
        face(rings[-1],"wood")
        for idx,(start,end) in enumerate(zip(centers,centers[1:])):
            lo,hi = rings[idx:idx+2]
            for j in range(3):
                k = (j+1)%3
                face((lo[j],lo[k],hi[k],hi[j]),"wood")
            anchors.extend(start+t*(end-start) for t in (.12,.38,.65,.90))
    xy = np.array([project(p) for p in anchors])-offset
    for j,(u,v) in enumerate(landmarks(leaf,g)):
        if compact and j%2:
            continue
        target = np.array((u+.5,v+.5))
        delta = xy-target
        idx = np.argmin(abs(np.linalg.norm(delta,axis=1)-5)+.3*abs(delta[:,1]-2))
        base = anchors[idx]
        along = target-xy[idx]
        cross = np.array([-along[1],along[0]])/max(.1,np.linalg.norm(along))
        middle = xy[idx]+.62*along
        z = base[2]+(-along[1]+4*sin(j*2.4))/K
        mz = .38*base[2]+.62*z+.012
        pts = (base,point(*(middle+2.1*cross),mz+.006),point(*(middle-2.1*cross),mz-.006),point(*target,z))
        volume = np.dot(pts[1]-base,np.cross(pts[2]-base,pts[3]-base))
        for order in ((0,1,2),(1,3,2),(0,2,3),(0,3,1)):
            face([pts[k] for k in (order[::-1] if volume>=0 else order)],"leaf")

    # Build dense sprays around occupied source patches, with depth on both sides of the stems.
    visible = leaf & (crop[:,:,3]>120)
    step=13 if compact else 8
    for top in range(0,60,step):
        for left in range(0,w,step+1):
            ys,xs = np.where(visible[top:top+step,left:left+step+1])
            if len(xs)<15:
                continue
            u,v = left+xs.mean(),top+ys.mean()
            root = anchors[np.argmin(np.linalg.norm(xy-[u,v],axis=1))]
            z = root[2]+(project(root)[1]-oy-v)/K
            z += .039*sin(left*.6+top*.41)
            radius = .020+.006*cos(left+top)
            coords = np.column_stack((xs-xs.mean(),ys-ys.mean()))
            angle = .31+.5*sin(left*.43+top*.51)
            indices = [np.argmax(coords @ (cos(angle+j*tau/4),sin(angle+j*tau/4))) for j in range(4)]
            if len(set(indices))<4:
                continue
            if compact:
                indices=indices[:3]
            ring = [point(u+dx,v+dy,z-dy/K) for dx,dy in coords[indices]]
            center = point(u,v,z)
            outward = 1 if root[2]-center[2] < (project(center)[1]-project(root)[1])/K else -1
            for peak in (root,point(u,v,z+outward*radius)):
                for j,start in enumerate(ring):
                    end = ring[(j+1)%len(ring)]
                    triangle = (start,end,peak)
                    if np.dot(np.cross(end-start,peak-start),peak-center)<0:
                        triangle = triangle[::-1]
                    face(triangle,"leaf")

    for j,(u,v) in enumerate(HEADS):
        root = anchors[np.argmin(np.linalg.norm(xy-[u,v],axis=1))]
        z = max(root[2]+.038,(cv+5-oy-v)/K)
        center = point(u,v,z)
        axis = center-root
        axis /= np.linalg.norm(axis)
        side = np.cross(axis,[1,0,0])
        side /= np.linalg.norm(side)
        normal = np.cross(axis,side)
        sides=3 if compact else 5
        ring = [center+.027*(side*cos(k*tau/sides)+normal*sin(k*tau/sides)) for k in range(sides)]
        for k in range(sides):
            q = (k+1)%sides
            face((root,ring[q],ring[k]),"leaf")
            face((ring[k],ring[q],center+.020*axis),"bloom")
    return mesh,"Four rooted woody stems with forked sprays, individual leaves and pale blossoms in a nursery pot"
