"""Low-poly furniture profiles; generated approximations require visual review."""
import math,re
from model_geometry import Mesh
from furniture_templates import sampled_material
from furniture_templates import make as furniture_template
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
    label=(props.get('GroupName','')+' '+props.get('CustomName','')).lower()
    kind=None
    if re.search(r'\b(chair\d*|bed\d*|couch\d*|sofa\d*|table\d*|desk\d*)\b',label):
        height=.85 if 'couch' in label else .55 if 'bed' in label else .78
        if 'chair' in label:height=.65 if 'stacked hay' in label else 1.0
        data=[]
        half=.26 if 'chair' in label else .45
        for x in (-half,half):
            for y in (-half,half):
                for z in (0,height):data.extend((x,z,y,0,0,0,1,0))
        replacement=furniture_template(data,name,values,image,props,solid)
        if replacement:return project_front(replacement[0],name,values,image,solid),replacement[1]+' catalogue profile'
    if any(x in label for x in ('shelve','bookshelf','bookcase','shelving')):kind='shelves'
    elif any(x in label for x in ('locker','safe','fridge','freezer','drawer','tool box','military chest','wooden box','groceries box','command block','military crate','wardrobe','cabinet','vending','stove','oven','counter')):kind='cabinet'
    elif 'barrel' in label:kind='barrel'
    elif ' bin' in label:kind='bin'
    elif 'floor lamp' in label:kind='lamp'
    elif label.strip()=='portable barrier':kind='barrier'
    elif 'rack' in label:kind='rack'
    elif 'bathtub' in label or props.get('CustomName','').lower()=='bath':kind='tub'
    elif 'toilet' in label:kind='urinal' if props.get('CustomName')=='toilet1' else 'toilet'
    elif label.startswith('well '):kind='well'
    elif 'umbrella bucket' in label:kind='bucket'
    elif 'ladder' in label:kind='ladder'
    else:return None
    extent=bounds(values,image)
    if extent is None:
        if kind=='barrier':extent=(-.45,.45,-.3,.3,.9)
        elif kind=='rack':extent=(-.45,.45,-.3,.3,1.5)
        elif kind in ('tub','toilet','urinal','well','bucket'):extent=(-.45,.45,-.45,.45,.6)
        else:return None
    degrees={'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0)
    x0,x1,y0,y1,z=extent
    c,s=math.cos(math.radians(-degrees)),math.sin(math.radians(-degrees))
    ps=[(x*c-y*s,x*s+y*c) for x,y in ((x0,y0),(x0,y1),(x1,y0),(x1,y1))]
    x0,x1=min(p[0] for p in ps),max(p[0] for p in ps)
    y0,y1=min(p[1] for p in ps),max(p[1] for p in ps)
    if kind in ('barrier','rack'):
        # The feet set sprite extents; their diagonal pixels do not describe the frame width.
        x0,x1,y0,y1=-.45,.45,-.30,.30
    cx=(x0+x1)/2;cy=(y0+y1)/2
    m=Mesh();body=sampled_material(image,solid);frame=sampled_material(image,solid,.5)
    if kind in ('tub','toilet','urinal','well','bucket'):cx=cy=0
    if kind in ('cabinet','bin'):
        m.box(x0,x1,y0,y1,0,z,body)
        if kind=='bin':m.box(x0-.01,x1+.01,y0-.01,y1+.01,z-.04,z+.015,frame)
    elif kind=='shelves':
        for height in (.02,z*.36,z*.69,z-.035):m.box(x0,x1,y0,y1,height,height+.035,body)
        # Rotate the back and uprights with the actual source Facing.
        for x in (x0,x1-.035):
            for y in (y0,y1-.035):m.box(x,x+.035,y,y+.035,0,z,frame)
        if 'large vhs' in label or 'old shelves' in label or owner=='Erikas_Tiles':m.box(x0,x1,y0,y0+.025,0,z,body)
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
    elif kind=='tub':
        gx,gy=map(int,props.get('SpriteGridPos','0,0').split(','));lo_x,hi_x,lo_y,hi_y=props['_GridBounds']
        m.box(-.44,.44,-.5,.5,.07,.14,body)
        for x in (-.47,.39):m.box(x,x+.08,-.5,.5,.10,.58,body)
        if gy==lo_y:m.box(-.45,.45,-.5,-.42,.1,.58,body)
        if gy==hi_y:m.box(-.45,.45,.42,.5,.1,.58,body)
    elif kind=='toilet':
        m.ellipsoid(0,.03,.23,.17,.24,.22,body,12,4)
        m.torus(0,.08,.45,.235,.05,body,12,4)
        m.box(-.24,.24,-.34,-.19,.4,.91,body)
        m.box(-.26,.26,-.35,-.18,.90,.94,body)
    elif kind=='urinal':
        m.box(-.19,.19,-.47,-.39,.48,1.35,body)
        m.ellipsoid(0,-.27,.56,.20,.23,.16,body,12,4)
        m.torus(0,-.24,.65,.17,.035,body,12,4)
        m.segment((0,-.43,1.35),(0,-.43,1.58),.018,frame)
    elif kind=='well':
        for level in range(4):m.torus(0,0,.12+level*.15,.36,.09,body,12,4)
        m.frustum(0,0,.1,.27,.27,.02,frame,12)
        for x in (-.38,.38):m.box(x-.04,x+.04,-.04,.04,.55,1.15,frame)
        m.segment((-.44,0,1.02),(.44,0,1.02),.04,frame)
        m.segment((0,0,1.02),(0,0,.3),.01,frame)
    elif kind=='bucket':
        m.frustum(0,0,0,.16,.19,.48,body,12)
        m.torus(0,0,.48,.18,.018,frame,12,4)
    elif kind=='ladder':
        for x in (x0,x1):m.segment((x,y1,.02),(x,y0,z),.022,frame)
        steps=max(2,min(9,round(z/.22)))
        for i in range(1,steps):
            t=i/steps;y=y1+(y0-y1)*t;m.segment((x0,y,z*t),(x1,y,z*t),.017,body)
        if 'step' in label or 'fold' in label:
            for x in (x0,x1):m.segment((x,y0,z),(x,y0-(y1-y0),.02),.022,frame)
    return project_front(m.transformed(degrees),name,values,image,solid),kind+' inspected profile'
