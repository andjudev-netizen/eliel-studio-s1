"""Construit la maquette 3D de la carte de Kôléva (V7) dans Blender 5.3.

La silhouette vient du contour extérieur de References/Koleva_V7_reference.png.
Le relief est une série de huit terrasses taillées par distance à la côte ;
la planche imprimée (rues, étiquettes, lagunes peintes) sert de texture de surface.
Sortie : Koleva_V7.blend + Koleva_V7.glb + caméras, lumières et monde d'aperçu.
"""
from pathlib import Path
import json
import math
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'carte_koleva_contours.json').read_text(encoding='utf-8'))
W, H = DATA['width'], DATA['height']
PX = float(DATA['px_to_m'])
BX, BY, BW, BH = DATA['emprise_px']
OX = W / 2.0
OY = BY + BH / 2.0
IMG_PATH = ROOT / 'References' / 'Koleva_V7_reference.png'

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = 'METRIC'
S.unit_settings.scale_length = 1.0
S.unit_settings.length_unit = 'METERS'


def W2(px, py):
    """pixel de l'image de référence -> mètres Blender (x vers l'est, y vers le nord)."""
    return ((px - OX) * PX, (OY - py) * PX)


def srgb(r, g, b):
    def c(v):
        v = v / 255.0
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return (c(r), c(g), c(b), 1.0)


