"""Boiler room desk and its source-visible tabletop equipment."""


from PIL import Image

from begonia_furniture import material, orient
from model_geometry import Mesh

NAMES = {"shisan_rpd5_16", "shisan_rpd5_17"}


def _sampled(images, key, image, values, rect, size):
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    sample = canvas.crop(rect)
    if min(sample.getchannel("A").getdata()) < 245:
        raise ValueError(f"{key}: sampled finish contains transparent margin")
    patch = sample.convert("RGB").resize(size, Image.Resampling.BICUBIC)
    rgba = Image.new("RGBA", patch.size, (0, 0, 0, 255))
    rgba.paste(patch, mask=None)
    images[key] = rgba
    return key


def _box(mesh, x0, x1, y0, y1, z0, z1, key):
    mesh.box(x0, x1, y0, y1, z0, z1, key)


def _book(mesh, x, y, z, width, depth, height, spine, pages, trim):
    mesh.box(x-width/2, x+width/2, y-depth/2, y+depth/2, z, z+height, pages)
    mesh.box(x-width/2+.005, x+width/2-.004, y-depth/2-.003, y-depth/2+.006,
             z+.005, z+height-.006, spine)
    mesh.box(x-width/2+.006, x+width/2-.005, y+depth/2-.007, y+depth/2+.004,
             z+.006, z+height-.007, trim)

def _sheet(mesh, x0, x1, y0, y1, z0, z1, key):
    high = [(x0, y1, z1), (x1, y1, z1)]
    front = [(x0, y0, z0), *high, (x1, y0, z0)]
    back = [(x, y - .004, z) for x, y, z in front[::-1]]
    mesh.face(front, key)
    mesh.face(back, key)
    for a, b in zip(front, front[1:] + front[:1]):
        mesh.face([(a[0], a[1] - .004, a[2]), (b[0], b[1] - .004, b[2]), b, a], key)


