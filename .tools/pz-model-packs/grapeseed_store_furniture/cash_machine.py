"""Dodgey Custom ATM casing and recessed control panel, fitted to both original sprites."""

import numpy as np
from PIL import Image, ImageDraw

from grapeseed_garden_shop.pale_planter import filled_field, finish
from model_geometry import Mesh
from source_fit import project, source_canvas


def make(name, values, image, textures):
    mesh = Mesh()
    east = name.endswith("_40")
    canvas = source_canvas(values,image)
    x0,x1 = -.44,.29
    front,back = .084,-.452

    def world(p):
        x,y,z = p
        return (y-.0234375,x+.0234375,z) if east else p

    def quad(points, role, samples=None):
        points = [world(p) for p in points]
        samples = [world(p) for p in samples] if samples is not None else points
        uv = [(np.clip((u-left)/width,.002,.998),np.clip((v-top)/height,.002,.998))
              for u,v in map(project,samples)]
        mesh.face(points if east else points[::-1],name+role,uv if east else uv[::-1])

    profile = [(front,0),(front,1.14),(-.276,1.88),(back,1.59),(back,0)]
    side = [(x1,y,z) for y,z in profile]
    # Restrict unseen casing faces to native side enamel to keep front lettering on the front.
    left,top,width,height = 0,0,canvas.shape[1],canvas.shape[0]
    solid = canvas[:,:,3]>184
    textures[name+"face"] = finish(filled_field(canvas,solid))
    side_mask = Image.new("1",(width,height))
    ImageDraw.Draw(side_mask).polygon([project(world(p)) for p in side], fill=1)
    r,g,b = canvas[:,:,:3].transpose(2,0,1)
    side_mask = np.array(side_mask)&solid&(b-g<=13)&(g-r<=19)
    textures[name+"case"] = finish(filled_field(canvas,side_mask))
    for x in (x0,x1):
        # A triangle fan from the rear bottom spans the convex side profile.
        for j in (0,1,2):
            pts = [(x,*profile[k]) for k in (4,j,j+1)]
            src = [(x1,y,z) for _,y,z in pts]
            if x==x1:
                pts.reverse()
                src.reverse()
            quad(pts,"case",src)
    for j in (0,2,3,4):
        y,z = profile[j]
        v,h = profile[(j+1)%5]
        pts = [(x0,y,z),(x1,y,z),(x1,v,h),(x0,v,h)]
        if j==0:
            quad(pts,"face")
        elif j in (2,4):
            low,high = (.45,.84) if j==2 else (.07,.32)
            src = [(x1,-.32,low),(x1,-.12,low),(x1,-.12,high),(x1,-.32,high)]
            quad(pts,"case",src)
        else:
            src = [(x1,-.36+(x-x0)/(x1-x0)*.19,zz) for x,_,zz in pts]
            quad(pts,"case",src)
    def panel(u,t,inset=0):
        return (x0+(x1-x0)*u,front-.36*t-inset,1.14+.74*t)
    def strip(u0,u1,t0,t1,depth=0):
        return [panel(u0,t0,depth),panel(u1,t0,depth),panel(u1,t1,depth),panel(u0,t1,depth)]
    outer = strip(0,1,0,1)
    rim = strip(.12,.88,.17,.79)
    bed = strip(.12,.88,.17,.79,.028)
    for j in range(4):
        k=(j+1)%4
        quad([outer[j],outer[k],rim[k],rim[j]],"face")
        quad([rim[j],rim[k],bed[k],bed[j]],"face")
    quad(bed,"face",rim)
    return mesh,"Steel ATM with recessed terminal, native lettering, worn access shutter and side seam"
