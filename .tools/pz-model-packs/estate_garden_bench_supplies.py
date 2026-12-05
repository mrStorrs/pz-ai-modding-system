"""Pegboard tools, hand tools, mixing bowl and boxed supplies for the TT-BW bench."""

from math import cos, sin
from estate_planted_pairs.planted import leaf, vessel
from PIL import Image
from model_geometry import Mesh
from nearest_pixels import nearest_pixels


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {f"robin_garden01_{i}" for i in (1,3,5,7)}:
        return None
    south = name.endswith(("_5","_7"))
    mesh = Mesh()
    ox, oy = values[4:6]
    art = name+"_source"
    seeds = [(x,y) for y in range(image.height) for x in range(image.width) if image.getpixel((x,y))[3]==255]
    expanded = image.copy()
    expanded.putdata([image.getpixel(p) for p in nearest_pixels(seeds,*image.size)])
    images[art] = expanded
    def point(u,v,z):
        diag=(v-224+78.383666*z)/32
        diff=(u-64)/64
        return (diag+diff)/2,(diag-diff)/2,z
    def material(label,rgb):
        key=name+"_"+label
        images[key]=Image.new("RGBA",(2,2),(*rgb,255))
        return key
    wood=material("wood",(175,144,104)); steel=material("steel",(159,161,158))
    package=material("paper",(190,170,133))
    def box(u,v,z,width,depth,h,mat):
        x,y,_=point(u,v,z)
        start=len(mesh.faces)
        mesh.box(x-depth/2,x+depth/2,y-width/2,y+width/2,z,z+h,mat)
        for k in (1,3,5):
            pts,_,_=mesh.faces[start+k]
            uv=[]
            for a,b,c in pts:
                sx=64+64*(a-b)
                if south:sx=126-sx
                uv.append((max(0,min(1,(sx-ox-.5)/(image.width-1))),
                           max(0,min(1,(224+32*(a+b)-78.383666*c-oy-.5)/(image.height-1)))))
            mesh.faces[start+k]=(pts,art,uv)
        if mat == package:
            # Wrap the printed sides onto the hidden faces, retaining the folded paper bottom.
            for source_face, reverse_face in ((3,2),(5,4)):
                source_pts, _, source_uv = mesh.faces[start+source_face]
                dest_pts, _, _ = mesh.faces[start+reverse_face]
                axis = 0 if source_face == 3 else 1
                uv_by_position = {(pt[axis],pt[2]): uv for pt,uv in zip(source_pts,source_uv)}
                mesh.faces[start+reverse_face] = dest_pts,art,[uv_by_position[pt[axis],pt[2]] for pt in dest_pts]
    if name.endswith(("_1", "_7")):
        def swatch(label,u,v):
            sx=(126-u if south else u)-ox
            sy=v-oy
            key=name+"_"+label
            images[key]=expanded.crop((sx-1,sy-1,sx+2,sy+2))
            return key
        ledge=1.188
        green=swatch("olive_enamel",30,126)
        x,y,z=point(30,132,ledge)
        can = Mesh()
        interior = swatch("can_interior",24,117)
        vessel(can,x,y,.105,.182,"taper",green,interior,interior,green)
        mesh.add(can.transformed(dz=z))
        for side in (-1,1):
            # The can's upper handle arches over its open filling aperture.
            a=(x,y+side*.084,z+.17)
            b=(x,y+side*.047,z+.29)
            mesh.segment(a,b,.012,green,5)
            mesh.segment(b,(x,y,z+.30),.012,green,5)
        mesh.segment((x,y-.07,z+.065),(x,y-.23,z+.205),.025,green,7)
        for i,(u,v) in enumerate(((45,121),(53,117),(60,113),(67,118),(72,112))):
            x,y,z=point(u,v,ledge)
            bottle=swatch("bottle_"+str(i),u,v-4)
            mesh.frustum(x,y,z,.045,.057,.075,bottle,8)
            mesh.frustum(x,y,z+.075,.057,.021,.088,bottle,8)
            mesh.frustum(x,y,z+.163,.018,.018,.042,steel,6)
            mesh.box(x-.046,x+.029,y-.018,y+.018,z+.201,z+.230,swatch("trigger_"+str(i),u,v-19))
        for i,(u,v) in enumerate(((38,175),(55,180))):
            x,y,z=point(u,v,.76)
            pot=swatch("pot_"+str(i),u,v-4)
            mesh.frustum(x,y,z,.080,.105,.125,pot,10)
            soil=swatch("loam_"+str(i),u,v-16)
            mesh.frustum(x,y,z+.124,.100,.100,.006,soil,10)
            leaves=[swatch(f"plant_{i}_{k}",u-4+3*k,v-22-k%2*3) for k in range(3)]
            for k in range(11):
                a=k*2.39996
                tip=(x+.072*cos(a),y+.072*sin(a),z+.18+.03*(k%4))
                mesh.segment((x,y,z+.128),tip,.005,leaves[k%3],3)
                for j in range(3):
                    theta=a+j*2.094
                    end=(tip[0]+.062*cos(theta),tip[1]+.062*sin(theta),tip[2]+.025)
                    leaf(mesh,tip,end,.025,leaves[(k+j)%3])
        box(79,164,.76,.42,.22,.21,swatch("toolbox",77,162))
        x,y,z=point(79,164,.76)
        for dy in (-.065,.065):
            mesh.segment((x,y+dy,z+.20),(x,y+dy,z+.25),.009,steel,5)
        mesh.segment((x,y-.065,z+.25),(x,y+.065,z+.25),.009,steel,5)
        for u,v in ((58,219),(67,222),(77,217),(86,212),(95,208)):
            box(u,v,.198,.13,.13,.23,package)
    else:
        # Both orientations have the same peg positions and shelf heights.
        for u,v in ((33,159),(42,154),(57,146)):
            x = -.295
            y = x-(u-64)/64
            z = (224+32*(x+y)-v)/78.383666
            mesh.segment((x,y,z+.19),(x,y,z+.36),.018,wood,6)
            if u == 42:
                mesh.segment((x,y,z+.19),(x,y,z+.11),.013,steel,5)
                mesh.box(x-.014,x+.014,y-.046,y+.046,z+.103,z+.123,steel)
                for dy in (-.039,0,.039):
                    mesh.segment((x,y+dy,z+.11),(x+.018,y+dy,z+.022),.007,steel,4)
            else:
                # Closed, shallow dished spade with pointed tip and rounded shoulders.
                rim=[(x,y+dy,z+dz) for dy,dz in ((0,.012),(.052,.069),(.051,.157),(.028,.19),(-.028,.19),(-.051,.157),(-.052,.069))]
                for j,a in enumerate(rim):
                    b=rim[(j+1)%len(rim)]
                    mesh.face([(x+.019,y,z+.109),a,b],steel)
                    mesh.face([(x-.008,y,z+.115),b,a],steel)
        for u,v in ((60,165),(72,169),(78,159)):
            x,y,z=point(u,v,.758)
            mesh.segment((x-.19,y,z+.025),(x+.12,y,z+.025),.016,wood,6)
            box(u+10,v+5,z,.055,.13,.035,steel)
        for u,v,w,d,h in ((39,224,.10,.17,.24),(47,227,.11,.12,.26),
                           (56,222,.13,.12,.28),(64,216,.15,.14,.25),
                           (74,211,.18,.17,.22),(82,206,.17,.15,.20)):
            box(u,v,.198,w,d,h,package)
        x,y,z=point(28,173,.758)
        bowl=material("bowl",(180,187,182));inside=material("interior",(117,148,155))
        ceramic = Mesh()
        vessel(ceramic,x,y,.12,.10,"taper",bowl,inside,inside,bowl)
        mesh.add(ceramic.transformed(dz=z))
        box(43,177,.758,.11,.09,.072,steel)
    if south:
        for i,(pts,mat,uv) in enumerate(mesh.faces):
            mesh.faces[i]=([(b-1/64,a+1/64,c) for a,b,c in reversed(pts)],mat,list(reversed(uv)) if uv else None)
            if i in mesh.face_normals:
                mesh.face_normals[i] = [(ny, nx, nz) for nx, ny, nz in reversed(mesh.face_normals[i])]
    return mesh,"Garden workbench supplies with individual bottles, plants, tools and source-printed packaging"
