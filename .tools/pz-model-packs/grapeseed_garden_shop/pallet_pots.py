"""Three nailed pallets carried on two courses of fluted nursery pots."""

from math import pi, sqrt, tau
import numpy as np

from model_geometry import Mesh
from source_fit import K, project, source_canvas
from .nursery_pallet import DECK, position
from .pale_planter import filled_field, finish

# Registered pot stamps, ordered front, left and right on each deck.
LAYOUT = {
    38: (((41,156),(9,140),(74,139)),((41,113),(7,96),(76,98))),
    39: (((40,155),(7,137),(76,139)),((41,114),(6,96),(74,97))),
}
TIERS = ((0,0),(1,41),(0,84))
WALL = ((13.8,0),(18.5,29),(20.,31.5),(20.1,35.8),(17.4,35.8),(16.6,30))


BOARD_BOTTOM = .085
EDGE_Y = (-.452,.526)


def pallet(art, materials):
    brown,green=(source_canvas(*art[f"location_garden_goods_01_{idx}"]) for idx in (38,39))
    # Where the two stocks agree, the original artwork exposes unchanged
    # timber, including the dark nailheads and the shadowed ends of each slat.
    same=np.max(abs(brown-green),axis=2)<=3
    y,x=np.indices(same.shape)
    field=filled_field(brown,same&(brown[:,:,3]>165)&(y>=83)&(y<167))
    key="stacked_pallet_wood"
    materials[key]=finish(field[83:167])
    mesh=Mesh()
    for left,right in ((-.468,-.226),(-.218,.016),(.024,.270),(.278,.515)):
        mesh.box(left,right,*EDGE_Y,BOARD_BOTTOM,DECK,key)
    for lo,hi in ((EDGE_Y[0],-.433),(.010,.034),(.505,EDGE_Y[1])):
        profile=((-.456,.045),(-.389,0),(.431,0),(.503,.045),(.503,BOARD_BOTTOM),(-.456,BOARD_BOTTOM))
        front=[(x,lo,z) for x,z in profile]
        back=[(x,hi,z) for x,z in profile]
        mesh.face(front,key)
        mesh.face(back[::-1],key)
        for j in range(len(profile)):
            k=(j+1)%len(profile)
            mesh.face((front[j],back[j],back[k],front[k]),key)
    for j,(points,_,_) in enumerate(mesh.faces):
        normal=np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0]))
        uv=[]
        for x,y,z in points:
            if normal[0]<-.00001:x=.047-x
            if normal[1]<-.00001:y=.074-y
            if normal[2]<-.00001:z=DECK
            u,v=project((x,y,z+84/K))
            uv.append((np.clip(u/128,.001,.999),np.clip((v-83)/84,.001,.999)))
        mesh.faces[j]=points,key,uv
    return mesh


def source_pot(idx, art):
    if idx==39:
        canvas=source_canvas(*art["location_garden_goods_01_23"])
        return canvas[123:205,41:94]
    # The open wooden display exposes the same brown pot's lip and soil.
    canvas=source_canvas(*art["location_garden_goods_01_40"])
    samples=[canvas[v:v+82,u:u+50] for u,v in ((45,94),(4,140),(76,144))]
    agree=np.max(abs(samples[1]-samples[2]),axis=2)<4
    return np.where(agree[:,:,None],samples[1],samples[0])


def vessel(idx, height, art, materials):
    stamp=source_pot(idx,art)
    red,green,blue,alpha=stamp.transpose(2,0,1)
    y,x=np.indices(alpha.shape)
    color=(green>=red*.98)&(green>blue*1.06) if idx==39 else (red>green*1.17)&(green>blue*1.13)
    field=filled_field(stamp,color&(alpha>155)&(abs(x-21.7)<20)&(y>=26)&(y<79))
    key=f"pallet_pot_{idx}"
    wave=.84*2/pi*np.arcsin(np.sin(np.linspace(0,4*pi,126)+.58))
    rows=[]
    for i,((r0,h0),(r1,h1)) in enumerate(zip(WALL,WALL[1:])):
        t=np.linspace(0,1,9)[:,None]
        r,h=r0*(1-t)+r1*t,h0*(1-t)+h1*t
        u=21.6+r*wave
        v=72.4-h+.52*r*np.sqrt(1-wave**2)
        if i==3:v=39.5+11.6*np.sqrt(1-wave**2)+t*.45
        if i==4:v=39.8-11.6*np.sqrt(1-wave**2)+t*3.5
        rows.append(field[np.rint(v).astype(int),np.rint(u).astype(int)])
    materials[key]=finish(np.concatenate(rows))
    soil=(red>green*1.06)&(green>blue*1.08)&(alpha>170)&(((x-21.6)/15)**2+((y-42.1)/7)**2<1)
    soil_field=filled_field(stamp,soil)
    sy,sx=np.indices((28,32))
    materials[key+"_earth"]=finish(soil_field[np.rint(42+(sy-13.5)*.42).astype(int),np.rint(21.6+(sx-15.5)*.96).astype(int)])
    mesh=Mesh()
    count=10
    angle=np.arange(count)*tau/count
    rings=[]
    for rad,rise in WALL:
        radius=rad*.959/(64*sqrt(2))
        rings.append(np.stack((radius*np.cos(angle),radius*np.sin(angle),np.full(count,height*rise/35.8)),axis=1))
    mesh.face(rings[0][::-1],key,[(.42,.02)]*count)
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        v0=(9*i+.5)/45
        v1=(9*i+8.5)/45
        for j in range(count):
            k=(j+1)%count
            mesh.face((lo[j],lo[k],hi[k],hi[j]),key,
                      [(j/count,v0),((j+1)/count,v0),((j+1)/count,v1),(j/count,v1)])
    mesh.face(rings[-1],key+"_earth",[(.5+.48*np.cos(a),.5+.48*np.sin(a)) for a in angle])
    return mesh


def make(name, values, image, art, materials):
    idx=int(name.rsplit("_",1)[1])
    board=pallet(art,materials)
    mesh=Mesh()
    for du,rise in TIERS:
        mesh.add(board.transformed(dx=du/128,dy=-du/128,dz=rise/K))
    for tier,(front,left,right) in enumerate(LAYOUT[idx]):
        z=DECK+TIERS[tier][1]/K
        unit=vessel(idx,TIERS[tier+1][1]/K+BOARD_BOTTOM-z,art,materials)
        # The decks occlude the rear position. Keep the fourth bearing pot
        # in the original model and align it with the three measured centres.
        rear=tuple(l+r-f for l,r,f in zip(left,right,front))
        for u,v in (front,left,right,rear):
            x,y=position(u+21.6,v+72.4,z)
            # Seat the lip against the upper boards between the three bearers.
            # The displacement is under three source pixels at the rear corner.
            reach=max(rad for rad,_ in WALL)*.959/(64*sqrt(2))+.002
            shift=-TIERS[tier+1][0]/128
            lo,hi=(.034,.505) if y>0 else (-.433,.010)
            y=np.clip(y,lo+shift+reach,hi+shift-reach)
            mesh.add(unit.transformed(dx=x,dy=y,dz=z))
    finish_name="olive green" if idx==39 else "ochre brown"
    return mesh, f"Three worn slatted timber pallets supported by two courses of {finish_name} nursery pots"
