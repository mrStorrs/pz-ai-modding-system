"""Ochre nursery shrub with the branching silhouette of the original foliage stamp."""

from math import cos, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project
from .nursery_pots import native, position, pot

ORIGIN = (35,146)
PATHS = (
    ((29,51,4),(29,38,3),(29,22,-2),(27,10,-5),(29,1,-6)),
    ((29,38,3),(23,31,2),(17,24,-2),(13,19,-4),(5,15,-6)),
    ((29,22,-2),(23,17,-3),(16,14,-5)),
    ((29,22,-2),(34,11,-3),(40,5,-7)),
    ((29,51,4),(36,44,4),(42,40,1),(42,29,-3),(40,20,-6)),
    ((42,40,1),(48,36,1),(54,29,0)),
    ((42,29,-3),(46,23,-5)),
    ((20,51,3),(13,46,3),(10,40,2),(10,32,0)),
    ((10,40,2),(6,36,3),(4,30,3)),
    ((29,51,4),(29,44,5),(22,41,5),(15,38,4),(13,35,3)),
)
CLUSTERS = ((19,38,11,12,5),(29,34,10,16,1),(39,37,10,13,1),(9,31,5,7,1),
            (31,19,5,7,-3),(16,22,5,7,-1),(44,31,5,7,-3))


# Native blade tip and visibility on the front and rear branch sets.
LEAVES = (
    (26,27,1,1),(2,28,1,0),(6,28,1,0),(32,29,1,0),(25,31,0,0),(21,32,0,0),(13,33,1,0),
    (25,36,0,0),(5,37,1,0),(31,38,1,0),(22,39,1,0),(36,43,1,0),(24,45,1,0),(13,48,1,0),
    (22,3,1,0),(31,4,1,0),(42,8,1,1),(18,12,1,0),(7,13,1,1),(23,14,1,0),(3,15,1,1),
    (15,18,0,0),(3,20,1,1),(20,22,1,0),(37,22,1,0),(34,0,1,0),(42,0,1,1),(39,4,1,0),
    (19,6,1,1),(36,11,1,0),(30,12,1,0),(28,15,1,0),(34,15,1,1),(11,16,1,0),(38,18,1,0),
    (26,20,1,0),(44,20,1,0),(48,20,1,0),(33,21,0,0),(8,22,1,0),(19,2,1,1),(44,5,1,0),
    (16,7,1,0),(45,9,1,0),(41,12,1,1),(47,17,1,0),(51,26,1,0),(55,32,1,0),(0,33,1,0),
    (1,36,1,0),(51,36,1,0),(1,40,1,0),(50,39,1,0),(52,43,1,0),(4,45,1,0),(44,47,1,0),
    (10,50,1,0),(15,51,1,0),(41,51,1,0),(17,55,1,0),(33,54,1,0),(30,7,1,0),(15,11,1,0),
    (6,16,1,0),(19,17,1,0),(4,23,1,0),(11,24,1,1),(26,24,1,0),(32,25,1,0),(17,29,1,0),
    (15,38,0,0),(8,40,1,0),(21,48,1,0),(47,24,1,0),(42,25,1,0),(21,27,1,0),(10,28,0,0),
    (44,31,1,0),(38,34,1,0),(38,39,1,0),(26,40,0,0),(44,41,0,0),(14,42,1,0),(18,42,0,0),
    (30,43,1,0),(48,43,1,0),(9,44,0,0),(33,46,1,0),(39,46,1,0),(25,50,1,0),(36,51,1,0),
    (29,52,1,0),(15,24,1,1),(36,26,1,0),(48,30,1,0),(32,33,1,0),(9,35,1,0),(43,36,0,0),
    (17,46,1,0),(22,53,1,0),(25,56,1,0),(24,8,1,0),(17,34,1,0),(47,34,1,0),(36,30,1,0),
    (28,47,1,0),
)


def world(u,v,z):
    return np.array((*position(ORIGIN[0]+u,ORIGIN[1]+v,z),z))


