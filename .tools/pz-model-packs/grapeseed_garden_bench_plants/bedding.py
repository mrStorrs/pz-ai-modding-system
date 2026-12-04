"""Source-registered blue and pink bedding flowers in weathered nursery troughs."""

from math import cos, pi, sin, sqrt, tau

import numpy as np
from PIL import Image, ImageFilter

from grapeseed_garden_shop.pale_planter import filled_field, finish
from source_fit import K, project, source_canvas
from .nursery_trough import frame, position, world as trough_point


# Flower centers in the original 126 × 68 ornamental bed, before each tile's crop.
EAST = ((97,23),(109,27),(114,35),(105,35),(95,28),(93,38),(87,46),(76,49),
        (76,42),(66,46),(64,56),(53,53),(47,48),(78,28),(82,35),(65,35),(51,41))
WEST = ((76,49),(76,42),(66,46),(64,56),(53,53),(47,48),(40,43),(28,39),
        (16,32),(8,32),(16,26),(27,25),(31,17),(40,22),(40,31),(48,29),
        (65,35),(55,35),(51,41))
OFFSETS = ((-19,158),(19,156),(-15,159),(20,156))


DEPTH_OFFSETS = ({5:-.5,9:.5,16:-.5},{6:-1.,9:-2.},{5:-.5,7:3.},{6:-.5,9:-2.})


def world(length,width,rise,mirrored):
    # Register the apron and all four toes to the native #14/#15 frame outlines.
    origin = np.array(trough_point(0,.5,0,mirrored))
    scale = (1.04,1.007,1) if mirrored else (1.027,1,1)
    return (trough_point(length,width,rise,mirrored)-origin)*scale+origin+(0,-.005,0)


def ground(point,mirrored):
    a,b = np.array([world(.055,.10,21,mirrored),world(.945,.90,21,mirrored)])
    return np.array((*np.clip(point[:2],np.minimum(a,b)[:2],np.maximum(a,b)[:2]),20.9/K))


def seat_root(root,points,mirrored):
    # Keep every sloping stem edge inside the opening until it clears the top of the timber.
    corners = np.array([world(.028,.07,23,mirrored),world(.972,.93,23,mirrored)])[:,:2]
    low,high = corners.min(axis=0),corners.max(axis=0)
    allowed_low,allowed_high = low.copy(),high.copy()
    for tip in points:
        fraction = (23.05/K-root[2])/(tip[2]-root[2])
        if fraction>=1:
            continue
        allowed_low = np.maximum(allowed_low,(low-fraction*tip[:2])/(1-fraction))
        allowed_high = np.minimum(allowed_high,(high-fraction*tip[:2])/(1-fraction))
    return np.array((*np.clip(root[:2],allowed_low,allowed_high),root[2]))


def foliage(mesh,mirrored,key):
    boundary = ((.08,.11),(.36,.09),(.66,.10),(.91,.11),(.94,.32),(.92,.64),
                (.91,.89),(.66,.92),(.35,.90),(.08,.88),(.06,.66),(.07,.36))
    if not mirrored:
        boundary = boundary[::-1]
    base = [world(s,t,20.9,mirrored) for s,t in boundary]
    tips = [world(s,t,25.2+1.05*cos(j*2.1),mirrored) for j,(s,t) in enumerate(boundary)]
    for j in range(len(tips)):
        q = (j+1)%len(tips)
        mesh.face((base[j],base[q],tips[q],tips[j]),key,((.04,.94),(.94,.94),(.94,.05),(.04,.05)))
        mesh.face((tips[j],tips[q],world(.5,.5,26,mirrored)),key,((.04,.94),(.94,.94),(.50,.05)))


def individual_leaves(mesh,source,mask,mirrored,key):
    light = np.where(mask,source[:,:,1],0).astype("uint8")
    image = Image.fromarray(light).filter(ImageFilter.GaussianBlur(.65))
    peaks = np.asarray(image)==np.asarray(image.filter(ImageFilter.MaxFilter(5)))
    selected = []
    for v,u in sorted(zip(*np.where(peaks&mask)),key=lambda p:-int(light[p])):
        if any((u-x)**2+(v-y)**2<24 for x,y in selected):
            continue
        selected.append((u,v))
        if len(selected)==19:
            break
    for i,(u,v) in enumerate(selected):
        rise = 28+1.5*cos(i*2.1)
        z = rise/K
        tip = np.array((*position(u,v,z),z))
        root = ground(tip+[.085*cos(i*2.4),.085*sin(i*2.4),0],mirrored)
        axis = tip-root
        across = np.cross(axis,(.5,.5,1))
        across *= .032/max(.0001,np.linalg.norm(across))
        ridge = np.cross(across,axis)
        ridge *= .014/max(.0001,np.linalg.norm(ridge))
        mid = root+.58*axis+ridge
        # Raise low leaf edges enough to let the blade project over the rim.
        mid[2] = max(mid[2],24.8/K+abs(across[2]))
        root = seat_root(root,(tip,mid+across,mid-across),mirrored)
        front = ((.5,.95),(.05,.48),(.95,.48))
        for vertices,uv in (((root,mid+across,mid-across),front),
                            ((mid+across,tip,mid-across),((.05,.48),(.5,.05),(.95,.48))),
                            ((root,mid-across,tip),((.5,.95),(.95,.48),(.5,.05))),
                            ((root,tip,mid+across),((.5,.95),(.5,.05),(.05,.48)))):
            mesh.face(vertices,key,uv)