def mat_simple(name, color, rough=.6, metal=0.0, emission=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = color
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if emission is not None and 'Emission Color' in bs.inputs:
        bs.inputs['Emission Color'].default_value = emission
        bs.inputs['Emission Strength'].default_value = strength
    m.use_backface_culling = False
    m.diffuse_color = color
    return m


# --- Collections ------------------------------------------------------------
COL = bpy.data.collections.new('CARTE_KOLEVA_V7')
S.collection.children.link(COL)
COL_DECOR = bpy.data.collections.new('CARTE_TITRES_ET_REPERES')
COL.children.link(COL_DECOR)
RENDU = bpy.data.collections.new('RENDU')
S.collection.children.link(RENDU)

# --- Matières ----------------------------------------------------------------
MAT_TETE = bpy.data.materials.new('Koleva_Planche_imprimee'); MAT_TETE.use_nodes = True
nt = MAT_TETE.node_tree
bs = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
tex = nt.nodes.new('ShaderNodeTexImage')
img = bpy.data.images.load(str(IMG_PATH)); img.name = 'Koleva_V7_planche_source'
img.colorspace_settings.name = 'sRGB'
tex.image = img
tex.interpolation = 'Linear'; tex.extension = 'EXTEND'
nt.links.new(tex.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = .63
bs.inputs['Metallic'].default_value = .08
if 'Emission Color' in bs.inputs:
    nt.links.new(tex.outputs['Color'], bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value = .10
MAT_TETE.use_backface_culling = False

MAT_FALAISE = mat_simple('Koleva_Falaise_ardoise', srgb(29, 37, 46), rough=.78, metal=.12)
MAT_MER = mat_simple('Koleva_Mer_nocturne', srgb(6, 12, 22), rough=.36, metal=.22)
MAT_IVOIRE = mat_simple('Koleva_Ivoire_emissif', srgb(242, 237, 221), rough=.5,
                        emission=srgb(255, 243, 220), strength=1.5)
MAT_ARGENT = mat_simple('Koleva_Gris_texte', srgb(173, 184, 195), rough=.55,
                        emission=srgb(173, 184, 195), strength=.55)
MAT_OR = mat_simple('Koleva_Or_repere', srgb(255, 186, 42), rough=.25, metal=.35,
                    emission=srgb(255, 166, 26), strength=2.4)
MAT_LIGNE = mat_simple('Koleva_Ligne_eau', srgb(30, 54, 68), rough=.45, metal=.15,
                       emission=srgb(17, 38, 52), strength=.25)


def obj_from(name, verts, faces, uvs=None, mats=None, face_mats=None, collection=COL):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update(calc_edges=True)
    if mats:
        for m in mats: me.materials.append(m)
    if face_mats is not None:
        for p, mi in zip(me.polygons, face_mats): p.material_index = mi
    if uvs is not None:
        uv = me.uv_layers.new(name='UVMap')
        for li, loop in enumerate(me.loops):
            uv.data[li].uv = uvs[loop.vertex_index]
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


# --- 1. Mer -----------------------------------------------------------------
ocean_verts = [(-30000, -30000, 0), (30000, -30000, 0), (30000, 30000, 0), (-30000, 30000, 0)]
ob_mer = obj_from('Koleva_Mer', ocean_verts, [(0, 1, 2, 3)], mats=[MAT_MER])
# --- 2. Terrasses ------------------------------------------------------------
z_prev = 0.0
layer_objs = []
for lev in DATA['levels']:
    li = lev['level']; z = float(lev['z_m']); z_prev = 0.0 if li == 0 else float(DATA['levels'][li - 1]['z_m'])
    verts = []; uvs = []; faces = []; fmat = []
    for poly in lev['polygons']:
        if len(poly) < 3:
            continue
        p3 = [Vector((W2(px, py)[0], W2(px, py)[1], 0.0)) for px, py in poly]
        tris = tessellate_polygon([p3])
        base = len(verts)
        for px, py in poly:
            wx, wy = W2(px, py)
            verts.append((wx, wy, z)); uvs.append((px / W, 1.0 - py / H))
        for tri in tris:
            a, b, c = tri
            # orientation vers le haut
            va, vb, vc = p3[a], p3[b], p3[c]
            if (vb - va).cross(vc - va).z < 0:
                b, c = c, b
            faces.append((base + a, base + b, base + c)); fmat.append(0)
        # falaises entre ce niveau et le précédent
        bottom = {}
        for i, (px, py) in enumerate(poly):
            wx, wy = W2(px, py); bottom[i] = len(verts)
            verts.append((wx, wy, z_prev)); uvs.append((px / W, 1.0 - py / H))
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            faces.append((base + i, base + j, bottom[j], bottom[i])); fmat.append(1)
    ob = obj_from('Koleva_Relief_%02d_%03dm' % (li, int(z)), verts, faces, uvs,
                  [MAT_TETE, MAT_FALAISE], fmat)
    ob['terrasse'] = li; ob['altitude_m'] = z
    layer_objs.append(ob)
    print('TERRASSE', li, z, len(verts), 'verts', len(faces), 'faces')

# --- 3. Liseré de côte (or) --------------------------------------------------
cu = bpy.data.curves.new('Koleva_Littoral_or', 'CURVE'); cu.dimensions = '3D'
cu.resolution_u = 1; cu.bevel_depth = 4.6; cu.bevel_resolution = 1
sp = cu.splines.new('POLY')
coast_poly = DATA['levels'][0]['polygons'][0]
sp.points.add(len(coast_poly) - 1)
for i, (px, py) in enumerate(coast_poly):
    wx, wy = W2(px, py)
    sp.points[i].co = (wx, wy, float(DATA['levels'][0]['z_m']) + 2.0, 1.0)
sp.use_cyclic_u = True
ob_litt = bpy.data.objects.new('Koleva_Littoral_or', cu); COL_DECOR.objects.link(ob_litt)
cu.materials.append(MAT_OR)

# --- 4. Titre et sous-titre (objets TEXTE 3D) ---------------------------------
def add_text(name, body, font_path, target_width_m, center_px, z, mat,
             extrude=18.0, bevel=0.0, align_y='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    try: cu.font = bpy.data.fonts.load(font_path)
    except Exception as e: print('FONT_FALLBACK', name, e)
    cu.align_x = 'CENTER'; cu.align_y = align_y
    cu.size = 100.0; cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 1
    cu.resolution_u = 4; cu.fill_mode = 'BOTH'; cu.space_character = 1.0
    ob = bpy.data.objects.new(name, cu); COL_DECOR.objects.link(ob)
    cu.materials.append(mat)
    wx, wy = W2(*center_px)
    ob.location = (wx, wy, z)
    bpy.context.view_layer.update()
    d = ob.dimensions
    if d.x > 0:
        f = target_width_m / d.x
        ob.scale = (f, f, f)
    print('TEXTE', name, 'dims', tuple(round(v, 1) for v in ob.dimensions), 'scale', tuple(round(v, 4) for v in ob.scale))
    return ob


add_text('Koleva_Titre', 'KÔLÉVA', 'C:/Windows/Fonts/ariblk.ttf', 300 * PX, (187, 66), 22, MAT_IVOIRE, extrude=16)
add_text('Koleva_SousTitre', "CARTE DE L'ÎLE / 07", 'C:/Windows/Fonts/arialbd.ttf', 270 * PX, (186, 121), 16, MAT_ARGENT, extrude=7)
add_text('Koleva_PiedDeCarte',
         "V7  ·  RELIEF NUMÉRIQUE  ·  12,0 × 7,2 km  ·  49,25 km² DE TERRES  ·  ÉCHELLE PROVISOIRE  ·  1 px = 8 m",
         'C:/Windows/Fonts/arial.ttf', 890 * PX, (1030, 1005), 10, MAT_ARGENT, extrude=3)

# --- 5. Boussole nord ----------------------------------------------------------
cpx, cpy = 1489, 66
cx, cy = W2(cpx, cpy)
# pointe nord en losange avec encoche
rel = [(0, 390), (-150, -190), (-48, -120), (0, -250), (48, -120), (150, -190)]
bv = [(cx + x, cy + y, 12) for x, y in rel]
# épaisseur vers le bas : extrusion simple
bv += [(x, y, 0) for x, y, _ in bv]
bn = len(rel)
bf = [tuple(range(bn))] + [(i, (i + 1) % bn, (i + 1) % bn + bn, i + bn) for i in range(bn)]
bo = obj_from('Koleva_Boussole_N', bv, bf, mats=[MAT_IVOIRE], collection=COL_DECOR)
# la face du dessus est un n-gone concave : Blender la découpe correctement pour le rendu
add_text('Koleva_Boussole_N_lettre', 'N', 'C:/Windows/Fonts/arialbd.ttf', 27 * PX, (1489, 34), 20, MAT_IVOIRE, extrude=5)
# un petit trait vertical sous la pointe
cu2 = bpy.data.curves.new('Koleva_Boussole_trait', 'CURVE'); cu2.dimensions = '3D'; cu2.bevel_depth = 3.0
s2 = cu2.splines.new('POLY'); s2.points.add(1); s2.use_cyclic_u = False
s2.points[0].co = (cx, cy - 300, 12, 1); s2.points[1].co = (cx, cy - 520, 12, 1)
ob2 = bpy.data.objects.new('Koleva_Boussole_trait', cu2); COL_DECOR.objects.link(ob2); cu2.materials.append(MAT_IVOIRE)

# --- 6. Épingle dorée de Cocody (reprise du repère de la référence) ------------
# point dans un polygone (ray casting) pour connaître l'altitude de la terrasse
def point_in_poly(x, y, poly):
    inside = False; n = len(poly); j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def altitude_au_pixel(px, py):
    for lev in reversed(DATA['levels']):
        for poly in lev['polygons']:
            if point_in_poly(px, py, poly):
                return float(lev['z_m'])
    return 0.0


PIN_PX = (903.8, 337.1)
pz = altitude_au_pixel(*PIN_PX)
pxw, pyw = W2(*PIN_PX)
# cercle au sol
def add_ring(name, center_w, z, radius, thick, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = thick; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = i * 2 * math.pi / 64
        sp.points[i].co = (center_w[0] + radius * math.cos(a), center_w[1] + radius * math.sin(a), z, 1)
    ob = bpy.data.objects.new(name, cu); COL_DECOR.objects.link(ob); cu.materials.append(mat)
    return ob

add_ring('Koleva_Pin_anneau_1', (pxw, pyw), pz + 4, 95, 8, MAT_OR)
add_ring('Koleva_Pin_anneau_2', (pxw, pyw), pz + 4, 170, 5, MAT_OR)
# épingle : sphère + pointe (mesh uv sphere + cone)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=70, location=(pxw, pyw, pz + 270))
pin = bpy.context.object; pin.name = 'Koleva_Pin_tete'
for c in list(pin.users_collection): c.objects.unlink(pin)
COL_DECOR.objects.link(pin); pin.data.materials.append(MAT_OR)
# pointe (cône inversé) : Bmesh cone
me = bpy.data.meshes.new('Koleva_Pin_pointe'); import bmesh
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20,
                                       radius1=4.0, radius2=72.0, depth=230.0)
bm.to_mesh(me); bm.free(); me.materials.append(MAT_OR)
po = bpy.data.objects.new('Koleva_Pin_pointe', me); COL_DECOR.objects.link(po)
po.location = (pxw, pyw, pz + 110)

# --- 7. Lignes de bathymétrie (option douce) -----------------------------------
# anneaux discrets autour de la côte, construits à partir du champ de distance de l'image
# (ils sont générés par extraire_carte_koleva.py s'il existe un fichier de bathymétrie)
bathy_path = ROOT / 'carte_koleva_bathymetrie.json'
if bathy_path.exists():
    bd = json.loads(bathy_path.read_text(encoding='utf-8'))
    for k, poly in enumerate(bd.get('contours', [])):
        cu = bpy.data.curves.new('Koleva_Bathy_%02d' % k, 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = 3.2; cu.bevel_resolution = 0
        sp = cu.splines.new('POLY'); sp.points.add(len(poly) - 1); sp.use_cyclic_u = True
        for i, (px, py) in enumerate(poly):
            wx, wy = W2(px, py); sp.points[i].co = (wx, wy, 1.2, 1)
        ob = bpy.data.objects.new('Koleva_Bathy_%02d' % k, cu); COL_DECOR.objects.link(ob)
        cu.materials.append(MAT_LIGNE)

# --- 8. Présentation : monde, lumière, caméras --------------------------------
world = bpy.data.worlds.new('Monde_Koleva_mer_nocturne'); S.world = world; world.use_nodes = True
wn = world.node_tree
bg = next(n for n in wn.nodes if n.bl_idname == 'ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.006, 0.012, 0.024, 1.0); bg.inputs['Strength'].default_value = .35

sun = bpy.data.lights.new('Soleil_Koleva', 'SUN'); sun.energy = 3.2; sun.angle = .045; sun.color = (1.0, .93, .84)
so = bpy.data.objects.new('Soleil_Koleva', sun); RENDU.objects.link(so)
light_dir = Vector((0.30, 0.55, -0.78))     # vient du nord-ouest, éclaire la façade nord de la maquette
so.rotation_euler = light_dir.to_track_quat('-Z', 'Y').to_euler()
fill = bpy.data.lights.new('Contrejour_bleu', 'SUN'); fill.energy = .8; fill.color = (.55, .72, 1.0); fill.angle = .15
fo = bpy.data.objects.new('Contrejour_bleu', fill); RENDU.objects.link(fo)
fo.rotation_euler = Vector((-0.35, -0.45, -0.82)).to_track_quat('-Z', 'Y').to_euler()


def add_cam(name, loc, target, ortho, res):
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = ortho
    cd.clip_start = 10.0; cd.clip_end = 200000.0
    ob = bpy.data.objects.new(name, cd); RENDU.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    ob['resolution_x'] = res[0]; ob['resolution_y'] = res[1]
    return ob


cam_hero = add_cam('Cam_Hero_Relief', (2600, -11000, 19000), (-100, 100, 200), 14850, (1920, 1280))
cam_plan = add_cam('Cam_Plan_V7', (0, 0, 26000), (0, 0, 0), 13300, (1920, 1280))
# la caméra top-down : rotation (0,0,0) regarde vers -Z avec +Y en haut
cam_plan.rotation_euler = (0, 0, 0)
S.camera = cam_hero
S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = True; S.cycles.device = 'CPU'
S.render.resolution_x = 1920; S.render.resolution_y = 1280; S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'
S.render.film_transparent = False
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.name for i in type(S.view_settings).bl_rna.properties['look'].enum_items] else 'None'

# --- 9. Propriétés de la maquette pour contrôle de l'échelle -------------------
S['koleva_reference'] = 'Koleva_V7_reference.png fournie par l utilisateur (1536 x 1024)'
S['koleva_echelle_provisoire'] = '1 pixel = 8 m'
S['koleva_emprise_m'] = '12008 x 7152 m'
S['koleva_surface_terres_km2'] = 49.25
S['koleva_altitudes_symboliques'] = '80 m (côte) à 750 m (sommet), terrasses de 5 à 10 m de hauteur'
S['koleva_avertissement'] = 'Le relief est une interprétation artistique par distance à la côte : aucune altitude réelle mesurée.'

# --- 10. Export GLB de la maquette (sans lumières ni caméras) -------------------
def export_glb():
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in COL.all_objects:
        if o.type in {'MESH', 'CURVE', 'FONT'}: o.select_set(True)
    act = next(o for o in COL.all_objects if o.type == 'MESH')
    bpy.context.view_layer.objects.active = act
    fp = str(ROOT / 'Koleva_V7.glb')
    bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_image_format='AUTO')
    print('GLB_OK', fp)

export_glb()
S.camera = cam_hero

# Vue d'ouverture du fichier : sans ce réglage, le clip du viewport (1 000 m par défaut)
# coupe toute la carte qui s'étend sur 12 000 m et l'écran paraît vide.
def setup_viewports():
    vrot = cam_hero.rotation_euler.to_quaternion()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            for sp in area.spaces:
                if sp.type != 'VIEW_3D':
                    continue
                sp.clip_start = 10.0
                sp.clip_end = 200000.0
                sp.region_3d.view_location = (-100.0, 100.0, 200.0)
                sp.region_3d.view_distance = 30000.0
                sp.region_3d.view_rotation = vrot
                sp.region_3d.view_perspective = 'PERSP'
                sp.shading.type = 'MATERIAL'
                sp.overlay.show_overlays = False
    print('VIEWPORT_OUVERTURE_OK')

setup_viewports()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'Koleva_V7.blend'), compress=True)
print('KOLEVA_V7_OK')
