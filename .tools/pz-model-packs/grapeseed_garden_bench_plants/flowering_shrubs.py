"""Two flowering nursery shrubs traced separately from the orange and pink Grapeseed tiles."""

from math import cos, pi, sin, tau

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project, source_canvas
from .nursery_pots import position, pot


# Center and pigmented area of each individually traced source blossom.
ORANGE = (
    (62.0,132.12,22),(53.25,139.25,23),(70.38,139.25,19),(66.38,142.25,23),
    (61.5,143.5,18),(85.88,142.38,18),(93.75,149.38,18),(52.88,150.25,25),
    (76.75,149.88,19),(42.88,151.88,15),(67.5,153.25,22),(59.88,154.75,18),
    (77.38,154.88,15),(42.5,156.0,18),(60.38,157.12,25),(75.12,158.38,15),
    (78.12,159.88,16),(38.88,160.88,21),(80.25,163.25,25),(58.0,165.12,24),
    (67.75,168.38,24),(39.0,168.12,20),(80.75,171.12,20),
)

PINK = (
    (51.12,138.75,23),(68.5,138.38,20),(64.88,141.75,23),(50.5,149.5,23),
    (74.88,149.12,19),(91.5,148.12,19),(41.12,151.25,17),(65.25,152.88,22),
    (58.25,153.38,18),(75.25,153.88,13),(40.38,155.38,16),(58.38,155.88,24),
    (73.5,157.5,18),(37.75,159.75,22),(76.12,159.5,16),(78.62,162.75,23),
    (55.75,163.88,24),(65.75,167.88,25),(37.0,167.5,20),(78.88,170.38,21),
)


ORANGE_OFFSETS = {14:(1.5,.5),16:(0,-1.5),18:(0,1.5)}
PINK_OFFSETS = {11:(1,1),14:(.5,1.)}


def vertex(u,v,z):
    return np.array((*position(u,v,z),z))


def ray_hits(u,v,triangles,screen):
    a,b,c = screen.transpose(1,0,2)
    ab,ac = b-a,c-a
    area = ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
    dx,dy = u-a[:,0],v-a[:,1]
    den = np.where(abs(area)>1e-9,area,1)
    s,t = (dx*ac[:,1]-dy*ac[:,0])/den,(ab[:,0]*dy-ab[:,1]*dx)/den
    hit = (abs(area)>1e-9)&(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)
    p,q,r = triangles[hit].transpose(1,0,2)
    return p+s[hit,None]*(q-p)+t[hit,None]*(r-p)


