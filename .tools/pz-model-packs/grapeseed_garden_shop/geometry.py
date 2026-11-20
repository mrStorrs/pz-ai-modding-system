"""Fitted store displays, garden containers, garden sculpture and timber stock."""

from math import cos, sin, tau

from PIL import Image

from grapeseed_garden_bench_plants.geometry import (
    K, PALETTE, canvas_canopy, color, crown_root, join, paint_materials, plant_pot, position, pot_finish, ring, screen, sculpture
)
from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "42Grapeseed"
PREFIX = "location_garden_goods_01_"
BEAR = "grapeseed_wall_art_01_38"
NAMES = (*(PREFIX+str(i) for i in (5,6,*range(8,47),*range(48,56))), BEAR)
PANELS = {}
for start in (48,50,52,54):
    west=start in (48,52)
    group=tuple(PREFIX+str(n) for n in (
        (start+1,start) if west else (start,start+1)
    ))
    for sprite in group:
        PANELS[sprite]=(group,west)

FINISHES={
    **PALETTE, "pale_wood":(159,126,86), "wood_grain":(103,70,46),
    "soil_bag":(146,152,147), "bag_green":(96,132,93), "frame":(63,64,57),
    "steel":(94,92,78), "bath":(139,145,142), "basin":(106,130,135),
    "flamingo":(139,63,109), "pink_dark":(104,50,76), "beak":(178,155,91),
    "dark_wood":(78,57,42), "dirt":(78,60,39), "rim":(76,80,64),
    "gold":(153,100,57), "blue":(64,92,112), "charcoal":(55,54,47),
    "ear":(109,77,54), "muzzle":(123,86,58), "stone_base":(77,74,62),
    "bert_coat":(77,101,87), "succulent":(67,103,40),
}


def box(m,x0,x1,y0,y1,z0,z1,key):
    m.box(x0,x1,y0,y1,z0,z1,color(key))


def stock_pallet(m, sx=.47,sy=.44, z=0):
    for x in (-sx+.067,0,sx-.067):
        box(m,x-.060,x+.060,-sy,sy,z,z+.076,"wood_grain")
    for j in range(6):
        y=-sy+(2*sy/6)*j
        box(m,-sx-.008,sx+.008,y+.003,y+(2*sy/6)-.004,z+.069,z+.119,"pale_wood")


def wood_planter(m,n):
    h=.674 if n<16 else .585
    center=position(64,219,0)
    x,y=center[:2]
    a=.428 if n!=24 else .451
    b=.425
    key="pale_wood" if n<16 else "wood_grain"
    box(m,x-a,x+a,y-b,y+b,0,.084,key)
    for p in (-1,1):
        box(m,x-a-.013,x+a+.013,y+p*b-.037,y+p*b+.037,.073,h-.018,key)
        box(m,x+p*a-.036,x+p*a+.036,y-b+.024,y+b-.024,.076,h-.019,key)
        box(m,x-a-.018,x+a+.018,y+p*b-.051,y+p*b+.051,h-.069,h+.013,key)
        box(m,x+p*a-.050,x+p*a+.050,y-b+.039,y+b-.039,h-.071,h+.012,key)
        if n>=24:
            for q in (-1,1):
                box(m,x+p*a-.039,x+p*a+.039,y+q*b-.041,y+q*b+.041,0,h+.018,"stave")
    box(m,x-a+.041,x+a-.041,y-b+.041,y+b-.041,.064,h-.090,"earth")
    u,v=screen((x,y,h-.09))
    return [(x,y,h-.09,.34,u,v)]


