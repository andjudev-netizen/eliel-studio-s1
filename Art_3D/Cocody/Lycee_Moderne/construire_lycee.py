"""BABI LIFE - LYCEE MODERNE / quartier populaire
Construction 3D complete dans Blender (aucun HTML).
Scene : portail rouge et creme, grille vert sombre, mur a devise, batiment scolaire,
maisons modestes delabrees autour, terre battue, vegetation et details de rue.
Le fichier est construit a l'echelle 1 Blender unit = 1 metre.

Execution :
  blender -b --python construire_lycee.py
"""
import bpy, bmesh, math, random, sys
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parent
TEX = ROOT / 'Textures'
random.seed(24122026)

# ----------------------------------------------------------------------------
# 0. Scene neuve
# ----------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = 'METRIC'
S.unit_settings.scale_length = 1.0
COL = bpy.data.collections.new('LYCEE_MODERNE_QUARTIER')
S.collection.children.link(COL)
RENDU = bpy.data.collections.new('RENDU')
S.collection.children.link(RENDU)

# ----------------------------------------------------------------------------
# 1. Materiaux PBR (textures image reelles, exportables GLB / Unreal)
# ----------------------------------------------------------------------------
def lin(v):
    v = v / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def col(rgb):
    return (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1.0)

M = {}          # nom -> materiau
TILE = {}       # nom -> taille de repetition en metres
_imgs = {}

def _img(name, data=False):
    key = (name, data)
    if key not in _imgs:
        im = bpy.data.images.load(str(TEX / name))
        im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        im.pack()
        _imgs[key] = im
    return _imgs[key]

