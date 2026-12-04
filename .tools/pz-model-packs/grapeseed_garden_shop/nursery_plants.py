"""Measured snake plant blades and branching spade-leaved nursery shrubs."""

from math import cos, sin, tau
import numpy as np
from model_geometry import Mesh
from source_fit import K
from .pale_planter import filled_field, finish


def point(center, u, v, d):
    cx,cy=center
    return np.array(((u-cx+d)/128,(cx-u+d)/128,(cy+d/2-v)/K))


def closed_faces(mesh, faces, key):
    # Leaves grow in opposite directions. Keep both sides outward on each shell.
    volume=sum(np.dot(ps[0],np.cross(ps[k],ps[k+1])) for ps in faces for k in range(1,len(ps)-1))
    for ps in faces:
        mesh.face(ps[::-1] if volume<0 else ps,key)


# Each upright blade follows its measured base, bend, shoulder and tip in the source crop.
SWORDS = (
    ((32, 102), (30.4, 69.25, 3.0), (23.25, 33.0, 2.5), (19.65, 7.0), -9),
    ((34, 102), (32.05, 65.0, 4.15), (33.75, 37.35, 1.7), (33.35, 19.1), -15),
    ((39, 102), (44.5, 63.95, 4.75), (47.5, 23.0, 2.3), (47.65, 0.65), -11),
    ((41, 101), (43.15, 67.0, 1.5), (40.5, 33.35, 1.45), (40.0, 16.35), 4),
    ((30, 102), (20.45, 74.65, 4.0), (16.35, 47.0, 1.1), (10.0, 22.35), -4),
    ((29, 105), (18.8, 84.0, 3.8), (12.25, 61.75, 1.1), (7.0, 45.35), 6),
    ((33, 103), (26.3, 75.05, 3.9), (24.5, 46.6, 1.45), (20.05, 28.65), 10),
    ((39, 103), (38.0, 81.0, 3.4), (35.5, 58.0, 2.2), (36.0, 40.9), 12),
    ((44, 103), (49.0, 78.0, 3.8), (51.75, 57.5, 2.6), (50.9, 41.1), 4),
    ((49, 102), (53.65, 83.0, 3.4), (59.5, 64.5, 2.2), (58.35, 44.35), 10),
    ((26, 101), (18.0, 88.65, 2.05), (11.2, 77.25, 2.3), (0.5, 69.0), -12),
    ((30, 105), (27.0, 93.0, 4.1), (25.8, 78.0, 2.5), (24.35, 65.0), 15),
    ((37, 105), (34.0, 88.0, 3.4), (32.0, 76.0, 2.4), (31.0, 59.0), -7),
    ((42, 105), (46.0, 89.0, 3.1), (45.0, 77.0, 2.1), (44.0, 56.0), -12),
    ((47, 105), (51.35, 88.0, 3.8), (53.6, 75.0, 2.4), (54.65, 64.0), 15),
    ((35, 106), (29.0, 96.0, 4.05), (23.0, 87.0, 2.4), (19.0, 79.0), 6),
)
CENTERS = ((51,46),(32,57),(5,41),(50,8),(32,29),(33,8),(23,60),(24,73),(14,43),
           (45,21),(23,45),(71,76),(32,79),(57,39),(58,71),(30,20),(68,37),(61,31),
           (35,42),(42,48),(59,21),(31,91),(46,78),(40,3),(57,81),(4,69),(70,51),
           (59,56),(34,67),(41,13),(71,66),(11,63),(14,73),(41,58),(45,91),(54,91),
           (9,50),(46,30),(18,53),(66,89),(51,61),(38,86),(61,47))
