"""Grapeseed flower benches, rimmed pots, garden arrangements and stone beds."""

from math import cos, hypot, pi, sin, tau

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh
from .strange_grow import finish_plant
from source_foliage import leaf_patches
from projected_solid_finish import finish_source_surfaces

OWNER = "42Grapeseed"
PREFIX = "location_garden_goods_02_"
STRANGE = "grapeseed_wall_art_01_39"
NAMES = (*(PREFIX+str(i) for i in (*range(31),32,33,34,35)),STRANGE)
K = 78.383666
PALETTE = {
    "earth": (53,43,33), "bark": (90,76,50), "stave": (81,51,35),
    "tray_edge": (101,68,47), "tray_side": (67,45,34),
    "plastic": (62,74,53), "ceramic": (199,193,184), "ochre": (108,73,36),
    "terra": (100,56,45), "grey": (68,73,63), "dark_circle": (51,51,51),
    "light_circle": (118,114,113), "stone": (134,120,102), "mortar": (89,72,54),
    "hat_red": (145,31,19), "hat_green": (91,104,31), "trousers": (61,73,91),
    "boot": (76,54,37), "coat": (51,96,132), "skin": (174,136,105),
    "beard": (183,182,167), "leaf_dark": (57,82,35)
}
POTS = {
    # Rim centre U/V, radius across the source, foreground foot pixel, finish.
    8:(61,199,19,232,"plastic"), 9:(64,195,20,232,"ceramic"),
    10:(62,198,21,231,"ochre"), 11:(63,200,21,229,"grey"),
    12:(62,198,22,231,"terra"), 13:(62,193,21,233,"plastic"),
    14:(65,197,20,233,"ceramic"), 15:(64,192,21,232,"ochre"),
    16:(62,202,19,236,"plastic"), 17:(63,196,20,236,"ceramic"),
    18:(62,195,23,235,"ochre"), 19:(63,201,18,233,"grey"),
    20:(63,202,23,235,"terra"), 21:(62,201,21,235,"plastic"),
    22:(66,196,21,235,"ceramic"), 23:(65,194,23,234,"ochre"),
    32:(62,205,22,218,"plastic"), 33:(61,197,22,218,"ceramic"),
    34:(62,207,23,222,"plastic"), 35:(62,209,24,225,"plastic"),

}
GROUPS = {
    24: ((61,184,20,218,"ceramic"), (26,209,15,239,"grey"),(99,206,19,238,"ochre")),
    25: ((62,182,17,218,"ochre"), (24,201,18,227,"grey"),(62,216,22,246,"ceramic")),
    27: ((31,197,19,227,"grey"), (60,169,13,193,"grey")),
    28: ((53,184,19,220,"ceramic"), (91,206,21,242,"plastic"), (64,225,12,243,"terra")),
    29: ((48,177,16,209,"ceramic"), (94,194,22,234,"plastic")),
}


def color(key):
    return "grapeseed_bench_" + key


def position(u, v, z):
    d=(u-64)/64
    s=(v-224+K*z)/32
    return ((s+d)/2,(s-d)/2,z)


def screen(point):
    x,y,z=point
    return 64+64*(x-y),224+32*(x+y)-K*z


def join(m, a, b, key):
    for i in range(len(a)):
        j=(i+1)%len(a)
        m.face((a[i],a[j],b[j]),color(key))
        m.face((a[i],b[j],b[i]),color(key))


def pot_finish(finish,rgb):
    field=Image.new("RGBA",(40,36))
    for v in range(field.height):
        for u in range(field.width):
            seam=(-14 if u%5==0 else 3) if finish!="ceramic" else 2
            shade=seam + 8*cos(u*.46+v*.06) + 4*sin(u*2.8+v*.67)
            shade-=6 if v>28 else 0
            field.putpixel((u,v),tuple(round(max(0,min(255,c+shade))) for c in rgb)+(255,))
    return field


def ring(x,y,z,r,n=12):
    return [(x+r*cos(i*tau/n+pi/12),y+r*sin(i*tau/n+pi/12),z) for i in range(n)]


def tapered_foot(m,x,y,dx,dy,z,r,key):
    low=[(x-r,y-r,0),(x+r,y-r,0),(x+r,y+r,0),(x-r,y+r,0)]
    top=[(a+dx,b+dy,z) for a,b,_ in low]
    m.face(low[::-1],color(key))
    join(m,low,top,key)
    m.face(top,color(key))


