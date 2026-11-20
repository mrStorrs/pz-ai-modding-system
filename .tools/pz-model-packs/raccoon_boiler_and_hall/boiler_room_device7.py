"""Source-matched finite wall fixtures for RaccoonCity boiler-room Device7."""
import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES={'shisan_rpd5_26','shisan_rpd5_27'}
PREFIX='boiler_room_device7_'
K=78.383666
WALL=-.5


def norm(v):
    d=math.sqrt(sum(x*x for x in v))
    return tuple(x/d for x in v) if d>1e-12 else (1.,0.,0.)


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def face_oriented(mesh,points,material,uv,expected):
    if dot(cross(sub(points[1],points[0]),sub(points[2],points[0])),expected)<0:
        points=list(reversed(points));uv=list(reversed(uv))
    mesh.face(points,material,uv)


def full_canvas(values,image):
    canvas=Image.new('RGBA',(values[6],values[7]))
    canvas.alpha_composite(image,(values[4],values[5]))
    return canvas


def fill_nearest(image):
    image=image.copy().convert('RGBA');w,h=image.size;pixels=image.load();queue=deque();seen=bytearray(w*h)
    for y in range(h):
        for x in range(w):
            if pixels[x,y][3]>8:
                i=y*w+x;seen[i]=1;queue.append((x,y))
    if not queue:
        return Image.new('RGBA',image.size,(100,100,100,255))
    while queue:
        x,y=queue.popleft();color=pixels[x,y][:3]
        for xx,yy in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if 0<=xx<w and 0<=yy<h:
                i=yy*w+xx
                if not seen[i]:
                    pixels[xx,yy]=color+(255,);seen[i]=1;queue.append((xx,yy))
    image.putalpha(255)
    return image


