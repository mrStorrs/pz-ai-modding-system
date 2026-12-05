from PIL import Image
import math
from estate_garden_vessels.robin_light_4 import make, SOURCE, PREFIX, _pixel_clusters
from model_geometry import Mesh, Atlas
from estate_powered_lamps import LampMesh

def build_page(art, props_of):
    names = [f'robin_light_{i}' for i in range(4, 8)]
    images = {}
    result = {}
    for n in names:
        values, base = art[n]
        ov, overlay = art[n.replace('light_', 'light_on_')]
        frame = Image.new('RGBA', tuple(values[6:8]))
        frame.alpha_composite(base, tuple(values[4:6]))
        frame.alpha_composite(overlay, tuple(ov[4:6]))
        off = {}
        on = {}
        mesh = make('Estate 39', n, props_of(n), values, base, off, art)[0]
        clusters = _pixel_clusters(base, lambda p: p[3] > 64 and min(p[:3]) >= 90 and (max(p[:3]) - min(p[:3]) < 25))
        for i, center in enumerate(SOURCE[n]['bulbs']):
            cluster = min(clusters, key=lambda c: math.dist(c['center'], center))
            clusters.remove(cluster)
            pts = cluster['pixels']
            left = min((x for x, y in pts))
            top = min((y for x, y in pts))
            key = PREFIX + n + f'_bulb_{i}'
            patch = off[key].copy()
            for x in range(patch.width):
                for y in range(patch.height):
                    sx, sy = min(pts, key=lambda pt: math.dist(pt, (left + x - 1, top + y - 1)))
                    patch.putpixel((x, y), (*frame.getpixel((values[4] + sx, values[5] + sy))[:3], 255))
            on[key] = patch
        assert not clusters
        images.update(off)
        out = Mesh()
        tags = []
        for i, (points, key, uv) in enumerate(mesh.faces):
            changed = '_bulb_' in key and off[key].tobytes() != on[key].tobytes()
            for tag in ['[!lit]', '[lit]'] if changed else ['shared']:
                mat = key
                if tag == '[lit]':
                    mat = key + '_powered'
                    images[mat] = on[key]
                out.face(points, mat, uv, mesh.face_normals.get(i))
                tags.append(tag)
        assert '[lit]' in tags
        result[n] = (out, tags)
    group = []
    for name, (mesh, tags) in result.items():
        ordered = LampMesh()
        for i in sorted(range(len(tags)), key=tags.__getitem__):
            ordered.face(*mesh.faces[i], mesh.face_normals.get(i))
            emissive = tags[i] == '[lit]'
            ordered.parts.append((tags[i], 'powered_glass' if emissive else 'atlas'))
        group.append((name, ordered))
    return ('estate-light02', Atlas(images, 512), group)
