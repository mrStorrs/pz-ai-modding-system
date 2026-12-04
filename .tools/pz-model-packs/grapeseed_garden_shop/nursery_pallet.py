"""Nursery stock on the four nailed boards of Grapeseed's garden pallet."""

from math import cos, pi, sin, sqrt, tau
import numpy as np

from model_geometry import Mesh
from source_fit import K, source_canvas
from . import gnome_stock, nursery_plants
from .pale_planter import filled_field, finish

DECK = .190
# Stem, soil and wall positions share the cropped original nursery-pot coordinates.
CENTERS = {33: (21.5, 72.1), 10: (36.5, 133.5), 12: (42.4, 114.8)}
PROFILES = {
    33: ((13.8,0),(18.5,29),(20,31.5),(20.1,35.7),(17.4,35.8),(16.6,30)),
    10: ((14.3,0),(16.0,3.0),(18.1,27.5),(18.4,30.8),(15.8,30.9),(15.1,28.0)),
    12: ((13.0,0),(15.3,15),(17.0,17),(18.2,25.6),(15.5,23.2)),
}
STACKS = ((5,137),(75,138),(38,123),(41,153))


def position(u,v,z):
    side = (u-64)/128
    depth = (v-224+K*z)/64
    return depth+side,depth-side


def vessel(name, kind, stamp, materials):
    mesh = Mesh()
    cu, cv = CENTERS[kind]
    levels = PROFILES[kind]
    r,g,b,a = stamp.transpose(2,0,1)
    yy, xx = np.indices(r.shape)
    if kind == 33:
        pigment = (g>=r*.98)&(g>b*1.06)&(g>25)&(yy>=25)
    elif kind == 10:
        pigment = (np.maximum.reduce((r,g,b))-np.minimum.reduce((r,g,b))<30)&(r>105)&(yy>=95)
    else:
        pigment = (np.maximum.reduce((r,g,b))-np.minimum.reduce((r,g,b))<23)&(r<91)&(r>18)&(yy>=84)
    field=filled_field(stamp,pigment&(a>165)&(abs(xx-cu)<21))
    sides={33:12,10:10,12:8}[kind]
    key=name+"_wall"
    rings=[]
    strips=[]
    for radius,rise in levels:
        ring=[]
        for j in range(sides):
            angle=j*tau/sides
            ring.append((radius*cos(angle)/(64*sqrt(2)),radius*sin(angle)/(64*sqrt(2)),rise/K))
        rings.append(ring)
    for i,((r0,h0),(r1,h1)) in enumerate(zip(levels,levels[1:])):
        for t in np.linspace(0,1,8):
            rad, height = r0*(1-t)+r1*t,h0*(1-t)+h1*t
            samples=[]
            for angle in np.linspace(0,tau,99):
                # Use the visible wall between its silhouettes to retain the
                # vertical ribbing as a continuous wrap on the hidden half.
                phi=np.arcsin(np.sin(1.5*pi/2-2*angle))/2
                u=cu+rad*sin(phi)
                v=cv-height+.5*rad*cos(phi)
                if kind==33:
                    # The source exaggerates the elliptical rim. Sample the
                    # observed lip and inside wall separately from the fluting.
                    front=cos(phi)
                    if i==len(levels)-2:
                        v=39.5-12*front+t*3.3
                    elif i==len(levels)-3:
                        v=39.5+12*front
                    else:
                        v=72.4-(height/35.7)*32.8+rad*.60*front
                samples.append(field[min(round(v),len(field)-1),round(u)])
            strips.append(samples)
        v0,v1=(i*8+.5)/((len(levels)-1)*8),((i+1)*8-.5)/((len(levels)-1)*8)
        for j in range(sides):
            k=(j+1)%sides
            mesh.face((rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]),key,
                      [(j/sides,v0),((j+1)/sides,v0),((j+1)/sides,v1),(j/sides,v1)])
    materials[key]=finish(np.array(strips))
    mesh.face(rings[0][::-1],key,[(.35,.01)]*sides)
    soilkey=name+"_earth"
    radius,rise=levels[-1]
    if kind==33:
        soil=(r>g*1.075)&(g>b*1.08)&(a>180)&(((xx-cu)/17)**2+((yy-(cv-rise))/7)**2<1)
        soilfield=filled_field(stamp,soil)
        pixels=[]
        for t in np.linspace(-1,1,25):
            row=[]
            for s in np.linspace(-1,1,35):
                row.append(soilfield[round(cv-rise+t*radius*.45),round(cu+s*radius)])
            pixels.append(row)
        materials[soilkey]=finish(np.array(pixels))
    else:
        # The plants conceal their compost. The filled olive pots expose it.
        soilkey=name.rsplit("_",1)[0]+"_33_earth"
    mesh.face(rings[-1],soilkey,[(.5+(x-y)*32/radius,.5+(x+y)*32/radius) for x,y,z in rings[-1]])
    mesh.smooth({key})
    return mesh


STOCK = {
    20: ((10,12,83),(10,55,81),(10,25,64)),
    21: ((12,6,102),(12,47,101),(12,24,83)),
    22: ((12,20,111),(33,8,140),(33,73,140),(33,40,126)),
}


def make(name, values, image, art, materials):
    idx=int(name.rsplit("_",1)[1])
    stock=Mesh()
    # The foreground copies preserve the isolated source finishes. Other copies
    # in each display are exact translations of the same nursery sprite.
    all_pots=source_canvas(*art["location_garden_goods_01_23"])
    stamps={33:all_pots[123:205,41:94]}
    if idx==20:
        canvas=source_canvas(values,image)
        stamps[10]=canvas[83:226,12:79]
    if idx in (21,22):
        shrub_canvas=source_canvas(*art["location_garden_goods_01_22"])
        stamps[12]=shrub_canvas[111:234,20:111]
    units={}
    for kind,stamp in stamps.items():
        prefix=f"{name}_{kind}"
        unit=vessel(prefix,kind,stamp,materials)
        if kind in (10,12):
            plant=nursery_plants.snake if kind==10 else nursery_plants.shrub
            unit.add(plant(prefix,stamp,CENTERS[kind],materials))
        units[kind]=unit
    layout=tuple((33,u,v) for u,v in STACKS) if idx==23 else STOCK[idx]
    for kind,u,v in layout:
        cu,cv=CENTERS[kind]
        x,y=position(u+cu,v+cv,DECK)
        stock.add(units[kind].transformed(dx=x,dy=y,dz=DECK))
        if idx==23:
            stock.add(units[kind].transformed(dx=x,dy=y,dz=DECK+30/K))
    # Paper Co's unstocked pallet stack exposes the same four boards. Its
    # top layer matches the original garden deck after a 2,39 pixel shift.
    bare=source_canvas(*art["location_gas_paperco_01_6"])
    deck=np.roll(bare,(39,2),axis=(0,1))
    mesh=gnome_stock.deck(deck,name,materials,np.zeros(deck.shape[:2],bool))
    mesh.add(stock)
    description={20:"Three white pots of upright striped snake plants",
                 21:"Three black nursery pots with branching leafy shrubs",
                 22:"A branching nursery shrub with three olive soil pots",
                 23:"Four two-tier stacks of soil-filled fluted nursery pots"}
    return mesh,description[idx]+" on a four-board shipping pallet"