# Centre, bearing and dimensions of the fitted leaf lobes.
LEAVES = (
    (51.4, 46.0, -0.75, 7.39, 5.2), (28.2, 54.7, -1.06, 5.26, 5.2), (7.8, 43.3, -1.9, 3.27, 5.2),
    (47.2, 6.6, -0.09, 4.6, 5.2), (35.3, 29.6, -1.79, 7.25, 8.0), (33.8, 10.3, -2.58, 3.65, 2.54),
    (24.4, 59.0, -1.1, 3.93, 5.2), (26.3, 72.1, -1.52, 5.48, 5.2), (14.5, 45.8, -0.99, 3.63, 5.2),
    (42.6, 21.0, -1.63, 3.93, 4.64), (24.8, 47.4, -0.94, 5.07, 5.9), (71.0, 75.5, 0.48, 6.84, 5.2),
    (29.7, 79.0, -1.71, 6.49, 6.6), (54.2, 38.6, -0.96, 4.15, 5.2), (61.8, 70.4, -1.38, 5.22, 9.12),
    (29.5, 21.4, -0.83, 5.38, 3.24), (66.2, 39.4, -1.03, 4.91, 3.94), (61.0, 29.6, 0.12, 3.6, 5.2),
    (36.8, 42.5, -1.82, 4.36, 3.94), (43.4, 48.0, -1.37, 6.02, 7.72), (59.0, 23.8, -1.62, 3.62, 3.24),
    (29.6, 89.0, 2.81, 8.34, 6.6), (49.3, 77.5, -1.48, 5.92, 5.76), (41.8, 4.4, -1.3, 3.64, 3.94),
    (58.8, 79.1, 0.26, 7.56, 9.12), (5.4, 69.5, 2.36, 4.64, 3.24), (71.8, 53.8, -0.16, 4.44, 5.2),
    (60.8, 55.6, -1.0, 6.77, 5.9), (34.0, 65.6, -2.02, 6.16, 5.2), (42.4, 14.8, -1.44, 3.71, 3.24),
    (74.0, 65.0, -0.98, 5.29, 5.9), (12.4, 65.8, -0.65, 4.45, 5.9), (16.3, 73.0, 2.91, 5.72, 3.8),
    (44.8, 56.6, -1.57, 6.52, 7.16), (45.4, 92.4, -1.11, 4.35, 7.16), (55.3, 89.0, -0.39, 7.05, 6.6),
    (9.9, 48.0, -3.47, 8.59, 5.2), (47.0, 32.8, -0.78, 6.64, 7.16), (17.1, 53.0, -1.98, 3.89, 5.2),
    (65.1, 87.6, 0.79, 7.43, 3.8), (52.5, 59.6, -3.1, 3.32, 5.2), (37.5, 84.6, -1.72, 5.16, 5.2),
    (59.6, 47.4, -2.44, 6.25, 5.2),
)
STEMS=(
    ((41,93,-1),(41,66,-3),(41,37,-5),(40,6,-6)),
    ((42,92,-1),(47,66,0),(52,38,3),(58,24,4)),
    ((42,92,-2),(40,65,-4),(35,43,-8),(30,24,-13)),
    ((40,92,0),(31,70,2),(19,54,7),(8,43,12)),
    ((41,93,0),(28,78,-2),(18,69,-6),(8,69,-14)),
    ((44,93,1),(53,70,4),(60,57,10),(67,41,15)),
    ((43,92,1),(50,82,6),(62,76,13),(69,69,16)),
)


def plant_paint(mesh,name,stamp,center,limit,materials):
    r,g,b,a=stamp.transpose(2,0,1)
    y,x=np.indices(r.shape)
    foliage=(g>=r*.95)&(g>b*1.15)&(a>160)&(y<limit)
    field=filled_field(stamp,foliage)
    materials[name+"_leaf"]=finish(field[:limit])
    if any(key=="twig" for _,key,_ in mesh.faces):
        bark=foliage&(g<76)&(r>18)
        materials[name+"_twig"]=finish(filled_field(stamp,bark)[:limit])
    cx,cy=center
    for i,(points,key,_) in enumerate(mesh.faces):
        uv=[]
        for x,y,z in points:
            u=cx+64*(x-y)
            v=cy+32*(x+y)-K*z
            uv.append((np.clip(u/stamp.shape[1],.001,.999),np.clip(v/limit,.001,.999)))
        mesh.faces[i]=points,name+"_"+key,uv