def make_mat(name, tex=None, nor=None, color=(200, 200, 200), rough=0.82, metal=0.0,
             tile=3.0, emission=0.0, double=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = col(color)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if tex:
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = _img(tex); t.location = (-520, 260); t.label = tex
        m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    if nor:
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = _img(nor, True); t.location = (-760, -140)
        n = m.node_tree.nodes.new('ShaderNodeNormalMap'); n.location = (-420, -140)
        n.inputs['Strength'].default_value = 1.0
        m.node_tree.links.new(t.outputs['Color'], n.inputs['Color'])
        m.node_tree.links.new(n.outputs['Normal'], bs.inputs['Normal'])
    if emission > 0:
        try:
            bs.inputs['Emission Color'].default_value = col(color)
            bs.inputs['Emission Strength'].default_value = emission
        except Exception:
            pass
    m.use_backface_culling = not double
    M[name] = m; TILE[name] = tile
    return m

PLASTER_N = 'plastered_wall_02_nor_gl_1k.jpg'
CONCRETE_N = 'concrete_floor_02_nor_gl_1k.jpg'
BARK_N = 'bark_brown_02_nor_gl_1k.jpg'

make_mat('rouge_platre', 'rouge_platre_diff.jpg', PLASTER_N, tile=3.1, rough=.87)
make_mat('creme_platre', 'creme_platre_diff.jpg', PLASTER_N, tile=3.4, rough=.86)
make_mat('ocre_platre', 'ocre_platre_diff.jpg', PLASTER_N, tile=3.4, rough=.88)
make_mat('vert_delave', 'vert_delave_diff.jpg', PLASTER_N, tile=3.1, rough=.89)
make_mat('gris_ciment', 'gris_ciment_diff.jpg', PLASTER_N, tile=3.2, rough=.9)
for nm, tx in [('parpaing_base', 'parpaing_base_diff.jpg'), ('parpaing_ocre', 'parpaing_ocre_diff.jpg'),
               ('parpaing_bleu', 'parpaing_bleu_diff.jpg'), ('parpaing_rose', 'parpaing_rose_diff.jpg'),
               ('parpaing_vert', 'parpaing_vert_diff.jpg')]:
    make_mat(nm, tx, 'parpaing_nor.jpg', tile=1.6, rough=.93)
make_mat('laterite', 'laterite_diff.jpg', 'laterite_nor.jpg', tile=4.2, rough=.93)
make_mat('laterite_claire', 'laterite_claire_diff.jpg', 'laterite_nor.jpg', tile=4.2, rough=.93)
make_mat('cour_beton', 'concrete_floor_02_diff_1k.jpg', CONCRETE_N, tile=4.2, rough=.82)
make_mat('tole_rouille', 'tole_rouille_diff.jpg', 'tole_rouille_nor.jpg', tile=1.6, rough=.58, metal=.32)
make_mat('tole_grise', 'tole_grise_diff.jpg', 'tole_rouille_nor.jpg', tile=1.6, rough=.5, metal=.42)
make_mat('vert_fer', 'vert_fer_diff.jpg', 'tole_rouille_nor.jpg', tile=1.6, rough=.56, metal=.24)
make_mat('bois_vieux', 'bois_planches_diff.jpg', BARK_N, tile=1.7, rough=.72)
make_mat('herbe', 'leafy_grass_diff_1k.jpg', 'leafy_grass_nor_gl_1k.jpg', tile=2.8, rough=.96)
make_mat('tronc', 'bark_brown_02_diff_1k.jpg', BARK_N, tile=1.7, rough=.9)

for nm, c, r, mt in [
    ('peinture_navy', (27, 36, 59), .48, 0.0), ('peinture_noire', (19, 21, 22), .55, .0),
    ('serrurerie', (38, 44, 43), .38, .55), ('vitre', (22, 38, 43), .11, .18),
    ('vitre_claire', (84, 120, 128), .08, .25), ('nuit_interieur', (11, 13, 14), .92, 0.0),
    ('acier_galva', (147, 152, 148), .44, .5), ('plastique_noir', (25, 26, 27), .42, 0.0),
    ('plastique_bleu', (26, 80, 107), .46, .0), ('plastique_vert_fonce', (22, 54, 40), .52, .0),
    ('tissu_blanc', (211, 209, 194), .92, 0.0), ('tissu_rouge', (151, 54, 45), .9, .0),
    ('tissu_jaune', (192, 146, 51), .9, 0.0), ('tissu_bleu', (47, 93, 135), .9, 0.0),
    ('papier_mur', (188, 173, 143), .95, 0.0), ('rouille', (122, 66, 38), .84, .15),
    ('gravier', (108, 99, 88), .95, 0.0), ('peinture_blanche', (210, 205, 184), .63, 0.0),
    ('brique_terre', (136, 76, 55), .93, 0.0), ('pneu_noir', (24, 24, 25), .86, .0),
    ('orange_sec', (211, 119, 41), .9, 0.0), ('flag_vert', (26, 120, 73), .8, .0),
    ('flag_blanc', (230, 227, 210), .8, .0), ('ampoule', (230, 219, 185), .3, .0),
    ('eau_sale', (59, 46, 34), .08, .0), ('papier_mache', (166, 145, 111), .96, .0),
    ('magenta_dechet', (160, 47, 88), .78, .0),
]:
    make_mat(nm, color=c, rough=r, metal=mt, tile=1.0)
for nm in ('tissu_blanc', 'tissu_rouge', 'tissu_jaune', 'tissu_bleu', 'orange_sec',
           'flag_vert', 'flag_blanc', 'magenta_dechet', 'papier_mache', 'papier_mur'):
    M[nm].use_backface_culling = False

# feuillages : quads simples double-face, 3 teintes
for nm, c in [('feuille_fonce', (42, 74, 36)), ('feuille_moyenne', (68, 103, 43)), ('feuille_claire', (95, 129, 56))]:
    make_mat(nm, color=c, rough=.68, tile=1.0, double=True)

# ----------------------------------------------------------------------------
# 2. Constructeur de maillage leger et UV en metres
# ----------------------------------------------------------------------------
class Build:
    def __init__(self, name, bevel=0.0):
        self.name = name; self.bevel = bevel
        self.v = []; self.f = []; self.fm = []; self.fuv = []; self.fsmooth = []

    def _add(self, pts, ids, mat, uvs, smooth=False):
        self.f.append(tuple(ids)); self.fm.append(mat); self.fuv.append([tuple(u) for u in uvs]); self.fsmooth.append(smooth)

    def mesh_face(self, pts, mat, tile=None, uvs=None, smooth=False):
        k = len(self.v); pts = [Vector(p) for p in pts]
        self.v.extend([tuple(p) for p in pts])
        if uvs is None:
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-9: n = Vector((0, 0, 1))
            n.normalize(); tt = tile or TILE.get(mat, 1.5)
            if abs(n.z) >= max(abs(n.x), abs(n.y)):
                uvs = [(p.x / tt, p.y / tt) for p in pts]
            elif abs(n.y) >= abs(n.x):
                uvs = [(p.x / tt, p.z / tt) for p in pts]
            else:
                uvs = [(p.y / tt, p.z / tt) for p in pts]
        self._add(pts, range(k, k + len(pts)), mat, uvs, smooth)

    def quad(self, p0, p1, p2, p3, mat, uvs=None, smooth=False):
        self.mesh_face([p0, p1, p2, p3], mat, uvs=uvs, smooth=smooth)

    def tri(self, p0, p1, p2, mat, uvs=None, smooth=False):
        self.mesh_face([p0, p1, p2], mat, uvs=uvs, smooth=smooth)

    def box(self, center, size, mat, rot=0.0, world_uv=True, tile=None):
        cx, cy, cz = center; hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        ca, sa = math.cos(rot), math.sin(rot)
        loc = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
               (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        world = [(cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z) for x, y, z in loc]
        k = len(self.v); self.v.extend(world)
        tt = tile or TILE.get(mat, 1.5)
        faces = [([0, 3, 2, 1], (0, 1)), ([4, 5, 6, 7], (0, 1)), ([0, 1, 5, 4], (0, 2)),
                 ([1, 2, 6, 5], (1, 2)), ([2, 3, 7, 6], (0, 2)), ([3, 0, 4, 7], (1, 2))]
        for fi, axes in faces:
            src = world if world_uv else loc
            uvs = [(src[i][axes[0]] / tt, src[i][axes[1]] / tt) for i in fi]
            self._add([Vector(world[i]) for i in fi], [k + i for i in fi], mat, uvs)

    def rod(self, a, b, r, mat, r2=None, segs=10, tile=None, caps=True, smooth=True):
        a = Vector(a); b = Vector(b); axis = (b - a)
        if axis.length < 1e-7: return
        axis.normalize(); u = axis.orthogonal().normalized(); v = axis.cross(u)
        r2 = r if r2 is None else r2
        k = len(self.v); tt = tile or TILE.get(mat, 1.0)
        for i in range(segs):
            ang = 2 * math.pi * i / segs
            d = u * math.cos(ang) + v * math.sin(ang)
            self.v.append(tuple(a + d * r)); self.v.append(tuple(b + d * r2))
        for i in range(segs):
            j = (i + 1) % segs
            ia, ja, ib, jb = k + 2 * i, k + 2 * j, k + 2 * i + 1, k + 2 * j + 1
            u0, u1 = 2 * math.pi * i / segs * r / tt, 2 * math.pi * (i + 1) / segs * r / tt
            self._add([Vector(self.v[q]) for q in (ia, ja, jb, ib)], [ia, ja, jb, ib], mat,
                      [(u0, 0), (u1, 0), (u1, axis.length / tt), (u0, axis.length / tt)], smooth)
        if caps:
            self._add([Vector(self.v[k + 2 * i]) for i in range(segs)], [k + 2 * i for i in range(segs - 1, -1, -1)], mat, [(0.5 + .2 * math.cos(2 * math.pi * i / segs), .5 + .2 * math.sin(2 * math.pi * i / segs)) for i in range(segs - 1, -1, -1)])
            self._add([Vector(self.v[k + 2 * i + 1]) for i in range(segs)], [k + 2 * i + 1 for i in range(segs)], mat, [(0.5 + .2 * math.cos(2 * math.pi * i / segs), .5 + .2 * math.sin(2 * math.pi * i / segs)) for i in range(segs)])

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        mats = list(dict.fromkeys(self.fm))
        for m in mats: me.materials.append(M[m])
        mi = {m: i for i, m in enumerate(mats)}
        uv = me.uv_layers.new(name='UVMap')
        for pi, p in enumerate(me.polygons):
            p.material_index = mi[self.fm[pi]]; p.use_smooth = self.fsmooth[pi]
            for li, uvc in zip(p.loop_indices, self.fuv[pi]):
                uv.data[li].uv = uvc
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        COL.objects.link(ob)
        if self.bevel > 0:
            bpy.context.view_layer.objects.active = ob
            ob.select_set(True)
            md = ob.modifiers.new('Biseau', 'BEVEL'); md.width = self.bevel; md.segments = 2
            md.limit_method = 'ANGLE'; md.angle_limit = math.radians(28)
            try:
                bpy.ops.object.modifier_apply(modifier=md.name)
            except Exception as e:
                print('BEVEL_FAIL', self.name, e)
            ob.select_set(False)
        print('BUILT', self.name, len(self.v), 'verts', len(self.f), 'faces', flush=True)
        return ob


def wall(b, x0, x1, y0, y1, z0, z1, mat, **kw):
    b.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, **kw)


def add_text(name, txt, fontfile, mat, width, height, loc, extrude=0.04, bevel_depth=0.002):
    fnt = bpy.data.fonts.load(fontfile, check_existing=True)
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    cu.bevel_depth = bevel_depth; cu.bevel_resolution = 1; cu.resolution_u = 6
    cu.font = fnt; cu.materials.append(M[mat])
    ob = bpy.data.objects.new(name, cu); COL.objects.link(ob)
    bpy.context.view_layer.update()
    sc = min(width / max(ob.dimensions.x, 1e-5), height / max(ob.dimensions.y, 1e-5))
    ob.scale = (sc, sc, sc)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.location = loc
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.convert(target='MESH'); ob.select_set(False)
    print('TEXT', txt, 'dims', [round(x, 2) for x in ob.dimensions], flush=True)
    return ob


def build_gate():
    g = Build('LYCEE_Portail', bevel=0.016)
    # --- murs de cloture ---
    # gauche : x -22 .. -5.6 ; droite : 5.6 .. 12.25 et 15.55 .. 22
    for xa, xb in [(-22.0, -5.6), (5.6, 12.25), (15.55, 22.0)]:
        # soubassement ciment
        wall(g, xa, xb, -0.27, 0.27, 0.0, 0.34, 'gris_ciment')
        # mur enduit creme
        wall(g, xa, xb, -0.21, 0.21, 0.34, 2.92, 'creme_platre')
        # couronnement leger
        wall(g, xa - 0.025, xb + 0.025, -0.26, 0.26, 2.92, 3.05, 'creme_platre')
    # bande rouge sur le panneau a devise (mur droit, entre portail et portillon)
    wall(g, 5.76, 12.10, -0.238, -0.212, 2.11, 2.215, 'rouge_platre')
    # pilastres d'angle et de milieu
    for x, w in [(-22.0, .48), (-15.6, .40), (-9.6, .40), (21.95, .50), (18.7, .38)]:
        g.box((x, 0.02, 1.53), (w, .58, 3.06), 'rouge_platre')
        g.box((x, 0.02, 3.11), (w + .10, .66, .10), 'rouge_platre')
    # plots de fondation sous piliers d'angle
    for x in (-22.0, 21.95):
        g.box((x, 0.02, .22), (.66, .70, .44), 'gris_ciment')
    # murs de retour lateraux et mur du fond (cour fermee, acces par les deux portails)
    for xw in (-22.0, 21.95):
        wall(g, xw - .20, xw + .20, 0.21, 40.40, 0.0, .34, 'gris_ciment')
        wall(g, xw - .16, xw + .16, 0.21, 40.40, .34, 2.72, 'creme_platre')
        wall(g, xw - .22, xw + .22, 0.21, 40.40, 2.72, 2.84, 'creme_platre')
        for yy in (8.0, 16.0, 24.0, 32.0, 39.9):
            g.box((xw, yy, 1.42), (.50, .46, 2.84), 'rouge_platre')
            g.box((xw, yy, 2.90), (.58, .54, .10), 'rouge_platre')
    wall(g, -22.0, 21.95, 40.18, 40.58, 0.0, .34, 'gris_ciment')
    wall(g, -22.0, 21.95, 40.22, 40.54, .34, 2.72, 'creme_platre')
    wall(g, -22.05, 22.0, 40.16, 40.60, 2.72, 2.84, 'creme_platre')

    # --- grands piliers du portail ---
    for sx in (-1, 1):
        cx = sx * 4.85
        g.box((cx, 0.0, 2.60), (1.50, 0.95, 5.20), 'rouge_platre')
        g.box((cx, 0.0, 5.25), (1.63, 1.04, .12), 'rouge_platre')
        g.box((cx, 0.0, 5.34), (1.48, .92, .08), 'rouge_platre')
        # petit socle peint plus sombre / use
        g.box((cx, -0.478, 1.67), (.23, .06, .30), 'plastique_noir')
        g.box((cx, -0.512, 1.67), (.145, .012, .205), 'ampoule')
        # applique sur le retour vers la grille
        g.box((cx - sx * 0.76, -0.10, 2.86), (.055, .26, .34), 'plastique_noir')
    # --- panneau d'enseigne ---
    g.box((0.0, -0.06, 4.68), (11.42, 0.36, 1.12), 'creme_platre')
    # fine bordure / corniche haute et basse
    g.box((0.0, -0.245, 5.285), (11.55, .12, .075), 'rouge_platre')
    g.box((0.0, -0.245, 4.075), (11.55, .10, .065), 'rouge_platre')
    add_text('LYCEE_Enseigne', 'LYCÉE MODERNE', 'C:/Windows/Fonts/ariblk.ttf', 'peinture_navy', 7.15, .74, (0.0, -0.256, 4.69), extrude=.045, bevel_depth=.0035)

    # --- grand portail vert, deux vantaux ---
    z0, z1 = 0.055, 3.76
    for sx in (-1, 1):                 # -1 = vantail gauche, +1 = droit
        xa, xb = (-4.10, -0.02) if sx < 0 else (0.02, 4.10)
        cx = (xa + xb) / 2; w = xb - xa
        # feuille pleine
        g.box((cx, -0.075, (z0 + z1) / 2), (w - .09, .032, z1 - z0 - .10), 'vert_fer', world_uv=False)
        # cadre peripherique en tubes carres
        for xx in (xa + .045, xb - .045):
            g.box((xx, -0.08, (z0 + z1) / 2), (.095, .092, z1 - z0), 'vert_fer', world_uv=False)
        for zz in (z0 + .05, z1 - .05):
            g.box((cx, -0.08, zz), (w, .092, .10), 'vert_fer', world_uv=False)
        # traverses de renfort
        for zz in (z0 + .90, z0 + 1.76, z0 + 2.72):
            g.box((cx, -0.115, zz), (w - .04, .055, .075), 'vert_fer', world_uv=False)
        # traverse verticale centrale de chaque vantail
        g.box((cx, -0.105, (z0 + z1) / 2), (.075, .060, z1 - z0 - .12), 'vert_fer', world_uv=False)
        # bas de porte frotte / rouille
        g.box((cx, -0.12, z0 + .035), (w - .04, .06, .055), 'rouille', world_uv=False)
        # gonds
        for zz in (z0 + .55, z0 + 2.95):
            g.box((xa + .005 if sx < 0 else xb - .005, -0.085, zz), (.12, .11, .19), 'serrurerie')
        # poignee verticale
        hx = -0.145 if sx < 0 else 0.145
        g.rod((hx, -0.18, 1.08), (hx, -0.18, 1.86), .026, 'serrurerie', segs=10)
        for zz in (1.17, 1.77):
            g.box((hx, -0.135, zz), (.09, .085, .055), 'serrurerie')
    # verrou / targette central
    g.box((0.0, -0.155, 1.34), (.24, .07, .095), 'serrurerie')
    g.box((0.0, -0.19, 1.34), (.08, .02, .055), 'acier_galva')

    # --- portillon pieton : encadrement rouge, deux battants ouverts vers la cour ---
    for x0, x1 in ((12.25, 12.70), (15.10, 15.55)):
        g.box(((x0 + x1) / 2, -0.015, 1.55), (x1 - x0, .76, 3.10), 'rouge_platre')
        g.box(((x0 + x1) / 2, -0.015, 3.16), (x1 - x0 + .08, .83, .12), 'rouge_platre')
    g.box((13.90, -0.015, 2.74), (3.25, .70, .50), 'rouge_platre')
    g.box((13.90, -0.015, 3.025), (3.38, .80, .09), 'rouge_platre')
    # battants : rotation vers l'interieur (+Y). gauche +68 deg, droite -68 deg.
    for hinge_x, direc, ang in ((12.72, 1, math.radians(68)), (15.08, -1, math.radians(-68))):
        w = 1.15; z0p, z1p = 0.06, 2.40
        ca, sa = math.cos(ang), math.sin(ang)
        def pworld(lx, ly, lz):
            return (hinge_x + lx * ca - ly * sa, 0.0 + lx * sa + ly * ca, lz)
        def leafbox(lx, ly, lz, sx, sy, sz, mat, world_uv=False):
            c = pworld(lx, ly, lz)
            g.box(c, (sx, sy, sz), mat, rot=ang, world_uv=world_uv)
        lxc = direc * w / 2
        leafbox(lxc, 0.0, (z0p + z1p) / 2, w - .04, .026, z1p - z0p - .06, 'vert_fer')
        leafbox(direc * .045, 0.0, (z0p + z1p) / 2, .085, .075, z1p - z0p, 'vert_fer')
        leafbox(direc * (w - .045), 0.0, (z0p + z1p) / 2, .085, .075, z1p - z0p, 'vert_fer')
        for zz in (z0p + .045, (z0p + z1p) / 2, z1p - .045):
            leafbox(lxc, -0.015, zz, w, .075, .08 if zz != (z0p + z1p) / 2 else .06, 'vert_fer')
        # poignee sur chaque battant
        leafbox(direc * (w - .20), -0.07, 1.15, .03, .05, .28, 'serrurerie')
        for zz in (z0p + .55, z0p + 1.60):
            leafbox(direc * (w - .02), -0.015, zz, .10, .09, .14, 'serrurerie')
        # bas rouille
        leafbox(lxc, 0.0, z0p + .035, w - .06, .06, .05, 'rouille')

    # --- devise manuscrite et paraphe rouge ---
    add_text('LYCEE_Devise', 'Savoir · Réussir · Bâtir son avenir', 'C:/Windows/Fonts/segoesc.ttf', 'peinture_noire', 5.62, .42, (8.86, -0.226, 1.55), extrude=.016, bevel_depth=.002)
    # paraphe : ruban legerement courbe sous le texte
    pts = []
    n = 24
    for i in range(n + 1):
        t = i / n
        x = 6.0 + (12.0 - 6.0) * t
        z = 1.18 + .045 * math.sin(math.pi * t) - .04 * (t - .5) ** 2
        pts.append((x, z))
    for i in range(n):
        d = .012 + .045 * (math.sin(math.pi * i / n) ** .7)
        x0, z0p = pts[i]; x1, z1p = pts[i + 1]
        g.quad((x0, -0.226, z0p - d), (x1, -0.226, z1p - d), (x1, -0.226, z1p + d), (x0, -0.226, z0p + d), 'rouge_platre',
               uvs=[(x0 / .5, 0), (x1 / .5, 0), (x1 / .5, .2), (x0 / .5, .2)])
    g.finish()


def fenetre(b, xc, zc, w, h, style='louver', yfacade=23.0):
    """Fenetre de salle de classe : bois, persiennes ou barreaux de securite."""
    yf = yfacade - 0.012
    # tableau sombre
    b.box((xc, yf, zc), (w, 0.028, h), 'nuit_interieur', world_uv=False)
    # encadrement bois
    for xx in (xc - w / 2 - .045, xc + w / 2 + .045):
        b.box((xx, yfacade - .055, zc), (.10, .085, h + .12), 'bois_vieux', world_uv=False)
    for zz in (zc - h / 2 - .04, zc + h / 2 + .04):
        b.box((xc, yfacade - .055, zz), (w + .18, .085, .09), 'bois_vieux', world_uv=False)
    # seuil de ciment moulure
    b.box((xc, yfacade - .095, zc - h / 2 - .105), (w + .34, .23, .085), 'cour_beton', world_uv=False)
    if style == 'louver':
        # persiennes bois verticales (2 vantaux) + lames
        for half in (-1, 1):
            cx = xc + half * w * .255
            for i in range(int(h / .125)):
                zz = zc - h / 2 + .075 + i * .125
                b.box((cx, yf - .035, zz), (w * .49, .04, .042), 'bois_vieux', world_uv=False,
                      tile=1.7)
            b.box((xc + half * .012, yf - .07, zc), (.028, .06, h), 'bois_vieux', world_uv=False)
        # poignee de volet
        b.box((xc - .07, yf - .095, zc - .12), (.04, .035, .11), 'serrurerie', world_uv=False)
    else:
        # vitre en retrait, croisillons et barreaux
        b.box((xc, yf - .012, zc), (w - .03, .016, h - .03), 'vitre', world_uv=False)
        # petits reflets (deux carreaux plus clairs)
        b.box((xc - w * .22, yf - .022, zc + h * .18), (w * .36, .012, h * .38), 'vitre_claire', world_uv=False)
        b.box((xc, yf - .055, zc), (.055, .07, h), 'bois_vieux', world_uv=False)
        b.box((xc, yf - .055, zc + .08), (w, .07, .052), 'bois_vieux', world_uv=False)
        for i in range(-1, 2):
            b.box((xc + i * w * .25, yf - .105, zc), (.026, .026, h), 'serrurerie', world_uv=False)
        # morceau de carton / journal collé sur une vitre cassee
        if int(abs(xc) * 10) % 3 == 0:
            b.box((xc + w * .17, yf - .045, zc - h * .18), (w * .23, .015, h * .32), 'papier_mache', world_uv=False)


def balustrade(b, x0, x1, y, z0, h=0.95, mat='creme_platre', pas=.27):
    # mains courantes en ciment moule
    b.box(((x0 + x1) / 2, y, z0 + .08), (x1 - x0, .21, .13), mat, world_uv=False)
    b.box(((x0 + x1) / 2, y, z0 + h - .06), (x1 - x0 + .08, .25, .12), mat, world_uv=False)
    n = int((x1 - x0) / pas)
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / n
        # profil de balustre : 3 petits futs renfles
        b.rod((xx, y, z0 + .13), (xx, y, z0 + .31), .065, mat, segs=8)
        b.rod((xx, y, z0 + .31), (xx, y, z0 + .58), .105, mat, segs=8)
        b.rod((xx, y, z0 + .58), (xx, y, z0 + h - .11), .055, mat, segs=8)
    # petits piliers d'about
    for xx in (x0 - .08, x1 + .08):
        b.box((xx, y, z0 + h / 2 + .05), (.24, .28, h + .1), mat, world_uv=False)
        b.box((xx, y, z0 + h + .14), (.32, .34, .12), mat, world_uv=False)


def build_school():
    b = Build('LYCEE_Batiment', bevel=0.017)
    # ------------------------------------------------------------------ corps
    x0, x1 = -18.6, 18.6
    y0, y1 = 23.0, 31.8
    zbase, zhaut = 0.27, 8.02
    b.box(((x0 + x1) / 2, (y0 + y1) / 2, (zbase + zhaut) / 2), (x1 - x0, y1 - y0, zhaut - zbase), 'creme_platre')
    # soubassement gris anti-humidite
    b.box(((x0 + x1) / 2, (y0 + y1) / 2 + .08, zbase + .22), (x1 - x0 + .10, y1 - y0 + .14, .44), 'gris_ciment')
    # nez de dalle / bandeau entre les niveaux
    b.box((-0.0, 21.30, 3.91), (38.3, 3.72, .24), 'cour_beton')      # plancher galerie etage
    b.box((0.0, 21.75, 7.87), (39.0, 4.10, .26), 'creme_platre')      # dalle de toit avec debord
    b.box((0.0, 20.92, 3.74), (38.9, .36, .24), 'ocre_platre')
    b.box((0.0, 19.78, 7.75), (39.2, .24, .18), 'ocre_platre')

    # --------------------------------------------------------------- colonnes
    colonnes = [-18.4, -13.8, -9.2, -4.6, -1.95, 1.95, 4.6, 9.2, 13.8, 18.4]
    for xx in colonnes:
        b.box((xx, 20.72, (zbase + 7.72) / 2), (.42, .42, 7.72 - zbase), 'creme_platre')
        # base et chapiteau de ciment
        b.box((xx, 20.72, zbase + .16), (.52, .52, .32), 'gris_ciment')
        b.box((xx, 20.72, 3.88), (.56, .56, .15), 'cour_beton')
        b.box((xx, 20.72, 7.63), (.54, .54, .15), 'cour_beton')
    # poutre de rive de la galerie (au-dessus des colonnes)
    b.box((0.0, 20.72, 7.64), (37.4, .46, .25), 'creme_platre')

    # ------------------------------------------------------- rampe et garde-corps
    balustrade(b, -18.45, -2.02, 20.30, 3.93, .94)
    balustrade(b, 2.02, 18.45, 20.30, 3.93, .94)
    # garde-corps de toiture (plus simple, barreaudage en ciment)
    for xa, xb in ((-18.8, -2.0), (2.0, 18.8)):
        b.box(((xa + xb) / 2, 20.12, 8.55), (xb - xa, .18, .13), 'creme_platre')
        b.box(((xa + xb) / 2, 20.12, 8.10), (xb - xa, .22, .18), 'creme_platre')
        n = int((xb - xa) / .34)
        for i in range(n + 1):
            xx = xa + (xb - xa) * i / n
            b.box((xx, 20.12, 8.32), (.10, .12, .49), 'creme_platre', world_uv=False)
    # murets lateraux de la terrasse
    for xx in (-18.95, 18.95):
        b.box((xx, 26.0, 8.35), (.22, 11.3, .55), 'creme_platre')

    # --------------------------------------------------------------- fenetres
    xs_fenetres = [-16.1, -11.5, -6.9, -2.3, 2.3, 6.9, 11.5, 16.1]
    for i, xx in enumerate(xs_fenetres):
        fenetre(b, xx, 1.72, 1.80, 1.58, 'glass' if i % 2 == 0 else 'louver', 23.0)
        fenetre(b, xx, 5.24, 1.80, 1.58, 'louver' if i % 2 == 0 else 'glass', 23.0)
    # portes d'entree centrales (bois, double battant)
    for s in (-1, 1):
        b.box((s * .45, 22.92, 1.47), (.86, .115, 2.36), 'bois_vieux', world_uv=False)
        # panneaux moulures
        for zz in (0.80, 1.43, 2.08):
            b.box((s * .45, 22.85, zz), (.66, .035, .50), 'bois_vieux', world_uv=False)
            b.box((s * .45, 22.825, zz), (.52, .028, .36), 'bois_vieux', world_uv=False)
    b.box((0.0, 22.92, 2.72), (1.92, .13, .27), 'ocre_platre')
    b.box((0.0, 22.84, 1.32), (.025, .05, .40), 'serrurerie')
    # seuil de l'escalier central
    for i, dep in enumerate((.42, .84)):
        b.box((0.0, 19.82 - i * .38, .27 - .085 * (i + 1) / 2), (4.30 - i * .45, dep, .16 + .085 * (i + 1)), 'cour_beton')

    # ----------------------------------------------------------- toit / annexes
    # escalier d'acces en toiture (cage de beton)
    b.box((13.1, 27.6, 9.20), (4.5, 4.6, 2.20), 'creme_platre')
    b.box((13.1, 27.6, 10.34), (4.9, 5.0, .20), 'cour_beton')
    b.box((13.1, 25.28, 8.97), (.88, .10, 1.76), 'bois_vieux', world_uv=False)
    b.box((13.1, 25.205, 9.90), (1.1, .08, .16), 'cour_beton')
    # reservoirs à eau sur le toit
    for xc, yc, mat in [(-12.8, 27.8, 'plastique_noir'), (-10.5, 27.8, 'plastique_noir')]:
        b.box((xc, yc, 8.28), (1.60, 1.60, .32), 'gris_ciment')
        b.rod((xc, yc, 8.42), (xc, yc, 10.22), .62, mat, segs=16)
        for zz in (8.55, 9.15, 9.75, 10.15):
            b.rod((xc, yc, zz), (xc, yc, zz + .06), .67, mat, segs=16, caps=False)
    # tuyau d'eveier de toiture, gouttiere et descente
    b.box((0.0, 19.86, 7.60), (39.0, .11, .12), 'acier_galva')
    for xx in (-18.9, 18.9):
        b.rod((xx, 19.86, 7.55), (xx, 19.86, .25), .052, 'acier_galva', segs=8)
        b.box((xx, 19.86, 7.44), (.22, .16, .17), 'acier_galva')
    # quelques fils electriques noirs sous la galerie
    for zc in (3.42, 3.48):
        for i in range(-17, 17):
            xa = i * 1.07; xb = (i + 1) * 1.07
            za = zc - .05 * math.sin(math.pi * (i % 16) / 16)
            zb = zc - .05 * math.sin(math.pi * ((i + 1) % 16) / 16)
            b.rod((xa, 21.10, za), (xb, 21.10, zb), .012, 'plastique_noir', segs=5, caps=False)
    b.finish()


def maison_fenetre(b, xc, y0, zc, w, h, style='bois'):
    yf = y0 - 0.014
    # fond sombre
    b.box((xc, yf, zc), (w, .030, h), 'nuit_interieur', world_uv=False)
    # cadre beton / bois use
    for xx in (xc - w / 2 - .055, xc + w / 2 + .055):
        b.box((xx, y0 - .055, zc), (.11, .09, h + .15), 'bois_vieux', world_uv=False)
    for zz in (zc - h / 2 - .05, zc + h / 2 + .05):
        b.box((xc, y0 - .055, zz), (w + .22, .09, .10), 'bois_vieux', world_uv=False)
    # appui ciment
    b.box((xc, y0 - .11, zc - h / 2 - .12), (w + .36, .22, .10), 'cour_beton', world_uv=False)
    if style == 'bois':
        # deux volets de bois plein avec lames
        for s in (-1, 1):
            xx = xc + s * w * .25
            b.box((xx, yf - .038, zc), (w * .47, .036, h - .04), 'bois_vieux', world_uv=False, tile=1.4)
            for z in [zc - h / 2 + .12 + i * .15 for i in range(int((h - .2) / .15))]:
                b.box((xx, yf - .064, z), (w * .43, .025, .032), 'bois_vieux', world_uv=False, tile=1.4)
            b.box((xx, yf - .085, zc), (.024, .03, h - .08), 'serrurerie', world_uv=False)
    elif style == 'grille':
        b.box((xc, yf - .02, zc), (w - .08, .014, h - .08), 'vitre', world_uv=False)
        for i in range(4):
            b.box((xc - w * .33 + i * w * .22, yf - .075, zc), (.025, .028, h), 'serrurerie', world_uv=False)
        for zz in (zc - h * .30, zc, zc + h * .30):
            b.box((xc, yf - .055, zz), (w, .028, .025), 'serrurerie', world_uv=False)
    elif style == 'rideau':
        # volet roulant ou rideau verdatre non entretenu
        b.box((xc, yf - .03, zc), (w - .10, .025, h - .09), 'vert_delave', world_uv=False, tile=1.2)
        for i in range(int(h / .16)):
            zz = zc - h / 2 + .10 + i * .16
            b.box((xc, yf - .055, zz), (w - .12, .022, .03), 'gris_ciment', world_uv=False)
    elif style == 'casse':
        # vitre sombre + morceau de contreplaque
        b.box((xc, yf - .02, zc), (w - .07, .016, h - .07), 'vitre', world_uv=False)
        b.box((xc - w * .20, yf - .055, zc - h * .14), (w * .46, .02, h * .46), 'papier_mache', world_uv=False, tile=.8)
        b.box((xc + w * .26, yf - .055, zc + h * .20), (.026, .03, h), 'serrurerie', world_uv=False)


def maison(b, x0, x1, y0, y1, h, wall_mat, roof_mat, door_x, windows, porch=False,
           porte_mat='bois_vieux', gouttiere=True):
    w = x1 - x0; d = y1 - y0; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    # soubassement / terrasse
    b.box((cx, cy - .08, .125), (w + .28, d + .30, .25), 'cour_beton')
    # murs
    b.box((cx, cy, .25 + (h - .25) / 2), (w, d, h - .25), wall_mat)
    # bandeau superieur en beton
    b.box((cx, cy, h + .02), (w + .10, d + .10, .16), 'cour_beton')
    # toit a deux pans en tole ondulee
    rise = .68 + .028 * d
    eave = h + .10
    ridge = eave + rise
    xa, xb = x0 - .36, x1 + .36
    ya, yb = y0 - .62, y1 + .62
    ym = (y0 + y1) / 2
    b.quad((xa, ya, eave), (xb, ya, eave), (xb, ym, ridge), (xa, ym, ridge), roof_mat)
    b.quad((xb, yb, eave), (xa, yb, eave), (xa, ym, ridge), (xb, ym, ridge), roof_mat)
    # pignons triangulaires
    b.tri((x0, y0, h - .02), (x0, y1, h - .02), (x0, ym, ridge - .025), wall_mat)
    b.tri((x1, y0, h - .02), (x1, y1, h - .02), (x1, ym, ridge - .025), wall_mat)
    # faîtage
    b.box((cx, ym, ridge + .035), (xb - xa + .06, .22, .12), 'rouille')
    # brisis de tole : chevrons et rive de bois
    for s in (-1, 1):
        yy = ya if s < 0 else yb
        b.box((cx, yy, eave - .025), (xb - xa + .08, .085, .085), 'bois_vieux')
    # quelques tôles plus rouillees / plus claires posees en reprise
    if (hash((x0, y0)) % 3) == 0:
        b.quad((x0 + w * .15, ya - .006, eave + .012), (x0 + w * .55, ya - .006, eave + .012),
               (x0 + w * .55, ym + .1, ridge + .008), (x0 + w * .15, ym + .1, ridge + .008),
               'tole_grise' if roof_mat == 'tole_rouille' else 'tole_rouille')
    # gouttiere et descente
    if gouttiere:
        b.rod((x0 - .30, ya - .035, eave - .08), (x1 + .30, ya - .035, eave - .08), .058, 'acier_galva', segs=8)
        b.rod((x1 + .14, ya - .035, eave - .10), (x1 + .14, y0 - .09, .25), .043, 'acier_galva', segs=8)
    # porte d'entree
    z0 = .25; hd = 2.02; wd = .96
    b.box((door_x, y0 - .015, z0 + hd / 2), (wd, .10, hd), porte_mat, world_uv=False, tile=1.6)
    # cadre de porte en beton
    b.box((door_x, y0 - .06, z0 + hd + .065), (wd + .26, .10, .13), 'cour_beton')
    for s in (-1, 1):
        b.box((door_x + s * (wd / 2 + .065), y0 - .055, z0 + hd / 2 + .03), (.11, .10, hd + .12), 'cour_beton')
    # panneaux de porte pour un peu de relief
    for zz in (z0 + .52, z0 + 1.05, z0 + 1.58):
        b.box((door_x, y0 - .075, zz), (wd - .23, .022, .39), porte_mat, world_uv=False, tile=1.6)
    b.box((door_x + wd * .34, y0 - .09, z0 + .98), (.045, .04, .13), 'serrurerie', world_uv=False)
    b.box((door_x - .20, y0 - .085, z0 + 1.12), (.20, .025, .10), 'serrurerie', world_uv=False)
    # fenetres demandees : (xc, w, style)
    for xc, fw, sty in windows:
        maison_fenetre(b, xc, y0, 1.48, fw, 1.12, sty)
    # fenetres laterales sur les maisons isolees (cote rue)
    if y1 - y0 > 9.5:
        for side_x, sx in ((x1, 1), (x0, -1)):
            b.box((side_x + sx * .012, ym + 1.9, 1.64), (.02, 1.20, 1.02), 'nuit_interieur', world_uv=False)
            for zz in (1.07, 2.20):
                b.box((side_x + sx * .035, ym + 1.9, zz), (.065, 1.30, .085), 'bois_vieux', world_uv=False)
            for yy in (ym + 1.28, ym + 2.52):
                b.box((side_x + sx * .035, yy, 1.64), (.065, .085, 1.2), 'bois_vieux', world_uv=False)
    # petit auvent / perron pour deux maisons
    if porch:
        wx = w * .58; px0 = cx - wx / 2; px1 = cx + wx / 2; py = y0 - 1.35
        b.box((cx, y0 - .67, .13), (wx, 1.30, .14), 'cour_beton')
        for xx in (px0 + .12, px1 - .12):
            b.rod((xx, py + .12, .2), (xx, py + .12, 2.55), .060, 'bois_vieux', segs=8)
        b.quad((px0 - .10, py - .04, 2.48), (px1 + .10, py - .04, 2.48),
               (px1 + .10, y0 - .02, 2.78), (px0 - .10, y0 - .02, 2.78), roof_mat)
        b.box((cx, py + .02, 2.455), (wx + .18, .075, .075), 'bois_vieux')
    return ridge


def build_houses():
    b = Build('LYCEE_Maisons', bevel=0.012)
    # ---------------- rangée OUEST (entre la rue et le lycée) ----------------
    # W1 : ocre delave, toit rouille, perron
    maison(b, -34.6, -25.0, 0.8, 11.2, 3.10, 'parpaing_ocre', 'tole_rouille', -30.7,
           [(-27.3, 1.05, 'bois'), (-33.0, 0.95, 'grille')], porch=True, porte_mat='bois_vieux')
    # W2 : ciment gris, volets bleus, toit gris
    maison(b, -34.8, -24.7, 12.6, 22.6, 3.48, 'parpaing_base', 'tole_grise', -31.2,
           [(-27.1, 1.10, 'rideau'), (-32.9, 1.05, 'bois')], porch=False, porte_mat='plastique_bleu')
    # W3 : vieux rose, toit tres rouille, fenetre condamnee
    maison(b, -34.6, -24.1, 24.4, 35.8, 3.00, 'parpaing_rose', 'tole_rouille', -30.3,
           [(-27.2, 0.96, 'casse'), (-32.8, 1.10, 'grille')], porch=False, porte_mat='vert_delave')
    # ---------------- rangée EST ----------------------------------------------
    # E1 : bleu-vert delave, perron
    maison(b, 24.2, 34.0, 0.9, 10.8, 3.15, 'parpaing_bleu', 'tole_rouille', 26.8,
           [(31.5, 1.10, 'grille'), (28.7, .95, 'bois')], porch=True, porte_mat='bois_vieux')
    # E2 : murs cremes salis / ciment, toiture grise
    maison(b, 24.8, 34.7, 12.5, 23.0, 3.52, 'parpaing_base', 'tole_grise', 27.5,
           [(31.6, 1.12, 'bois'), (29.1, .92, 'rideau')], porch=False, porte_mat='rouille')
    # E3 : vert delave, volets, porte sombre
    maison(b, 24.1, 33.8, 24.8, 36.0, 3.05, 'parpaing_vert', 'tole_rouille', 27.0,
           [(31.0, 1.05, 'bois'), (29.0, .95, 'casse')], porch=False, porte_mat='bois_vieux')

    # petits murets de cloture basse des maisons (devant la rue, trous et portails)
    # W1 : mur bas devant avec portillon ouvert
    for xa, xb in [(-34.9, -33.1), (-30.7, -24.7)]:
        wall(b, xa, xb, -0.12, 0.06, 0.0, .92, 'parpaing_base')
        wall(b, xa, xb, -0.16, 0.10, .92, 1.00, 'cour_beton')
    # E1 : mur bas degrade
    for xa, xb in [(24.0, 25.8), (27.9, 34.2)]:
        wall(b, xa, xb, -0.12, 0.06, 0.0, .88, 'parpaing_base')
    # tas de parpaings et gravats contre le mur ouest
    for i in range(6):
        xx = -24.8 - (i % 3) * .42; zz = .10 + (i // 3) * .22
        b.box((xx, .8, zz), (.38, .20, .21), 'parpaing_base', rot=(.04 if i % 2 else -.025))
    b.finish()


def add_leaf_cloud(b, rnd, center, rx, ry, rz, n, lmin=.22, lmax=.44, shell=.35,
                   mats=('feuille_fonce', 'feuille_moyenne', 'feuille_claire'), weights=(.38, .42, .20)):
    cx, cy, cz = center
    for _ in range(n):
        # direction uniforme sur la sphere
        zz = rnd.uniform(-1, 1); ang = rnd.uniform(0, 2 * math.pi); rr = math.sqrt(max(0, 1 - zz * zz))
        dx, dy = rr * math.cos(ang), rr * math.sin(ang)
        rad = shell + (1 - shell) * rnd.random() ** .55
        p = Vector((cx + dx * rx * rad, cy + dy * ry * rad, cz + zz * rz * rad))
        # feuille en losange, inclinee aleatoirement
        aa = rnd.uniform(0, 2 * math.pi)
        a = Vector((math.cos(aa), math.sin(aa), rnd.uniform(-.55, .55))).normalized()
        rv = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.6, .6)))
        bb = a.cross(rv)
        if bb.length < 1e-4: bb = a.cross(Vector((0, 0, 1)))
        bb.normalize()
        ln = rnd.uniform(lmin, lmax); wd = ln * rnd.uniform(.44, .72)
        q = [p + a * ln * .5, p + bb * wd * .5, p - a * ln * .5, p - bb * wd * .5]
        mat = rnd.choices(mats, weights=weights, k=1)[0]
        b.mesh_face(q, mat, uvs=[(0, .5), (.5, 1), (1, .5), (.5, 0)])