def make(name,values,image,materials):
    mesh,cu,cv,soil_rise = pot(37,(40,175),materials)
    soil = soil_rise/K
    center = np.array(position(cu,cv,0))
    stamp = native("vegetation_foliage_01_13")[::2,::2]
    height,width = stamp.shape[:2]
    _,green,blue,alpha = stamp.transpose(2,0,1)
    wood = (blue>green)&(alpha>170)
    leaf = (green>blue)&(alpha>170)
    for key,mask in (("twigs",wood),("leaf",leaf),("cluster",wood|leaf)):
        materials[name+key] = finish(filled_field(stamp,mask))

    def point(u,v,depth):
        return world(u,v,max(soil-.003,(cv+.60*depth-(ORIGIN[1]+v))/K))

    def seat(vertex,rear):
        xy = vertex[:2]-center
        z = vertex[2]
        if rear:
            xy = .80*np.array((-xy[1],xy[0]))-.013
            z = soil+.81*(z-soil)
        limit = .16+2*max(0,z-32.29/K)
        xy *= min(1,limit/max(.0001,np.linalg.norm(xy)))
        return np.array((*tuple(center+xy),z))

    def face(points,original,key):
        coords = [np.clip(((u-ORIGIN[0])/width,(v-ORIGIN[1])/height),0,1) for u,v in map(project,original)]
        mesh.face(points,name+key,coords)

    def stem(path,rear):
        anchors = []
        for j,(a,b) in enumerate(zip(path,path[1:])):
            start,end = point(*a),point(*b)
            axis = end-start
            axis /= np.linalg.norm(axis)
            side = np.cross(axis,[1,0,0])
            side /= np.linalg.norm(side)
            normal = np.cross(axis,side)
            rings = [[q+radius*(side*cos(i*tau/3)+normal*sin(i*tau/3)) for i in range(3)]
                     for q,radius in ((start,.010 if a[1]>36 else .007),
                                      (end,.006 if j==len(path)-2 else .009))]
            placed = [[seat(p,rear) for p in ring] for ring in rings]
            if j==0 and a[1]==51:
                for vertex in placed[0]:
                    vertex[2] = min(vertex[2],soil-.25/K)
            for i in range(3):
                corners = ((0,i),(0,(i+1)%3),(1,(i+1)%3),(1,i))
                face([placed[r][k] for r,k in corners],[rings[r][k] for r,k in corners],"twigs")
            if j==len(path)-2:
                face(placed[1],rings[1],"twigs")
            # Each leaf starts on the line between the final triangular cross-section centres.
            low,high = np.mean(placed,axis=1)
            anchors.extend((start+t*(end-start),low+t*(high-low)) for t in (.12,.38,.68,.92))
        return anchors

    anchors = []
    rear_anchors = {}
    for index,path in enumerate(PATHS):
        if index in (0,1,3):
            rear_anchors.update((len(anchors)+j,root) for j,(_,root) in enumerate(stem(path,True)))
        anchors.extend(stem(path,False))
    xy = np.array([project(original) for original,_ in anchors])-ORIGIN
    for index,(u,v,front,rear) in enumerate(LEAVES):
        if not (front or rear):
            continue
        target = np.array([u+.5,v+.5])
        delta = xy-target
        k = np.argmin(abs(np.linalg.norm(delta,axis=1)-4.2)+.35*abs(delta[:,1]-2.3))
        origin,root = anchors[k]
        along = target-xy[k]
        cross = np.array([-along[1],along[0]])/max(.1,np.linalg.norm(along))
        z = max(soil+.028,origin[2]+(xy[k,1]-target[1]+3.8*sin(index*2.4))/K)
        tip = world(*target,z)
        mid = origin+.65*(tip-origin)
        mid[2] += .008
        middle = np.array(project(mid))-ORIGIN
        sides = []
        for sign in (1,-1):
            radius = .85
            for reach in (1.25,1.8,2.35,2.9,3.45):
                x,y = (middle+sign*cross*reach).astype(int)
                if not (0<=x<width and 0<=y<height and leaf[y,x]):
                    break
                radius = reach
            sides.append(world(*(middle+radius*sign*cross),mid[2]+.004*sign))
        original = (origin,*sides,tip)
        for reverse,enabled in ((False,front),(True,rear)):
            if not enabled:
                continue
            base = rear_anchors[k] if reverse else root
            points = (base,*(seat(p,reverse) for p in original[1:]))
            volume = np.dot(points[1]-base,np.cross(points[2]-base,points[3]-base))
            for order in ((0,1,2),(1,3,2),(0,2,3),(0,3,1)):
                indices = order[::-1] if volume>=0 else order
                face([points[i] for i in indices],[original[i] for i in indices],"leaf")

    for index,(u,v,radius,height_px,depth) in enumerate(CLUSTERS):
        z0 = point(u,v,depth)[2]
        bands = []
        for t,scale in ((-.88,.32),(-.05,1),(.70,.57)):
            band = []
            for j in range(5):
                angle = j*tau/5+.21*index
                d = radius*.77*scale*sin(angle)
                band.append(world(u+radius*scale*cos(angle),v-t*height_px+.5*d,max(soil+.009,z0+t*height_px/K)))
            bands.append(band)
        surfaces = [bands[0][::-1],bands[-1]]
        for low,high in zip(bands,bands[1:]):
            surfaces.extend((low[j],low[(j+1)%5],high[(j+1)%5],high[j]) for j in range(5))
        for surface in surfaces:
            placed = [seat(p,False) for p in surface]
            if index==2:
                # The low right fork leans over the rolled lip.
                for p in placed:
                    p[:2] = center+.95*(p[:2]-center)
            face(placed,surface,"cluster")
    return mesh,"Ochre shrub with burgundy forked stems, individual leaves and a fluted terracotta pot"
