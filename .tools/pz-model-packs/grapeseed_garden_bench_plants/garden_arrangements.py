"""Place the individual nursery stock at the offsets painted into each arrangement."""

from math import cos, sin, tau
import numpy as np
from model_geometry import Mesh
from source_fit import K, project, source_canvas
from grapeseed_garden_shop.pale_planter import filled_field,finish
from grapeseed_garden_shop import bert, gnome_stock, flower_display
from . import bedding, charcoal_flowers, golden_shrub, flowering_shrubs, multistem, oval_shrubs, branching_pots
from .nursery_pots import position


def placed(mesh,du,dv):
    x,y=position(64+du,224+dv,0)
    return mesh.transformed(dx=x,dy=y)


def casting(name,art,materials,mirrored,du,dv):
    reference="location_garden_goods_01_"+("9" if mirrored else "8")
    values,image=art[reference]
    figure=source_canvas(values,image)
    target=source_canvas(*art[name])
    figure[:,:,:3]=np.roll(target,(-dv,-du),axis=(0,1))[:,:,:3]
    gnome=bert.cast(name,mirrored,values,figure,materials,stock=name.endswith(("_28","_29")),pigment_test=gnome_stock.red_pigment)
    return placed(gnome,du,dv)


def loose_rock(mesh,name,canvas,materials,u,v,width,height,sides=7):
    cx,cy=position(u,v,0)
    key=name+"_rock"
    patch=canvas[v-height-3:v+3,u-width:u+width+1]
    r,g,b,a=patch.transpose(2,0,1)
    mask=(r>g)&(r<g*1.27)&(g>b)&(a>170)
    materials[key]=finish(filled_field(patch,mask))
    rings=[]
    for z,scale in ((0,.73),(.32*height,1),(.75*height,.75)):
        ring=[]
        for i in range(sides):
            angle=tau*i/sides
            radius=scale*width/90.51*(1+.11*cos(3*angle))
            ring.append((cx+radius*cos(angle),cy+.8*radius*sin(angle),z/K))
        rings.append(ring)
    def face(points):
        uv=[]
        for p in points:
            x,y=project(p)
            uv.append((np.clip((x-u+width)/(2*width),.02,.98),
                       np.clip((y-v+height+3)/(height+5),.02,.98)))
        mesh.face(points,key,uv)
    face(rings[0][::-1])
    for i in range(sides):
        j=(i+1)%sides
        for lo,hi in zip(rings,rings[1:]):
            face((lo[i],lo[j],hi[j],hi[i]))
        face((rings[-1][i],rings[-1][j],(cx-.013,cy+.015,height/K)))


def make(name,art,materials):
    prefix="location_garden_goods_02_"
    if name in (prefix+"24",prefix+"25"):
        pink=name.endswith("_24")
        layout=(
            ((23,flowering_shrubs,32,2),(17,multistem,-4,-19),(11,charcoal_flowers,-37,5))
            if pink else
            ((19,golden_shrub,-35,-2),(18,multistem,0,-19),(9,oval_shrubs,-2,15))
        )
        mesh=Mesh()
        for number,module,u,v in layout:
            donor=prefix+str(number)
            options={"count":8} if number==19 else {}
            plant,_=module.make(donor,*art[donor],materials,compact=True,**options)
            mesh.add(placed(plant,u,v))
        rocks=((42,242,10,8),(67,238,13,12)) if pink else ((88,232,11,10),)
        for i,(u,v,width,height) in enumerate(rocks):
            loose_rock(mesh,name+str(i),source_canvas(*art[name]),materials,u,v,width,height,sides=5)
        return mesh,("Pink flowering, four-stem and cream shrubs with two loose stones" if pink else
                     "Golden, blue-green and mauve shrubs in three weathered nursery pots beside a loose stone")
    if name in (prefix+"28",prefix+"29"):
        pink=name.endswith("_28")
        mesh=casting(name,art,materials,False,-20 if pink else -3,3 if pink else 5)
        layout=(((21,branching_pots,29,-2),(9,oval_shrubs,-5,-12)) if pink else
                ((13,flowering_shrubs,30,3),(22,oval_shrubs,-3,-19)))
        for number,module,u,v in layout:
            donor=prefix+str(number)
            plant,_=module.make(donor,*art[donor],materials,compact=True)
            mesh.add(placed(plant,u,v))
        if pink:
            donor="location_garden_goods_01_11"
            pot=flower_display.flower_unit(11,donor,*art[donor],materials)
            # The upper-left casting in the shop display matches the miniature pot.
            mesh.add(placed(pot,0,15))
            loose_rock(mesh,name,source_canvas(*art[name]),materials,53,234,8,6,sides=5)
        return mesh,("Red gnome with a mauve shrub, branched green shrub and miniature pink flowers"
                     if pink else "Red gnome beside orange and blue flowering nursery pots")
    if name==prefix+"26":
        donor=prefix+"4"
        trough,_=bedding.make(donor,*art[donor],materials)
        mesh=placed(trough,-10,-6)
        mesh.add(casting(name,art,materials,True,6,18))
        return mesh,"Blue flower trough on a weathered bench with a red-hatted gnome at its front corner"
    if name==prefix+"27":
        gold=prefix+"19"
        shrub,_=golden_shrub.make(gold,*art[gold],materials,count=12,compact=True)
        mesh=placed(shrub,0,-18)
        tuft=prefix+"11"
        flowers,_=charcoal_flowers.make(tuft,*art[tuft],materials,compact=True)
        mesh.add(placed(flowers,-34,-3))
        mesh.add(casting(name,art,materials,True,2,5))
        loose_rock(mesh,name,source_canvas(*art[name]),materials,82,219,12,13)
        return mesh,"Golden and cream nursery shrubs behind a red garden gnome and a loose stone"
    raise ValueError(name)