def add_tree(b, x, y, trunk_h, rx, ry, rz, nleaves, seed):
    rnd = random.Random(seed)
    leanx = rnd.uniform(-.5, .5); leany = rnd.uniform(-.4, .4)
    base = Vector((x, y, .03)); top = Vector((x + leanx, y + leany, trunk_h))
    # tronc legerement conique
    b.rod(base, top, .34, 'tronc', r2=.19, segs=12)
    for k in range(4):   # racines / contreforts
        a = k * 1.57 + rnd.random() * .7; d = Vector((math.cos(a), math.sin(a), 0))
        b.rod(base + d * .32 + Vector((0, 0, .0)), base + d * .12 + Vector((0, 0, .52)), .12, 'tronc', r2=.06, segs=7)
    crown = top + Vector((leanx * .8, leany * .8, rz * .55))
    # branches maitresses visibles dans la couronne
    for k in range(7):
        a = k * .9 + rnd.random() * .5
        d = Vector((math.cos(a), math.sin(a), rnd.uniform(-.12, .55))).normalized()
        st = top - Vector((0, 0, rnd.uniform(.1, .9)))
        en = crown + Vector((d.x * rx * rnd.uniform(.55, .9), d.y * ry * rnd.uniform(.55, .9), d.z * rz * rnd.uniform(.25, .7)))
        b.rod(st, en, .095, 'tronc', r2=.028, segs=8)
        # petite touffe de feuilles autour de la branche
        add_leaf_cloud(b, rnd, en, rx * .43, ry * .43, rz * .36, 75, .2, .38, .15)
    # couronne principale
    add_leaf_cloud(b, rnd, crown, rx, ry, rz, nleaves, .24, .47, .40)


