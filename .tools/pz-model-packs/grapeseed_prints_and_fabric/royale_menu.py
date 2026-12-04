"""Three-tile Royale menu board with its raised central title and four printed panels."""

import numpy as np

from grapeseed_garden_shop.pale_planter import filled_field, finish
from grapeseed_store_furniture.source import crop_sampled_materials
from mesh_clip import partition
from model_geometry import Mesh


def make(name, group, props, canvas, offset, images, wall_point):
    key = group[0] + "_menu"
    pixels = np.array(canvas, dtype=int)
    opaque = pixels[...,3] >= 160
    field = filled_field(pixels, opaque)
    yy,xx = np.indices((70,170))
    # Both donors are exposed timber along the menu's outer rails.
    u = xx-107
    lower = field[np.rint(162.4-u/2).astype(int),offset+u]
    side_u = -109 + xx%3
    side = field[np.rint(102+yy*.80-side_u/2).astype(int),offset+side_u]
    images[key+"_wood"] = finish(.48*lower + .52*side)
    images[key+"_face"] = finish(field)
    mesh = Mesh()
    bounds = [(-110,-70,99,163.5),(-70,17,99,163.5),(17,61,99,163.5),(-70,17,83,99)]
    for left,right,top,bottom in bounds:
        corners = [(left,top),(left,bottom),(right,bottom),(right,top)]
        # The artwork's horizontal axis runs toward decreasing world Y.
        def plane(depth):
            return [wall_point(u,h-u/2,True,depth) for u,h in corners]
        front = plane(-.454)
        back = [(x-.046,y,z) for x,y,z in front]
        face_uv = [((offset+u)/(canvas.width-1),(h-u/2)/(canvas.height-1)) for u,h in corners]
        wood_uv = [((u+110)/171,(h-83)/81) for u,h in corners]
        mesh.face(front[::-1],key+"_face",face_uv[::-1])
        mesh.face(back,key+"_wood",wood_uv)
        for i,j in ((0,1),(1,2),(2,3),(3,0)):
            if top==99 and ((i==0 and left!=-110) or (i==2 and right!=61)):
                continue
            if (top==83 and i==1) or (top==99 and i==3):
                continue
            mesh.face([front[j],back[j],back[i],front[i]],key+"_wood")
    for u0,u1 in ((-110,-70),(17,61)):
        left,right=[wall_point(u,99-u/2,True,-.454) for u in (u0,u1)]
        mesh.face([(left[0]-.046,*left[1:]),(right[0]-.046,*right[1:]),right,left],key+"_wood")
    crop_sampled_materials(mesh, images)
    y = group.index(name)
    cells = tuple((0,i) for i in range(len(group)))
    return partition(mesh.transformed(dy=-y),{**props,"_GridCells":cells}), "Stepped Royale menu with four printed dishes, price strips and a raised timber heading"