def color_tile(canvas,box,key,images,bright=False,scale=1.0):
    if key in images:return key
    crop=canvas.crop(box);samples=[p[:3] for p in crop.getdata() if p[3]>128]
    if not samples:samples=[(120,120,120)]
    channels=[sorted(p[i] for p in samples) for i in range(3)]
    rgb=tuple(channels[i][len(samples)//2] for i in range(3))
    if bright:rgb=tuple(min(255,round(c*1.06+4)) for c in rgb)
    rgb=tuple(round(c*scale) for c in rgb)
    tex=Image.new('RGBA',(8,8))
    for y in range(8):
        for x in range(8):
            shade=(.88+.035*y+.012*((x+y)%3))
            tex.putpixel((x,y),tuple(min(255,max(0,round(c*shade))) for c in rgb)+(255,))
    images[key]=tex
    return key


def crop_tile(canvas,box,key,images):
    if key in images:return key
    x0,y0,x1,y1=box
    image=fill_nearest(canvas.crop(box))
    if image.width<2 or image.height<2:raise ValueError('source material crop too small')
    images[key]=image
    return key



def sampled_line_tile(canvas,lines,key,images,bright=False):
    if key in images:return key
    samples=[]
    for a,b in lines:
        steps=max(1,int(math.dist(a,b)*2))
        dx=b[0]-a[0];dy=b[1]-a[1];length=max(1e-9,math.hypot(dx,dy));nx=-dy/length;ny=dx/length
        for j in range(steps+1):
            t=j/steps;x=a[0]+dx*t;y=a[1]+dy*t
            for off in (-1.,-.5,0.,.5,1.):
                px=int(math.floor(x+nx*off));py=int(math.floor(y+ny*off))
                if 0<=px<canvas.width and 0<=py<canvas.height:
                    color=canvas.getpixel((px,py))
                    if color[3]>128:samples.append(color[:3])
    if not samples:samples=[(110,110,110)]
    ordered=sorted(samples,key=lambda c:sum(c))
    rgb=ordered[int((.92 if bright else .5)*(len(ordered)-1))]
    if bright:rgb=tuple(min(255,round(c*1.20+8)) for c in rgb)
    tex=Image.new('RGBA',(8,8))
    for y in range(8):
        for x in range(8):
            shade=.90+.025*y+.012*((x+y)%3)
            tex.putpixel((x,y),tuple(min(255,max(0,round(c*shade))) for c in rgb)+(255,))
    images[key]=tex
    return key

def screen_point(name,pixel,depth,canvas_values=None):
    px,py=pixel
    if name.endswith('_26'):
        x=WALL+depth;y=x+(64-px)/64
    else:
        y=.5+depth;x=y+(px-64)/64
    z=(224+32*(x+y)-py)/K
    return (x,y,z)


def material_uv(pixel,box):
    x,y=pixel;x0,y0,x1,y1=box
    return ((x-x0-.5)/max(1,x1-x0-1),(y-y0-.5)/max(1,y1-y0-1))


def prism_poly(mesh,name,poly,depth,thickness,front_material,front_box,side_material,back_material):
    """Extrude a convex source-aligned polygon out from the real wall plane."""
    front=[screen_point(name,p,depth,None) for p in poly]
    back=[screen_point(name,p,depth-thickness,None) for p in poly]
    front_uv=[material_uv(p,front_box) for p in poly]
    axis=(1.,0.,0.) if name.endswith('_26') else (0.,1.,0.)
    face_oriented(mesh,front,front_material,front_uv,axis)
    face_oriented(mesh,list(reversed(back)),back_material,list(reversed([(0,0)]*len(back))),tuple(-x for x in axis))
    center=tuple(sum(p[i] for p in front+back)/(len(front)+len(back)) for i in range(3))
    for i in range(len(poly)):
        j=(i+1)%len(poly);pts=[front[i],back[i],back[j],front[j]]
        mid=tuple(sum(p[k] for p in pts)/4 for k in range(3));expected=norm(sub(mid,center))
        face_oriented(mesh,pts,side_material,[(0,0),(1,0),(1,1),(0,1)],expected)


def back_panel(mesh,name,poly,material):
    xs=[p[0] for p in poly];ys=[p[1] for p in poly]
    box=(min(xs)-1,min(ys)-1,max(xs)+1,max(ys)+1)
    prism_poly(mesh,name,poly,.020,.020,material,box,material,material)


def line_prism(mesh,name,poly,depth,thickness,material):
    # Local UVs stay in a single sampled material tile.
    front=[screen_point(name,p,depth,None) for p in poly]
    back=[screen_point(name,p,depth-thickness,None) for p in poly]
    axis=(1.,0.,0.) if name.endswith('_26') else (0.,1.,0.)
    face_oriented(mesh,front,material,[(0,0),(1,0),(1,1),(0,1)],axis)
    face_oriented(mesh,list(reversed(back)),material,[(0,0),(1,0),(1,1),(0,1)],tuple(-x for x in axis))
    center=tuple(sum(p[i] for p in front+back)/(len(front)+len(back)) for i in range(3))
    for i in range(len(poly)):
        j=(i+1)%len(poly);pts=[front[i],back[i],back[j],front[j]];mid=tuple(sum(p[k] for p in pts)/4 for k in range(3));face_oriented(mesh,pts,material,[(0,0),(1,0),(1,1),(0,1)],norm(sub(mid,center)))


def tube(mesh,name,path,radius,material,depth=.045,sides=6):
    points=[screen_point(name,p,depth,None) for p in path]
    for a,b in zip(points,points[1:]):
        axis=norm(sub(b,a));extended_a=tuple(a[i]-axis[i]*radius*.35 for i in range(3));extended_b=tuple(b[i]+axis[i]*radius*.35 for i in range(3))
        mesh.segment(extended_a,extended_b,radius,material,sides)


def strip_poly(p0,p1,width):
    x0,y0=p0;x1,y1=p1;dx=x1-x0;dy=y1-y0;length=math.hypot(dx,dy);nx=-dy/length*width/2;ny=dx/length*width/2
    return [(x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny)]


def quad_material_box(poly):
    return (math.floor(min(p[0] for p in poly)),math.floor(min(p[1] for p in poly)),math.ceil(max(p[0] for p in poly)),math.ceil(max(p[1] for p in poly)))


def grille(mesh,name,bounds,lines,images,canvas,images_prefix):
    """Recessed dark cavity with separate finite frame rails and open slats."""
    a,b,c,d=bounds;region=(int(min(p[0] for p in bounds)),int(min(p[1] for p in bounds)),int(max(p[0] for p in bounds)+1),int(max(p[1] for p in bounds)+1))
    dark=color_tile(canvas,region,images_prefix+'_cavity',images,scale=.45)
    frame_lines=[(bounds[i],bounds[(i+1)%4]) for i in range(4)]
    frame=sampled_line_tile(canvas,frame_lines,images_prefix+'_frame',images,True)
    slats=[]
    for intercept in lines:
        p0=(a[0]+1,intercept);p1=(b[0]-1,intercept+(b[1]-a[1])*(b[0]-a[0]-2)/(b[0]-a[0]));slats.append((p0,p1))
    slat=sampled_line_tile(canvas,slats,images_prefix+'_slat',images,True)
    back_panel(mesh,name,bounds,dark)
    # Four real frame strips; endpoint overlap keeps the frame physically connected.
    for i,j in ((0,1),(1,2),(2,3),(3,0)):
        line_prism(mesh,name,strip_poly(bounds[i],bounds[j],1.8),.055,.035,frame)
    for p0,p1 in slats:
        line_prism(mesh,name,strip_poly(p0,p1,1.0),.055,.008,slat)


def prepare(images,source_art):
    canvases={}
    for name in sorted(NAMES):
        values,image=source_art[name];canvas=full_canvas(values,image);canvases[name]=canvas
        if name.endswith('_26'):
            crop_tile(canvas,(22,108,57,139),PREFIX+'26_top_left',images)
            crop_tile(canvas,(40,112,56,131),PREFIX+'26_top_right',images)
            crop_tile(canvas,(33,157,59,182),PREFIX+'26_junction',images)
            color_tile(canvas,(0,108,43,218),PREFIX+'26_pipe',images,True)
            color_tile(canvas,(4,198,39,219),PREFIX+'26_fitting',images,True)
            color_tile(canvas,(4,157,39,182),PREFIX+'26_side',images)
            color_tile(canvas,(0,108,43,218),PREFIX+'26_back',images)
        else:
            crop_tile(canvas,(5,131,69,194),PREFIX+'27_panel',images)
            color_tile(canvas,(5,65,68,132),PREFIX+'27_cavity',images,scale=.45)
            color_tile(canvas,(5,65,68,132),PREFIX+'27_grillemetal',images,True)
            color_tile(canvas,(5,132,69,193),PREFIX+'27_panel_edge',images)
            color_tile(canvas,(4,65,69,233),PREFIX+'27_back',images)
    return canvases


def make26(images,canvas):
    n='shisan_rpd5_26';m=Mesh()
    # Two source-visible upper casings and the offset mid-height junction casing.
    prism_poly(m,n,[(40,110),(50,110),(55,116),(55,129),(50,133),(28,137),(24,131),(24,121)],.060,.060,PREFIX+'26_top_left',(22,108,57,139),PREFIX+'26_side',PREFIX+'26_back')
    prism_poly(m,n,[(39,112),(52,109),(57,122),(45,132)],.060,.060,PREFIX+'26_top_right',(38,107,58,137),PREFIX+'26_side',PREFIX+'26_back')
    prism_poly(m,n,[(31,162),(48,157),(61,166),(45,181)],.060,.060,PREFIX+'26_junction',(30,155,62,186),PREFIX+'26_side',PREFIX+'26_back')
    pipe=PREFIX+'26_pipe';fitting=PREFIX+'26_fitting'
    # Bent, finite plumbing follows the five distinct hanging runs and the source-visible left return.
    tube(m,n,[(28,132),(22,138),(15,142),(8,145)],.013,pipe,.055)
    tube(m,n,[(28,132),(22,138),(15,142),(8,145),(8,151),(10,156),(14,160),(14,216)],.013,pipe,.046)
    tube(m,n,[(34,160),(25,160),(19,165),(16,172),(16,216)],.012,pipe,.044)
    tube(m,n,[(39,161),(31,166),(26,174),(22,181),(22,216)],.012,pipe,.043)
    tube(m,n,[(35,131),(32,145),(26,154),(22,164),(22,216)],.013,pipe,.049)
    tube(m,n,[(42,130),(43,143),(42,152),(37,160),(30,166),(30,180),(35,185),(35,193)],.012,pipe,.052)
    tube(m,n,[(52,128),(57,140),(61,151),(62,160),(60,168),(60,195)],.013,pipe,.050)
    tube(m,n,[(41,164),(35,171),(33,179),(36,184),(36,198)],.011,pipe,.050)
    tube(m,n,[(48,166),(43,171),(41,178),(41,187),(45,191),(45,203)],.010,pipe,.047)
    tube(m,n,[(40,175),(35,181),(29,185),(27,191),(32,195),(32,202)],.010,pipe,.047)
    # Rounded pale end caps overlap their own finite pipe endpoints.
    for p in ((14,216),(16,216),(22,216),(35,193),(60,195),(36,198),(45,203),(32,202)):
        x,y,z=screen_point(n,p,.045);m.ellipsoid(x,y,z,.012,.012,.012,fitting,7,3)
    return m


def make27(images,canvas):
    n='shisan_rpd5_27';m=Mesh();back=PREFIX+'27_back';edge=PREFIX+'27_panel_edge'
    center=[(7,132),(66,159),(66,191),(7,164)]
    prism_poly(m,n,center,.055,.055,PREFIX+'27_panel',(5,131,69,194),edge,back)
    top=[(7,66),(63,95),(63,130),(7,100)]
    grille(m,n,top,[72+i*2.5 for i in range(11)],images,canvas,PREFIX+'27')
    bottom_left=[(5,184),(34,199),(34,217),(5,203)]
    bottom_right=[(36,198),(67,214),(67,232),(36,216)]
    grille(m,n,bottom_left,[187+i*2.35 for i in range(6)],images,canvas,PREFIX+'27lowerl')
    grille(m,n,bottom_right,[201+i*2.35 for i in range(6)],images,canvas,PREFIX+'27lowerr')
    return m


def make(owner,name,props,values,image,images,source_art=None):
    if owner!='RaccoonCityB42' or name not in NAMES:return None
    if source_art is None:raise ValueError('Both original Device7 sprites are required as source_art')
    if PREFIX+'26_top_left' not in images:
        canvases=prepare(images,source_art)
    else:
        canvases={n:full_canvas(*source_art[n]) for n in sorted(NAMES)}
    mesh=make26(images,canvases[name]) if name.endswith('_26') else make27(images,canvases[name])
    return mesh,'Finite source-shaped boiler-room wall fixture with actual pipe runs, housings, weathered panels, recessed cavity and separated grille slats; wall attachment retained from source metadata.'
