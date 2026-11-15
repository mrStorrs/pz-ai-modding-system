"""Low-poly profiles for furniture inspected in the Constown/Cathaya catalogues."""
import math,re
from model_geometry import Mesh
from furniture_templates import sampled_material
from authored_models import project_front


def bounds(values,image):
    _,_,w,h,ox,oy,ow,oh=values;scale=1 if (ow,oh)==(64,128) else 2
    mask=image.getchannel('A').point(lambda a:255 if a>180 else 0);box=mask.getbbox()
    if box is None:return None
    a,b,c,d=box
    bottom=[x for x in range(a,c) if mask.getpixel((x,d-1))]
    u=(ox+sum(bottom)/len(bottom)-ow/2)/(32*scale)
    v=(oy+d-(oh-16*scale))/(16*scale)
    x1=(u+v)/2;y1=(v-u)/2
    x0=(ox+a-ow/2)/(32*scale)+y1
    y0=x1-(ox+c-ow/2)/(32*scale)
    z=(oh-16*scale+16*scale*(x0+y0)-oy-b)/(39.191833*scale)
    if not (.1<x1-x0<2 and .1<y1-y0<2 and .1<z<3):return None
    return x0,x1,y0,y1,z


def make(owner,name,props,values,image,solid):
    if owner not in ('Constown42','Cathaya Valley 2.0 B42 version'):return None
    label=(props.get('GroupName','')+' '+props.get('CustomName','')).lower()
    kind=None
    if 'shelve' in label:kind='shelves'
    elif any(x in label for x in ('locker','safe','fridge','drawers','tool box','military chest','wooden box','groceries box','command block','military crate')):kind='cabinet'
    elif 'barrel' in label:kind='barrel'
    elif ' bin' in label:kind='bin'
    elif 'floor lamp' in label:kind='lamp'
    elif label.strip()=='portable barrier':kind='barrier'
    elif 'rack' in label:kind='rack'
    else:return None
    extent=bounds(values,image)
    if extent is None:return None
    x0,x1,y0,y1,z=extent;cx=(x0+x1)/2;cy=(y0+y1)/2
    m=Mesh();body=sampled_material(image,solid);frame=sampled_material(image,solid,.5)
    degrees={'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0)
    if kind in ('cabinet','bin'):
        m.box(x0,x1,y0,y1,0,z,body)
        if kind=='bin':m.box(x0-.01,x1+.01,y0-.01,y1+.01,z-.04,z+.015,frame)
    elif kind=='shelves':
        for height in (.02,z*.36,z*.69,z-.035):m.box(x0,x1,y0,y1,height,height+.035,body)
        # Rotate the back and uprights with the actual source Facing.
        c,s=math.cos(math.radians(-degrees)),math.sin(math.radians(-degrees))
        ps=[(x*c-y*s,x*s+y*c) for x,y in ((x0,y0),(x0,y1),(x1,y0),(x1,y1))]
        a,b=min(p[0] for p in ps),max(p[0] for p in ps);d,e=min(p[1] for p in ps),max(p[1] for p in ps)
        upright=Mesh()
        for x in (a,b-.035):
            for y in (d,e-.035):upright.box(x,x+.035,y,y+.035,0,z,frame)
        if 'large vhs' in label or 'old shelves' in label:upright.box(a,b,d,d+.025,0,z,body)
        m.add(upright.transformed(degrees))
    elif kind=='barrel':m.frustum(cx,cy,0,min(x1-x0,y1-y0)/2,min(x1-x0,y1-y0)/2,z,body,12)
    elif kind=='lamp':
        r=min(x1-x0,y1-y0)/2
        m.frustum(cx,cy,0,r*.65,r*.65,.035,frame,12)
        m.frustum(cx,cy,.03,.018,.018,z*.77,frame,8)
        m.frustum(cx,cy,z*.72,r,r*.60,z*.28,body,12)
    elif kind=='barrier':
        for x in (x0,x1-.04):
            m.box(x,x+.035,y0,y1,0,.035,frame);m.box(x,x+.035,cy-.017,cy+.017,0,z,frame)
        for height in (.12,z-.04):m.box(x0,x1,cy-.017,cy+.017,height,height+.03,body)
        for i in range(1,8):
            x=x0+(x1-x0)*i/8;m.box(x,x+.02,cy-.01,cy+.01,.12,z-.02,body)
    elif kind=='rack':
        for x in (x0,x1-.035):
            m.box(x,x+.035,y0,y1,0,.04,frame);m.box(x,x+.035,cy-.017,cy+.017,0,z,frame)
        m.box(x0,x1,cy-.017,cy+.017,z-.035,z,body)
        if 'containers' in label:m.box(x0+.06,x1-.06,y0+.04,y1-.04,.1,z*.28,body)
    return project_front(m,name,values,image),kind+' inspected profile'