def make(name,values,image,materials,compact=False):
    orange = name.endswith("_13")
    kind,origin = (33,(42,154)) if orange else (35,(40,100))
    mesh,cu,cv,soil = pot(kind,origin,materials,sides=7 if compact else 14)
    soil /= K
    canvas = source_canvas(values,image)
    red,green,blue,alpha = canvas.transpose(2,0,1)
    yy,xx = np.indices(alpha.shape)
    plant = (yy>121)&(yy<195)&(alpha>165)
    leaves = (green>red*1.05)&(green>blue*1.15)&plant
    petals = (red>green*1.23)&plant&(yy<179)
    petals &= (green>blue*1.45) if orange else (blue>green*1.08)
    stems = plant&(yy>180)&(red>green*1.10)&(~leaves)&(xx>45)&(xx<78)
    for key,mask in (("leaves",leaves),("flowers",petals),("wood",stems)):
        materials[name+key] = finish(filled_field(canvas[122:202,28:99],mask[122:202,28:99]))

    def emit(points,key):
        uv = [np.clip(((x-28)/71,(y-122)/80),.001,.999) for x,y in map(project,points)]
        mesh.face(points,name+key,uv)

    def join(low,high,key):
        for j in range(len(low)):
            k = (j+1)%len(low)
            emit((low[j],low[k],high[k],high[j]),key)

    patches = np.array([(x,y) for x in range(43,82,3) for y in range(149,180,3)])
    patch_weight = np.array([95*np.mean(leaves[y-4:y+5,x-5:x+6]) for x,y in patches])
    crowns,tops = [],[]
    cx,cy = position(cu,cv,0)
    for index,(u,depth,row) in enumerate(((49,-3,159),(61,4,152),(75,-2,157))):
        u -= 0 if orange else 2
        base = np.array([cx+(u-61)*.007+depth*.007,cy-(u-61)*.007+depth*.007,soil-.010])
        top = vertex(u,row,(cv+depth-row)/K)
        tops.append(top)
        axis = top-base
        axis /= np.linalg.norm(axis)
        side = np.cross(axis,[1.,0.,0.])
        side /= np.linalg.norm(side)
        normal = np.cross(axis,side)
        bend = base+.51*(top-base)
        bend[1] += .013
        rings = [[p+r*(side*cos(j*tau/3)+normal*sin(j*tau/3)) for j in range(3)]
                 for p,r in ((base,.023),(bend,.016),(top,.009))]
        for low,high in zip(rings,rings[1:]):
            join(low,high,"wood")

        start = len(mesh.faces)
        rings = []
        for level,(rise,scale) in enumerate(((-.28,.61),(.24,.94),(.68,.76),(.95,.26))):
            ring = []
            for j in range(6):
                angle = j*tau/6+.18*level
                dx = scale*(14 if index==1 else 12)*cos(angle)
                forward = scale*10*sin(angle)
                v = row+14-rise*(29 if orange else 23)+.5*forward
                ring.append(vertex(u+dx,v,(cv+depth+forward*.88-v)/K))
            rings.append(ring)
        for level,(low,high) in enumerate(zip(rings,rings[1:])):
            for j in range(len(low)):
                q = (j+1)%len(low)
                points = (low[j],low[q],high[q],high[j])
                screen_uv = np.array([project(p) for p in points])
                if sin((j+.5)*tau/len(low))>.44 and abs(screen_uv[1,0]-screen_uv[0,0])>5:
                    emit(points,"leaves")
                    continue
                # A tangent or hidden face needs a full patch of the original leaf grain.
                x,y = np.mean(screen_uv,axis=0)
                distance = (x-patches[:,0])**2*.06+(y-patches[:,1])**2*.09
                px,py = patches[np.argmin(distance-patch_weight)]
                span = np.clip(np.linalg.norm(low[q]-low[j])*45,3.5,7.)
                rise = np.clip((np.mean(screen_uv[:2,1])-np.mean(screen_uv[2:,1]))*.5,2.,6.)
                uv = [((px+du-28)/71,(py+dv-122)/80) for du,dv in
                      ((-span,rise),(span,rise),(span,-rise),(-span,-rise))]
                mesh.face(points,name+"leaves",uv)
        emit(rings[0][::-1],"leaves")
        emit(rings[-1],"leaves")
        crowns.extend(mesh.faces[start:])

    tris = np.array([[ps[0],ps[j],ps[j+1]] for ps,_,_ in crowns for j in range(1,len(ps)-1)])
    screen = np.array([[project(p) for p in tri] for tri in tris])
    verts = tris.reshape(-1,3)
    corners = screen.reshape(-1,2)
    landmarks = []
    for row in range(134,186,3):
        ys,xs = np.where(leaves[row:row+3])
        if len(xs):
            for k in (xs.argmin(),xs.argmax()):
                uv = np.array((xs[k]+.5,row+ys[k]+.5))
                if all(np.sum((uv-prev)**2)>8 for prev in landmarks):
                    landmarks.append(uv)
    for row in range(137,189,4):
        for x in np.where(leaves[row])[0][::5]:
            uv = np.array((x+.5,row+.5))
            if all(np.sum((uv-prev)**2)>28 for prev in landmarks):
                landmarks.append(uv)

    for index,target in enumerate(landmarks):
        if compact and index%6:
            continue
        root = verts[np.argmin(np.sum((corners-target)**2,axis=1))]
        hits = ray_hits(*(target+[2.4*(-1 if index%2 else 1),2.7]),tris,screen)
        if len(hits):
            root = hits[hits[:,2].argmax()]
        root_uv = np.array(project(root))
        delta = target-root_uv
        cross = np.array([-delta[1],delta[0]])/max(1,np.linalg.norm(delta))
        middle = root_uv+.60*delta
        for rear in ((False,True) if index%3==0 else (False,)):
            if not orange and not rear and index==33:
                continue
            base = root
            if rear:
                if index==(48 if orange else 45):
                    continue
                hits = ray_hits(*(root_uv+.01*delta),tris,screen)
                if not len(hits):
                    continue
                base = hits[hits[:,2].argmin()]
            z = base[2]+(-delta[1]+(-2.8 if rear else 2.8))/K
            z_mid = .6*z+.4*base[2]+.009
            points = (base,vertex(*(middle+1.9*cross),z_mid),vertex(*(middle-1.9*cross),z_mid),vertex(*target,z))
            volume = np.dot(points[1]-base,np.cross(points[2]-base,points[3]-base))
            for order in ((0,1,2),(1,3,2),(0,2,3),(0,3,1)):
                emit([points[q] for q in (order[::-1] if volume>=0 else order)],"leaves")

    for index,(u,v,area) in enumerate(ORANGE if orange else PINK):
        hits = ray_hits(u,v,tris,screen)
        root = tops[np.argmin([abs(project(p)[0]-u) for p in tops])]
        for rear in ((False,True) if index in (1,4,6,10,13,18) and len(hits) else (False,)):
            z = (cv+4.3*sin(index*2.4)-v)/K
            if len(hits):
                z = hits[:,2].min()-.043 if rear else hits[:,2].max()+.035
            center = vertex(u,v,z)
            axis = center-root
            axis /= np.linalg.norm(axis)
            normal = np.array([.82*cos(index*2.3),.78*sin(index*2.3),1.])
            if rear:
                normal[:2] -= .6
            normal /= np.linalg.norm(normal)
            # A drooping flower keeps the underside of its cup facing the supporting twig.
            if normal@axis<.35:
                normal += axis*(.55-normal@axis)
                normal /= np.linalg.norm(normal)
            side = np.cross(normal,[1,0,0])
            side /= np.linalg.norm(side)
            along = np.cross(normal,side)
            radius = np.clip((area/pi)**.5,2.2,5.1)/76
            sides=3 if compact else 4
            low,high = [[center+radius*(scale*(side*cos(j*tau/sides)+along*sin(j*tau/sides))+rise*normal)
                        for j in range(sides)] for scale,rise in ((.70,-.54),(1,.29))]
            # The adjoining source blossoms overlap in projection. Separate their cups at the twig tips.
            offsets = ORANGE_OFFSETS if orange else PINK_OFFSETS
            if not rear and index in offsets:
                row,depth = offsets[index]
                shift = np.array(((row+depth)/64,(row+depth)/64,depth/K))
                low = [p+shift for p in low]
                high = [p+shift for p in high]
            for j in range(sides):
                q = (j+1)%sides
                if compact:
                    emit((root,high[q],high[j]),"flowers")
                else:
                    emit((root,low[q],low[j]),"leaves")
                    emit((low[j],low[q],high[q],high[j]),"flowers")
            emit(high,"flowers")
    return mesh,"Three flowering shrubs in a fluted nursery pot, with rooted trunks and individually traced blossoms"
