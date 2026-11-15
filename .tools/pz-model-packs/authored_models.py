"""Source-specific geometry for inspected gaps in the exported depth meshes."""
import math,re
from model_geometry import Mesh
from furniture_templates import sampled_material


def planar(name, props, values, fixed=-.47):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    if any(k in props for k in ('attachedW','attachedE')):west=True
    elif any(k in props for k in ('attachedN','attachedS')):west=False
    else:west=props.get('Facing') in ('E','W')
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


def project_front(mesh, name, values, image, solid=None):
    _,_,w,h,ox,oy,ow,oh = values
    scale = 1 if (ow,oh)==(64,128) else 2
    texture=name
    if solid is not None:
        material=sampled_material(image,solid)
        canvas=solid[material].resize(image.size)
        canvas.alpha_composite(image)
        texture=name+'_opaque';solid[texture]=canvas
    faces=[]
    for ps, material, uv in mesh.faces:
        p,q,r=ps[:3];a=[q[i]-p[i] for i in range(3)];b=[r[i]-p[i] for i in range(3)]
        normal=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
        projected=[((32*scale*(x-y)+ow/2-ox)/w,(oh-16*scale+16*scale*(x+y)-39.191833*scale*z-oy)/h) for x,y,z in ps]
        probes=projected+[(sum(u for u,v in projected)/len(ps),sum(v for u,v in projected)/len(ps))]
        opaque=all(0<=u<=1 and 0<=v<=1 and image.getpixel((min(w-1,int(u*w)),min(h-1,int(v*h))))[3]>200 for u,v in probes)
        inside=all(-.04<=u<=1.04 and -.04<=v<=1.04 for u,v in projected)
        if (opaque or solid is not None and inside) and normal[0]+normal[1]+normal[2]*.8164966>0:
            faces.append((ps,texture,[(max(0,min(1,u)),max(0,min(1,v))) for u,v in projected]))
        else:faces.append((ps,material,uv))
    mesh.faces=faces
    return mesh