def barrel(m):
    x,y,_=position(63,223,0)
    base,lower,mid,shoulder,lip,inner,floor=(
        ring(x,y,z,r,16) for z,r in (
            (0,.269),(.11,.32),(.365,.355),(.65,.319),(.773,.31),
            (.762,.259),(.625,.253)
        )
    )
    m.face(base[::-1],color("stave"))
    for a,b in zip((base,lower,mid,shoulder,lip,inner),(lower,mid,shoulder,lip,inner,floor)):
        join(m,a,b,"stave" if a not in (lip,inner) else "rim")
    m.face(floor,color("dirt"))
    for z,r in ((.154,.327),(.367,.349),(.566,.328)):
        lo=ring(x,y,z-.028,r+.014,16)
        hi=ring(x,y,z+.028,r+.013,16)
        lower_inner=ring(x,y,z-.027,r-.027,16)
        upper_inner=ring(x,y,z+.024,r-.027,16)
        for a,b in ((lo,hi),(hi,upper_inner),(upper_inner,lower_inner),(lower_inner,lo)):
            join(m,a,b,"steel")
    for i in range(10):
        angle=i*tau/10
        a=(x+.285*cos(angle),y+.285*sin(angle),.743)
        b=(x+.32*cos(angle+.1),y+.32*sin(angle+.1),.623+.055*sin(i))
        m.segment(a,b,.036,color("rim"),5)


def topped_pot(m,x,y,z,r,h,key):
    u,v=screen((x,y,z+h))
    _,ground=screen((x,y,z))
    return plant_pot(m,(u,v,r*89,ground+.32*r*89,key),z)


def bag(m,x,y,z,rx,ry):
    def row(height,factor):
        a,b=rx*factor,ry*factor
        return [(x+u,y+v,height) for u,v in (
            (-a,-.68*b),(-.73*a,-b),(.73*a,-b),(a,-.68*b),
            (a,.68*b),(.73*a,b),(-.73*a,b),(-a,.68*b))]
    a,b=(row(height,f) for height,f in ((z,.97),(z+.105,1)))
    m.face(a[::-1],color("soil_bag"))
    join(m,a,b,"soil_bag")
    m.face(b,color("bag_green"))


def bag_stock(m,n):
    stock_pallet(m)
    rows={42:6,43:8,44:3,45:10}[n]
    for layer in range(rows):
        for x in (-.233,.233):
            for y in (-.221,.221):
                offset=.012*sin(layer*2.1+x*5+y*2.4)
                bag(m,x+offset,y-offset,.108+layer*.095+x*.005+y*.007,.236,.222)