def add_bush(b, x, y, rx, ry, rz, n, seed):
    rnd = random.Random(seed)
    add_leaf_cloud(b, rnd, (x, y, rz * .75 + .04), rx, ry, rz, n, .13, .31, .15)
    # quelques rameaux
    for k in range(3):
        a = rnd.uniform(0, 6.28); dx = math.cos(a) * rx * .5; dy = math.sin(a) * ry * .5
        b.rod((x, y, .04), (x + dx, y + dy, rz * 1.25), .025, 'tronc', r2=.008, segs=6)


def add_wire(b, p0, p1, sag, rad=.013, segs=14, mat='plastique_noir'):
    p0 = Vector(p0); p1 = Vector(p1)
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        q0 = p0.lerp(p1, t0); q1 = p0.lerp(p1, t1)
        q0.z -= sag * 4 * t0 * (1 - t0); q1.z -= sag * 4 * t1 * (1 - t1)
        b.rod(q0, q1, rad, mat, segs=6, caps=False)


def build_vegetation():
    b = Build('LYCEE_Vegetation', bevel=0.0)
    # grands manguiers/arbres feconds dans la cour, derriere le mur (comme la reference)
    add_tree(b, -12.4, 6.3, 4.15, 4.55, 4.25, 3.65, 1600, 901)
    add_tree(b, 12.9, 8.6, 3.9, 3.55, 3.45, 3.15, 1100, 902)
    # arbres des arriere-cours des maisons
    add_tree(b, -30.2, 39.1, 3.2, 3.55, 3.4, 2.7, 800, 903)
    add_tree(b, 30.8, 39.4, 3.4, 3.65, 3.5, 2.85, 800, 904)
    add_tree(b, -24.9, 23.3, 2.6, 2.8, 2.8, 2.3, 500, 905)
    # buissons le long des murs et dans les courettes
    for i, (x, y, rx, ry, rz, n) in enumerate([
        (-21.05, .42, .85, .42, .65, 125), (-14.9, .40, .55, .35, .42, 65), (-7.0, .38, .45, .32, .38, 55),
        (8.0, .38, .60, .35, .45, 70), (17.0, .42, .62, .35, .48, 75), (21.1, .42, .9, .43, .68, 130),
        (-19.2, 2.0, .7, .5, .55, 75), (-8.1, 4.2, .9, .5, .65, 80), (8.0, 4.5, .75, .5, .62, 80),
        (18.0, 5.0, .8, .5, .64, 85), (-18.9, 20.5, .9, .6, .72, 95), (19.0, 20.5, .85, .6, .68, 90),
        (23.2, 1.5, .55, .5, .5, 70), (23.4, 23.6, .6, .5, .58, 75), (-22.5, 12.2, .45, .55, .55, 60),
        (-23.4, 24.2, .48, .6, .5, 65), (23.3, 36.9, .6, .6, .55, 65), (-23.7, 37.1, .6, .5, .55, 65),
    ]):
        add_bush(b, x, y, rx, ry, rz, n, 1200 + i)
    # herbes hautes / mauvaises herbes en touffes le long des soubassements
    rnd = random.Random(1310)
    for k in range(60):
        x = rnd.choice([rnd.uniform(-35, 35), rnd.uniform(-24.4, -22.3), rnd.uniform(22.3, 24.4)])
        y = rnd.choice([rnd.uniform(-.15, .08), rnd.uniform(-7.2, -6.8), rnd.uniform(36.2, 42.4)])
        for it in range(5):
            xx = x + rnd.uniform(-.15, .15); yy = y + rnd.uniform(-.12, .12)
            hh = rnd.uniform(.18, .52); ww = rnd.uniform(.04, .09)
            b.mesh_face([(xx - ww, yy, .035), (xx, yy + .015, .035 + hh), (xx + ww, yy, .035),
                         (xx + .02, yy - .03, .035 + hh * .72)], 'feuille_moyenne')
    b.finish()


