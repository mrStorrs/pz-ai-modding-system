"""The framed and nailed garden boxes shared by six Grapeseed plants."""

import numpy as np
from model_geometry import Mesh
from source_fit import K, source_canvas
from .pale_planter import filled_field, finish, square

OFFSETS = {24: 0, 25: -1, 26: -1, 27: 1, 28: 0, 29: 2}
HEIGHT = .563
SOIL = .484


def center(idx):
    side = (62 + OFFSETS[idx] - 64) / 128
    depth = (223.4 - 224) / 64
    return depth + side, depth - side


def bare_box(art):
    samples = []
    for idx, shift in OFFSETS.items():
        canvas = source_canvas(*art[f"location_garden_goods_01_{idx}"])
        samples.append(np.roll(canvas, -shift, axis=1))
    samples = np.array(samples)
    # Recover occluded boards from the variants that expose the same pixels.
    votes = np.zeros(samples.shape[:3], dtype=np.uint8)
    for i, sample in enumerate(samples):
        votes[i] = (np.max(np.abs(samples - sample), axis=3) <= 3).sum(axis=0)
    y, x = np.indices(votes.shape[1:])
    best = votes.argmax(axis=0)
    box = samples[best, y, x]
    r, g, b, a = box.transpose(2, 0, 1)
    timber = (a > 145) & (r > g * 1.13) & (g > b * 1.06) & (y >= 148)
    wood = filled_field(box, timber)
    dirt = timber & (abs(x - 62) / 47 + abs(y - 182) / 23 < .88)
    return wood, filled_field(box, dirt & (votes.max(axis=0) >= 2))


def shell(idx, art, materials):
    cx, cy = center(idx)
    corners = np.array(square(cx, cy, .414, .448, 0))
    mesh = Mesh()
    wood, earth = bare_box(art)
    prefix = "dark_planter_"
    # UVs are registered to the original world box. Rotate hidden sides onto
    # their opposite exposed face so all four retain rail grain and nailheads.
    for key, field in (("boards", wood), ("earth", earth)):
        materials[prefix + key] = finish(field[143:253, 4:121])

    def panel(points, side, key="boards"):
        uv = []
        for x, y, z in points:
            if side in (0, 3):
                x, y = 2*cx - x, 2*cy - y
            u = 64 + 64*(x-y) - OFFSETS[idx]
            v = 224 + 32*(x+y) - K*z
            uv.append((np.clip((u-4)/117, .001, .999), np.clip((v-143)/110, .001, .999)))
        mesh.face(points, prefix + key, uv)

    inner = np.array(square(cx, cy, .361, .395, HEIGHT))
    bed = np.array(square(cx, cy, .361, .395, SOIL))
    for i, start in enumerate(corners):
        j = (i+1) % 4
        edge = corners[j] - start
        inward = np.array((-edge[1], edge[0], 0)) / np.linalg.norm(edge)

        def at(t, z, recess=0):
            return start + t*edge + recess*inward + (0, 0, z)

        def wall(left, right, low, high, recess=0):
            panel((at(left,low,recess), at(right,low,recess),
                   at(right,high,recess), at(left,high,recess)), i)

        # The side artwork exposes an inset field of vertical slats between
        # horizontal rails. Use its actual relief on both hidden sides as well.
        left, right, low, high, recess = .135, .87, .117, .412, .022
        boundary = ((left,low),(right,low),(right,high),(left,high))
        frame = ((0,0),(1,0),(1,HEIGHT),(0,HEIGHT))
        for k, ((t,z),(s,h)) in enumerate(zip(boundary, boundary[1:] + boundary[:1])):
            panel((at(*frame[k]),at(*frame[(k+1)%4]),at(s,h),at(t,z)), i)
            panel((at(t,z),at(s,h),at(s,h,recess),at(t,z,recess)), i)
        wall(left, right, low, high, recess)
        panel((at(0,HEIGHT), at(1,HEIGHT), inner[j], inner[i]), i)
        panel((inner[i],inner[j],bed[j],bed[i]), i)
    panel(corners[::-1], 1)
    panel(bed, 1, "earth")
    return mesh