def fixture(m,n,tabletop):
    z=tabletop
    if n in (38,39,40,41):
        tall=n>=40
        ht=1.45 if tall else .91
        finish="ochre" if n==38 else "plastic"
        roots=[]
        for shelf in (0,1,2):
            level=z+shelf*(ht/2)
            for k in range(5):
                y=-.445+k*.179
                box(m,-.474,.474,y,y+.177,level,level+.083,"wood_grain" if tall else "pale_wood")
            for x in (-.412,.407):
                box(m,x-.027,x+.027,-.438,.437,level+.014,level+.061,"stave")
            if shelf==2:
                continue
            if n!=41:
                for x,y in ((-.25,-.23),(-.24,.23),(.24,-.23),(.23,.22)):
                    roots.append(topped_pot(m,x,y,level+.067,.184,(ht/2-.050 if not tall else .31),
                                            finish if not tall else ("ochre" if x>0 else "plastic")))
            else:
                if shelf==1:
                    box(m,.07,.43,-.39,.35,level+.073,level+.407,"wood_grain")
                    box(m,.15,.415,-.404,.362,level+.079,level+.406,"pale_wood")
                    offsets=((-0.28,-0.21),(-0.13,.29))
                else:
                    offsets=((-0.27,-0.21),(.22,.22))
                for x,y in offsets:
                    roots.append(topped_pot(m,x,y,level+.078,.142,.235,"ceramic"))
        if tall:
            for x in (-.441,.441):
                for y in (-.415,.415):
                    box(m,x-.035,x+.035,y-.038,y+.038,z,z+ht+.038,"stave")
        return roots if n==41 else []

    west=n in (33,35,37)
    rx,ry=(.180,.362) if west else (.362,.180)
    u,v={32:(51,184),33:(55,174),34:(73,173),35:(73,183),
         36:(50,184),37:(54,174)}[n]
    dx,dy,_=position(u,v-(rx+ry)*32-1,z)
    upper={32:.392,33:.405,34:.407,35:.405,36:.393,37:.416}[n]
    levels=(upper-.282,upper) if n<=33 else (.072,upper)
    for x in (-rx,rx):
        for y in (-ry,ry):
            box(m,x-.012,x+.012,y-.012,y+.012,z,z+upper+.091,"frame")
    for side in (-1,1):
        lo,hi=(-rx,rx) if west else (-ry,ry)
        along=side*(ry if west else rx)
        top=z+upper+.132
        to_point = lambda t,h:(t,along,h) if west else (along,t,h)
        m.segment(to_point(lo,top-.055),to_point(lo+.035,top),.011,color("steel"),5)
        m.segment(to_point(lo+.031,top),to_point(hi-.031,top),.011,color("steel"),5)
        m.segment(to_point(hi-.035,top),to_point(hi,top-.055),.011,color("steel"),5)
    for height in levels:
        h=z+height
        for x in (-rx,rx):
            box(m,x-.011,x+.011,-ry,ry,h,h+.022,"steel")
        for i in range(9):
            t=i/8
            if west:
                x=-rx+2*rx*t
                box(m,x-.007,x+.007,-ry,ry,h+.003,h+.017,"frame")
            else:
                y=-ry+2*ry*t
                box(m,-rx,rx,y-.007,y+.007,h+.003,h+.017,"frame")
        for y in (-ry,ry):
            box(m,-rx,rx,y-.011,y+.011,h-.001,h+.022,"steel")
    m.faces=[([(x+dx,y+dy,z) for x,y,z in ps],k,uv) for ps,k,uv in m.faces]
    pots = {
        32: ((34,122,8,.146,1), (48,126,8,.146,1), (63,132,8,.146,1),
             (34,143,8,.146,0), (49,148,8,.146,0), (63,153,8,.146,0)),
        33: ((40,126,8,.145,1), (57,120,8,.145,1), (72,113,8,.145,1),
             (40,147,8,.145,0), (54,142,8,.145,0), (69,135,8,.145,0)),
        34: ((60,108,8,.149,1),),
        35: ((55,125,7,.14,1),(65,132,8,.15,1),(80,123,8,.15,1),(94,117,8,.15,1)),
        36: ((38,113,11,.233,1),(64,126,11,.232,1)),
        37: (),
    }
    roots=[]
    for u,v,r,h,level in pots[n]:
        seat=z+levels[level]+.014
        roots.append(plant_pot(m,(u,v,r,v+K*h+.32*r,"ceramic"),seat))
    if n==35:
        for i,(x,y,soil,r,u,v) in enumerate(roots):
            for blade in range(3):
                a=(blade*tau/3+i*.4)
                length=.29+.102*((blade+i)%3)
                start=(x+.014*cos(a),y+.014*sin(a),soil-.008)
                tip=(x+.064*cos(a),y+.064*sin(a),soil+length)
                m.segment(start,tip,.017,color("succulent"),5)
    if n in (34,37):
        height=z+upper+.013
        center=(83,120) if n==34 else (65,122)
        x,y,_=position(*center,height+.107)
        rx2,ry2=(.181,.126) if n==34 else (.128,.193)
        box(m,x-rx2,x+rx2,y-ry2,y+ry2,height,height+.054,"wood_grain")
        for side in (-1,1):
            box(m,x-rx2,x+rx2,y+side*ry2-.017,y+side*ry2+.017,height+.044,height+.108,"wood_grain")
            box(m,x+side*rx2-.017,x+side*rx2+.017,y-ry2,y+ry2,height+.044,height+.108,"wood_grain")
        box(m,x-rx2+.015,x+rx2-.015,y-ry2+.015,y+ry2-.015,height+.044,height+.079,"earth")
        for off in (-.082,.082):
            a,b=(x+off,y) if n==34 else (x,y+off)
            roots.append((a,b,height+.079,.115,*screen((a,b,height+.106))))
    return roots


