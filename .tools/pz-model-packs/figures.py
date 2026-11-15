"""Solid static Halloween display figures, without NPC or animation logic."""
from model_geometry import Mesh,COLORS
from authored_models import project_front
from PIL import Image


def make(owner,name,props,values,image,solid):
    if owner!='PertsPartyTiles' or not name.startswith('pert_halloween_02_'):return None
    m=Mesh();group=props.get('GroupName');label=props.get('CustomName')
    if group=='Skeleton' and label=='Abe':
        m.frustum(0,0,.61,.14,.19,.40,'black',8)
        m.ellipsoid(0,0,1.15,.105,.095,.13,'beard',8,3)
        m.frustum(0,0,1.28,.17,.17,.025,'black',12)
        m.frustum(0,0,1.305,.115,.105,.25,'black',12)
        for x in (-.105,.105):
            m.segment((x,0,.67),(x,.31,.45),.055,'black',6)
            m.segment((x,.31,.45),(x,.36,.08),.048,'black',6)
            m.ellipsoid(x,.42,.07,.065,.12,.05,'black',8,3)
            side=-1 if x<0 else 1
            m.segment((side*.17,0,.97),(side*.24,.11,.73),.045,'black',6)
            m.segment((side*.24,.11,.73),(side*.13,.33,.59),.03,'black',6)
            m.ellipsoid(side*.13,.33,.59,.035,.05,.025,'beard',6,2)
        m.box(-.16,.16,-.12,.12,.53,.60,'black')
        m.face([(-.08,.155,1.0),(0,.17,.79),(.08,.155,1.0)],'white')
    elif group=='Ghost' and label=='Lloyd':
        m.frustum(0,0,.80,.14,.19,.50,'maroon',8)
        m.ellipsoid(0,0,1.47,.105,.10,.14,'skin',8,3)
        m.ellipsoid(0,-.025,1.56,.11,.10,.07,'darkwood',8,3)
        for x in (-.09,.09):
            m.segment((x,0,.83),(x,.02,.12),.06,'darkmetal',8)
            m.ellipsoid(x,.08,.07,.07,.14,.05,'black',8,3)
            side=-1 if x<0 else 1
            m.segment((side*.18,0,1.22),(side*.22,.02,.92),.05,'maroon',8)
            m.segment((side*.22,.02,.92),(side*.20,.07,.77),.035,'maroon',8)
            m.ellipsoid(side*.20,.07,.75,.035,.03,.06,'skin',6,2)
        m.face([(-.065,.16,1.28),(0,.17,1.07),(.065,.16,1.28)],'white')
    elif label=='Meat-man':
        m.segment((0,0,.80),(0,0,1.42),.045,'red',8)
        m.ellipsoid(0,0,1.61,.085,.08,.11,'beard',8,3)
        for z in (1.05,1.15,1.25,1.35):m.torus(0,0,z,.105,.012,'beard',8,4)
        for side in (-1,1):
            for a,b in [((side*.1,0,1.38),(side*.26,0,1.72)),((side*.26,0,1.72),(side*.23,.02,1.97)),((side*.07,0,.86),(side*.11,.02,.48)),((side*.11,.02,.48),(side*.15,.04,.08))]:m.segment(a,b,.022,'beard',6)
            m.ellipsoid(side*.23,.02,1.99,.03,.035,.05,'red',6,2)
            m.ellipsoid(side*.15,.09,.06,.04,.09,.035,'red',6,2)
    else:return None
    degrees={'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0)
    if group=='Ghost':
        alpha=image.getchannel('A').getextrema()[1];faces=[]
        for ps,material,uv in m.faces:
            key='ghost_'+material;solid.setdefault(key,Image.new('RGBA',(8,8),COLORS[material]+(alpha,)))
            faces.append((ps,key,uv))
        m.faces=faces
        return m.transformed(degrees),'translucent solid static display figure'
    return project_front(m.transformed(degrees),name,values,image,solid),'solid static display figure'
