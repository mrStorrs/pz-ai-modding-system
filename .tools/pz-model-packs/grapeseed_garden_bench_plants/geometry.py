"""Grapeseed flower benches, rimmed pots, garden arrangements and stone beds."""

from math import cos, pi, sin, tau


from model_geometry import Mesh
from .strange_grow import finish_plant

OWNER = "42Grapeseed"
PREFIX = "location_garden_goods_02_"
STRANGE = "grapeseed_wall_art_01_39"
NAMES = (*(PREFIX+str(i) for i in (*range(31),32,33,34,35)),STRANGE)
K = 78.383666


def color(key):
    return "grapeseed_bench_" + key


def position(u, v, z):
    d=(u-64)/64
    s=(v-224+K*z)/32
    return ((s+d)/2,(s-d)/2,z)


def join(m, a, b, key):
    for i in range(len(a)):
        j=(i+1)%len(a)
        m.face((a[i],a[j],b[j]),color(key))
        m.face((a[i],b[j],b[i]),color(key))


def ring(x,y,z,r,n=12):
    return [(x+r*cos(i*tau/n+pi/12),y+r*sin(i*tau/n+pi/12),z) for i in range(n)]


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
    if 24<=n<=29:
        from .garden_arrangements import make as arrangement
        return arrangement(name,art,materials)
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
    if n==30:
        from .covered_basin import make as covered_basin
        return covered_basin(name,values,image,materials)
    raise ValueError(name)
