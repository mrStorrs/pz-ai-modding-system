"""Bounded, deterministic solid foliage and planters for custom furniture."""
import hashlib,math,random
from model_geometry import Mesh
from furniture_templates import sampled_material


def make(name,props,values,image,solid):
    label=(props.get('GroupName','')+' '+props.get('CustomName','')).lower()
    if not any(word in label for word in ('plant','flowerbed','flower chest','garden pot','dragon tree','decorate plant','bamboo')):return None
    if props.get('MoveType')=='WallObject' or any(k.startswith('attached') for k in props):return None
    _,_,w,h,ox,oy,ow,oh=values;scale=1 if (ow,oh)==(64,128) else 2
    height=max(.4,min(2.5,(oh-16*scale-oy)/(39.191833*scale)-.25))
    opaque=image.getchannel('A').point(lambda a:255 if a>200 else 0).getbbox()
    if opaque is None:return None
    crop=image.crop((opaque[0],opaque[1]+int((opaque[3]-opaque[1])*.7),opaque[2],opaque[3]));body=sampled_material(crop,solid)
    rng=random.Random(int.from_bytes(hashlib.sha256(label.encode()).digest()[:8],'little'))
    m=Mesh();box=any(word in label for word in ('planter','flowerbed','chest','container'))
    if box:
        base=min(.6,height*.55)
        m.box(-.46,.46,-.42,.42,0,base,body)
        m.box(-.43,.43,-.39,.39,base,base+.015,'soil')
        centers=[(-.27,-.18),(.25,-.15),(-.22,.20),(.25,.20)]
    else:
        base=min(.42,height*.35)
        m.frustum(0,0,0,.16,.23,base,body,10)
        m.frustum(0,0,base-.01,.20,.20,.02,'soil',10)
        centers=[(0,0)]
    if any(word in label for word in ('empty','tainted water','water container','coffin','broken','straw')):return m,'planter/container'
    flowering=any(word in label for word in ('flower','rose'))
    upper=image.crop((0,0,w,max(1,h//2)))
    greens=sum(a>150 and g>r*1.15 and g>b*1.1 and g>35 for r,g,b,a in upper.getdata())
    if greens<5 and not flowering:return m,'empty planter/container'
    for cx,cy in centers:
        stem=max(.12,height-base)
        m.segment((cx,cy,base),(cx,cy,base+stem*.8),.015,'wood',6)
        for j in range(6):
            angle=j*math.tau/6+rng.uniform(-.2,.2);z=base+stem*(.3+.1*j)
            x=cx+math.cos(angle)*.19;y=cy+math.sin(angle)*.19
            side=(-math.sin(angle)*.065,math.cos(angle)*.065)
            tip=(cx+math.cos(angle)*.34,cy+math.sin(angle)*.34,z+.05)
            ps=[(cx,cy,z-.05),(x+side[0],y+side[1],z+.06),tip,(x-side[0],y-side[1],z+.06)]
            color='leaf' if j%2 else 'green';m.face(ps,color);m.face(ps[::-1],color)
            if flowering:
                color='pink' if 'red' not in label else 'red'
                m.ellipsoid(x,y,z+.06,.055,.055,.035,color,6,2)
    return m,'solid planter and foliage'
