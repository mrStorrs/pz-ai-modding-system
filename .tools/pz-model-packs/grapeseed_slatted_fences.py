"""Three finishes of Grapeseed's open eight-slat fence, corners and end posts."""

from math import floor

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_picket_fences import runs
from model_geometry import Mesh
from source_fit import K, project, source_canvas

PREFIX = "grapeseed_fences_01_"
NAMES = tuple(PREFIX+str(i) for i in range(24,36))
SPANS = (((60,66),(69,75),(77,83),(85,91),(92,98),(101,106),(109,115),(117,123)),
         ((2,8),(10,15),(16,22),(25,31),(34,40),(42,48),(50,56),(59,65)))


def panel(mesh, sprite, key, west, images, skip_seam=False, post=False):
    canvas = source_canvas(*sprite)
    mask = canvas[:,:,3]>145
    spans = SPANS[int(west)]
    if post:
        xs = np.where(mask.any(axis=0))[0]
        spans = [(int(xs[0]),int(xs[-1]))]
    fixed = -.480 if west else -.507
    # Twelve original map stacks paint the white north panel over the olive one.
    overlay = .003 if key==PREFIX+"28" else 0.
    thick = .024
    sign = -1 if west else 1

    def at(along,depth,z):
        return (depth,along,z) if west else (along,depth,z)

    def along(u):
        return fixed+sign*(u-64)/64

    for index,(left,right) in enumerate(spans):
        if skip_seam and index==0:
            continue
        center = (left+right+1)/2
        column = floor(center)
        opaque = np.where(mask[:,column])[0]
        half = (right-left+1)/128-thick/2
        a,b = along(center)-half-overlay,along(center)+half+overlay
        z = (224+32*(fixed+along(center))-opaque[0]-.7)/K
        front,back = fixed+thick/2+overlay,fixed-thick/2-overlay
        if post:
            back -= .006
        lo = [at(q,d,-overlay) for q,d in ((a,back),(b,back),(b,front),(a,front))]
        if west:
            lo.reverse()
        hi = [(x,y,z+overlay-.009*(j in (0,1))) for j,(x,y,_) in enumerate(lo)]
        patch = canvas[opaque[0]:opaque[-1]+1,left:right+1]
        tex = key+f"-slat{index}"
        images[tex] = finish(filled_field(patch,patch[:,:,3]>145))

        def painted(points):
            uv = [np.clip(((u-left)/patch.shape[1],(v-opaque[0])/len(patch)),.005,.995)
                  for u,v in map(project,points)]
            mesh.face(points,tex,uv)

        painted(lo[::-1])
        painted(hi)
        for j in range(4):
            k = (j+1)%4
            painted((lo[j],lo[k],hi[k],hi[j]))
    if post:
        return
    gap = 32 if west else 100
    strips = runs(mask[:,gap])
    assert len(strips)==3
    ground = 224+32*(fixed+along(gap+.5))
    for i,(top,bottom) in enumerate(strips):
        depth = fixed-thick/2
        low,high = (ground-bottom+.75)/K,(ground-top-.25)/K
        # The rails are visible through several gaps along each face.
        samples = []
        for u in np.where((mask.sum(axis=0)>5)&(mask.sum(axis=0)<65))[0]:
            bands = runs(mask[:,u])
            if len(bands)==3:
                first,last = bands[i]
                samples.append((u,canvas[np.rint(np.linspace(first,last,6)).astype(int),u,:3]))
        us,colors = zip(*samples)
        vs = np.linspace(spans[0][0],spans[-1][1],64)
        paint = np.array([[np.interp(vs,us,channel) for channel in row]
                          for row in np.asarray(colors).transpose(1,2,0)]).transpose(0,2,1)
        tex = key+f"-rail{i}"
        images[tex] = finish(paint[:,:,:3])
        start = (-.523 if west else -.51)+overlay
        bounds = (start,start+1,depth-.029-overlay,depth+.003+overlay)
        if west:
            bounds = (*bounds[2:],*bounds[:2])
        mesh.box(*bounds,low-overlay,high+overlay,tex)
        for face in range(len(mesh.faces)-6,len(mesh.faces)):
            vertices,_,_ = mesh.faces[face]
            uv = []
            for p in vertices:
                t = p[int(west)]-start
                if west:
                    t = 1-t
                v = (high+overlay-p[2])/(high-low+2*overlay)
                if all(q[2]==vertices[0][2] for q in vertices):
                    v = (p[int(not west)]-(depth-.029-overlay))/(.032+2*overlay)
                uv.append(tuple(np.clip((t,v),.002,.998)))
            mesh.faces[face] = vertices,tex,uv


def make(owner,name,props,values,image,images,source_art):
    index = NAMES.index(name)
    base = index-index%4
    part = index%4
    mesh = Mesh()
    if part==3:
        panel(mesh,(values,image),name,False,images,post=True)
    else:
        for facing in ((0,1) if part==2 else (part,)):
            key = NAMES[base+facing]
            panel(mesh,source_art[key],key,bool(facing),images,skip_seam=part==2 and facing==0)
    return mesh,"Weathered slatted timber "+("north panel","west panel","joined corner","terminal upright")[part]
