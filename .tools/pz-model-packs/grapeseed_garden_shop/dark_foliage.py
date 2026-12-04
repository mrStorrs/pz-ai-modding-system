"""Source-fitted garden herbs and pink flower spikes in the timber boxes."""

from itertools import combinations
from math import cos, sin, pi, tau
import numpy as np

from model_geometry import Mesh
from source_fit import K, project
from .dark_planter import SOIL
from .nursery_plants import closed_faces
from .pale_planter import filled_field, finish
from .planter_foliage import point

# Each visible upright ends at a measured shoot tip. Depth is relative to
# the planter centre and separates rear stalks from those on the near rim.
TIPS = {
    24: ((23,165,.02),(40,162,.12),(54,151,-.26),(70,153,.07),(89,152,-.06),
         (94,171,.19),(73,176,.18),(50,177,.19),(58,165,.02)),
    25: ((26,145,-.03),(48,127,.025),(66,141,.12),(76,131,-.22),(92,136,-.055),
         (99,139,.155),(38,163,-.12),(57,157,.20),(79,160,.046)),
    26: ((31,152,-.14),(43,153,.04),(57,151,-.24),(73,147,.127),(84,149,-.06),
         (93,161,.17),(65,174,.2),(47,166,.17),(29,176,.10)),
    27: ((34,143,-.13),(45,139,-.04),(58,147,.09),(67,139,-.21),
         (72,144,.03),(89,143,.18),(68,171,.22),(83,172,.13),(42,165,.10)),
    28: ((10,173,-.04),(21,155,-.14),(35,135,-.29),(47,140,.045),
         (64,141,-.10),(87,148,.15),(102,143,.025),(106,159,.08),
         (84,169,.18),(63,181,.26),(43,176,.21),(23,173,.15)),
}
# Leaf counts and observed single-leaf radii for each original plant.
SHAPES = {24:(57,3.7,2.3),25:(109,2.9,1.65),26:(58,4.2,2.7),27:(32,5.3,3.0),28:(48,6.2,3.5)}
SPIKES = ((34,141,159,-.13),(45,139,148,-.04),(58,146,163,.09),(66,139,152,-.21),
          (71,143,158,.03),(89,142,159,.18),(68,170,185,.22),(82,171,184,.13))


def leaf_profiles(mask, count, length, width):
    # Fit ellipses to the actual foliage mask. Reward newly covered pixels,
    # penalizing protrusions into the transparent gaps and other materials.
    y,x=np.where(mask)
    candidates=[]
    for cy,cx in zip(y[::6],x[::6]):
        for a in (0,pi/4,pi/2,3*pi/4):
            offsets=np.arange(-int(length)-1,int(length)+2)
            dy,dx=np.meshgrid(offsets,offsets,indexing="ij")
            inside=((dx*cos(a)+dy*sin(a))/length)**2+((dy*cos(a)-dx*sin(a))/width)**2<=1
            yy=cy+dy[inside];xx=cx+dx[inside]
            valid=(xx>=0)&(xx<mask.shape[1])&(yy>=0)&(yy<mask.shape[0])
            inds=yy[valid]*mask.shape[1]+xx[valid]
            hits=inds[mask.flat[inds]]
            if len(hits)>.55*len(inds):
                candidates.append((cx,cy,a,hits,len(inds)-len(hits)))
    covered=np.zeros(mask.size,bool)
    fits=[]
    for _ in range(count):
        if not candidates:break
        costs=[np.count_nonzero(~covered[hits])-.92*miss for _,_,_,hits,miss in candidates]
        i=int(np.argmax(costs))
        if costs[i]<=0:break
        x,y,angle,hits,_=candidates.pop(i)
        covered[hits]=True
        fits.append((x,y,angle))
    return fits


def folded_blade(points):
    # A curved petiole can shift the base across the midrib plane. Select the
    # exposed triangles from the five blade vertices in their actual positions.
    faces=[]
    for i,j,k in combinations(range(5),3):
        p,q,r=points[[i,j,k]]
        side=(points-p)@np.cross(q-p,r-p)
        if side.max()<1.e-12:
            faces.append((p,q,r))
        elif side.min()>-1.e-12:
            faces.append((p,r,q))
    return faces


def petiole(mesh, joint, root, blade):
    # Both ends lie inside their adjoining solids. Four faces suffice for
    # these narrow tapered stems at the original sprite resolution.
    axis=root-joint
    axis=axis/np.linalg.norm(axis)
    lateral=np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [1,0,0])
    lateral/=np.linalg.norm(lateral)
    across=np.cross(axis,lateral)
    end=root+.006*blade/np.linalg.norm(blade)
    ring=[end+.008*(cos(i*tau/3)*lateral+sin(i*tau/3)*across) for i in range(3)]
    closed_faces(mesh,[ring]+[(joint,ring[(i+1)%3],ring[i]) for i in range(3)],"stem")