def birdbath(m,x,y,z,h):
    m.box(x-.154,x+.154,y-.154,y+.154,z,z+.057,color("bath"))
    rings=[ring(x,y,z+h*a,r,10) for a,r in ((.048,.132),(.153,.121),
       (.273,.080),(.546,.071),(.61,.113),(.77,.08),(.853,.19),
       (.961,.234),(1,.23),(.990,.212),(.943,.168),(.925,.124))]
    m.face(rings[0][::-1],color("bath"))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        join(m,a,b,"bath" if i<8 else "basin")
    m.face(rings[-1],color("basin"))


def garden_stock(m,n):
    stock_pallet(m)
    if n==31:
        for x,y,h in ((-.19,-.19,1.02),(.22,-.17,.89),(-.18,.23,.89)):
            birdbath(m,x,y,.113,h)
        return []
    pots=(
        ((-.223,.097,.162,.379,"ceramic"),(.247,-.089,.165,.381,"ceramic"))
        if n in (20,21) else
        ((-.25,-.18,.175,.337,"plastic"),(.22,-.19,.174,.335,"plastic"),
         (-.22,.20,.169,.335,"plastic"),(.20,.217,.174,.334,"plastic"))
    )
    roots=[]
    for i,(x,y,r,h,key) in enumerate(pots):
        if n==23 and i==3:
            x+=.068
            y+=.060
        if n==23:
            h=.44 if i!=3 else .386
        roots.append(topped_pot(m,x,y,.113,r,h,("plastic" if n==21 else key)))
        if n==23:
            topped_pot(m,x,y,.113+h-.096,r*.96,h*.99,key)
    return roots if n!=23 else []


def tabletop_flowers(m,n,z):
    roots=[]
    p=((-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-.73,1),(.43,1))
    for i,(a,b) in enumerate(p):
        x=a*.299
        y=b*.281-.041
        r=.119 if n!=12 else .133
        h=.164 if n!=12 else .21
        roots.append(topped_pot(m,x,y,z,r,h,"terra" if n==11 else "ceramic"))
    return roots


def gnome(m,n,values,image):
    if n in (5,6):
        x,y,_=position(65,215,0)
        m.frustum(x,y,0,.026,.015,.63,color("frame"),6)
        m.ellipsoid(x,y,.60,.244,.184,.149,color("flamingo"),10,3)
        t=-1
        tail=(x+.136,y-.080,.628)
        m.segment(tail,(x+.258,y-.154,.665),.058,color("pink_dark"),7)
        neck=(x+t*.102,y-t*.09,.657)
        tip=(x+t*.196,y-t*.181,.940)
        m.segment(neck,tip,.040,color("flamingo"),8)
        m.ellipsoid(*tip,.065,.056,.050,color("flamingo"),8,3)
        m.segment(tip,(tip[0]+t*.023,tip[1]-t*.034,tip[2]-.102),.032,color("beak"),6)
        u,v=screen((x,y,.57))
        statue=Mesh()
        _,v_floor=screen((x,y,0))
        sculpture(statue,u,v_floor+4,.885)
        m.add(statue.transformed(dz=.601))
    elif n in (8,9):
        ox,oy=values[4:6]
        x0,y0,x1,y1=image.getchannel("A").getbbox()
        u=ox+(x0+x1)/2
        sculpture(m,u if n==8 else 128-u,oy+y1-2,1.11,True)
    else:
        stock_pallet(m)
        for x,y,h in ((-.228,-.192,1.14),(.212,-.19,1.07),(-.244,.205,1.04),(.188,.202,1.02)):
            u,v=screen((x,y,0))
            figure=Mesh()
            sculpture(figure,u,v+4,h,n<18)
            m.add(figure.transformed(dz=.102))
    if n in (8,9,16,17):
        m.faces=[(points,color("bert_coat") if key==color("coat") else key,uv)
                 for points,key,uv in m.faces]
    if n in (6,9,17,19):
        cx=position(64,220,0)[0]-position(64,220,0)[1]
        m.faces=[([(y+cx,x-cx,z) for x,y,z in ps[::-1]],k,uv[::-1]) for ps,k,uv in m.faces]


