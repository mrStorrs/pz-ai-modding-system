"""Three registered cast-stone birdbaths displayed on a worn Grapeseed pallet."""

from math import pi, sqrt, tau
import numpy as np

from model_geometry import Mesh
from source_fit import K, project, source_canvas
from . import gnome_stock
from .nursery_pallet import DECK, position
from .pale_planter import filled_field, finish

CROP=((0,122),(57,128),(35,103))


PROFILE = ((4,0,"base"),(4,3.8,"base"),(6,3.8,10.2),(6,6.6,9.5),
           (6,12.8,4.7),(6,18.8,8.8),(6,23.5,6.),(6,25.5,4.8),(6,31.6,9.1),
           (6,38.8,7.1),(6,52.5,4.7),(6,55.4,6.),(8,59.3,14.2),
           (12,64.6,22.),(12,70.6,25.2),(12,73.6,25.4),(12,74.,23.8),
           (12,71.8,22.7),(12,68.8,17.0))


def finishes(canvas, materials):
    pieces=np.stack([canvas[v:v+102,u:u+58] for u,v in CROP])
    # The two foremost castings expose the entire surface; the rear one
    # supplies matching texels where a rim crosses in front of the column.
    agree=np.max(abs(pieces[1]-pieces[2]),axis=2)<=3
    stamp=np.where(agree[:,:,None],pieces[1],pieces[0])
    y,x=np.indices(stamp.shape[:2])
    r,g,b,a=stamp.transpose(2,0,1)
    width=np.interp(y,[0,3,12,21,29,35,40,50,57,62,68,75,79,85,88,99],[12,18,26,25,18,5.7,6.,8.2,9.5,6.,9.,5.4,11,24,23,3])
    inside=(abs(x-29)<width)&(a>160)&(y<=99)&(abs(r-g)<27)&(abs(g-b)<34)
    stone=filled_field(stamp,inside&(y>26))
    glaze=filled_field(stamp,inside&(y<27)&(g>r+3)&(b>=g)&(r>77))
    rim=filled_field(stamp,inside&(y<30)&(abs(g-r)<5)&(r>127))
    materials["birdbath_rim"]=finish(rim[:33,1:56])
    materials["birdbath_bowl"]=finish(glaze[:33,1:56])
    materials["birdbath_plinth"]=finish(stone[70:101,3:54])
    cu,cv=29.,87.8
    n=136
    wave=.83*2/pi*np.arcsin(np.sin(np.linspace(0,4*pi,n)+.7))
    h=np.linspace(0,73,78)[:,None]
    rr=np.interp(h,[z for _,z,rad in PROFILE[2:16]],[rad for _,z,rad in PROFILE[2:16]])
    u=cu+rr*wave;v=cv-h+.47*rr*np.sqrt(1-wave**2)
    materials["birdbath_stone"]=finish(stone[np.rint(v).astype(int),np.rint(u).astype(int)])


def pallet(name, art, materials):
    bare=source_canvas(*art["location_gas_paperco_01_6"])
    deck=np.roll(bare,(39,2),axis=(0,1))
    mesh=gnome_stock.deck(deck,name,materials,np.zeros(deck.shape[:2],bool))
    r,g,b,a=deck.transpose(2,0,1)
    edge_wood=(r>g*1.055)&(g>b*1.105)&(a>145)
    materials["birdbath_pallet_edges"]=finish(filled_field(deck,edge_wood)[189:251])
    for idx,(ps,key,uv) in enumerate(mesh.faces):
        normal=np.cross(np.subtract(ps[1],ps[0]),np.subtract(ps[2],ps[0]))
        if abs(normal[2])>1.e-7:continue
        mapped=[]
        for x,y,z in ps:
            if abs(normal[0])>abs(normal[1]):
                x=.475 if z>=.082 else .47
            elif normal[1]<0:
                y=-y
            u,v=project((x,y,z))
            mapped.append((np.clip(u/128,.002,.998),np.clip((v-189)/62,.002,.998)))
        mesh.faces[idx]=ps,"birdbath_pallet_edges",mapped
    return mesh


def casting():
    cu,cv=29.,87.8
    unit=Mesh()
    rings=[]
    for count,z,rad in PROFILE:
        angle=np.arange(count)*tau/count-pi/4
        distance=.176/np.maximum(abs(np.cos(angle)),abs(np.sin(angle))) if rad=="base" else rad/(64*sqrt(2))
        # The bowl sits a fraction of a pixel to the left of the turned column.
        shift=max(0,(z-45)/(74-45))*(-.65)/128
        ps=np.stack((distance*np.cos(angle)+shift,distance*np.sin(angle)-shift,np.full(count,z/K)),axis=1)
        rings.append(ps)
    def paint(ps,ts,kind):
        uv=[]
        for (x,y,z),t in zip(ps,ts):
            sx=cu+64*(x-y);sy=cv+32*(x+y)-K*z
            if kind=="plinth":
                if x+y<0:sx=2*cu-sx;sy=cv-32*(x+y)-K*z
                uv.append((np.clip((sx-3)/51,.001,.999),np.clip((sy-70)/31,.001,.999)))
            elif kind=="bowl":
                sx=28.2+64*(x-y)*.88
                sy=14.2+32*(x+y)*.85
                uv.append(((sx-1)/55,sy/33))
            elif kind=="rim":
                uv.append((np.clip((sx-1)/55,.001,.999),np.clip(sy/33,.001,.999)))
            else:uv.append((t,min(1,z*K/73)))
        unit.face(ps,"birdbath_"+kind,uv)
    paint(rings[0][::-1],np.zeros(4),"plinth")
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        kind="plinth" if i<2 else "rim" if i==15 else "bowl" if i>15 else "stone"
        j=k=0
        while j<len(lo) or k<len(hi):
            a,b=j/len(lo),k/len(hi)
            low,high=lo[j%len(lo)],hi[k%len(hi)]
            end_low,end_high=(j+1)*len(hi),(k+1)*len(lo)
            if end_low==end_high:
                paint((low,lo[(j+1)%len(lo)],hi[(k+1)%len(hi)],high),
                      (a,(j+1)/len(lo),(k+1)/len(hi),b),kind)
            elif end_low<end_high:
                paint((low,lo[(j+1)%len(lo)],high),(a,(j+1)/len(lo),b),kind)
            else:
                paint((low,hi[(k+1)%len(hi)],high),(a,(k+1)/len(hi),b),kind)
            if end_low<=end_high:j+=1
            if end_high<=end_low:k+=1
    paint(rings[-1],np.zeros(len(rings[-1])),"bowl")
    return unit


def make(name, values, image, art, materials):
    finishes(source_canvas(values,image),materials)
    mesh=pallet(name,art,materials)
    unit=casting()
    for u,v in CROP:
        x,y=position(u+29.,v+87.8,DECK)
        mesh.add(unit.transformed(dx=x,dy=y,dz=DECK))
    return mesh, "Three mossed stone birdbaths with square plinths, turned columns and pale basins on nailed timber"