def build_street_details():
    b = Build('LYCEE_Details', bevel=0.004)
    rnd = random.Random(4242)
    # --- flaques d'eau boueuse et terre humide ---
    for (cx, cy, rx, ry, seed) in [(8.2, -4.4, 1.65, .57, 11), (-13.4, -2.4, 1.75, .48, 12),
                                   (-26.0, -3.4, 1.4, .5, 13), (26.8, -3.1, 1.25, .43, 14),
                                   (33.0, 42.0, 1.2, .6, 15), (0.9, -6.6, 1.0, .32, 16)]:
        rr = random.Random(seed); pts = []
        for i in range(14):
            a = 2 * math.pi * i / 14; k = rr.uniform(.72, 1.0)
            pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k, .0285))
        b.mesh_face(pts, 'eau_sale', uvs=[(p[0] / 2, p[1] / 2) for p in pts])
    # --- cailloux et gravats sur le chemin ---
    for i in range(95):
        x = rnd.uniform(-35, 35); y = rnd.uniform(-7.35, -.25)
        s = rnd.uniform(.035, .13); mat = rnd.choice(['gris_ciment', 'cour_beton', 'gris_ciment', 'rouille', 'parpaing_base'])
        b.box((x, y, .03 + s * .3), (s, s * rnd.uniform(.6, 1.2), s * rnd.uniform(.3, .65)), mat, rot=rnd.uniform(0, 3.14), world_uv=False)
    # --- dechets epars : emballages, papiers, sacs plastiques ---
    for i in range(28):
        x = rnd.uniform(-34.8, 34.8); y = rnd.choice([rnd.uniform(-.9, -.14), rnd.uniform(-7.3, -6.5), rnd.uniform(-6.3, -1.0)])
        mat = rnd.choice(['papier_mache', 'papier_mur', 'tissu_blanc', 'magenta_dechet', 'orange_sec'])
        w = rnd.uniform(.14, .4); d = rnd.uniform(.07, .2)
        b.mesh_face([(x - w, y - d, .04), (x + w, y - d * .7, .041), (x + w * .8, y + d, .04), (x - w * .7, y + d * .9, .039)], mat)
    # --- tas d'ordures contre le mur d'enceinte, coin ouest ---
    tx, ty = -20.0, -.85
    for i in range(28):
        x = tx + rnd.uniform(-1.1, 1.1); y = ty + rnd.uniform(-.40, .40); z = .03 + rnd.uniform(0, .45)
        mat = rnd.choice(['plastique_noir', 'plastique_noir', 'tissu_blanc', 'papier_mache', 'plastique_bleu'])
        sx, sy, sz = rnd.uniform(.15, .45), rnd.uniform(.14, .38), rnd.uniform(.10, .32)
        b.box((x, y, z), (sx, sy, sz), mat, rot=rnd.uniform(0, 3.14), world_uv=False)
    for i in range(5):
        b.box((tx - .8 + i * .35, ty - .2, .14 + (i % 2) * .12), (.36, .3, .12), 'papier_mache', rot=rnd.uniform(-.4, .4))
    # --- poteaux EDF en bois + isolateurs + cables ---
    for px, py in [(-22.7, -1.1), (22.8, -1.1)]:
        b.rod((px, py, .03), (px, py, 6.95), .135, 'bois_vieux', r2=.095, segs=10)
        b.box((px, py, 6.35), (.10, 1.60, .105), 'bois_vieux')
        b.box((px, py, 5.45), (.085, 1.0, .075), 'bois_vieux')
        for off in (-.68, -.34, 0, .34, .68):
            b.rod((px, py + off, 6.40), (px, py + off, 6.58), .052, 'cour_beton', segs=8)
            b.rod((px, py + off, 6.58), (px, py + off, 6.68), .038, 'acier_galva', segs=8)
        # bandes de ferraillage / affiche delavee sur le poteau
        b.box((px, py - .125, 1.65), (.32, .018, .42), 'papier_mur')
    # cables entre poteaux (3 conducteurs + un cable telephonique plus bas)
    for off in (-.68, -.34, 0):
        add_wire(b, (-22.7, -1.1 + off, 6.60), (22.8, -1.1 + off, 6.60), .95, .013, 18)
    add_wire(b, (-22.7, -1.1, 5.55), (22.8, -1.1, 5.55), 1.15, .025, 16)
    # descentes de service vers les maisons
    add_wire(b, (-22.7, -1.1, 6.60), (-30.2, .8, 3.62), .45, .012, 10)
    add_wire(b, (22.8, -1.1, 6.60), (30.0, .9, 3.67), .50, .012, 10)
    # --- ligne a linge entre les maisons de l'ouest ---
    ly = 23.35; lz = 2.58
    for px in (-34.3, -25.1):
        b.rod((px, ly, .03), (px, ly, 2.74), .045, 'bois_vieux', segs=8)
        b.box((px, ly, .12), (.24, .24, .18), 'cour_beton')
    add_wire(b, (-34.3, ly, lz), (-25.1, ly, lz), .24, .011, 12)
    for i, (x0, x1, ztop, col, seed) in enumerate([(-32.7, -31.6, 2.40, 'tissu_bleu', 1), (-31.3, -30.5, 2.35, 'tissu_blanc', 2),
                                                  (-30.1, -28.6, 2.32, 'tissu_rouge', 3), (-28.3, -27.7, 2.28, 'tissu_jaune', 4),
                                                  (-27.4, -26.4, 2.32, 'tissu_blanc', 5)]):
        rr = random.Random(seed); zb = ztop - rr.uniform(.55, .90)
        pts = [(x0, ly - .02, ztop), (x1, ly - .02, ztop + .01), (x1 + .05, ly - .03, zb), (x0 - .05, ly - .02, zb - .02)]
        b.mesh_face(pts, col)
        for xx, zz in ((x0, ztop), (x1, ztop)):
            b.box((xx, ly - .02, zz), (.03, .035, .12), 'bois_vieux', world_uv=False)
    # --- bidons d'eau en plastique dans les courettes ---
    for (tx, ty, col) in [(34.05, 11.65, 'plastique_vert_fonce'), (-23.9, 37.4, 'plastique_noir')]:
        b.box((tx, ty, .12), (.74, .74, .22), 'cour_beton')
        b.rod((tx, ty, .22), (tx, ty, 1.42), .41, col, segs=16)
        for zz in (.35, .85, 1.30):
            b.rod((tx, ty, zz), (tx, ty, zz + .045), .445, col, segs=16, caps=False)
        b.rod((tx, ty, 1.42), (tx, ty, 1.48), .18, col, segs=12)
        # robinet
        b.rod((tx + .40, ty, .45), (tx + .55, ty, .45), .04, 'acier_galva', segs=8)
        b.box((tx + .55, ty, .39), (.045, .12, .13), 'acier_galva')
    # --- vieux pneu use contre la maison E1 ---
    tc = Vector((23.95, 11.9, .27))
    for i in range(16):
        a0 = 2 * math.pi * i / 16; a1 = 2 * math.pi * (i + 1) / 16
        p0 = tc + Vector((math.cos(a0) * .36, 0, math.sin(a0) * .36)); p1 = tc + Vector((math.cos(a1) * .36, 0, math.sin(a1) * .36))
        b.rod(p0, p1, .105, 'pneu_noir', segs=8, caps=False)
    # --- petits bancs de ciment dans la cour ---
    for (bx, by, ln, rot) in [(-8.7, 10.0, 1.9, 0.0), (9.1, 13.5, 1.9, math.pi / 2)]:
        for k, off in enumerate((-.65, .65)):
            b.box((bx + math.cos(rot) * off, by + math.sin(rot) * off, .24), (ln if rot == 0 else .35, .35 if rot == 0 else ln, .42), 'cour_beton')
        b.box((bx, by, .49), (ln + .2 if rot == 0 else .45, .48 if rot == 0 else ln + .2, .10), 'cour_beton')
    # --- mâts et drapeaux ivoiriens ---
    for (px, py) in [(-3.0, 18.9), (3.0, 18.9)]:
        b.rod((px, py, .05), (px, py, 7.15), .05, 'acier_galva', segs=10)
        b.rod((px, py, 7.15), (px, py, 7.29), .09, 'acier_galva', segs=10)
        b.box((px, py, .10), (.35, .35, .20), 'cour_beton')
        x0 = px + .07; x1 = px + 1.65
        for j, mat in enumerate(['orange_sec', 'tissu_blanc', 'flag_vert']):
            # legerement ondule
            z0, z1 = 5.95, 6.98
            xa = x0 + j * .53; xb = x0 + (j + 1) * .53
            b.mesh_face([(xa, py, z0), (xb, py, z0 + .035 * (j + 1) / 3), (xb, py, z1 + .035), (xa, py, z1)],
                        mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        break  # un seul drapeau suffit, l'autre mat reste nu
    # --- affiches dechirees sur le mur de cloture (affiches d'ecole / avis) ---
    for (cx, zc, w, h) in [(-8.0, 1.73, .46, .61), (-13.4, 1.55, .32, .46), (-17.5, 1.15, .5, .68)]:
        b.box((cx, -.226, zc), (w, .012, h), 'papier_mur')
        # bandes d'impression simples pour suggerer un texte
        for i in range(int(h / .11)):
            b.box((cx - rnd.uniform(-.03, .03), -.235, zc - h * .36 + i * .11), (w * rnd.uniform(.45, .78), .008, .018), 'gris_ciment')
        b.box((cx + w * .32, -.237, zc - h * .30), (.05, .008, .12), 'rouille')
    b.finish()


def build_ground():
    g = Build('LYCEE_Sol', bevel=0.0)
    # socle de terre battue du terrain (72 x 50 m)
    g.quad((-35.5, -7.5, 0.012), (35.5, -7.5, 0.012), (35.5, 42.5, 0.012), (-35.5, 42.5, 0.012), 'laterite')
    # bande de chemin poussiereux devant les portails et maisons
    g.quad((-35.5, -7.45, 0.025), (35.5, -7.45, 0.025), (35.5, 0.0, 0.025), (-35.5, 0.0, 0.025), 'laterite_claire')
    # cour d'ecole en terre tassee claire
    g.quad((-22.0, 0.0, 0.033), (22.0, 0.0, 0.033), (22.0, 20.1, 0.033), (-22.0, 20.1, 0.033), 'laterite_claire')
    # dalle de sol du batiment scolaire
    wall(g, -19.8, 19.8, 19.5, 32.5, 0.04, 0.27, 'cour_beton')
    # allee betonnee du portail au batiment
    wall(g, -3.4, 3.4, 0.0, 20.1, 0.036, 0.062, 'cour_beton')
    # joints de dalle de l'allee
    for yy in [1.28 * i for i in range(1, 16)]:
        wall(g, -3.4, 3.4, yy - .012, yy + .012, 0.062, 0.064, 'gris_ciment')
    # bandes de bordure le long de l'allee
    for sx in (-1, 1):
        wall(g, sx * 3.4 - .10, sx * 3.4 + .10, 0.0, 20.1, 0.032, 0.085, 'cour_beton')
    # pelouses de la cour
    for x0, x1 in [(-18.6, -4.6), (4.6, 18.6)]:
        wall(g, x0, x1, 4.2, 19.2, 0.034, 0.05, 'herbe')
        # bordure ciment
        for yy in (4.2, 19.2):
            wall(g, x0, x1, yy - .09, yy + .09, 0.032, 0.09, 'cour_beton')
        for xx in (x0, x1):
            wall(g, xx - .09, xx + .09, 4.2, 19.2, 0.032, 0.09, 'cour_beton')
    g.finish()


build_ground()
build_gate()
build_school()
build_houses()
build_vegetation()
build_street_details()


# ---------------------------------------------------------------------------
# 6. Export GLB (uniquement le quartier) et eclairage d'apercu dans le .blend
# ---------------------------------------------------------------------------
def export_glb():
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in COL.objects:
        if o.type == 'MESH':
            o.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in COL.objects if o.type == 'MESH')
    fp = str(ROOT / 'Lycee_Moderne_Quartier.glb')
    bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_image_format='AUTO')
    print('GLB_OK', fp, flush=True)