def make(idx, canvas, materials):
    mesh=Mesh()
    stems=[]
    for j,(u,v,d) in enumerate(TIPS[idx]):
        end=point(u,v,d)
        x=62+(u-62)*.55
        foot=point(x,184+64*d*.64,d*.64)
        foot[2]=SOIL-.018
        knee=foot*.42+end*.58
        knee[:2]+=(.017*cos(j*2.1),.019*sin(j))
        rings=[]
        for hub,rad in ((foot,.016),(knee,.013)):
            rings.append([hub+np.array((rad*cos(i*tau/3),rad*sin(i*tau/3),0)) for i in range(3)])
        base,mid=rings
        faces=[base[::-1]]
        for i in range(3):
            k=(i+1)%3
            faces.extend(((base[i],base[k],mid[k],mid[i]),(mid[i],mid[k],end)))
        closed_faces(mesh,faces,"stem")
        for p,q in ((foot,knee),(knee,end)):
            stems.append((np.array(project(p)),np.array(project(q)),p,q))
    r,g,b,a=canvas.transpose(2,0,1)
    yy,xx=np.indices(r.shape)
    mask=(a>130)&(g>=r*.98)&(g>b*1.09)&(yy<208)
    count,length,width=SHAPES[idx]
    for j,(u,v,angle) in enumerate(leaf_profiles(mask,count,length,width)):
        delta=np.array((cos(angle),sin(angle)))*length*1.28
        lateral=np.array((-sin(angle),cos(angle)))*width*1.45
        target=np.array((u,v))
        best=None
        for ap,aq,p,q in stems:
            axis=aq-ap
            pos=np.clip((target-ap)@axis/(axis@axis),.02,.98)
            screen=ap+axis*pos
            dist=np.linalg.norm(target-screen)
            if best is None or dist<best[0]:best=(dist,p+pos*(q-p),screen)
        dist,joint,screen=best
        if delta@(target-screen)<0:delta=-delta
        d=(joint[0]+joint[1])*.5
        tipdepth=.048*cos(j*2.39)+.021*sin(j*.9)
        # Seat the lowest lobes above the recessed soil even where the source
        # shows them hanging toward the viewer over the front rail.
        d=max(d,(v+abs(delta[1])+K*(SOIL+.035)-224)/64+abs(tipdepth))
        root=point(*(target-delta),d)
        ring=(point(*(target+lateral),d+tipdepth*.6+.012),
              point(u,v,d+tipdepth*.6+.041),
              point(*(target-lateral),d+tipdepth*.6-.012),
              point(u,v,d+tipdepth*.6-.012))
        end=point(*(target+delta),d+tipdepth)
        if np.linalg.norm(root-joint)<.095 and (idx!=28 or (screen-target)@delta<-.45*(delta@delta)):
            root=joint
        else:
            petiole(mesh,joint,root,end-root)
        faces=[]
        if idx==28:
            # Two side lobes and their sinuses distinguish these broad leaves.
            outline=[root]
            for along,across in ((-.13,1.12),(.28,.47),(1,0),(.33,-.44),(-.03,-1.18),(-.53,-.70)):
                xy=target+delta*along+lateral*across
                outline.append(point(*xy,d+tipdepth*(along+1)*.5+.020*across))
            for p,q in zip(outline,outline[1:]+outline[:1]):
                faces.extend(((ring[1],p,q),(ring[3],q,p)))
        else:
            left,ridge,right,_=ring
            faces=folded_blade(np.array((root,left,ridge,right,end)))
        closed_faces(mesh,faces,"leaf")
    # Dense interior leaf whorls sit directly on the branches. Their sampled
    # mids and veins remain visible from above and between the outer shoots.
    for j,(ap,aq,p,q) in enumerate(stems):
        if j%2==0:continue
        frac={24:.71,25:.56,26:.66,27:.20,28:.51}[idx]
        hub=p+(q-p)*frac
        radius={24:.066,25:.064,26:.083,27:.064,28:.115}[idx]
        mesh.ellipsoid(*hub,radius,radius*.85,radius*(1.38 if idx==25 else 1.09),"leaf",5,2)
    stemmask=mask&(g<91)
    if idx==25:
        near=mask.copy()
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0)):
            near|=np.roll(mask,(dy,dx),axis=(0,1))
        stemmask=near&(a>150)&(r>g*1.16)&(g>b*1.16)&(yy<174)
    masks={"leaf":mask,"stem":stemmask}
    if idx==27:
        flowers=(a>125)&(r>g*1.12)&(b>g*.91)&(b>r*.54)&(yy<195)
        masks["bloom"]=flowers
        for j,(x,top,bot,d) in enumerate(SPIKES):
            stalk=np.array(TIPS[idx][j])
            anchor=point(*stalk)
            head=point(x,top,d)
            foot=point(x,bot,d)
            mesh.segment(foot,head,.014,"bloom",3)
            if np.linalg.norm(anchor-head)>.0001:mesh.segment(anchor,head,.009,"stem",3)
            for k,v in enumerate(np.linspace(top+1,bot-1,max(3,(bot-top)//2))):
                s=(-1 if k%2 else 1)
                x0,y0,z0=point(x+s*1.0,v,d+.008*sin(k*2))
                mesh.ellipsoid(x0,y0,z0,.032,.029,.035,"bloom",3,2)
    for label,valid in masks.items():
        key=f"dark_{idx}_{label}"
        materials[key]=finish(filled_field(canvas,valid)[122:211,:])
        for j,(points,kind,_) in enumerate(mesh.faces):
            if kind==label:
                uv=[(np.clip(u/128,.001,.999),np.clip((v-122)/89,.001,.999)) for u,v in map(project,points)]
                mesh.faces[j]=points,key,uv
    return mesh