def _equipment(images, name, values, image, source_art=None):
    m = Mesh()
    steel = material(images, "boiler_desk_steel", (112, 120, 122))
    edge = material(images, "boiler_desk_edge", (78, 86, 88))
    top = _sampled(images, f"boiler_desk_top_{name}", image, values,
                   (82, 183, 90, 191), (64, 64))
    typebody = material(images, "boiler_typewriter_case", (48, 42, 35))
    typerim = material(images, "boiler_typewriter_trim", (91, 78, 61))
    keys = material(images, "boiler_typewriter_keys", (156, 147, 125))
    paper = material(images, "boiler_typewriter_paper", (198, 194, 174))
    lamp = material(images, "boiler_lamp_gray", (87, 94, 96))
    lampedge = material(images, "boiler_lamp_edge", (56, 62, 64))
    book_spines = [
        material(images, f"boiler_book_{i}", c)
        for i, c in enumerate(((44, 38, 32), (100, 63, 36), (76, 73, 58),
                               (133, 103, 66), (57, 61, 55), (119, 82, 53),
                               (92, 69, 44)))
    ]
    pages = material(images, "boiler_book_pages", (194, 183, 150))
    booktrim = material(images, "boiler_book_trim", (145, 126, 92))
    notebook = material(images, "boiler_notebook_cover", (154, 124, 72))
    cup = material(images, "boiler_cup_orange", (171, 84, 46))
    dark = material(images, "boiler_dark", (36, 37, 34))

    # One-tile desktop with rolled edge, steel apron and two genuine open bays.
    a=(-.48,-.38,.711); b=(.48,-.38,.711); c=(.48,.38,.711); d=(-.48,.38,.711)
    A=(-.48,-.38,.752); B=(.48,-.38,.752); C=(.48,.38,.752); D=(-.48,.38,.752)
    m.face([a,d,c,b], edge)
    m.face([A,B,C,D], top, [(0,0),(1,0),(1,1),(0,1)])
    m.face([a,b,B,A], edge)
    m.face([b,c,C,B], edge)
    m.face([c,d,D,C], edge)
    m.face([d,a,A,D], edge)
    _box(m, -.45, .45, -.35, .35, .655, .711, steel)
    # Cabinet end and closed drawer front share the underside apron.
    cabinet_values, cabinet_image = (source_art or {}).get(
        "shisan_rpd5_16", (values, image)
    )
    cabinet = _sampled(images, "boiler_desk_cabinet_sample",
                       cabinet_image, cabinet_values,
                       (98, 203, 106, 211), (32, 32))
    _box(m, .12, .465, -.31, .31, 0, .655, cabinet)
    _box(m, .178, .191, -.311, .311, .632, .646, edge)
    # The source-facing cabinet side has one shallow drawer over a lower door.
    _box(m, .132, .453, .308, .318, .565, .637, cabinet)
    _box(m, .141, .444, .308, .321, .551, .558, edge)
    _box(m, .292, .352, .316, .333, .594, .603, edge)
    _box(m, .301, .343, .332, .337, .596, .601, lampedge)
    _box(m, .141, .444, .308, .317, .043, .050, edge)
    _box(m, .141, .444, .308, .317, .536, .543, edge)
    _box(m, .141, .148, .309, .319, .048, .538, edge)
    _box(m, .437, .444, .309, .319, .048, .538, edge)
    m.segment((.324, .307, .29), (.324, .334, .29), .009, edge, 8)
    # Opposite open leg frame: four slim legs with continuous top rails.
    for x in (-.405, .405):
        for y in (-.315, .315):
            if x > 0:
                continue
            _box(m, x-.027, x+.027, y-.027, y+.027, 0, .711, steel)
    for y in (-.315, .315):
        _box(m, -.405, .195, y-.025, y+.025, .652, .704, edge)
    _box(m, -.39, .195, -.327, -.289, .105, .125, edge)
    _box(m, -.39, .195, .284, .323, .105, .125, edge)

    # Compact portable typewriter, platen, front keyboard and inserted paper.
    tm = Mesh()
    _box(tm, .105, .365, .085, .275, .752, .888, typebody)
    _box(tm, .085, .385, .070, .099, .760, .806, typerim)
    _box(tm, .12, .35, .270, .295, .824, .844, lampedge)
    _sheet(tm, .13, .33, .243, .288, .840, .960, paper)
    for r in range(2):
        for c in range(7):
            x = .133 + c*.032
            y = .123 + r*.031
            _box(tm, x, x+.021, y, y+.018, .886, .901, keys)
    _box(tm, .11, .36, .096, .108, .845, .864, typebody)
    for x in (-.111, .118):
        tm.frustum(x+.23, .08, .809, .013, .013, .052, typerim, 8)
    tm.frustum(.115, .099, .812, .010, .010, .048, lampedge, 8)
    tm.segment((.13,.265,.864),(.34,.265,.864),.012,typerim,10)
    for x in (.12,.35):
        tm.frustum(x,.265,.851,.018,.018,.026,lampedge,10)
        tm.frustum(x,.265,.877,.012,.012,.010,typerim,10)
    m.add(tm)

    # Four visible books form a freestanding stack: pale fore-edge, varied cloth spines.
    bx, by = .33, -.40
    book_heights = (.047, .044, .053, .046, .051, .048, .050)
    z = .752
    for i, h in enumerate(book_heights):
        w, d = ((.205, .120), (.194, .112), (.205, .119), (.190, .112),
                (.205, .120), (.195, .114), (.200, .116))[i]
        _book(m, bx + (0.004 if i%2 else -0.004), by, z, w, d, h,
              book_spines[i], pages, booktrim)
        z += h - .0013

    # Articulated metal task lamp: weighted base, hinged two-link arm and shade.
    lx, ly = -.16, -.16
    m.frustum(lx, ly, .752, .075, .064, .026, lampedge, 12)
    m.frustum(lx, ly, .778, .063, .050, .012, lamp, 12)
    joint = (lx+.035, ly-.004, .778)
    elbow = (lx+.125, ly-.015, .918)
    headjoint = (lx+.222, ly-.026, .959)
    m.segment(joint, elbow, .014, lamp, 8)
    m.segment(elbow, headjoint, .012, lamp, 8)
    m.ellipsoid(*elbow, .022, .022, .022, lampedge, 10, 4)
    # Shallow downward shade with a visible rim and dark inner opening.
    m.frustum(headjoint[0], headjoint[1], headjoint[2]-.038,
              .052, .032, .045, lamp, 12)
    m.frustum(headjoint[0], headjoint[1], headjoint[2]-.041,
              .053, .050, .006, lampedge, 12)
    m.frustum(headjoint[0],headjoint[1],headjoint[2]-.042,.024,.024,.009,dark,10)

    # Small tan memo pad and the orange cup visible beside the typewriter in E art.
    _box(m, -.262, -.177, .17, .235, .752, .762, notebook)
    _box(m, -.257, -.182, .173, .232, .762, .765, pages)
    m.frustum(.09, .02, .751, .027, .024, .057, cup, 12)
    m.frustum(.09, .02, .805, .023, .020, .005, typerim, 12)
    m.frustum(.09, .02, .807, .016, .016, .004, dark, 12)

    # Preserve the original gray finish on the steel apron and desk sides.
    scaled = Mesh()
    for i, (points, key, uv) in enumerate(m.faces):
        normals = m.face_normals.get(i)
        scaled.face([(x*.90, y*.86, z) for x,y,z in points], key, uv,
                    normals=[(nx*.90, ny*.86, nz) for nx,ny,nz in normals] if normals else None)
    return scaled


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = _equipment(images, name, values, image, source_art)
    return orient(m, props), "One-piece steel office desk with closed cabinet, open leg bay, typewriter with paper, articulated lamp, stacked books, memo pad, and small mug"