def make(owner,name,props,values,image,solid):
    label=props.get('CustomName','').lower()
    if owner=='Roccos_Tiles' and name in ('Roccos_Tiles_Plants_03_22','Roccos_Tiles_Plants_03_30','Roccos_Tiles_Plants_03_38','Roccos_Tiles_Plants_03_42'):
        return planar(name,props,values),'source wall-flower decoration'
    if owner=='HavenFall' and 'hanging' in props.get('GroupName','').lower() and label=='singlebed':
        m=Mesh();body=sampled_material(image,solid);gx,gy=map(int,props.get('SpriteGridPos','0,0').split(','));lo_x,hi_x,lo_y,hi_y=props['_GridBounds']
        middle=(lo_y+hi_y)/2;half=(hi_y-lo_y+1)/2
        def height(y):return .3+.45*((gy+y-middle)/half)**2
        for i in range(8):
            y0=-.5+i/8;y1=y0+.125;ps=[(-.32,y0,height(y0)),(.32,y0,height(y0)),(.32,y1,height(y1)),(-.32,y1,height(y1))]
            m.face(ps,body);m.face(ps[::-1],body)
        for end,edge in ((lo_y,-.5),(hi_y,.5)):
            if gy==end:
                m.segment((0,edge,0),(0,edge,.9),.04,'wood')
                for x in (-.32,.32):m.segment((x,edge,.75),(0,edge,.9),.009,'darkwood',5)
        return m.transformed({'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0)),'hammock section with sagging fabric'
    if owner=='RaccoonCityB42' and props.get('GroupName')=='Speaker' and label=='cabinet':
        m=Mesh();body=sampled_material(image,solid);frame=sampled_material(image,solid,.5)
        m.box(-.35,.10,-.25,.25,0,1.25,body)
        m.box(.10,.52,-.25,.25,0,.5,body)
        for z in (.33,.88):m.segment((-.125,.25,z),(-.125,.27,z),.14,frame,12)
        m=m.transformed({'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0))
        return project_front(m,name,values,image,solid),'stacked speakers and subwoofer'
    if owner=='RaccoonCityB42' and props.get('GroupName') in ('Bar','Bar Middle','Bar Corner') and 'counter' in label and (label.startswith(('counter w','counter e')) or label.startswith('counter') and label[-1:] in ('1','2','3') and props.get('GroupName')=='Bar'):
        m=Mesh();body=sampled_material(image,solid);frame=sampled_material(image,solid,.6)
        m.box(-.47,.47,-.4,.4,.92,.98,body)
        m.box(-.28,.28,-.22,.22,0,.035,frame)
        a,b,c,d=(-.12,-.05,.035),(.12,-.05,.035),(.39,-.05,.92),(-.39,-.05,.92)
        back=[(x,.05,z) for x,y,z in (a,b,c,d)]
        m.face([a,b,c,d],body);m.face(back[::-1],body)
        for i in range(4):j=(i+1)%4;m.face([[a,b,c,d][i],back[i],back[j],[a,b,c,d][j]],body)
        m=m.transformed({'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0))
        return project_front(m,name,values,image,solid),'tapered bar support and countertop'
    if owner=='Erikas_Tiles' and 'folding' in props.get('GroupName','').lower():
        frame=sampled_material(image,solid,.7);body=sampled_material(image,solid)
        m=Mesh()
        for x in (-.25,.25):
            m.segment((x,-.32,.02),(x,.20,.51),.016,frame)
            m.segment((x,.32,.02),(x,-.24,.94),.016,frame)
        for y,z in ((-.29,.06),(.29,.06),(-.19,.78)):
            m.segment((-.25,y,z),(.25,y,z),.014,frame)
        m.ellipsoid(0,.01,.47,.25,.22,.025,body,12,3)
        m.box(-.24,.24,-.25,-.22,.70,.91,body)
        m=m.transformed({'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0))
        return project_front(m,name,values,image,solid),'folding metal chair'
    if props.get('MoveType')=='FloorRug':
        _,_,w,h,ox,oy,ow,oh=values;scale=1 if (ow,oh)==(64,128) else 2;z=.008
        ps=[]
        for px,py in ((0,h),(w,h),(w,0),(0,0)):
            a=(ox+px-ow/2)/(32*scale);b=(oy+py-(oh-16*scale)+39.191833*scale*z)/(16*scale)
            ps.append(((a+b)/2,(b-a)/2,z))
        uv=[(0,1),(1,1),(1,0),(0,0)]
        if (ps[1][0]-ps[0][0])*(ps[2][1]-ps[0][1])-(ps[1][1]-ps[0][1])*(ps[2][0]-ps[0][0])<0:ps.reverse();uv.reverse()
        m=Mesh();m.face(ps,name,uv)
        return m,'floor rug/decal'
    attached=props.get('MoveType')=='WallObject' or any(k.startswith('attached') for k in props)
    whole_label=(props.get('GroupName','')+' '+label).lower()
    wall_graphic=attached and any(word in whole_label for word in ('painting','poster','sign','vines','flower','plaque','portrait','logo','mural','wallpaper'))
    if re.fullmatch(r'(painting|poster|wallpaper)\d*',label) or label=='melos wallpapers' or wall_graphic or (label=='sign' and any(k.startswith('attached') for k in props)) or props.get('GroupName')=='Emoji' or (owner=='Roccos_Tiles' and '_Poster_' in name) or (owner=='Constown42' and name.startswith('pineville_artworks_')) or (owner=='Cathaya Valley 2.0 B42 version' and (props.get('GroupName')=='Guangzhou' or label=='paper')):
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
            return project_front(m,name,values,image,solid),'three-level shelf section'
        if name in ('robin_furniture_light01_5','robin_furniture_light01_7'):
            body=sampled_material(image,solid);frame=sampled_material(image,solid,.35)
            m.box(-.437,.437,-.297,.297,0,1.5813,frame)
            m.box(-.41,.41,.297,.32,.04,1.54,body)
            return project_front(m,name,values,image,solid),'fridge south orientation'
    return None