def wood_panels(m,name,props,art):
    group,west=PANELS[name]
    cells=((0,0),(0,1)) if west else ((0,0),(1,0))
    gx,gy=cells[group.index(name)]
    h=.79
    pallet=Mesh()
    stock_pallet(pallet,.934,.47)
    m.add(pallet.transformed(dx=.5))
    for i in range(11):
        z=.103+i*.063
        drift=.002*sin(i*1.9)
        box(m,-.465+drift,1.465+drift,-.465,.465,z,z+.065,"pale_wood")
    for x in (-.445,.466,1.445):
        box(m,x-.012,x+.012,-.466,-.436,h-.042,h+.220,"steel")
    for z in (h+.045,h+.198):
        box(m,-.454,1.454,-.465,-.439,z,z+.024,"steel")
    if west:
        m.faces=[([(y,x,z) for x,y,z in ps[::-1]],k,uv[::-1]) for ps,k,uv in m.faces]
    canvas=Image.new("RGBA",(128,256))
    for sprite,(x,y) in zip(group,cells):
        values,image=art[sprite]
        dx,dy=x-gx,y-gy
        canvas.alpha_composite(image,(values[4]+64*(dx-dy),values[5]+32*(dx+dy)))
    m=partition(m.transformed(dx=-gx,dy=-gy),{**props,"_GridCells":cells})
    return m,(0,0,128,256,0,0,128,256),canvas


