"""Source-fitted raised Estate 39 planters with compact supported foliage."""

from collections import defaultdict
from math import cos, pi, sin, sqrt
from statistics import median

from PIL import Image

from model_geometry import Mesh

K = 78.383666
HEIGHTS = {
    "robin_garden01_32": 1.30,
    "robin_garden01_33": 1.07,
    "robin_garden01_34": 0.96,
    "robin_garden01_35": 0.91,
    "robin_garden01_36": 0.91,
    "robin_garden01_37": 0.91,
    "robin_garden01_38": 1.00,
    "robin_garden01_39": 0.94,
    "robin_garden01_62": 1.00,
    "robin_garden01_63": 1.30,
    "robin_garden02_24": 1.46,
    "robin_garden02_25": 1.49,
    "robin_garden02_26": 1.10,
    "robin_garden02_27": 1.08,
    "robin_garden02_28": 1.10,
}
TIGHT = {"robin_garden01_62", "robin_garden01_63"}
SHRUBS = {
    "robin_garden01_32",
    "robin_garden01_63",
    "robin_garden02_24",
    "robin_garden02_25",
}
SOIL_Z = 0.426
RAIL_HEIGHT = 0.459


def swatch(images, name, label, rgb):
    key = f"estate_planters_{name}_{label}"
    images[key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    return key


def shade(rgb, gain):
    return tuple(min(255, round(c * gain)) for c in rgb)


def source_wood(name, image, values, images):
    candidates = [
        p[:3]
        for y in range(int(image.height * 0.70), image.height)
        for x in range(image.width)
        if (p := image.getpixel((x, y)))[3] >= 160
    ]
    wood = tuple(round(median(p[c] for p in candidates)) for c in range(3))
    color = f"estate_planters_{name}_wood"
    rear = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            gain = 1.11 + 0.063 * sin(x * 1.87 + 0.21 * sin(y / 5))
            rear.putpixel((x, y), (*shade(wood, gain), 255))
    images[color] = rear
    field = Image.new("RGBA", (128, 256), (*wood, 255))
    field.alpha_composite(image, tuple(values[4:6]))
    field.putdata([(*shade(p[:3], 1.21), 255) for p in field.getdata()])
    key = f"estate_planters_{name}_wood_print"
    images[key] = field
    return color, key, swatch(images, name, "recessed_board", shade(wood, 0.69))


def project(point):
    x, y, z = point
    return (
        max(0, min(1, (63.5 + 64 * (x - y)) / 127)),
        max(0, min(1, (223.5 + 32 * (x + y) - K * z) / 255)),
    )


def crate(mesh, extent, wood, picture, shadow, soil, finish_reverse=False):
    a, b = extent, extent - 0.027
    mesh.box(-a, a, -a, a, 0, 0.061, wood)
    mesh.box(-b, b, -b, b, 0.056, 0.088, wood)
    inside = b - 0.040
    # Recessed backing keeps the slat gaps dark on the unpainted sides.
    for low, high in ((-b + 0.011, -b + 0.023), (b - 0.023, b - 0.011)):
        mesh.box(-b + 0.014, b - 0.014, low, high, 0.092, RAIL_HEIGHT - 0.031, shadow)
        mesh.box(low, high, -b + 0.014, b - 0.014, 0.094, RAIL_HEIGHT - 0.033, shadow)
    # The slats are finite and keep the outside lip above the recessed planting surface.
    for side in (-1, 1):
        for i in range(5):
            width = 2 * b / 5
            low = -b + i * width + 0.010
            high = low + width - 0.020
            lo, hi = sorted((side * inside, side * b))
            mesh.box(low, high, lo, hi, 0.083, RAIL_HEIGHT, wood)
            mesh.box(lo, hi, low, high, 0.081, RAIL_HEIGHT - 0.004, wood)
    for low, high in ((0.145, 0.197), (RAIL_HEIGHT - 0.048, RAIL_HEIGHT)):
        mesh.box(-b, b, -b - 0.007, -inside + 0.018, low, high, wood)
        mesh.box(-b, b, inside - 0.018, b + 0.007, low, high, wood)
        mesh.box(
            -b - 0.006,
            -inside + 0.016,
            -b + 0.002,
            b - 0.002,
            low + 0.002,
            high - 0.002,
            wood,
        )
        mesh.box(
            inside - 0.016,
            b + 0.006,
            -b + 0.002,
            b - 0.002,
            low + 0.002,
            high - 0.002,
            wood,
        )
    for i, (points, material, uv) in enumerate(mesh.faces):
        a, b, c = points[:3]
        nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
        ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
        if material == wood and nx + ny > 1e-7:
            mesh.faces[i] = (points, picture, [project(p) for p in points])
        elif finish_reverse and material == wood and nx + ny < -1e-7:
            mesh.faces[i] = (points, picture, [project((-x,-y,z)) for x,y,z in points])
    mesh.box(
        -inside - 0.007,
        inside + 0.007,
        -inside - 0.007,
        inside + 0.007,
        0.076,
        SOIL_Z,
        soil,
    )


def foliage_sites(name, image, values, extent, top):
    bins = defaultdict(list)
    xoff, yoff = values[4:6]
    for y in range(round(image.height * 0.72)):
        for x in range(image.width):
            r, g, b, alpha = image.getpixel((x, y))
            if alpha < 128 or max(r, g, b) < 37:
                continue
            green = g > r * 0.93 and g > b * 1.12
            bright = min(r, g, b) > 118 and max(r, g, b) - min(r, g, b) < 68
            colored = (
                (r > g * 1.35 and b > g * 0.71 and r > 101)
                or (r > 110 and g > r * 0.70 and b < min(r, g) * 0.67)
                or (b > g * 1.10 and b > 77)
                or (b > r * 1.18 and g > r * 1.15)
            )
            if green or bright or colored:
                bloom = name not in SHRUBS and (bright or colored) and not green
                bins[(x // 10, y // 10, bloom)].append((x + xoff, y + yoff, r, g, b))
    sites = []
    for (_, _, bloom), pixels in sorted(bins.items()):
        if len(pixels) < (4 if bloom else 7):
            continue
        u, v = [median(p[c] for p in pixels) + 0.5 for c in range(2)]
        d = (u - 64) / 64
        reach = 2 * extent - abs(d)
        if reach < 0:
            continue
        low = max(-reach, (v - 224 + K * (SOIL_Z + 0.030)) / 32)
        high = min(reach, (v - 224 + K * top) / 32)
        if high <= low:
            continue
        offset = ((round(u) * 33 + round(v) * 71) % 97) / 97
        diagonal = low + (high - low) * (0.2 + 0.68 * offset)
        z = (224 + 32 * diagonal - v) / K
        if z <= SOIL_Z + 0.006:
            continue
        color = tuple(round(median(p[c] for p in pixels)) for c in range(2, 5))
        sites.append(
            ((diagonal + d) / 2, (diagonal - d) / 2, z, color, bloom, len(pixels))
        )
    leaves = sorted((s for s in sites if not s[4]), key=lambda s: -s[-1])[:23]
    flowers = sorted((s for s in sites if s[4]), key=lambda s: -s[-1])[:28]
    return leaves, flowers


def leaf_finish(images, name, image, values, position, tint, label):
    u, v = project(position)
    x, y = round(u * 127 + 0.5) - values[4], round(v * 255 + 0.5) - values[5]
    patch = Image.new("RGBA", (14, 14), (*tint, 255))
    for py in range(14):
        for px in range(14):
            sx, sy = x + px - 7, y + py - 7
            if not (0 <= sx < image.width and 0 <= sy < image.height):
                continue
            color = image.getpixel((sx, sy))
            if color[3] >= 128:
                sample = shade(color[:3], 1.16)
                soft = tuple(round(t * 0.72 + a * 0.28) for t, a in zip(tint, sample))
                patch.putpixel((px, py), (*soft, 255))
    key = f"estate_planters_{name}_leaf_{label}"
    images[key] = patch
    return key


def lobe(mesh, position, extent, material):
    x, y, z = position
    rx, ry, rz = extent
    mesh.ellipsoid(x, y, z, rx, ry, rz, material, 7, 3)


def blade(mesh, position, angle, length, width, order, material):
    x, y, z = position
    dx, dy = cos(angle), sin(angle)
    edge = [
        (x - dx * length * 0.18, y - dy * length * 0.18, z),
        (
            x + dx * length * 0.30 + dy * width,
            y + dy * length * 0.30 - dx * width,
            z + order * 0.008,
        ),
        (x + dx * length, y + dy * length, z + order * 0.024),
        (
            x + dx * length * 0.43 - dy * width,
            y + dy * length * 0.43 + dx * width,
            z + order * 0.010,
        ),
    ]
    a = (x + dx * 0.045, y + dy * 0.045, z + order * 0.012 + 0.007)
    b = (a[0], a[1], a[2] - 0.013)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([edge[i], edge[j], a], material)
        mesh.face([edge[j], edge[i], b], material)


def foliage(mesh, name, image, values, extent, images):
    shrub = name in SHRUBS
    leaves, flowers = foliage_sites(name, image, values, extent, HEIGHTS[name])
    if not leaves and not flowers:
        raise ValueError(f"Original planter has no visible foliage: {name}")
    foliage_rgb = [
        p[:3]
        for p in image.getdata()
        if p[3] >= 128 and p[1] > p[2] * 1.13 and p[1] > p[0] * 0.92 and 43 < p[1] < 129
    ]
    greens = (
        tuple(round(median(p[c] for p in foliage_rgb)) for c in range(3))
        if foliage_rgb
        else (55, 78, 46)
    )
    stem = swatch(images, name, "stem", shade(greens, 0.71))
    rise = max(0.26, HEIGHTS[name] - SOIL_Z)
    canopy = leaf_finish(
        images,
        name,
        image,
        values,
        (0, 0, SOIL_Z + rise / 2),
        shade(greens, 1.19),
        "dense_canopy",
    )
    for y in (-0.59, 0, 0.59):
        for x in (-0.59, 0, 0.59):
            if shrub:
                continue
            where = (extent * x, extent * y, SOIL_Z + 0.055 + 0.038 * (1 - abs(x + y)))
            if name not in ("robin_garden01_38", "robin_garden01_62"):
                lobe(mesh, where, (extent * 0.48, extent * 0.48, 0.13), canopy)

    if shrub:
        bark_color = (87, 51, 41) if name.endswith("02_25") else (79, 78, 47)
        bark = swatch(images,name,"forked_bark",bark_color)
        color, length, width, lift, spread = {
            "robin_garden01_32": ((120,144,61),0.068,0.031,0.032,0.90),
            "robin_garden01_63": ((79,114,78),0.125,0.021,0.13,0.65),
            "robin_garden02_24": ((99,134,79),0.115,0.042,0.055,1.02),
            "robin_garden02_25": ((101,134,53),0.079,0.024,0.067,0.84),
        }[name]
        paints = [swatch(images,name,"foliar_"+str(j),shade(color,gain))
                  for j,gain in enumerate((0.79,1.0,1.14))]
        for i in range(24):
            angle = i*2.399963
            level = (i+0.5)/24
            reach = extent*spread*(1.08-0.50*level)
            top = SOIL_Z+rise*(0.23+0.72*level)
            root = (0.40*reach*cos(angle),0.40*reach*sin(angle),SOIL_Z-0.018)
            tip = (reach*cos(angle),reach*sin(angle),top)
            mesh.segment(root,tip,0.012,bark,4)
            for j in range(5):
                t = 0.32+j*0.16
                theta = angle+j*2.4
                mid = tuple(a+(b-a)*t for a,b in zip(root,tip))
                end = (mid[0]+0.096*cos(theta),mid[1]+0.096*sin(theta),mid[2]+0.065)
                mesh.segment(mid,end,0.006,bark,3)
                for k in range(3):
                    az = theta+k*2.1
                    anchor = tuple(a+(b-a)*(0.55+k*0.22) for a,b in zip(mid,end))
                    x,y,z = anchor
                    dx,dy = cos(az),sin(az)
                    center = (x+length*0.48*dx,y+length*0.48*dy,z+lift*0.5)
                    cx,cy,cz = center
                    ring = [anchor,(cx-width*dy,cy+width*dx,cz),
                            (x+length*dx,y+length*dy,z+lift),(cx+width*dy,cy-width*dx,cz)]
                    for n in range(4):
                        mesh.face([ring[n],ring[(n+1)%4],(cx,cy,cz+0.007)],paints[(i+j+k)%3])
                        mesh.face([ring[(n+1)%4],ring[n],(cx,cy,cz-0.005)],paints[(i+j+k)%3])
        leaves = leaves[:14]
        flowers = []
    else:
        leaves = leaves[:9]

    for i, (x, y, z, color, _, area) in enumerate(leaves):
        point = (x, y, z)
        mesh.segment((x * 0.72, y * 0.72, SOIL_Z - 0.028), point, 0.006, stem, 4)
        paint = leaf_finish(images, name, image, values, point, shade(color, 1.18), i)
        size = min(0.112, 0.065 + sqrt(area) * 0.004)
        for offset in (-0.93, 0.49):
            blade(
                mesh,
                point,
                i * 2.399963 + offset,
                size * 1.34,
                size * 0.42,
                1 if offset > 0 else -1,
                paint,
            )

    rose_colors = {
        "robin_garden01_35": (223, 136, 58),
        "robin_garden01_36": (63, 112, 202),
        "robin_garden01_37": (142, 92, 175),
        "robin_garden02_26": (194, 84, 106),
        "robin_garden02_28": (71, 153, 168),
    }
    if name == "robin_garden01_33":
        petals = [swatch(images,name,"rust_petal_"+str(i),c) for i,c in
                  enumerate(((171,76,44),(203,109,53),(215,136,59)))]
        pollen = swatch(images,name,"flower_heart",(104,73,36))
        for i in range(30):
            a = i*2.399963
            radius = extent * 0.95 * sqrt((i+0.5)/30)
            x,y = radius*cos(a),radius*sin(a)
            z = SOIL_Z+rise*(0.85-0.47*(radius/extent)**2+0.11*sin(a))
            mesh.segment((x*0.86,y*0.86,SOIL_Z-0.012),(x,y,z),0.007,stem,4)
            for j in range(5):
                theta = a+j*2*pi/5
                blade(mesh,(x,y,z-j*0.042-0.048),theta,0.105,0.028,1,canopy)
                mesh.ellipsoid(x+0.029*cos(theta),y+0.029*sin(theta),z+0.008*cos(theta),
                               0.026,0.023,0.019,petals[(i+j)%3],5,2)
            mesh.ellipsoid(x,y,z+0.012,0.019,0.019,0.015,pollen,4,2)
        return
    if name == "robin_garden02_27":
        pale = swatch(images,name,"cream_buds",(227,221,178))
        olive = swatch(images,name,"olive_tips",(118,132,48))
        for i in range(13):
            theta = i*2.399963
            radius = extent*0.86*sqrt(i/12)
            z = SOIL_Z+rise*(0.43-0.25*(radius/extent)**2)
            lobe(mesh,(radius*cos(theta),radius*sin(theta),z),(0.15,0.14,0.115),canopy)
        for i in range(49):
            angle = i*2.399963
            x = extent*((i%7-3)*0.29+0.043*cos(angle))
            y = extent*((i//7-3)*0.29+0.043*sin(angle))
            z = SOIL_Z+rise*(0.62-0.22*((x/extent)**2+(y/extent)**2)+0.08*sin(angle))
            root = (x*0.89,y*0.89,SOIL_Z-0.009)
            tip = (x,y,z)
            mesh.segment(root,tip,0.006,stem,3)
            for j in range(3):
                theta = angle+j*2.4
                blade(mesh,(x,y,z-j*0.038),theta,0.074,0.018,1,olive)
                dx,dy = 0.031*cos(theta),0.031*sin(theta)
                base = (x,y,z-0.030)
                bud = (x+dx,y+dy,z+0.014*j)
                if j:
                    mesh.segment(base,bud,0.003,stem,3)
                else:
                    bud = tip
                mesh.ellipsoid(*bud,0.017,0.016,0.020,pale,4,2)
        return
    if name in ("robin_garden01_38", "robin_garden01_62"):
        full = name.endswith("_38")
        colors = ((204,205,182), (154,156,211), (113,135,191))
        green = swatch(images,name,"sword_leaf",(111,139,74))
        for i in range(22 if full else 13):
            az = i*2.399963
            radius = extent*0.79*sqrt((i+0.5)/(22 if full else 13))
            x,y = radius*cos(az),radius*sin(az)
            height = rise*(0.96-0.39*(radius/extent)**2 + 0.085*sin(az))
            dx,dy = 0.11*cos(az),0.11*sin(az)
            root = (x,y,SOIL_Z-0.012)
            tip = (x+dx,y+dy,SOIL_Z+height)
            mesh.segment(root,tip,0.007,stem,4)
            for j in range(4):
                theta = az+j*2.4
                length = 0.18+0.04*(j%2)
                base = (x+dx*j*0.07,y+dy*j*0.07,SOIL_Z+height*j*0.07)
                end = (base[0]+length*cos(theta),base[1]+length*sin(theta),base[2]+height*0.47)
                mid = tuple((a+b)*0.5 for a,b in zip(base,end))
                side = 0.040
                ring = [base,(mid[0]-side*sin(theta),mid[1]+side*cos(theta),mid[2]),end,
                        (mid[0]+side*sin(theta),mid[1]-side*cos(theta),mid[2])]
                for k in range(4):
                    for lift,first,last in ((0.006,k,(k+1)%4),(-0.006,(k+1)%4,k)):
                        mesh.face([ring[first],ring[last],(mid[0],mid[1],mid[2]+lift)],green)
            finish = swatch(images,name,"spike_"+str(i%3),colors[i%3])
            for j in range(7):
                t = 1-j*0.050
                theta = az+j*2.399963
                width = 0.014+0.0018*j
                mesh.ellipsoid(x+dx*t+width*0.63*cos(theta),y+dy*t+width*0.63*sin(theta),
                               SOIL_Z+height*t,width,width,0.023,finish,5,2)
        for i in range(20 if full else 12):
            theta = i*2.399963
            radius = extent*0.79*sqrt((i+0.5)/(20 if full else 12))
            x,y = radius*cos(theta),radius*sin(theta)
            z = SOIL_Z+0.12+0.08*sin(theta)**2
            mesh.segment((x,y,SOIL_Z-0.006),(x,y,z),0.005,stem,3)
            rgb = ((189,136,157),(223,201,112),(117,132,187))[i%3]
            paint = swatch(images,name,"low_flower_"+str(i%3),rgb)
            for j in range(3):
                a = theta+j*2*pi/3
                mesh.ellipsoid(x+0.014*cos(a),y+0.014*sin(a),z,0.019,0.017,0.014,paint,4,2)
        return
    if name == "robin_garden01_39":
        colors = ((164,150,204), (135,155,213), (194,199,131))
        for i in range(13):
            angle = i*2.399963
            radius = extent*0.98*sqrt(i/12)
            x,y = radius*cos(angle),radius*sin(angle)
            z = SOIL_Z + rise*(0.77-0.41*(radius/extent)**2)
            mesh.segment((x*0.8,y*0.8,SOIL_Z-0.01),(x,y,z),0.011,stem,5)
            for j in range(4):
                blade(mesh,(x,y,z-0.10),angle+j*pi/2,0.15,0.050,1,canopy)
            color = colors[i%3]
            finish = swatch(images,name,"mophead_"+str(i%3),color)
            highlight = swatch(images,name,"floret_"+str(i%3),shade(color,1.16))
            mesh.ellipsoid(x,y,z,0.115,0.108,0.075,finish,8,3)
            for j in range(15):
                azimuth = j*2.399963
                level = (j+0.5)/15
                spread = sqrt(1-level**2)
                mesh.ellipsoid(x+0.108*spread*cos(azimuth),y+0.103*spread*sin(azimuth),
                               z+0.069*level,0.022,0.020,0.014,highlight if j%3 else finish,4,2)
        return
    if name == "robin_garden01_34":
        ivory = swatch(images, name, "ivory_petal", (229, 223, 209))
        pollen = swatch(images, name, "ochre_disk", (192, 140, 56))
        for i in range(32):
            angle = i * 2.399963
            radius = extent * sqrt((i+0.5)/32)
            x, y = radius*cos(angle), radius*sin(angle)
            height = SOIL_Z + rise*(0.94 - 0.40*radius/extent + 0.08*cos(2*angle))
            mesh.segment((x*0.84,y*0.84,SOIL_Z-0.01),(x,y,height),0.006,stem,4)
            blade(mesh,(x,y,height-0.12),angle,0.083,0.024,1,canopy)
            for j in range(6):
                theta = angle + j*pi/3
                mesh.ellipsoid(x+0.033*cos(theta),y+0.033*sin(theta),height,
                               0.024,0.023,0.012,ivory,4,2)
            mesh.ellipsoid(x,y,height+0.010,0.023,0.023,0.016,pollen,5,2)
        return
    if name in rose_colors:
        fill_roses(mesh, images, name, rose_colors[name], extent, rise, stem, canopy)
        return
    for index, (x, y, z, color, _, area) in enumerate(flowers):
        if name in ("robin_garden01_39", "robin_garden02_27"):
            size = min(0.120, 0.073 + sqrt(area) * 0.004)
        else:
            size = min(0.099, 0.052 + sqrt(area) * 0.004)
        point = (x, y, z)
        mesh.segment((x * 0.72, y * 0.72, SOIL_Z - 0.025), point, 0.005, stem, 4)
        paint = leaf_finish(
            images, name, image, values, point, shade(color, 1.23), f"flower_{index}"
        )
        mesh.ellipsoid(x, y, z, size, size * 0.88, size * 0.62, paint, 6, 2)
        if index % 3 != 0:
            middle = swatch(images, name, f"pollen_{index}", shade(color, 0.73))
            mesh.ellipsoid(
                x,
                y,
                z + size * 0.42,
                size * 0.38,
                size * 0.35,
                size * 0.24,
                middle,
                5,
                2,
            )

    if not shrub:
        add_blooms(mesh, images, name, extent, rise, stem, canopy)


def fill_roses(mesh, images, name, color, extent, rise, stem, canopy):
    paints = [swatch(images, name, "petal_" + str(i), shade(color, gain))
              for i, gain in enumerate((0.74, 0.97, 1.18))]
    for n in range(25):
        angle = n * 2.399963
        x = extent * ((n%5-2)*0.39 + 0.06*cos(angle))
        y = extent * ((n//5-2)*0.39 + 0.06*sin(angle))
        height = rise * (0.81 - 0.29*((x/extent)**2 + (y/extent)**2) + 0.08*sin(angle))
        z = SOIL_Z + height
        mesh.segment((0.8*x,0.8*y,SOIL_Z-0.008),(x,y,z),0.007,stem,4)
        for side in (-1,1):
            blade(mesh,(x,y,z-0.07),angle+side,0.106,0.036,side,canopy)
        for j in range(5):
            theta = angle+j*2*pi/5
            mesh.ellipsoid(x+0.039*cos(theta),y+0.039*sin(theta),z+0.008*sin(theta),
                           0.043,0.040,0.034,paints[(n+j)%3],5,2)
        mesh.ellipsoid(x,y,z+0.027,0.030,0.029,0.032,paints[n%2],5,2)


def add_blooms(mesh, images, name, extent, rise, stem, canopy):
    variety = name.rsplit("_", 1)[1]
    blossom_colors = {
        "33": ((171, 80, 47), (193, 90, 44)),
        "34": ((208, 196, 169), (225, 216, 185)),
        "35": ((225, 154, 73), (237, 189, 97)),
        "36": ((77, 127, 211), (118, 162, 223)),
        "37": ((147, 93, 172), (179, 125, 207)),
        "38": ((173, 183, 209), (123, 140, 192)),
        "39": ((168, 170, 214), (191, 207, 143), (214, 206, 220)),
        "62": ((102, 135, 195), (165, 178, 209)),
        "26": ((191, 77, 103), (227, 128, 142)),
        "27": ((225, 222, 177), (194, 190, 139)),
        "28": ((76, 152, 166), (113, 190, 195)),
    }[variety]
    petals = [
        swatch(images, name, f"extra_bloom_{n}", rgb)
        for n, rgb in enumerate(blossom_colors)
    ]
    spikes = variety in ("38", "62")
    count = 26 if not spikes else 12
    for n in range(count):
        angle = n * 2.399963
        fraction = 0.20 + 0.74 * sqrt((n + 1) / count)
        x, y = extent * fraction * cos(angle), extent * fraction * sin(angle)
        skirt = 0.24 + 0.42 * (1 - fraction) + 0.15 * sin(angle * 2.36)
        z = SOIL_Z + rise * skirt
        finish = petals[n % len(petals)]
        if spikes:
            point = (x * 1.07, y * 1.07, z + 0.126)
            mesh.segment((x * 0.82, y * 0.82, SOIL_Z), point, 0.005, stem, 4)
            blade(mesh, (x, y, z - 0.054), angle, 0.093, 0.021, 1, canopy)
            mesh.ellipsoid(*point, 0.031, 0.031, 0.070, finish, 5, 2)
        else:
            size = 0.027 if variety == "27" else 0.052
            if z - size * 0.6 > SOIL_Z + 0.15:
                mesh.segment((x, y, SOIL_Z + 0.09), (x, y, z), 0.004, stem, 4)
            mesh.ellipsoid(x, y, z, size, size * 0.93, size * 0.53, finish, 5, 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in HEIGHTS:
        return None
    extent = 0.318 if name in TIGHT else 0.46
    wood, picture, shadow = source_wood(name, image, values, images)
    soil = swatch(images, name, "soil", (47, 43, 31))
    mesh = Mesh()
    shrub_finish = name in SHRUBS
    crate(mesh, extent, wood, picture, shadow, soil, shrub_finish or name in {"robin_garden01_33","robin_garden02_27","robin_garden01_38","robin_garden01_62","robin_garden01_39","robin_garden01_34","robin_garden01_35","robin_garden01_36","robin_garden01_37","robin_garden02_26","robin_garden02_28"})
    foliage(mesh, name, image, values, extent - 0.012, images)
    return (
        mesh,
        "Raised plank planter with solid rails, recessed soil, and individually supported source-colored leaves and flowers",
    )