def setup_preview_scene():
    # Ciel HDRI et lumiere du jour
    w = bpy.data.worlds.new('Ciel Abidjan - jour'); w.use_nodes = True; S.world = w
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeBackground')
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    hdr = bpy.data.images.load(str(TEX / 'kloofendal_48d_partly_cloudy_puresky_2k.hdr'))
    hdr.pack(); env.image = hdr
    nt.links.new(env.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = .70
    ld = bpy.data.lights.new('Soleil Abidjan', 'SUN'); ld.energy = 3.4; ld.angle = .033
    lo = bpy.data.objects.new('Soleil Abidjan', ld); RENDU.objects.link(lo)
    lo.location = (15, -13, 20)
    lo.rotation_euler = (Vector((0, 3, 1.5)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
    # grand sol de contexte, uniquement pour les apercus (hors GLB) : latérite à grande échelle
    me = bpy.data.meshes.new('Apercu_sol_etendu')
    me.from_pydata([(-400, -400, -.035), (400, -400, -.035), (400, 400, -.035), (-400, 400, -.035)], [], [(0, 1, 2, 3)])
    me.materials.append(M['laterite']); me.update()
    uvp = me.uv_layers.new(name='UVMap')
    uvp.data[0].uv = (0, 0); uvp.data[1].uv = (24, 0); uvp.data[2].uv = (24, 24); uvp.data[3].uv = (0, 24)
    ob = bpy.data.objects.new('Apercu_sol_etendu', me); RENDU.objects.link(ob)
    # cameras de presentation
    cams = [('Camera_Portail', (2.2, -20.5, 2.40), (2.2, 3.0, 2.95), 26),
            ('Camera_Quartier', (43, -36, 26), (0, 7, 3.0), 38),
            ('Camera_Rue_Maisons', (-26.5, -17.5, 2.25), (-27.5, 5.0, 2.4), 24),
            ('Camera_Cour', (2.4, 1.6, 2.25), (0.0, 15.0, 3.3), 27)]
    for nm, loc, tgt, lens in cams:
        cd = bpy.data.cameras.new(nm); cd.lens = lens
        co = bpy.data.objects.new(nm, cd); RENDU.objects.link(co)
        co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        if nm == 'Camera_Portail': S.camera = co
    S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = True; S.cycles.device = 'CPU'
    S.render.resolution_x = 1280; S.render.resolution_y = 768; S.render.resolution_percentage = 100
    S.render.image_settings.file_format = 'PNG'
    S.view_settings.view_transform = 'AgX'


export_glb()
setup_preview_scene()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'Lycee_Moderne_Quartier.blend'), compress=True)
print('STEP5_OK')