def drying_plant(canvas, materials):
    from .planter_foliage import point
    from .nursery_plants import closed_faces

    mesh = Mesh()
    # Source 29 exposes a low crown, two tall ochre shoots and a curled lower
    # blade. Register their stem junctions before sweeping the individual leaves.
    nodes = ((64,190,.059),(61,182,.006),(54,176,-.024),(44,163,-.084),
             (62,168,-.13),(62,157,-.18),(70,174,-.045),(74,168,-.059),
             (72,184,.091),(83,188,.17),(49,187,.112))
    joints = [point(*node) for node in nodes]
    joints[0][2] = SOIL-.021
    for a,b in ((0,1),(1,2),(2,3),(1,4),(4,5),(0,6),(6,7),(0,8),(8,9),(0,10)):
        axis=joints[b]-joints[a]
        extension=.009*axis/np.linalg.norm(axis)
        mesh.segment(joints[a]-extension,joints[b]+extension,.014 if a in (0,1) else .009,"stem",3)
    # Index, shoulder, half-width and tip are measured on the original crop.
    leaves=((3,(35,157,-.12),2.5,(26,158,-.17)),
            (3,(37,162,-.045),2.2,(31,168,.018)),
            (3,(46,155,-.13),1.8,(52,154,-.18)),
            (2,(46,174,.008),1.5,(38,175,.064)),
            (5,(67,153,-.224),2.1,(73,153,-.26)),
            (4,(67,167,-.075),2.0,(72,171,-.037)),
            (7,(79,164,-.091),2.1,(85,164,-.14)),
            (8,(74,178,.052),1.3,(82,176,-.005)),
            (9,(90,187,.208),1.3,(96,185,.22)),
            (9,(87,184,.13),.8,(90,179,.086)),
            (0,(65,191,.18),2.7,(63,198,.255)),
            (10,(44,184,.162),2.0,(35,183,.18)))
    for j,(node,shoulder,width,tip) in enumerate(leaves):
        root = joints[node]
        u,v,d = shoulder
        direction = np.array(tip[:2])-nodes[node][:2]
        side = np.array((-direction[1],direction[0]))*width/np.linalg.norm(direction)
        bank = .019*np.cos(j*2.1)
        ring = (point(u+side[0],v+side[1],d+bank),point(u,v,d+.020),
                point(u-side[0],v-side[1],d-bank),point(u,v,d-.010))
        end = point(*tip)
        faces = []
        for a,b in zip(ring,ring[1:]+ring[:1]):
            faces.extend(((root,b,a),(a,b,end)))
        closed_faces(mesh,faces,"leaf")
    r,g,b,a=canvas.transpose(2,0,1)
    y,x=np.indices(r.shape)
    pigment=(a>120)&(g>r*.8)&(g>b*1.22)&(y>=149)&(y<=201)&(x>=23)&(x<=99)
    for label,mask in (("stem",pigment&(r<115)),("leaf",pigment)):
        key="dark_planter_dry_"+label
        materials[key]=finish(filled_field(canvas,mask)[149:201,23:99])
        for j,(points,kind,_) in enumerate(mesh.faces):
            if kind==label:
                uv=[(np.clip((64+64*(x-y)-23)/76,.001,.999),
                     np.clip((224+32*(x+y)-K*z-149)/52,.001,.999)) for x,y,z in points]
                mesh.faces[j]=points,key,uv
    return mesh


def make(name, values, image, art, materials):
    from . import dark_foliage

    idx=int(name.rsplit("_",1)[1])
    canvas=source_canvas(values,image)
    mesh=shell(idx,art,materials)
    crown=drying_plant(canvas,materials) if idx==29 else dark_foliage.make(idx,canvas,materials)
    mesh.add(crown)
    plant={24:"low blue-green herb",25:"tall paired leaves on brown stems",
           26:"rounded light-green herb",27:"pink flower spikes",28:"broad spreading green leaves",
           29:"sparse ochre plant with curled lower leaves"}
    return mesh, f"Nailed timber planter with recessed vertical slats, dark soil and {plant[idx]}"
