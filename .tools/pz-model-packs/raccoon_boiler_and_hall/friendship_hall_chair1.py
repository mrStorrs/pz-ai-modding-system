"""Build the low wooden armchair in Friendship Hall."""
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd5_46"
OWNER = "RaccoonCityB42"
SLUG = "friendship_hall_chair1"


def _mat(images, name, color):
    key = SLUG + "_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _slab(mesh, hx, hy, z0, z1, b, material):
    outline = [(-hx+b,-hy),(hx-b,-hy),(hx,-hy+b),(hx,hy-b),(hx-b,hy),(-hx+b,hy),(-hx,hy-b),(-hx,-hy+b)]
    low = [(x,y,z0) for x,y in outline]; high = [(x,y,z1) for x,y in outline]
    mesh.face(low[::-1], material); mesh.face(high, material)
    for i in range(len(outline)):
        j=(i+1)%len(outline); mesh.face([low[i],low[j],high[j],high[i]],material)


def _back_panel(mesh, y0, y1, material):
    # A shallow arched crest follows the molded top visible in the source.
    profile=[(-.205,.405),(.205,.405),(.205,.735),(.168,.768),(.075,.780),(-.030,.781),(-.132,.757),(-.205,.710)]
    a=[(x,y0,z) for x,z in profile]; b=[(x,y1,z) for x,z in profile]
    mesh.face(a,material); mesh.face(b[::-1],material)
    for i in range(len(profile)):
        j=(i+1)%len(profile); mesh.face([a[j],a[i],b[i],b[j]],material)


def _project(p, values):
    _,_,_,_,_,_,w,h=values; scale=1 if (w,h)==(64,128) else 2
    x,y,z=p
    px=32*scale*(x-y)+w/2
    py=h-16*scale+16*scale*(x+y)-39.191833*scale*z
    return (px-.5)/(w-1),(py-.5)/(h-1)


def _normal(points):
    a=[points[1][i]-points[0][i] for i in range(3)]; b=[points[2][i]-points[0][i] for i in range(3)]
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def make(owner,name,props,values,image,images,source_art=None):
    if owner != OWNER or name != NAME: return None
    if props.get("CustomName")!="Chair1" or props.get("GroupName")!="Friendship hall" or props.get("BedType")!="badBed":
        raise ValueError("Unexpected Friendship Hall Chair1 metadata")
    wood=_mat(images,"wood",(87,48,31)); edge=_mat(images,"edge",(66,37,27)); slat=_mat(images,"slat",(129,84,43))
    cushion=_mat(images,"cushion",(165,112,36)); cushion_side=_mat(images,"cushion_side",(112,68,28))
    sourcekey=SLUG+"_source"
    if sourcekey not in images:
        canvas=Image.new("RGBA",(values[-2],values[-1]),(87,48,31,255)); canvas.alpha_composite(image,(values[4],values[5])); images[sourcekey]=canvas
    m=Mesh()
    # Four tapered-looking posts, rails and a broad solid back panel.
    for x in (-.245,.245):
        for y in (-.235,.235):
            m.box(x-.026,x+.026,y-.026,y+.026,0,.435,wood)
    _back_panel(m,.198,.258,wood)
    # Three inset vertical details on the inner face of the back.
    for x in (-.145,-.045,.065):
        m.box(x-.014,x+.014,.184,.202,.500,.715,slat)
    # Seat rails and a single warm upholstered cushion with soft beveled corners.
    m.box(-.235,.235,-.219,-.150,.355,.425,edge)
    m.box(-.235,.235,.145,.222,.355,.425,edge)
    m.box(-.232,-.190,-.153,.149,.354,.428,edge)
    m.box(.190,.232,-.153,.149,.354,.428,edge)
    _slab(m,.206,.175,.420,.485,.032,cushion)
    # Arm supports connect the arms to the seat and rear uprights.
    for x in (-.230,.230):
        m.box(x-.021,x+.021,-.165,.182,.425,.575,wood)
        arm=Mesh(); _slab(arm,.047,.224,.555,.598,.025,wood)
        m.add(arm.transformed(dx=x))
    # Rear cross rail braces the back at seat height.
    m.box(-.222,.222,.175,.222,.465,.515,edge)
    transformed=[]
    for points, material, _ in m.faces:
        points=[(x*.82-.036,y*.82+.198,z*.91) for x,y,z in points]
        transformed.append((points,material,[]))
    m.faces=transformed
    # Project source color/detail only onto outward planes seen in this source view.
    view=(.58,.58,0.0); faces=[]
    for points,material,_ in m.faces:
        n=_normal(points); uv=[_project(p,values) for p in points]
        visible=n[0]*view[0]+n[1]*view[1]>1e-8 or n[2]>1e-8
        inbounds=all(-1e-8<=u<=1+1e-8 and -1e-8<=v<=1+1e-8 for u,v in uv)
        if visible and inbounds and material not in {cushion_side,edge}:
            faces.append((points,sourcekey,uv))
        else: faces.append((points,material,[(.5,.5)]*len(points)))
    m.faces=faces
    return m,"Low wooden armchair with arched solid back, three narrow back insets, padded golden seat, two connected arms and four floor-contact legs"
