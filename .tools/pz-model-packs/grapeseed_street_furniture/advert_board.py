"""Hinged Grapeseed street boards with the original four printed designs."""

import numpy as np

from model_geometry import Mesh
from source_fit import K
from grapeseed_garden_shop.pale_planter import filled_field, finish


def make(name, values, image, images):
    index = int(name.rsplit("_", 1)[1])
    mirrored = index in (49, 51)
    width, depth = 40 / 64, 38 / 64
    height = 77 / K
    # Reflected sprites retain the handedness of their printed text.
    def crop_x(x):
        return 84 - x if mirrored else x

    origin_u = values[4] + crop_x(4)
    lateral = (origin_u - 64) / 64
    diagonal = (values[5] + 89 - 224) / 32
    origin_x, origin_y = (diagonal+lateral)/2, (diagonal-lateral)/2

    def point(t, h, offset, rear):
        x = width*t
        y = -depth*(1-h*.94/2) if rear else -depth*h*.94/2
        y += -offset if rear else offset
        if mirrored:
            x,y = y,x
        return origin_x+x, origin_y+y, height*h

    def sample(u,v):
        x = np.clip(np.rint(crop_x(u)).astype(int),0,image.width-1)
        y = np.clip(np.rint(v).astype(int),0,image.height-1)
        return pixels[y,x,:3]

    pixels = np.asarray(image)
    wood, panel, backing = (name+suffix for suffix in ("_wood","_print","_back"))
    yy,xx = np.indices((64,5))
    h = yy/63
    red, green, blue, alpha = pixels.astype(int).transpose(2,0,1)
    timber = (alpha>225) & (red>green) & (green>=blue) & (red<80) & (red-blue<28)
    rail = filled_field(pixels, timber)
    u = np.rint(crop_x(4.0+17.8*h+xx*.21)).astype(int)
    v = np.rint(86-82*h+xx*.10).astype(int)
    images[wood] = finish(rail[v,u])
    yy,xx = np.indices((70,48))
    t,h = xx/47,1-yy/69
    images[panel] = finish(sample(8+34*t+16*h,79+17*t-70*h))
    yy,xx = np.indices((24,20))
    paper = (alpha>225) & (red>115) & (np.abs(red-green)<5) & (np.abs(green-blue)<5)
    inner = filled_field(pixels, paper)
    u = np.rint(crop_x(65+xx*.1+yy*.10)).astype(int)
    v = np.rint(59+yy*.18).astype(int)
    images[backing] = finish(inner[v,u])

    mesh = Mesh()
    def slab(t0,t1,h0,h1,outer,inner,front_material,rear):
        corners = ((t0,h0),(t1,h0),(t1,h1),(t0,h1))
        outer_ring = [point(t,h,outer,rear) for t,h in corners]
        inner_ring = [point(t,h,inner,rear) for t,h in corners]
        uv = [(0,1),(1,1),(1,0),(0,0)]
        if mirrored ^ rear:
            outer_ring.reverse()
            inner_ring.reverse()
        print_uv = [(1-u if rear else u,v) for u,v in uv]
        if mirrored ^ rear:
            print_uv.reverse()
        mesh.face(outer_ring[::-1],front_material,print_uv[::-1])
        mesh.face(inner_ring,backing if front_material==panel else wood)
        for i in range(4):
            j=(i+1)%4
            mesh.face([outer_ring[i],outer_ring[j],inner_ring[j],inner_ring[i]],wood,uv)

    ridge_inner = -depth*(1-.94)/2
    for rear in (False,True):
        for a,b in ((0,.067),(.933,1)):
            slab(a,b,0,1,.022,ridge_inner,wood,rear)
        slab(.067,.933,.072,.14,.022,ridge_inner,wood,rear)
        slab(.067,.933,.943,1,.022,ridge_inner,wood,rear)
        slab(.067,.933,.14,.943,.017,-.018,panel,rear)
    return mesh, "Folding timber street advert with scuffed rails, recessed printed panels and pale inner backing"
