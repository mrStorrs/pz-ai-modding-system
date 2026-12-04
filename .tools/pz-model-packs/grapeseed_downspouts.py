"""Open rainwater downspouts with staggered sleeve joints and a swept outlet."""

from math import cos, sin, sqrt, tau

import numpy as np
from PIL import Image

from grapeseed_garden_shop.nursery_pallet import position
from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_picket_fences import runs
from model_geometry import Mesh
from source_fit import K, project, source_canvas

NAMES = tuple(f"grapeseed_misc_details_{i}" for i in range(32) if i%8 in (6,7))


def make(owner,name,props,values,image,materials,source_art):
    canvas = source_canvas(values,image)
    mask = canvas[:,:,3]>145
    rows,cols = np.where(mask)
    left,top = cols.min(),rows.min()
    crop = canvas[top:rows.max()+1,left:cols.max()+1]
    albedo = filled_field(crop,crop[:,:,3]>145)
    shell,inner = name+"-outer",name+"-inner"
    materials[shell] = finish(albedo)
    right = int(name.rsplit("_",1)[1])%2==1
    shaft = np.flatnonzero(mask[top+15]).mean()+.5
    direction = 1 if right else -1
    bands = runs(mask[:top+176].sum(1)>=15)
    assert len(bands)==4
    # Sample the recessed mouth independently so rust from the shaft stays outside.
    inside = np.median(canvas[top+3:top+5,int(shaft)-2:int(shaft)+2,:3],axis=(0,1))
    materials[inner] = Image.fromarray(np.uint8(inside).reshape(1,1,3)).convert("RGBA")
    sections = [(0,top+4.2,8.0),(0,top+6.5,8.0),(0,top+8,5.8)]
    for a,b in bands[1:]:
        center = (a+b)/2
        sections.extend(((0,center-3.2,5.8),(0,center-2.8,8.4),
                         (0,center+.5,8.4),(0,center+1.4,5.8)))
    sections.extend(((.7,top+179,5.8),(2.6,top+184,5.8),(6.2,top+189,5.8),
                     (11.5,top+193.7,5.8),(14.9,top+196.12,5.8),
                     (15.3,top+196.4,9.3),(17.0,top+197.6,9.3)))
    centers = []
    for travel,v,_ in sections:
        z = (229+.5*travel-v)/K
        centers.append(np.array((*position(shaft+direction*travel,v,z),z)))
    mesh = Mesh()
    rings = []
    sides = 8
    for i,((_,_,r),p) in enumerate(zip(sections,centers)):
        axis = centers[min(i+1,len(centers)-1)]-centers[max(i-1,0)]
        axis /= np.linalg.norm(axis)
        side = np.array((0,1,0) if right else (1,0,0))
        normal = np.cross(axis,side)
        normal /= np.linalg.norm(normal)
        side = np.cross(normal,axis)
        rings.append([p+r/(64*sqrt(2))*(side*cos(j*tau/sides)+normal*sin(j*tau/sides)) for j in range(sides)])
    def face(pts,key):
        uv = [tuple(np.clip(((u-left)/crop.shape[1],(v-top)/crop.shape[0]),.002,.998)) for u,v in map(project,pts)]
        mesh.face(pts,key,uv)
    lips = []
    yy,xx = np.indices(crop.shape[:2])
    light = crop[:,:,:3].mean(axis=2)
    for k,idx in enumerate((0,-1)):
        u,v = project(centers[idx])
        area = (((xx+left-u)/9)**2+((yy+top-v)/(5 if idx==0 else 9))**2)
        edge = (area>.46)&(area<1.32)&(crop[:,:,3]>160)
        metal = edge&(light>=np.quantile(light[edge],.36))
        lip = name+f"-lip{k}"
        y,x = np.where(edge)
        bounds = np.s_[y.min():y.max()+1,x.min():x.max()+1]
        patch = crop[bounds]
        materials[lip] = finish(filled_field(patch,metal[bounds]))
        lips.append((lip,left+x.min(),top+y.min(),patch.shape[1],patch.shape[0]))
    def rim_face(pts,entry):
        key,lx,ly,w,h = entry
        mesh.face(pts,key,[tuple(np.clip(((u-lx)/w,(v-ly)/h),.002,.998)) for u,v in map(project,pts)])
    def shaft_uv(p,center):
        u,v = project(p)
        _,vc = project(center)
        # Mirror the hidden hemisphere at the same physical collar height.
        v = vc+abs(v-vc)
        return tuple(np.clip(((u-left)/crop.shape[1],(v-top)/crop.shape[0]),.002,.998))
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for j in range(sides):
            k = (j+1)%sides
            pts = (lo[j],lo[k],hi[k],hi[j])
            if i==0 or i==len(rings)-2:
                rim_face(pts,lips[0 if i==0 else 1])
            elif i<len(rings)-8:
                uv = [shaft_uv(p,centers[i+d]) for p,d in zip(pts,(0,0,1,1))]
                mesh.face(pts,shell,uv)
            else:
                face(pts,shell)
    # An open bore follows the bend. The collars thicken only the outside wall.
    liner = [[p+(q-p)*4.9/sec[2] for q in ring] for p,ring,sec in zip(centers,rings,sections)]
    bore_sections = [0,*range(len(sections)-7,len(sections))]
    for i,k in zip(bore_sections,bore_sections[1:]):
        for j in range(sides):
            h = (j+1)%sides
            face((liner[i][j],liner[k][j],liner[k][h],liner[i][h]),inner)
    for idx in (0,-1):
        for j in range(sides):
            k = (j+1)%sides
            pts = (rings[idx][j],rings[idx][k],liner[idx][k],liner[idx][j])
            rim_face(pts[::-1] if idx==0 else pts,lips[0 if idx==0 else 1])
    # A narrow dark tab hangs below the outlet edge in each original finish.
    bottom = rows.max()
    tip_u = np.mean(np.flatnonzero(mask[bottom]))+.5
    j = int(np.argmin([(project(p)[0]-tip_u)**2+(project(p)[1]-(bottom-6))**2 for p in rings[-1]]))
    root = .5*(rings[-1][j]+liner[-1][j])
    end = root.copy()
    end[2] -= (bottom+.5-project(root)[1])/K
    tab = name+"-tab"
    color = np.mean(canvas[bottom,mask[bottom],:3],axis=0)
    materials[tab] = Image.fromarray(np.uint8(color).reshape(1,1,3)).convert("RGBA")
    mesh.box(root[0]-.006,root[0]+.006,root[1]-.006,root[1]+.006,end[2],root[2]+.002,tab)
    return mesh,"Collared downspout with a rolled open mouth and bent lower outlet"