def snake(name,stamp,center,materials):
    mesh=Mesh()
    r,g,b,a=stamp.transpose(2,0,1)
    yy,xx=np.indices(r.shape)
    field=filled_field(stamp,(g>=r*.95)&(g>b*1.15)&(a>160)&(yy<111))
    for i,(base,bend,shoulder,tip,depth) in enumerate(SWORDS):
        root=point(center,*base,(base[0]-center[0])*.3)
        root[2]=27.0/K
        depth*=1.56
        rows=((base[0],base[1],2.4),bend,shoulder,(*tip,.18))
        rings=[]
        for j,(u,v,w) in enumerate(rows[:-1]):
            d=depth*(.10,.54,.81)[j]
            bank=w*(.96*sin(i*2.18)+.2*cos(j))
            ridge=d+.65*w
            ring=[point(center,u-w,v,d-bank), point(center,u,v,ridge),
                  point(center,u+w,v,d+bank)]
            if j==0:
                for p in ring:
                    p[:2]*=.84
                    p[2]=root[2]
            rings.append(ring)
        end=point(center,*tip,depth)
        key=f"{name}_sword{i}"
        # Sample the stripe along this particular blade. Its opposite face
        # shares the same longitudinal variegation, even where neighbours overlap.
        colors=[]
        for t in np.linspace(0,3,55):
            k=min(int(t),2)
            u,v,w=np.array(rows[k])*(1-(t-k))+np.array(rows[k+1])*(t-k)
            colors.append([field[round(v),max(0,round(u+w*offset))] for offset in np.linspace(-1,1,11)])
        materials[key]=finish(np.array(colors))
        mesh.face(rings[0][::-1],key,[(.5,.005)]*3)
        for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for k in range(3):
                n=(k+1)%3
                L,R=(.01,.5,.99)[k],(.01,.5,.99)[n]
                low,high=j/3,(j+1)/3
                mesh.face((lo[k],lo[n],hi[n]),key,[(L,low),(R,low),(R,high)])
                mesh.face((lo[k],hi[n],hi[k]),key,[(L,low),(R,high),(L,high)])
        for j in range(3):
            n=(j+1)%3
            mesh.face((rings[-1][j],rings[-1][n],end),key,
                      [((.01,.5,.99)[j],2/3),((.01,.5,.99)[n],2/3),(.5,.99)])
    mesh.faces=[(points[::-1],key,uv[::-1]) for points,key,uv in mesh.faces]
    return mesh


def shrub(name,stamp,center,materials):
    mesh=Mesh()
    segments=[]
    for index,trace in enumerate(STEMS):
        if index in (2,3,4,6):
            trace=(trace[0],trace[1],trace[-1])
        path=[point(center,*node) for node in trace]
        path[0][2]=22.3/K
        rings=[]
        for j,hub in enumerate(path[:-1]):
            radius=(.015,.013,.010,.006)[j]
            rings.append([hub+np.array((cos(k*tau/3)*radius,sin(k*tau/3)*radius,0)) for k in range(3)])
        faces=[rings[0][::-1]]
        for k in range(3):faces.append((rings[-1][k],rings[-1][(k+1)%3],path[-1]))
        for lo,hi in zip(rings,rings[1:]):
            for k in range(3):faces.append((lo[k],lo[(k+1)%3],hi[(k+1)%3],hi[k]))
        closed_faces(mesh,faces,"twig")
        for lo,hi,xyz0,xyz1 in zip(trace,trace[1:],path,path[1:]):
            segments.append((np.array(lo[:2]),np.array(hi[:2]),xyz0,xyz1))
    for j,(u,v) in enumerate(CENTERS):
        target=np.array((u,v+4.8))
        best=None
        for a,b,p,q in segments:
            tangent=b-a
            t=np.clip((target-a)@tangent/(tangent@tangent),.04,.86)
            xy=a+t*tangent
            cost=np.linalg.norm(xy-target)
            if best is None or cost<best[0]:best=cost,xy,p+t*(q-p)
        _,xy,root=best
        u,v,angle,width,length=LEAVES[j]
        direction=np.array((cos(angle),sin(angle)))
        lateral=np.array((-direction[1],direction[0]))
        depth=64*(root[0]+root[1])
        out=(1 if j%2 else -1)*(5+.55*np.linalg.norm(xy-(u,v)))
        mid=np.array((u,v))-.85*direction
        tip=np.array((u,v))+direction*length
        l=point(center,*(mid+lateral*width),depth+out+3.5*cos(j))
        rr=point(center,*(mid-lateral*width),depth+out-3.5*cos(j))
        ridge=point(center,*mid,depth+out+3.1)
        end=point(center,*tip,depth+out*1.34)
        ring=(l,ridge,rr)
        faces=[]
        for k in range(3):
            m=(k+1)%3
            faces.extend(((root,ring[m],ring[k]),(ring[k],ring[m],end)))
        closed_faces(mesh,faces,"leaf")
    # The original has dense shaded leaf clusters along its interior branches.
    # Keep the visible lobes separate around the outside of each cluster.
    for u,v,d,rx,rz in ((41,72,1,.134,.153),(34,51,-7,.107,.172),(45,24,-4,.080,.151),
                         (22,63,4,.095,.131),(54,65,5,.115,.161)):
        x,y,z=point(center,u,v,d)
        mesh.ellipsoid(x,y,z,rx,rx*.82,rz,"leaf",4,2)
    plant_paint(mesh,name,stamp,center,95,materials)
    return mesh
