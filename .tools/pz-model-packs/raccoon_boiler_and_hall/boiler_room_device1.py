"""Finite three-cell boiler assembly with four open steel tank cages."""

import math
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"
from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "boiler_room_device1_"
NAMES = {f"shisan_rpd5_{i}" for i in range(3)}
CELLS = ((0, 0), (1, 0), (2, 0))
K = 78.383666


def from_screen(points, depth=.09):
    return [
        ((px-128)/64 + depth, depth,
         (224 + 32*((px-128)/64 + 2*depth) - py)/K)
        for px,py in points
    ]


def source_colors(source_art):
    pixels = []
    for values, image in source_art.values():
        pixels.extend(
            rgb for rgb in image.convert("RGBA").getdata() if rgb[3] > 80
        )
    groups = {"steel": [], "yellow": [], "pipe": [], "dark": [], "blue": []}
    for r, g, b, _ in pixels:
        if r > 155 and g > 95 and b < 100 and r - b > 75:
            groups["yellow"].append((r, g, b))
        if max(r, g, b) - min(r, g, b) < 46 and 55 < r < 205:
            groups["steel"].append((r, g, b))
        if 120 < r < 208 and abs(r - g) < 26 and abs(g - b) < 24:
            groups["pipe"].append((r, g, b))
        if r + g + b < 240:
            groups["dark"].append((r, g, b))
        if b > r * 1.05 and g > r * 1.05 and b < 205:
            groups["blue"].append((r, g, b))
    defaults = {
        "steel": (151, 139, 120), "yellow": (224, 176, 11),
        "pipe": (157, 147, 135), "dark": (37, 39, 39), "blue": (124, 157, 160),
    }
    textures = {}
    for key, choices in groups.items():
        if choices:
            sample = choices[::max(1, len(choices) // 4096)]
            from PIL import Image
            tile = Image.new("RGBA", (32, 32))
            for i in range(32*32):
                rgb = sample[(i*37 + i//32*13) % len(sample)]
                if key == "pipe":
                    rgb = tuple(min(255, round(channel * 1.12)) for channel in rgb)
                tile.putpixel((i%32, i//32), tuple(rgb)+(255,))
            from PIL import ImageFilter
            textures[key] = tile.filter(ImageFilter.GaussianBlur(2.0))
        else:
            from PIL import Image
            textures[key] = Image.new("RGBA", (32, 32), defaults[key]+(255,))
    return textures


def tube_path(mesh, points, radius, material, sides=10):
    """Closed annular tube along a smooth polyline; endpoints remain open."""
    points = [tuple(p) for p in points]
    if len(points) > 2:
        smooth = [points[0]]
        for i, (p1, p2) in enumerate(zip(points, points[1:])):
            p0 = points[max(0, i-1)]
            p3 = points[min(len(points)-1, i+2)]
            t = .5
            midpoint = tuple(.5*(2*p1[j]+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t*t*t) for j in range(3))
            smooth.extend((midpoint, p2))
        points = smooth
    rows = []
    previous = None
    for i, point in enumerate(points):
        p = tuple(point)
        tangent = tuple(points[min(i + 1, len(points) - 1)][j] - points[max(i - 1, 0)][j] for j in range(3))
        length = math.sqrt(sum(v * v for v in tangent))
        tangent = tuple(v / length for v in tangent)
        ref = (0, 0, 1) if abs(tangent[2]) < .88 else (0, 1, 0)
        u = (tangent[1] * ref[2] - tangent[2] * ref[1], tangent[2] * ref[0] - tangent[0] * ref[2], tangent[0] * ref[1] - tangent[1] * ref[0])
        ul = math.sqrt(sum(v * v for v in u))
        u = tuple(v / ul for v in u)
        v = (tangent[1] * u[2] - tangent[2] * u[1], tangent[2] * u[0] - tangent[0] * u[2], tangent[0] * u[1] - tangent[1] * u[0])
        if previous:
            if sum(previous[j] * u[j] for j in range(3)) < 0:
                u = tuple(-x for x in u)
                v = tuple(-x for x in v)
        previous = u
        rows.append([tuple(p[j] + radius * (u[j] * math.cos(a * math.tau / sides) + v[j] * math.sin(a * math.tau / sides)) for j in range(3)) for a in range(sides)])
    inner_rows = []
    for row, center in zip(rows, points):
        inner_rows.append([
            tuple(center[j] + (p[j]-center[j])*(max(radius*.62,radius-.014))/radius for j in range(3))
            for p in row
        ])
    for ri, (row, next_row) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            u0, u1 = ri/(len(rows)-1), (ri+1)/(len(rows)-1)
            mesh.face([row[i], row[j], next_row[j], next_row[i]], material,
                      [(u0,i/sides),(u0,(i+1)/sides),(u1,(i+1)/sides),(u1,i/sides)])
    for ri, (row, next_row) in enumerate(zip(inner_rows, inner_rows[1:])):
        for i in range(sides):
            j=(i+1)%sides
            u0, u1 = ri/(len(rows)-1), (ri+1)/(len(rows)-1)
            mesh.face([row[j],row[i],next_row[i],next_row[j]],material,
                      [(u0,(i+1)/sides),(u0,i/sides),(u1,i/sides),(u1,(i+1)/sides)])
    for index, reverse in ((0, True), (-1, False)):
        end, inner = rows[index], inner_rows[index]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([end[j], end[i], inner[i], inner[j]] if reverse else [end[i], end[j], inner[j], inner[i]], material)


def bar(mesh, a, b, radius, material, sides=6):
    mesh.segment(a, b, radius, material, sides)


def cage(mesh, cx, cy, steel):
    half, high = .235, .88
    x0, x1, y0, y1 = cx-half, cx+half, cy-half, cy+half
    for x in (x0, x1):
        for y in (y0, y1):
            mesh.box(x-.013,x+.013,y-.014,y+.014,0,high+.004,steel)
    for z in (.016, .30, .60, high):
        for y in (y0, y1):
            mesh.box(x0-.005,x1+.005,y-.011,y+.011,z-.013,z+.015,steel)
        for x in (x0, x1):
            mesh.box(x-.011,x+.011,y0-.005,y1+.005,z-.012,z+.014,steel)
    for x in (x0,x1):
        for y in (cy-.095,cy+.095):
            mesh.box(x-.018,x+.017,y-.017,y+.016,0,.113,steel)
    for y in (cy-.095, cy+.095):
        mesh.box(x0+.005,x1-.005,y-.011,y+.012,.087,.114,steel)
    for x in (x0, x1):
        mesh.box(x-.011,x+.011,cy-.110,cy+.113,.087,.113,steel)


def drum(mesh, cx, cy, yellow, steel):
    radius, sides = .169, 12
    profile = [(.102,.978)]
    for z in (.16,.34,.56,.72):
        profile.extend(((z-.013,1.0),(z,1.055),(z+.014,1.0)))
    profile.append((.787,1.012))
    rings = [
        [(cx + radius*r*math.cos(i*math.tau/sides), cy + radius*r*math.sin(i*math.tau/sides), z)
         for i in range(sides)]
        for z,r in profile
    ]
    mesh.face(rings[0][::-1],yellow)
    mesh.face(rings[-1],yellow)
    for level,(lower,upper) in enumerate(zip(rings,rings[1:])):
        metal = steel if level % 3 in (1,2) else yellow
        for i in range(sides):
            j=(i+1)%sides
            mesh.face([lower[i],lower[j],upper[j],upper[i]],metal)

def build_whole(source_art, images):
    materials = {}
    keys = ("steel", "yellow", "pipe", "dark", "blue")
    if not all(PREFIX+key in images for key in keys):
        textures = source_colors(source_art)
        for key in keys:
            images[PREFIX+key] = textures[key]
    for key in keys:
        name = PREFIX + key
        materials[key] = name
    steel, yellow, pipe, dark, blue = (materials[k] for k in ("steel", "yellow", "pipe", "dark", "blue"))
    mesh = Mesh()
    centers = ((.156, .094), (.720, .096), (1.365, .112), (1.990, .132))
    for cx, cy in centers:
        cage(mesh, cx, cy, steel)
        drum(mesh, cx, cy, yellow, steel)

    # Main upper header makes the large source-visible return bend and open mouth.
    header = from_screen([(122,20),(125,35),(136,43),(175,62),(215,83),(255,103),(269,119),(272,136),(270,159),(260,177),(247,185),(247,226)])
    header += [(1.96,.09,.82),(1.80,.09,.66),(1.55,.09,.62),(1.30,.09,.72),(.95,.09,.84),(.68,.09,.89)]
    tube_path(mesh, header, .060, pipe, 8)
    # Coupling collars on the long header, with real annular sections.
    for t in (.25,.51,.73):
        i = round(t*(len(header)-1))
        p = header[i]
        mesh.torus(p[0], p[1], p[2], .060, .009, steel, sides=8, rings=3)
    # Smaller return pipe has a second open mouth and supported vertical drops.
    small = from_screen([(187,77),(190,95),(201,106),(215,113),(228,120),(240,132),(238,147),(224,162),(214,175),(208,204)], .10)
    small.append((1.34,.10,.80))
    tube_path(mesh, small, .043, pipe, 7)
    for i in (3,5):
        p=small[i]
        mesh.torus(p[0],p[1],p[2],.043,.008,steel,sides=8,rings=3)

    # A real lower transverse pipe, its hangers, and source-visible fine rods.
    bar(mesh, (.02,.10,1.50), (2.30,.10,1.50), .023, steel, 8)
    for cx,cy,ztop in ((.05,.09,2.48),(.43,.09,2.42),(.81,.10,2.36),(1.16,.10,2.30),(1.50,.10,2.26),(1.84,.10,2.20)):
        bar(mesh,(cx,cy,ztop), (cx,cy,1.50), .009, dark, 6)
    # Pale hanging members are tied into the transverse support, never floating.
    for x,z0,z1 in ((.06,.87,2.36),(.43,.94,2.07),(.91,.91,1.91),(1.32,.90,1.72)):
        bar(mesh,(x,.13,z0),(x,.13,z1),.012,blue,8)
        bar(mesh,(x-.025,.13,z0),(x+.025,.13,z0),.018,steel,6)
    # Plate is bracketed to the lower cross-support and has finite thickness.
    mesh.box(.60,.84,.13,.17,.99,1.42,blue)
    bar(mesh,(.62,.10,1.48),(.62,.13,1.03),.012,steel)
    bar(mesh,(.82,.10,1.41),(.82,.13,1.03),.012,steel)
    # Cable loops and small hanging control at the left, grounded at header/support.
    cable = [(.04,.02,1.72),(-.04,.02,1.74),(-.08,.02,1.83),(-.04,.02,1.91),(.06,.02,1.94),(.16,.02,1.88),(.17,.02,1.77),(.10,.02,1.72),(.04,.02,1.76)]
    tube_path(mesh,cable,.009,dark,6)
    bar(mesh,(.057,.025,1.934),(.057,.089,1.934),.011,steel,6)
    bar(mesh,(.028,.026,1.444),(.028,.101,1.505),.013,steel,6)
    mesh.box(-.015,.075,-.005,.055,1.36,1.48,steel)
    bar(mesh,(.03,.02,1.364),(.03,.02,1.26),.006,dark,6)
    # Two isolated copper-colored stubs retain only the observed exterior ends.
    bar(mesh,(-.48,-.141,.78),(-.079,-.141,.65),.025,pipe,8)
    bar(mesh,(2.225,-.103,.66),(2.55,-.103,.50),.025,pipe,8)
    return mesh


def flat_triangles(mesh):
    result = Mesh()
    for points, material, uv in mesh.faces:
        for i in range(1, len(points)-1):
            tri = [points[0], points[i], points[i+1]]
            a = [tri[1][j]-tri[0][j] for j in range(3)]
            b = [tri[2][j]-tri[0][j] for j in range(3)]
            n = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
            length = math.sqrt(sum(v*v for v in n))
            if length < 1e-10:
                continue
            normal = tuple(v/length for v in n)
            result.face(tri, material, [uv[0],uv[i],uv[i+1]], [normal]*3)
    adjacent = {}
    for i, (points, material, _) in enumerate(result.faces):
        normal = result.face_normals[i][0]
        for point in points:
            value = adjacent.setdefault((material, point), [0.0, 0.0, 0.0])
            for j in range(3):
                value[j] += normal[j]
    for i, (points, material, _) in enumerate(result.faces):
        normal = result.face_normals[i][0]
        smoothed = []
        for point in points:
            value = adjacent[(material, point)]
            length = math.sqrt(sum(v*v for v in value))
            candidate = tuple(v/length for v in value)
            smoothed.append(candidate if sum(candidate[j]*normal[j] for j in range(3)) > .28 else normal)
        result.face_normals[i] = smoothed
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Original source artwork required to recover boiler finishes")
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props, _GridCells=CELLS)
    whole = build_whole(source_art, images)
    local = whole.transformed(dx=-gx, dy=-gy)
    section = flat_triangles(partition(local, p))
    return section, "Three-cell boiler assembly: four supported yellow drums in open steel cages, two hollow return pipes with open mouths, cross-support, rods, cable and plate"
