"""Source-specific geometry for inspected gaps in the exported depth meshes."""
import math,re
from model_geometry import Mesh
from furniture_templates import sampled_material


def planar(name, props, values):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    west = 'attachedW' in props or props.get('Facing') in ('E', 'W')
    fixed = -.47
    points = []
    for px, py in ((0,h), (w,h), (w,0), (0,0)):
        a = (ox+px-ow/2)/(32*scale)
        if west:
            x, y = fixed, fixed-a
        else:
            x, y = fixed+a, fixed
        z = (oh-16*scale+16*scale*(x+y)-oy-py)/(39.191833*scale)
        points.append((x,y,z))
    m = Mesh(); uv = [(0,1),(1,1),(1,0),(0,0)]
    m.face(points,name,uv);m.face(points[::-1],name,uv[::-1])
    return m


def project_front(mesh, name, values, image):
    _,_,w,h,ox,oy,ow,oh = values
    scale = 1 if (ow,oh)==(64,128) else 2
    faces=[]
    for ps, material, uv in mesh.faces:
        p,q,r=ps[:3];a=[q[i]-p[i] for i in range(3)];b=[r[i]-p[i] for i in range(3)]
        normal=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
        projected=[((32*scale*(x-y)+ow/2-ox)/w,(oh-16*scale+16*scale*(x+y)-39.191833*scale*z-oy)/h) for x,y,z in ps]
        probes=projected+[(sum(u for u,v in projected)/len(ps),sum(v for u,v in projected)/len(ps))]
        opaque=all(0<=u<=1 and 0<=v<=1 and image.getpixel((min(w-1,int(u*w)),min(h-1,int(v*h))))[3]>200 for u,v in probes)
        if opaque and normal[0]+normal[1]+normal[2]*.8164966>0:faces.append((ps,name,projected))
        else:faces.append((ps,material,uv))
    mesh.faces=faces
    return mesh


def make(owner,name,props,values,image,solid):
    label=props.get('CustomName','').lower()
    if re.fullmatch(r'(painting|poster|wallpaper)\d*',label) or label=='melos wallpapers' or (label=='sign' and (props.get('MoveType')=='WallObject' or any(k.startswith('attached') for k in props))) or props.get('GroupName')=='Emoji':
        return planar(name,props,values),'wall artwork'
    if owner=='Estate 39':
        if props.get('MoveType')=='WallObject' or label in ('painting','sign'):
            return planar(name,props,values),'wall artwork'
        m=Mesh()
        if name.startswith('robin_furniture03_') and props.get('GroupName')=='Ro-Miku FS-BL':
            body=sampled_material(image,solid);metal=sampled_material(image,solid,.55)
            for z in (.03,.39,.75):m.box(-.5,.5,-.38,.38,z,z+.045,body)
            m.box(-.5,.5,-.42,-.38,0,.79,metal)
            # Grid partners share open edges; only the two terminal pieces get end panels.
            gx=int(props.get('SpriteGridPos','0,0').split(',')[0])
            if gx==0:m.box(-.5,-.46,-.38,.38,0,.79,metal)
            if gx==2:m.box(.46,.5,-.38,.38,0,.79,metal)
            m=m.transformed({'S':0,'E':270,'N':180,'W':90}[props['Facing']])
            return project_front(m,name,values,image),'three-level shelf section'
        if name in ('robin_furniture_light01_5','robin_furniture_light01_7'):
            body=sampled_material(image,solid);frame=sampled_material(image,solid,.35)
            m.box(-.437,.437,-.297,.297,0,1.5813,frame)
            m.box(-.41,.41,.297,.32,.04,1.54,body)
            return project_front(m,name,values,image),'fridge south orientation'
    return None