def hedge(m):
    x,y,_=position(63,224,0)
    for i in range(22):
        a=i*2.399963
        z=.14+(i//5)*.164
        r=(.236 if z<.70 else .143)*(.8+.21*cos(i))
        m.ellipsoid(x+r*cos(a),y+r*sin(a),z,.24,.221,.19,color("leaf_dark"),7,2)
    m.frustum(x,y,0,.31,.36,.25,color("leaf_dark"),9)


def bear(m):
    x,y,_=position(62,222,0)
    box(m,x-.371,x+.357,y-.360,y+.358,0,.49,"stone_base")
    for j in (-1,1):
        m.ellipsoid(x+j*.12,y+.03,.56,.127,.153,.084,color("dark_wood"),9,3)
        m.segment((x+j*.102,y,.57),(x+j*.102,y-.018,.99),.104,color("charcoal"),8)
    m.ellipsoid(x,y-.029,1.12,.232,.179,.291,color("blue"),11,4)
    m.ellipsoid(x+.085,y+.110,1.03,.144,.132,.204,color("gold"),8,3)
    for j in (-1,1):
        m.segment((x+j*.146,y-.014,1.285),(x+j*.202,y+.032,1.012),.068,color("blue"),8)
        m.ellipsoid(x+j*.200,y+.039,1.015,.071,.073,.077,color("ear"),7,3)
    m.ellipsoid(x,y-.045,1.562,.173,.150,.193,color("ear"),11,4)
    m.ellipsoid(x+.054,y+.058,1.521,.137,.123,.100,color("muzzle"),10,3)
    m.ellipsoid(x-.011,y-.062,1.703,.167,.148,.062,color("charcoal"),10,3)
    for j in (-1,1):
        m.ellipsoid(x+j*.115,y-.081,1.662,.061,.063,.060,color("ear"),7,3)


def plant_pixel(n,u,v,rgba,roots):
    r,g,b,a=rgba
    if a<125:
        return False
    x,y,z,rad,cu,cv=crown_root(roots,u,v)
    leaf=g>r*1.045 and g>b*1.14
    flower=(r>g*1.19 and b>g*.79) or r>g*.91 and g>b*1.58 and r>113
    pale=min(r,g,b)>152 and max(r,g,b)-min(r,g,b)<22
    if n in (13,14,15,*range(24,30)):
        return v<cv-7 or v<cv+9 and leaf
    return v<cv+3 and (leaf or flower or pale and v<cv-13)


FITS = {
    5:(1.230,1.221,1.032,0,0,-.052,0), 6:(1.206,1.242,1.051,0,.021,.015,-.014),
    8:(1.165,1.180,.870,0,0,.052,0), 9:(1.288,1.042,.901,0,0,-.022,.052),
    38:(1.106,1.164,1.115,-.115,-.115,-.004,-.007),
    39:(1.082,1.163,1.115,-.115,-.115,-.015,-.004),
    40:(1.091,1.024,1.163,-.016,-.016,0,0),
    46:(1.132,1.132,1.107,0,-.033,-.118,-.037),
}


def make(owner,name,props,values,image,materials,art):
    if owner!=OWNER or name not in NAMES:
        return None
    n=int(name.rsplit("_",1)[1])
    m=Mesh()
    roots=[]
    tabletop=.87 if "IsTableTop" in props else 0
    if name==BEAR:
        bear(m)
        description="Shaped bear statue with separate head, jacket, hands, and boots on a masonry plinth"
    elif n in (5,6,8,9,16,17,18,19):
        gnome(m,n,values,image)
        description="Fitted gnome figures with modeled hats, faces, beards and shoes"
    elif n in (10,11,12):
        roots=tabletop_flowers(m,n,tabletop)
        description="Individual pots with recessed soil and original flowers arranged on the tabletop"
    elif n in (13,14,15,*range(24,30)):
        roots=wood_planter(m,n)
        description="Timber planter with recessed soil, a supported plant and separate board trim"
    elif n==30:
        barrel(m)
        description="Seated timber barrel with rolled liner, three metal hoops and recessed dirt"
    elif n in (20,21,22,23,31):
        roots=garden_stock(m,n)
        description="Slatted stock pallet with individual seated containers and supported contents"
    elif n in (32,33,34,35,36,37,38,39,40,41):
        roots=fixture(m,n,tabletop)
        description="Physical open shelving with fitted supports, tiered shelves and individually seated stock"
    elif n in (42,43,44,45):
        bag_stock(m,n)
        description="Individual soil sacks stacked on a supported slatted wooden shipping pallet"
    elif n==46:
        hedge(m)
        description="Rounded multi-volume box hedge with planted base and source foliage"
    else:
        m,values,image=wood_panels(m,name,props,art)
        description="Joined two-cell layered timber stock with finite safety rail and slatted base"
    if name!=BEAR and n in FITS:
        sx,sy,sz,dx,dy,tx,ty=FITS[n]
        def fitted(x,y,z):
            return x*sx+dx+z*tx,y*sy+dy+z*ty,z*sz
        m.faces=[([fitted(*p) for p in points],k,uv) for points,k,uv in m.faces]
        roots=[(*fitted(x,y,z),r,*screen(fitted(x,y,z+.092))[:2])
               for x,y,z,r,u,v in roots]
    for key,rgb in FINISHES.items():
        if color(key) not in materials:
            materials[color(key)] = pot_finish(key,rgb) if key in (
                "plastic","ceramic","ochre","terra","grey"
            ) else Image.new("RGBA",(1,1),(*rgb,255))
    if n in (10,11,12,32,33,34,35,36,37,41):
        paint_materials(m,name,values,image,materials,
                       {"ceramic","ochre","terra","grey","plastic","wood_grain","pale_wood"})
    else:
        paint_observed_faces(m,name,values,image,materials,{color(k) for k in FINISHES})
    if roots:
        canvas_canopy(m,name,values,image,materials,n,roots,accept=plant_pixel)
    return m,description