def flower(mesh,materials,name,index,center,radius,source,region,leaf,mirrored):
    u,v = center
    rise = 27.5+2.4*sin(index*2.4)
    if index==9 and not mirrored:
        rise += .5
    z = rise/K
    head = np.array((*position(u,v,z),z))
    root = ground(head,mirrored)
    # Place the underside above the rim even on flowers that hang over the outer plank.
    normal = np.array((.20+.32*sin(index*2.1),.19+.31*cos(index*2.4),1.))
    normal /= np.linalg.norm(normal)
    east = np.cross((0,0,1),normal)
    east /= np.linalg.norm(east)
    north = np.cross(normal,east)
    key = f"{name}_petals_{index}"
    size = int(np.ceil(radius+2))
    x,y = int(round(u)),int(round(v))
    crop = source[y-size:y+size+1,x-size:x+size+1]
    mask = region[y-size:y+size+1,x-size:x+size+1]
    materials[key] = finish(filled_field(crop,mask))
    back = np.array(leaf.resize((2*size+1,2*size+1)))
    yy,xx = np.indices(back.shape[:2])
    colored = (xx-size)**2+(yy-size)**2>(size*.39)**2
    back[colored] = np.asarray(materials[key])[colored]
    materials[key+"_back"] = Image.fromarray(back)
    rim,uv,back_uv = [],[],[]
    for j in range(10):
        angle = tau*j/10+index*.67
        width = (.92 if j%2 else 1.14)*radius/(64*sqrt(2))
        p = head+width*(east*cos(angle)+north*sin(angle))+normal*(.010 if j%2 else .018)
        rim.append(p)
        back_uv.append((.5+.46*cos(angle),.5+.46*sin(angle)))
        px,py = project(p)
        uv.append(np.clip(((px-x+size+.5)/(2*size+1),(py-y+size+.5)/(2*size+1)),.01,.99))
    root = seat_root(root,rim,mirrored)
    variant = int(name.rsplit("_",1)[1])-4
    shift = DEPTH_OFFSETS[variant].get(index,0)*np.array((1/64,1/64,1/K))
    head += shift
    rim = [p+shift for p in rim]
    root = seat_root(root,rim,mirrored)
    for j in range(10):
        q = (j+1)%10
        mesh.face((root,rim[q],rim[j]),key+"_back",((.5,.5),back_uv[q],back_uv[j]))
        mesh.face((head,rim[j],rim[q]),key,((.5,.5),uv[j],uv[q]))


def make(name,values,image,materials):
    variant = int(name.rsplit("_",1)[1])-4
    mirrored = bool(variant%2)
    source = source_canvas(values,image)
    mesh = frame(name,source,materials,mirrored,placement=world)
    offset = OFFSETS[variant]
    landmarks = WEST if mirrored else EAST+(((40,43),) if variant==2 else ())
    centers = [(u+offset[0],v+offset[1]) for u,v in landmarks]
    red,green,blue,alpha = source.transpose(2,0,1)
    ys,xs = np.indices(alpha.shape)
    petals = (blue>red*1.24)&(blue>green*1.12) if variant<2 else (red>green*1.27)&(blue>green*1.15)
    petals &= alpha>150
    gold = (red>blue*1.28)&(green>blue*1.12)&(red>135)&(green>94)&(alpha>165)
    leaves = (green>red*1.06)&(green>blue*1.12)&(alpha>140)&(ys>157)
    leaf = finish(filled_field(source,leaves)[190:200,50:64])
    key = name+"_leaves"
    materials[key] = leaf
    foliage(mesh,mirrored,key)
    individual_leaves(mesh,source,leaves,mirrored,key)
    labels = np.argmin([(xs-u)**2+(ys-v)**2 for u,v in centers],axis=0)
    for i,(u,v) in enumerate(centers):
        region = (labels==i)&petals&((xs-u)**2+(ys-v)**2<85)
        y,x = np.where(region)
        if not len(x):
            raise ValueError(f"Missing native flower at {name} {(u,v)}")
        center = (.45*u+.55*x.mean(),.45*v+.55*y.mean())
        eye = gold&((xs-u)**2+(ys-v)**2<11)
        region |= eye
        radius = np.clip(sqrt(len(x)/pi)*1.05,3.8,6.5)
        flower(mesh,materials,name,i,center,radius,source,region,leaf,mirrored)
    return mesh,"Five-lobed bedding flowers with native petal and eye colors in a worn timber trough"