def plant_pot(m,spec,raised=0):
    u,v,w,bottom,finish=spec
    r=w/89
    foot_v=bottom-.32*w
    top=raised+(foot_v-v)/K
    x,y,_=position(u,foot_v,raised)
    floor = raised
    sides=12 if r>=.17 else 8
    low, shoulder, lip, edge, inner, soil = [
        ring(x,y,z,r*f,sides) for f,z in (
            (.76,floor),(.94,top-.079),(.995,top-.03),(1,top),
            (.85,top-.005),(.82,top-.092),
        )
    ]
    m.face(low[::-1],color(finish))
    for a,b in zip((low,shoulder,lip),(shoulder,lip,edge)):
        for i in range(sides):
            j=(i+1)%sides
            ps=(a[i],a[j],b[j],b[i])
            lo_uv,hi_uv=i/sides,(i+1)/sides
            tex=[(t,max(0,min(1,1-(z-raised)/(top-raised))))
                 for t,(_,_,z) in zip((lo_uv,hi_uv,hi_uv,lo_uv),ps)]
            m.face(ps,color(finish),tex)
    for a,b in ((edge,inner),(inner,soil)):
        join(m,a,b,finish)
    m.face(soil,color("earth"))
    return x,y,top-.092,r,u,v


def bench(m, righthand, dx=0,dy=0):
    a,b=(.231,.451) if righthand else (.451,.231)
    x,y=position(61,225,.0)[:2]
    x+=dx
    y+=dy
    top=.258
    m.box(x-a,x+a,y-b,y+b,.141,top-.044,color("tray_side"))
    m.box(x-a+.039,x+a-.039,y-b+.039,y+b-.039,top-.055,top-.017,color("earth"))
    for j in (-1,1):
        m.box(x-a-.008,x+a+.008,y+j*b-.027,y+j*b+.027,top-.063,top+.014,color("tray_edge"))
        m.box(x+j*a-.025,x+j*a+.025,y-b+.034,y+b-.034,top-.063,top+.014,color("tray_edge"))
    roots=[]
    for i in (-1,1):
        for j in (-1,1):
            tapered_foot(m,x+i*(a+.012),y+j*(b+.015),-i*.047,-j*.047,
                         top-.074,.027,"stave")
            sx,sy=x+i*a*.52,y+j*b*.41
            u,v=screen((sx,sy,top))
            roots.append((sx,sy,top-.021,.13,u,v))
    return roots


def crown_root(roots,u,v):
    return min(roots,key=lambda p: ((u-p[4])/max(12,p[3]*131))**2+
               .35*((min(0,p[5]-v))/13)**2+.09*((p[5]-v)/40)**2)


def eligible(number,u,v,rgb, roots):
    r,g,b,a=rgb
    if a<125:
        return False
    if number<8:
        x,y,z,radius,cu,cv=crown_root(roots,u,v)
        return v<cv+12 and (g>=r*.93 or b>r*1.06 or r>g*1.37 or min(r,g,b)>113)
    if number==26:
        return v<211 and (b>=r*1.04 or g>r*1.23) and not (39<u<77 and (v<203 or u<66))
    if number in GROUPS:
        x,y,z,radius,cu,cv=crown_root(roots,u,v)
        if number==27 and 35<u<74 and v>164:
            return False
        if number in (28,29) and u<65 and v>156:
            return False
        return v<cv+6 and (g>r*1.08 or r>g*1.26 and b>g*.81 or b>r*1.15 or g>b*1.4 and r>g*.7)
    x,y,z,radius,cu,cv=roots[0]
    return v<cv-3 or (v<cv+5 and g>r*1.16 and g>b*1.10)


