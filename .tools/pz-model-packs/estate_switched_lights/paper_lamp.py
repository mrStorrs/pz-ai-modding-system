from PIL import Image
from estate_powered_lamps import LampMesh
from estate_signage.robin_light_40 import make, PREFIX
from model_geometry import Atlas

def build_page(art, props_of):
    images = {}
    models = []
    corners = [(7, 14, 20, 23), (21, 14, 20, 23), (25, 19, 14, 17), (6, 12, 14, 17)]
    for index, (left, right, top_left, top_right) in enumerate(corners, start=40):
        name = f'robin_light_{index}'
        values, base = art[name]
        overlay_values, overlay = art[f'robin_light_on_{index}']
        frame = Image.new('RGBA', tuple(values[6:8]))
        x, y = values[4:6]
        frame.alpha_composite(base, (x, y))
        frame.alpha_composite(overlay, tuple(overlay_values[4:6]))
        powered = frame.crop((x, y, x + base.width, y + base.height))
        mesh, _ = make('Estate 39', name, props_of(name), values, base, images, art)
        lit_keys = {}
        for label, offset, height in (('upper', 0, 12), ('lower', 14, 10)):
            a, b = (top_left + offset, top_right + offset)
            quad = (left, a, left, a + height, right, b + height, right, b)
            patch = powered.transform((16, 24), Image.Transform.QUAD, quad, Image.Resampling.BILINEAR).convert('RGB').convert('RGBA')
            key = PREFIX + label
            if images[key].tobytes() != patch.tobytes():
                lit_keys[key] = name + '_' + key + '_powered'
                images[lit_keys[key]] = patch
        parts = []
        for i, (_, key, _) in enumerate(mesh.faces):
            if key in lit_keys:
                parts.extend([('[!lit]', i, key), ('[lit]', i, lit_keys[key])])
            else:
                parts.append(('shared', i, key))
        output = LampMesh()
        for tag, i, key in sorted(parts):
            points, _, uv = mesh.faces[i]
            output.face(points, key, uv, mesh.face_normals.get(i))
            output.parts.append((tag, 'powered_glass' if tag == '[lit]' else 'atlas'))
        models.append((name, output))
    return ('estate-paper-lanterns', Atlas(images, 512), models)
