"""Additional bounded furniture profiles for inspected source objects."""
import math
from model_geometry import Mesh
from furniture_templates import sampled_material
from authored_models import project_front


def hood(m, width, depth, bottom, radius, material):
    left=[(-width/2,-depth/2+radius*math.cos(i*math.pi/8),bottom+radius*math.sin(i*math.pi/8)) for i in range(9)]
    right=[(width/2,y,z) for x,y,z in left]
    m.face(left[::-1],material);m.face(right,material)
    for i in range(8):m.face([left[i],left[i+1],right[i+1],right[i]],material)


def make(owner,name,props,values,image,solid):
    label=(props.get('GroupName','')+' '+props.get('CustomName','')).lower()
    kind=None
    if 'whiteboard' in label:kind='whiteboard'
    elif 'radiator' in label:kind='radiator'
    elif 'casino slots' in label or 'slot machine' in label:kind='slots'
    elif 'mail box' in label or 'mailbox' in label:kind='mailbox'
    elif 'homeless dumpster' in label:kind='tent dumpster'
    elif 'barrier school bench' in label or 'stack school bench' in label:kind='stacked chair'
    elif 'microscope' in label:kind='microscope'
    elif 'telescop' in label:kind='telescope'
    elif 'computer' in label:kind='computer'
    elif 'photocopier' in label or 'electronic device' in label:kind='photocopier'
    elif 'recording tower' in label or 'electronic screens' in label:kind='console'
    elif 'vinyl player' in label:kind='record player'
    elif 'coffee machine' in label:kind='coffee machine'
    elif 'trash can rose' in label:kind='trashcan rose'
    elif owner=='Roccos_Tiles' and label=='rat dead body':kind='rat effigy'
    elif 'canopy' in label:kind='canopy'
    elif 'wheelchair' in label:kind='wheelchair'
    elif 'shoping cart' in label or 'shopping cart' in label:kind='shopping cart'
    elif owner=='Constown42' and props.get('GroupName')=='Ananez':kind='guitar'
    elif 'mdl-13h' in label:kind='amplifier'
    elif 'strip stand' in label:kind='stage'
    elif 'antenna' in label:kind='antenna'
    elif 'handcuffs' in label:kind='handcuffs'
    elif owner=='Constown42' and label=='purple snake':kind='snake'
    elif owner=='Constown42' and name=='pineville_industry_40':kind='electric column'
    elif 'vhs camera' in label:kind='video camera'
    if kind is None:return None
    m=Mesh();body=sampled_material(image,solid);frame=sampled_material(image,solid,.55)
    if kind=='whiteboard':
        m.box(-.48,.48,-.035,.035,.58,1.65,body)
        for x in (-.43,.43):
            m.segment((x,0,.05),(x,0,1.68),.018,frame)
            m.segment((x,-.23,.06),(x,.23,.06),.018,frame)
    elif kind=='radiator':
        for i in range(10):
            x=-.4+i*.09;m.segment((x,0,.1),(x,0,.8),.035,body,8)
        for z in (.15,.72):m.segment((-.43,0,z),(.43,0,z),.023,body)
        for x in (-.34,.34):m.box(x-.025,x+.025,-.1,.1,0,.12,frame)
    elif kind=='slots':
        m.box(-.31,.31,-.31,.31,0,.15,frame)
        m.box(-.28,.28,-.28,.15,.15,1.15,body)
        m.box(-.28,.28,.15,.32,.2,.46,body)
        hood(m,.56,.05,1.15,.28,body)
        m.box(-.25,.25,.15,.22,.55,.95,frame)
    elif kind=='mailbox':
        m.box(-.025,.025,-.025,.025,0,1.0,frame)
        m.box(-.16,.16,-.32,.32,.95,1.15,body)
        # A rounded roof runs along the mailbox depth.
        rings=[]
        for y in (-.32,.32):rings.append([(.16*math.cos(i*math.pi/8),y,1.15+.16*math.sin(i*math.pi/8)) for i in range(9)])
        m.face(rings[0],body);m.face(rings[1][::-1],body)
        for i in range(8):m.face([rings[0][i],rings[1][i],rings[1][i+1],rings[0][i+1]],body)
    elif kind=='tent dumpster':
        m.box(-.46,.46,-.4,.4,0,.55,body)
        m.box(-.42,.42,-.36,.36,.55,.58,frame)
        canvas=sampled_material(image.crop((0,0,image.width,max(1,image.height//2))),solid)
        ps=[(-.46,-.4,1.25),(.46,-.4,1.25),(.46,.4,.60),(-.46,.4,.60)]
        m.face(ps,canvas);m.face(ps[::-1],canvas)
        for x in (-.46,.46):m.segment((x,-.4,.55),(x,-.4,1.25),.02,frame)
    elif kind=='stacked chair':
        m.box(-.43,.43,-.4,.4,.36,.43,body)
        for x in (-.36,.36):
            for y in (-.34,.34):m.segment((x,y,0),(x,y,.4),.025,frame)
        m.box(-.35,.35,-.32,.32,.6,.66,body)
        for x in (-.30,.30):
            for y in (-.27,.27):m.segment((x,y,.65),(x,y,1.05),.021,frame)
    elif kind=='microscope':
        m.box(-.12,.12,-.16,.16,0,.035,body)
        m.segment((0,-.1,.03),(0,-.1,.38),.028,frame)
        m.box(-.1,.1,-.11,.09,.19,.22,body)
        m.segment((0,-.1,.37),(0,.07,.30),.033,body)
        m.segment((0,.07,.30),(0,.07,.24),.022,frame)
        m.segment((-.045,-.1,.26),(.045,-.1,.26),.035,body)
    elif kind=='telescope':
        for angle in (0,math.tau/3,2*math.tau/3):m.segment((math.cos(angle)*.30,math.sin(angle)*.30,0),(0,0,.7),.015,frame)
        m.segment((0,-.4,.79),(0,.32,.92),.065,body,12)
        m.segment((0,.31,.92),(0,.36,.93),.07,frame,12)
    elif kind=='computer':
        m.box(-.25,.25,-.16,.15,.08,.47,body)
        m.box(-.20,.20,.15,.17,.14,.42,frame)
        m.box(-.23,.23,-.12,.17,0,.06,body)
        m.box(-.27,.21,.18,.40,0,.035,body)
    elif kind=='photocopier':
        m.box(-.4,.4,-.35,.35,0,.75,body)
        m.box(-.42,.42,-.37,.37,.75,.80,frame)
        m.box(-.2,.2,-.37,-.32,.8,1.04,body)
    elif kind=='console':
        m.box(-.26,.26,-.24,.24,0,1.32,body)
        m.box(-.23,.23,.24,.26,.55,1.15,frame)
    elif kind=='record player':
        m.box(-.25,.25,-.23,.23,0,.12,body)
        m.frustum(-.03,.02,.12,.17,.17,.015,frame,16)
        m.box(-.25,.25,-.25,-.22,.11,.53,body)
        m.segment((.18,-.14,.15),(.14,.12,.15),.009,frame,6)
    elif kind=='coffee machine':
        m.box(-.26,.26,-.17,.15,0,.36,body)
        m.box(-.26,.26,.15,.31,0,.045,frame)
        m.box(-.26,-.21,.15,.31,.04,.32,body);m.box(.21,.26,.15,.31,.04,.32,body)
        m.box(-.26,.26,.15,.31,.28,.36,body)
        for x in (-.1,.1):m.segment((x,.24,.28),(x,.24,.21),.015,frame,6)
    elif kind=='trashcan rose':
        m.frustum(0,0,0,.23,.27,.65,body,12)
        m.torus(0,0,.65,.26,.018,frame,12,4)
        lid=[(.27*math.cos(i*math.tau/12),-.29+.09*math.sin(i*math.tau/12),.30+.25*math.sin(i*math.tau/12)) for i in range(12)]
        m.face(lid,body);m.face(lid[::-1],body)
        for x,y in ((-.12,-.08),(.10,.04),(0,.14)):
            m.segment((x,y,.6),(x+.06,y,1.0),.009,'wood',5)
            m.ellipsoid(x+.06,y,1.0,.045,.045,.05,'rust',6,2)
    elif kind=='rat effigy':
        m.segment((0,-.09,0),(0,-.09,1.4),.025,'wood',6)
        m.box(-.15,.15,-.09,.1,.85,1.30,body)
        m.ellipsoid(0,0,1.48,.10,.10,.13,frame,8,3)
        for x in (-.085,.085):m.ellipsoid(x,0,1.58,.05,.035,.06,body,6,2)
        m.ellipsoid(0,.12,1.46,.055,.11,.05,frame,6,2)
        for a,b in [((-.12,0,1.25),(-.35,0,1.65)),((-.35,0,1.65),(-.46,.02,1.74)),((.12,0,1.25),(.39,.02,1.35)),((.39,.02,1.35),(.45,.08,1.15)),((-.08,0,.88),(-.15,.02,.52)),((-.15,.02,.52),(-.22,.08,.29)),((.08,0,.88),(.18,.04,.55)),((.18,.04,.55),(.12,.08,.34))]:m.segment(a,b,.045,body,6)
    elif kind=='canopy':
        ps=[(-.5,-.45,2.10),(.5,-.45,2.10),(.5,.50,1.85),(-.5,.50,1.85)]
        m.face(ps,body);m.face(ps[::-1],body)
        for x in (-.47,.47):m.segment((x,-.45,1.55),(x,.50,1.85),.013,frame,6)
    elif kind=='wheelchair':
        m.box(-.25,.25,-.24,.24,.44,.49,body)
        m.box(-.25,.25,-.27,-.23,.49,.93,body)
        for x in (-.32,.32):
            wheel=Mesh();wheel.torus(0,0,0,.29,.025,frame,16,4)
            for ps,mat,uv in wheel.faces:m.face([(x+z,y,.32-px) for px,y,z in ps],mat,uv)
            for i in range(8):
                angle=i*math.tau/8;m.segment((x,0,.32),(x,math.cos(angle)*.28,.32+math.sin(angle)*.28),.004,frame,5)
            m.segment((x,-.27,.25),(x,.36,.24),.017,frame)
            m.segment((x,-.26,.45),(x,-.26,.98),.017,frame)
            m.segment((x,-.26,.70),(x,.26,.70),.018,frame)
            m.ellipsoid(x,.38,.075,.055,.055,.075,frame,8,3)
        m.box(-.23,.23,.39,.62,.08,.11,body)
    elif kind=='shopping cart':
        for x in (-.25,.25):
            m.segment((x,-.3,.13),(x,.35,.13),.015,frame)
            m.segment((x,-.30,.13),(x,-.30,.72),.015,frame)
            for y in (-.3,.35):m.ellipsoid(x,y,.06,.045,.045,.06,frame,8,3)
        for z,width in ((.35,.21),(.72,.3)):
            m.segment((-width,-.28,z),(width,-.28,z),.012,frame)
            m.segment((-width,.36,z),(width,.36,z),.012,frame)
            for x in (-width,width):m.segment((x,-.28,z),(x,.36,z),.012,frame)
        for i in range(7):
            x=-.21+i*.07;m.segment((x,-.28,.35),(x/.21*.3,-.28,.72),.005,frame,5)
            m.segment((x,.36,.35),(x/.21*.3,.36,.72),.005,frame,5)
        for i in range(8):
            y=-.28+i*.64/7
            for sign in (-1,1):m.segment((sign*.21,y,.35),(sign*.3,y,.72),.005,frame,5)
        m.segment((-.3,-.40,.82),(.3,-.40,.82),.022,body)
        for x in (-.3,.3):m.segment((x,-.28,.72),(x,-.40,.82),.013,frame)
    elif kind=='guitar':
        m.ellipsoid(0,0,.30,.19,.065,.20,body,12,4)
        m.ellipsoid(0,0,.51,.14,.055,.15,body,12,4)
        m.box(-.027,.027,-.025,.025,.55,1.21,frame)
        m.box(-.05,.05,-.025,.025,1.21,1.38,body)
        for x in (-.015,-.005,.005,.015):m.segment((x,.069,.22),(x,.027,1.30),.0014,frame,4)
        m.box(-.07,.07,.065,.075,.25,.29,frame)
        for x in (-.18,.18):m.segment((0,-.05,.12),(x,.18,0),.012,frame,6)
    elif kind=='amplifier':
        m.box(-.26,.26,-.18,.18,0,.58,body)
        m.box(-.27,.27,-.19,.19,.58,.75,body)
        m.segment((0,.18,.29),(0,.195,.29),.19,frame,16)
        m.segment((-.12,0,.80),(.12,0,.80),.015,frame)
    elif kind=='stage':
        m.box(-.5,.5,-.5,.5,0,.43,frame);m.box(-.5,.5,-.5,.5,.43,.48,body)
        if 'stairs' in label:
            m.box(-.38,.38,.5,.70,0,.30,body);m.box(-.38,.38,.70,.88,0,.15,body)
    elif kind=='antenna':
        m.segment((0,0,0),(0,0,1.6),.012,frame)
        for y in (-.24,.24):
            m.segment((0,y,1.27),(0,y,1.56),.007,frame,5)
            m.segment((0,y,1.5),(.40,y,1.5),.007,frame,5)
            m.segment((0,y,1.5),(-.40,y,1.5),.007,frame,5)
        for x in (-.35,-.18,0,.18,.35):m.segment((x,-.45,1.5),(x,.45,1.5),.005,body,5)
    elif kind=='handcuffs':
        for x in (-.095,.095):m.torus(x,0,.02,.055,.008,body,12,4)
        m.segment((-.035,0,.02),(.035,0,.02),.007,frame,5)
    elif kind=='snake':
        points=[(-.24,-.04,.025),(-.15,.04,.025),(-.05,.05,.025),(.05,-.04,.025),(.17,-.05,.03),(.24,0,.045)]
        for a,b in zip(points,points[1:]):m.segment(a,b,.015,body,6)
        m.ellipsoid(.24,0,.045,.035,.023,.018,body,8,3)
    elif kind=='electric column':
        for x in (-.05,.05):m.segment((x,0,0),(x,0,1.05),.025,frame)
        m.box(-.095,.095,-.06,.06,1.0,1.24,body)
    elif kind=='video camera':
        m.box(-.13,.13,-.08,.08,0,.13,body)
        m.segment((0,.08,.06),(0,.15,.06),.042,frame,12)
        m.segment((-.10,-.03,.17),(.10,-.03,.17),.012,frame,6)
    degrees={'S':0,'E':270,'N':180,'W':90}.get(props.get('Facing'),0)
    return project_front(m.transformed(degrees),name,values,image,solid),kind+' profile'