def canvas_canopy(mesh, name, values, image, materials, number, roots, accept=eligible):
    ox,oy=values[4:6]
    matte=Image.new("RGBA",image.size)
    occupied=[]
    for y in range(image.height):
        for x in range(image.width):
            p=image.getpixel((x,y))
            if accept(number,x+ox,y+oy,p,roots):
                matte.putpixel((x,y),p)
                occupied.append((x,y))
    if not occupied:
        raise ValueError("Missing canopy pixels for "+name)
    lx,ly,hx,hy=matte.getbbox()
    field=name+"_leaf_faces"
    materials[field]=matte.crop((lx,ly,hx,hy))
    limit=min(20 if len(roots)>2 else 27,(1430-mesh.triangles())//32)
    if limit<3:
        raise ValueError("Insufficient canopy geometry budget for "+name)
    spacing=max(5,round(((hx-lx)*(hy-ly)/limit)**.5*.70))
    clusters=leaf_patches(matte,occupied,limit=limit,spacing=spacing)
    trunks={}
    for i,patch in enumerate(clusters):
        u=sum(x for x,y in patch)/len(patch)+ox
        v=sum(y for x,y in patch)/len(patch)+oy
        root=crown_root(roots,u,v)
        x,y,soil,radius,cu,cv=root
        width=max(p[0] for p in patch)-min(p[0] for p in patch)
        depth=(x+y)/2 + min(.17,radius*.91)*sin(i*2.399963+number)
        tilt=.12*cos(i*1.387)
        points=[]
        uv=[]
        for j,(a,b) in enumerate(patch):
            delta=(a+ox-64)/64
            wave=depth+(a+ox-u)*tilt/64 + sin(j*2.1)*.004
            lx3,ly3=wave+delta/2,wave-delta/2
            z=(224+32*(lx3+ly3)-b-oy)/K
            points.append((lx3,ly3,z))
            uv.append(((a-lx)/(hx-lx),(b-ly)/(hy-ly)))
        centre=tuple(sum(q[j] for q in points)/len(points) for j in range(3))
        if centre[2]<soil-.008:
            continue
        if root not in trunks:
            trunks[root]=max(soil+.035,min(soil+.22,centre[2]-.045))
        trunk=trunks[root]
        start=(x,y,max(soil,min(trunk,centre[2]-.016)))
        if hypot(centre[0]-x,centre[1]-y)>.008 or centre[2]>start[2]+.009:
            mesh.segment(start,centre,.0038 if len(roots)==1 else .0031,color("bark"),4)
        cuv=tuple(sum(q[j] for q in uv)/len(uv) for j in range(2))
        # Fold the facet around a raised spine and close it with a back surface.
        # Travel along the view ray so both faces retain the exact source leaves.
        lift=min(.041,.014+width*.0021)
        ridge=(centre[0]+lift,centre[1]+lift,centre[2]+lift*64/K)
        back=(centre[0]-lift,centre[1]-lift,centre[2]-lift*64/K)
        for j in range(len(points)):
            k=(j+1)%len(points)
            mesh.face((points[j],points[k],ridge),field,(uv[j],uv[k],cuv))
            mesh.face((points[k],points[j],back),field,(uv[k],uv[j],cuv))
    for (x,y,soil,radius,u,v),height in trunks.items():
        mesh.segment((x,y,soil-.013),(x,y,height+.008),.009 if len(roots)==1 else .007,color("bark"),5)


def loose_stone(m,u,v,r,h,seed):
    x,y,_=position(u,v,0)
    m.frustum(x,y,0,r*.59,r*.85,h*.33,color("stone"),6)
    m.ellipsoid(x,y,h*.41,r,r*(.80+.04*(seed%3)),h*.52,color("stone"),6,2)


def masonry(m, number):
    x,y,_=position(63,229,0)
    r=.40
    base, outer, rim, inner, soil = (
        ring(x,y,z,r*s,12) for z,s in ((0,.83),(.116,1),(.245,.86),(.244,.60),(.111,.55))
    )
    m.face(base[::-1],color("mortar"))
    for a,b in zip((base,outer,rim,inner),(outer,rim,inner,soil)):
        join(m,a,b,"mortar")
    m.face(soil,color("earth"))
    for row,z in enumerate((.064,.158,.214)):
        for i in range(10):
            a=(i+row*.43)*tau/10
            r=.352-row*.018
            m.ellipsoid(x+r*cos(a),y+r*sin(a),z,
                        .074+.011*sin(i*2.7),.067+.012*cos(i*1.9),.069-row*.008,color("stone"),6,2)
    return .13


def sculpture(m,u,bottom,h,green=False):
    x,y,_=position(u,bottom-4,0)
    radius=.143*h
    k="hat_green" if green else "hat_red"
    for j in (-1,1):
        xx,yy=x+j*radius*.54,y+radius*.17
        m.frustum(xx,yy,0,radius*.42,radius*.38,h*.057,color("boot"),6)
        m.ellipsoid(xx,yy,h*.077,radius*.62,radius*.65,h*.078,color("boot"),6,2)
        m.segment((x+j*radius*.42,y,h*.116),(x+j*radius*.46,y,h*.33),radius*.43,color("trousers"),6)
    m.ellipsoid(x,y,h*.342,radius*1.10,radius*.88,h*.207,color("coat"),8,3)
    m.ellipsoid(x,y,h*.618,radius*.92,radius*.83,h*.135,color("skin"),8,3)
    m.ellipsoid(x+.047,y+.058,h*.512,radius*.82,radius*.64,h*.143,color("beard"),7,3)
    for j in (-1,1):
        shoulder=(x+j*radius*.86,y,h*.445)
        hand=(x+j*radius*1.14,y+.027,h*(.44+j*.095))
        m.segment(shoulder,hand,radius*.31,color("coat"),5)
        m.ellipsoid(*hand,radius*.34,radius*.31,radius*.34,color("skin"),6,2)
    m.frustum(x,y,h*.701,radius*.9,radius*.13,h*.309,color(k),9)
    m.ellipsoid(x+.053,y+.053,h*.632,radius*.38,radius*.34,h*.042,color("skin"),6,2)


def dense_topiary(m,root,n):
    x,y,soil,r,u,v=root
    rx,ry,height={34:(.223,.183,1.03),35:(.278,.302,.75)}[n]
    z0=soil-.018
    for index in range(5):
        z=(index+.5)/5
        width=(.99-.70*z)*(.92+.10*cos(index*4))
        m.ellipsoid(x+.026*cos(index*3.1),y+.032*sin(index*2.3),z0+z*height,
                    rx*width*.89,ry*width*.89,height*.158,color("leaf_dark"),8,2)


def paint_materials(mesh,name,values,image,materials,eligible_keys):
    colors = {color(k):materials[color(k)] for k in eligible_keys}
    painted = "grapeseed_finish_" + name + "_"
    canvas = Image.new("RGBA",(128,256))
    canvas.alpha_composite(image,tuple(values[4:6]))

    def compatible(key,rgb):
        r,g,b,a=rgb
        k=key.removeprefix(painted+"observed_"+color(""))
        brown = r>1.10*g and g>1.12*b
        if k in ("earth","tray_edge","tray_side","stave","tray_foot","wood_grain","pale_wood"):
            return brown
        if k=="ceramic":
            return (max(r,g,b)-min(r,g,b)<40 and r>89) or b>r*1.16 and g>=r
        if k in ("grey","plastic"):
            return r<114 and g<130 and (max(r,g,b)-min(r,g,b)<18 or g>r and g>b)
        if k in ("ochre","terra"):
            return brown and r<150
        if k=="hat_red":
            return r>g*1.65 and r>b*1.55
        if k in ("coat","trousers"):
            return b>r*1.14 and g>r and g<b*1.05
        if k=="beard":
            return r>113 and max(r,g,b)-min(r,g,b)<60
        if k=="skin":
            return r>105 and r>g*1.06 and g>b*1.08
        if k=="boot":
            return brown and r<122
        return False

    original = mesh.faces
    observed=Mesh()
    index = [i for i,(_,k,_) in enumerate(original) if k in colors]
    observed.faces = [original[i] for i in index]
    finish_source_surfaces(observed,canvas,colors,painted,accept_source_pixel=compatible)
    for i,face in zip(index,observed.faces):
        _,key,_=face
        if key.startswith(painted+"observed_"):
            original[i]=face
            materials[key]=colors[key]


def make(owner,name,props,values,image,materials,art):
    if owner!=OWNER or name not in NAMES:
        return None
    n=int(name.rsplit("_",1)[1])
    m=Mesh()
    if name==STRANGE:
        root=plant_pot(m,(58,194,20,235,"terra"))
        return finish_plant(m,root,values,image,materials)
    if n==0:
        from .violet_shoots import make as violet_trough
        return violet_trough(name,values,image,materials)
    if n==1:
        from .cream_sprays import make as cream_trough
        return cream_trough(name,values,image,materials)
    if n==2:
        from .pale_shrub import make as pale_trough
        return pale_trough(name,values,image,materials)
    if n==3:
        from .double_roses import make as rose_trough
        return rose_trough(name,values,image,materials)
    if n<8:
        from .bedding import make as bedding_trough
        return bedding_trough(name,values,image,materials)
    if n in (8,9,22):
        from .oval_shrubs import make as oval_shrub
        return oval_shrub(name,values,image,materials)
    if n in (10,21):
        from .branching_pots import make as branching_shrub
        return branching_shrub(name,values,image,materials)
    if n==11:
        from .charcoal_flowers import make as charcoal_flowers
        return charcoal_flowers(name,values,image,materials)
    if n==12:
        from .autumn_shrub import make as autumn_shrub
        return autumn_shrub(name,values,image,materials)
    if n in (13,23):
        from .flowering_shrubs import make as flowering_shrub
        return flowering_shrub(name,values,image,materials)
    if n==14:
        from .white_topiary import make as white_topiary
        return white_topiary(name,values,image,materials)
    if n==15:
        from .seed_plumes import make as seed_plumes
        return seed_plumes(name,values,image,materials)
    if n==16:
        from .broadleaf import make as broadleaf
        return broadleaf(name,values,image,materials)
    if n in (17,18):
        from .multistem import make as multistem
        return multistem(name,values,image,materials)
    if n==20:
        from .needle_shrub import make as needle_shrub
        return needle_shrub(name,values,image,materials)
    if n==19:
        from .golden_shrub import make as golden_shrub
        return golden_shrub(name,values,image,materials)
    if n==32:
        from .oval_shrubs import make as oval_shrub
        from .fieldstone import bed
        dx,dy,_=position(67,222,0)
        m=bed(*art[PREFIX+"33"],materials).transformed(dx=dx,dy=dy)
        donor=PREFIX+"8"
        plant,_=oval_shrub(donor,*art[donor],materials)
        dx,dy,_=position(65,227,0)
        m.add(plant.transformed(dx=dx,dy=dy))
        return m,"Olive broadleaf shrub with clustered golden tips in a fluted green pot and fieldstone bed"
    if n==34:
        from . import tall_cypress
        from .fieldstone import bed
        dx,dy,_=position(66,223,0)
        m=bed(*art[PREFIX+"33"],materials).transformed(dx=dx,dy=dy)
        m.add(tall_cypress.make(values,image,materials))
        return m,"Narrow cypress with raised needle sprays and a deep green skirt in a fieldstone bed"
    if n==35:
        from grapeseed_garden_shop.conifer import make as evergreen
        from source_fit import source_canvas
        from .fieldstone import bed
        m=bed(*art[PREFIX+"33"],materials)
        dx,dy,_=position(67,222,0)
        m=m.transformed(dx=dx,dy=dy)
        donor="location_garden_goods_01_15"
        crown=evergreen(donor,source_canvas(*art[donor]),materials)
        m.add(crown.transformed(dz=-27/K))
        return m,"Clipped evergreen with a dark skirt and stippled shoots in two courses of fieldstone"
    if n==33:
        from .multistem import make as multistem
        from .fieldstone import bed
        donor=PREFIX+"17"
        plant,_=multistem(donor,*art[donor],materials)
        # Original art places this shrub four pixels left and three down.
        dx,dy,_=position(60,227,0)
        m=bed(values,image,materials)
        m.add(plant.transformed(dx=dx,dy=dy))
        return m,"White nursery pot with four flowering stems in two courses of rough fieldstone"
    if n in POTS:
        raised=masonry(m,n) if 32<=n<=35 else 0
        roots=[plant_pot(m,POTS[n],raised)]
        description="rimmed source-shaped planter with a recessed soil bed and supported source-leaf crown"
        if 32<=n<=35:
            description="irregular three-course stone bed with a recessed centre, planted pot and separate leaf crown"
    elif n in GROUPS:
        roots=[plant_pot(m,spec) for spec in GROUPS[n]]
        if n>=27:
            sculpture(m,{27:56,28:38,29:54}[n],{27:233,28:237,29:233}[n],1.01)
        if n in (24,25,27):
            for i,(u,v,r) in enumerate({24:((42,242,.094),(67,238,.13)),25:((88,232,.106),),27:((78,227,.088),)}[n]):
                loose_stone(m,u,v,r,r*1.06,i)
        description="individual planted pots, modeled foliage and the source arrangement of ornaments"
    elif n==26:
        roots=bench(m,True,-.190,-.048)
        sculpture(m,61,246,1.08)
        description="wooden flower bench beside a shaped garden gnome with distinct hat, beard and boots"
    elif n==30:
        from .covered_basin import make as covered_basin
        return covered_basin(name,values,image,materials)
    else:
        raise ValueError(name)
    for key,rgb in PALETTE.items():
        if color(key) not in materials:
            materials[color(key)] = pot_finish(key,rgb) if key in (
                "plastic","ceramic","ochre","terra","grey"
            ) else Image.new("RGBA",(1,1),(*rgb,255))
    if n in (34,35):
        dense_topiary(m,roots[0],n)
    timber={"tray_edge","tray_side","stave"}
    ceramic={"ceramic","ochre","terra","grey","plastic"}
    if 24<=n<=29:
        paint_materials(m,name,values,image,materials,
                        timber | ceramic | {"hat_red","coat","trousers","beard","skin","boot"})
    else:
        paint_observed_faces(m,name,values,image,materials,{color(k) for k in PALETTE})
    if roots:
        canvas_canopy(m,name,values,image,materials,n,roots)
    return m,description
