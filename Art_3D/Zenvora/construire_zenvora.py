"""ZENVORA — moto sportive d'après l'image de référence fournie.

Scène Blender 5.3 entièrement procédurale : carrosserie noir / jaune / rouge / blanc,
optiques LED, roues à bâtons, frein à disque et étrier or, fourche inversée, moteur,
amortisseur à ressort rouge, échappement, selle matelassée et graphismes ZENVORA.
Repère : +X = avant de la moto, +Z = haut, le côté droit (détails visibles) est -Y.
"""
from pathlib import Path
import math
import bpy
import bmesh
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parent
REF = ROOT / 'References' / 'Zenvora_reference.png'
R = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = 'METRIC'
S.unit_settings.scale_length = 1.0
S.unit_settings.length_unit = 'METERS'
COL = bpy.data.collections.new('ZENVORA_MOTO')
S.collection.children.link(COL)
RENDU = bpy.data.collections.new('RENDU_ZENVORA')
S.collection.children.link(RENDU)
ROOT_OB = bpy.data.objects.new('ZENVORA_MOTO', None)
COL.objects.link(ROOT_OB)
ROOT_OB.empty_display_size = .2

COL_NAME = {}
for nm in ('01_ROUES', '02_FREINS_FOURCHE', '03_MOTEUR_CADRE', '04_ECHAPPEMENT',
           '05_CARROSSERIE', '06_SELLE_ARRIERE', '07_COMMANDES', '08_GRAPHISMES', '09_VISSERIE'):
    c = bpy.data.collections.new(nm); COL.children.link(c); COL_NAME[nm] = c


# ---------------------------------------------------------------------------
# Matériaux
# ---------------------------------------------------------------------------
def srgb(r, g, b):
    def c(v):
        v = v / 255.0
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return (c(r), c(g), c(b), 1.0)


def pbr(name, color, metal=0.0, rough=.4, coat=0.0, coat_rough=.03,
        emission=None, e_strength=0.0, bump=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = color
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    for key, val in (('Coat Weight', coat), ('Coat Roughness', coat_rough)):
        if key in bs.inputs: bs.inputs[key].default_value = val
    if emission is not None and 'Emission Color' in bs.inputs:
        bs.inputs['Emission Color'].default_value = emission
        bs.inputs['Emission Strength'].default_value = e_strength
    if bump is not None:
        sc, st, dist, det, rgr = bump
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = sc; noise.inputs['Detail'].default_value = det
        noise.inputs['Roughness'].default_value = rgr
        bn = nt.nodes.new('ShaderNodeBump')
        bn.inputs['Strength'].default_value = st; bn.inputs['Distance'].default_value = dist
        nt.links.new(noise.outputs['Fac'], bn.inputs['Height'])
        nt.links.new(bn.outputs['Normal'], bs.inputs['Normal'])
    m.use_backface_culling = False
    m.diffuse_color = color
    return m


M_NOIR = pbr('ZEN_Noir_obsidienne', srgb(10, 12, 16), metal=.50, rough=.22, coat=.85, coat_rough=.025,
             bump=(180, .035, .0005, 2, .5))
M_NOIR_MAT = pbr('ZEN_Noir_satine', srgb(18, 20, 23), metal=.05, rough=.46, coat=.2,
                 bump=(80, .10, .001, 3, .55))
M_CARBONE = pbr('ZEN_Carbone', srgb(25, 28, 32), metal=.25, rough=.33, coat=.3,
                bump=(160, .28, .0012, 2, .5))
M_JAUNE = pbr('ZEN_Jaune_candy', srgb(255, 184, 0), metal=.04, rough=.32, coat=.45, coat_rough=.025,
              emission=srgb(255, 150, 0), e_strength=.15)
M_ROUGE = pbr('ZEN_Rouge_racing', srgb(190, 2, 3), metal=.04, rough=.30, coat=.50, coat_rough=.025,
              emission=srgb(175, 2, 2), e_strength=.12)
M_BLANC = pbr('ZEN_Blanc_nacre', srgb(205, 207, 199), metal=.28, rough=.28, coat=.7)
M_ARGENT = pbr('ZEN_Argent_peint', srgb(188, 195, 202), metal=.70, rough=.26, coat=.5)
M_CHROME = pbr('ZEN_Chrome', srgb(238, 240, 242), metal=1.0, rough=.08)
M_ALU = pbr('ZEN_Aluminium_brosse', srgb(175, 180, 187), metal=1.0, rough=.25,
            bump=(320, .10, .0006, 3, .6))
M_ACIER = pbr('ZEN_Acier_noir', srgb(30, 34, 40), metal=.88, rough=.28)
M_JANTE = pbr('ZEN_Jante_graphite', srgb(31, 34, 39), metal=.62, rough=.34, coat=.25)
M_FONTE = pbr('ZEN_Fonte_moteur', srgb(69, 74, 80), metal=.82, rough=.44,
              bump=(230, .22, .0007, 3, .6))
M_NOIR_MOTEUR = pbr('ZEN_Moteur_noir', srgb(17, 19, 22), metal=.45, rough=.5,
                    bump=(170, .16, .0008, 3, .6))
M_OR = pbr('ZEN_Or_etrier', srgb(228, 167, 26), metal=.88, rough=.22, coat=.35)
M_CAOUTCHOUC = pbr('ZEN_Caoutchouc', srgb(17, 17, 18), metal=.0, rough=.80,
                   bump=(75, .32, .003, 3, .6))
M_PNEU = pbr('ZEN_Pneu_gomme', srgb(11, 12, 14), metal=.0, rough=.72,
             bump=(95, .45, .0027, 3, .65))
M_CUIR = pbr('ZEN_Sele_cuir', srgb(5, 5, 7), metal=.0, rough=.80, coat=0.0,
             bump=(190, .25, .0012, 4, .6))
M_CUIR_ROUGE = pbr('ZEN_Surpiqure_rouge', srgb(172, 38, 24), metal=.0, rough=.48)
M_ROUGE_TISSU = pbr('ZEN_Tissu_rouge', srgb(180, 28, 18), metal=.0, rough=.56,
                    bump=(260, .2, .0007, 3, .6))
_bs_cuir = next(n for n in M_CUIR.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
if 'Specular IOR Level' in _bs_cuir.inputs:
    _bs_cuir.inputs['Specular IOR Level'].default_value = .22
M_VERRE = pbr('ZEN_Verre_fume', srgb(14, 20, 28), metal=.15, rough=.08, coat=1.0)
M_LED = pbr('ZEN_LED_blanc', srgb(192, 228, 255), metal=.0, rough=.14,
            emission=srgb(125, 195, 255), e_strength=4.5)
M_LED_FROID = pbr('ZEN_LED_glacé', srgb(151, 210, 255), metal=.0, rough=.12,
                  emission=srgb(95, 176, 255), e_strength=3.2)
M_FEU_ROUGE = pbr('ZEN_Feu_arriere', srgb(195, 12, 10), metal=.0, rough=.12,
                  emission=srgb(255, 15, 8), e_strength=6.5)
M_AMBRE = pbr('ZEN_Clignotant_ambre', srgb(250, 119, 6), metal=.0, rough=.16,
              emission=srgb(255, 103, 3), e_strength=4.0)
M_TROU = pbr('ZEN_Trous_disque', srgb(3, 3, 4), metal=.0, rough=.8)


# ---------------------------------------------------------------------------
# Outils de géométrie
# ---------------------------------------------------------------------------
def link_obj(ob, col):
    col.objects.link(ob)
    ob.parent = ROOT_OB
    return ob


def add_mesh(name, verts, faces, mat, col, smooth=False, bevel=0.0, bevel_seg=2,
             recalc=True, solidify=0.0, subsurf=0, bevel_angle=30):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    me.validate(verbose=False)
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me)
        if bm.faces: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(me); bm.free(); me.update()
    for p in me.polygons:
        p.use_smooth = bool(smooth and len(p.vertices) == 4)
    if mat is not None: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); link_obj(ob, col)
    if bevel > 0:
        m = ob.modifiers.new('Chanfreins', 'BEVEL'); m.width = bevel; m.segments = bevel_seg
        m.limit_method = 'ANGLE'; m.angle_limit = R(bevel_angle)
    if solidify > 0:
        m = ob.modifiers.new('Épaisseur', 'SOLIDIFY'); m.thickness = solidify; m.offset = 0
    if subsurf > 0:
        m = ob.modifiers.new('Lissage', 'SUBSURF'); m.levels = subsurf; m.render_levels = subsurf
    return ob


def box(name, center, size, mat, col, rot=(0, 0, 0), bevel=.004, seg=2):
    x, y, z = [s / 2 for s in size]
    loc = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
           (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    rotm = Euler(rot, 'XYZ').to_matrix(); cv = Vector(center)
    vv = [tuple(cv + rotm @ Vector(p)) for p in loc]
    ff = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return add_mesh(name, vv, ff, mat, col, smooth=False, bevel=bevel, bevel_seg=seg)


def box_between(name, p1, p2, depth, thick, mat, col, bevel=.004, roll=0):
    p1 = Vector(p1); p2 = Vector(p2); d = p2 - p1
    if d.length < 1e-6: return None
    q = d.normalized().to_track_quat('X', 'Z')
    q = q @ Euler((0, roll, 0), 'XYZ').to_quaternion()
    c = (p1 + p2) / 2
    xs = d.length / 2; ys = depth / 2; zs = thick / 2
    loc = [(-xs, -ys, -zs), (xs, -ys, -zs), (xs, ys, -zs), (-xs, ys, -zs),
           (-xs, -ys, zs), (xs, -ys, zs), (xs, ys, zs), (-xs, ys, zs)]
    vv = [tuple(c + q @ Vector(p)) for p in loc]
    ff = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return add_mesh(name, vv, ff, mat, col, bevel=bevel)


def cyl_between(name, p1, p2, r1, mat, col, r2=None, segs=18, bevel=0.0, smooth=True):
    p1 = Vector(p1); p2 = Vector(p2); r2 = r1 if r2 is None else r2
    d = p2 - p1
    if d.length < 1e-8: return None
    u = d.normalized()
    h = Vector((0, 1, 0)) if abs(u.y) < .95 else Vector((1, 0, 0))
    e1 = u.cross(h).normalized(); e2 = u.cross(e1).normalized()
    verts = []
    for p, rr in ((p1, r1), (p2, r2)):
        for j in range(segs):
            a = 2 * math.pi * j / segs
            verts.append(tuple(p + e1 * (rr * math.cos(a)) + e2 * (rr * math.sin(a))))
    faces = [tuple(range(segs - 1, -1, -1)), tuple(range(segs, 2 * segs))]
    for j in range(segs):
        k = (j + 1) % segs
        faces.append((j, k, segs + k, segs + j))
    return add_mesh(name, verts, faces, mat, col, smooth=smooth, bevel=bevel)


def revolve_y(name, profile, y0, cx, cz, mat, col, sides=96, smooth=True, bevel=0.0):
    """Révolution autour de l'axe Y (profil fermé (r, y)).

    Le profil est parcouru dans l'ordre fourni puis refermé ; r est le rayon
    dans le plan XZ et y est l'épaisseur axiale.
    """
    n = len(profile); verts = []
    for i in range(sides):
        a = 2 * math.pi * i / sides; ca, sa = math.cos(a), math.sin(a)
        for r, y in profile:
            verts.append((cx + r * ca, y0 + y, cz + r * sa))
    faces = []
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(n):
            nj = (j + 1) % n
            faces.append((i * n + j, ni * n + j, ni * n + nj, i * n + nj))
    return add_mesh(name, verts, faces, mat, col, smooth=smooth, bevel=bevel)


def annulus_y(name, cx, cz, rin, rout, y0, y1, mat, col, sides=96, bevel=.0):
    return revolve_y(name, [(rin, y0), (rout, y0), (rout, y1), (rin, y1)], 0, cx, cz, mat, col, sides, True, bevel)


def ellipsoid(name, center, radii, mat, col, seg=32, rings=16, rot=(0, 0, 0), smooth=True):
    verts = []; faces = []
    for i in range(rings + 1):
        phi = math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg
            verts.append((radii[0] * math.sin(phi) * math.cos(th),
                          radii[1] * math.sin(phi) * math.sin(th),
                          radii[2] * math.cos(phi)))
    for i in range(rings):
        for j in range(seg):
            nj = (j + 1) % seg
            faces.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + nj, i * seg + nj))
    rm = Euler(rot, 'XYZ').to_matrix(); c = Vector(center)
    vv = [tuple(c + rm @ Vector(v)) for v in verts]
    return add_mesh(name, vv, faces, mat, col, smooth=smooth)


def tube_curve(name, pts, radius, mat, col, closed=False, kind='BEZIER', radii=None, res=4):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = res; cu.resolution_u = 10
    if kind == 'BEZIER':
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            bp = sp.bezier_points[i]; bp.co = tuple(p); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    else:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1.0)
    sp.use_cyclic_u = bool(closed)
    ob = bpy.data.objects.new(name, cu); link_obj(ob, col); cu.materials.append(mat)
    return ob


def loft_x(name, stations, mat, col, n=24, exponent=2.4, smooth=True, cap=True, bevel=0.0):
    verts = []; faces = []
    for x, zmin, zmax, hw in stations:
        zc = (zmin + zmax) / 2; hh = (zmax - zmin) / 2
        for j in range(n):
            a = 2 * math.pi * j / n
            cy, sz = math.cos(a), math.sin(a)
            y = math.copysign(abs(cy) ** (2.0 / exponent), cy) * hw
            z = zc + math.copysign(abs(sz) ** (2.0 / exponent), sz) * hh
            verts.append((x, y, z))
    ns = len(stations)
    for i in range(ns - 1):
        for j in range(n):
            k = (j + 1) % n
            faces.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    if cap:
        faces.append(tuple(range(n - 1, -1, -1)))
        faces.append(tuple(range((ns - 1) * n, ns * n)))
    return add_mesh(name, verts, faces, mat, col, smooth=smooth, bevel=bevel)


def bvh_for(ob):
    return BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices],
                                [tuple(p.vertices) for p in ob.data.polygons])


def decal_xz(name, poly, side, base_ob, offset, mat, col, bvh=None, solidify=0.0):
    """Plaque mince appliquée sur le flanc d'un maillage (raycast depuis l'extérieur)."""
    bvh = bvh or bvh_for(base_ob)
    pts = []
    for x, z in poly:
        origin = Vector((x, side * 4.0, z)); d = Vector((0, -side, 0))
        loc, normal, idx, dist = bvh.ray_cast(origin, d)
        if loc is None:
            pts.append((x, side * .20, z))
        else:
            pts.append(tuple(loc + normal * offset))
    p2 = [Vector((x, 0.0, z)) for x, z in poly]
    tris = tessellate_polygon([p2])
    faces = []
    for a, b, c in tris:
        pa, pb, pc = pts[a], pts[b], pts[c]
        # orientation vers l'extérieur du côté
        nrm = (Vector(pb) - Vector(pa)).cross(Vector(pc) - Vector(pa))
        if nrm.y * side < 0: b, c = c, b
        faces.append((a, b, c))
    return add_mesh(name, pts, faces, mat, col, smooth=False, recalc=False, solidify=solidify)


def decal_mirrored(name, poly, base_ob, offset, mat, col, offset_left=None):
    a = decal_xz(name + '_D', poly, -1, base_ob, offset, mat, col)
    b = decal_xz(name + '_G', poly, +1, base_ob, offset if offset_left is None else offset_left, mat, col)
    return a, b


def text_obj(name, body, width, loc, mat, col, font='C:/Windows/Fonts/ariblk.ttf',
             rot=(R(90), 0, 0), extrude=.0, bevel=.0, centered=True):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body
    try: cu.font = bpy.data.fonts.load(font)
    except Exception: pass
    cu.size = 1.0; cu.align_x = 'CENTER' if centered else 'LEFT'; cu.align_y = 'CENTER'
    cu.extrude = extrude; cu.bevel_depth = bevel; cu.resolution_u = 5; cu.fill_mode = 'BOTH'
    cu.space_character = 1.06
    ob = bpy.data.objects.new(name, cu); link_obj(ob, col); cu.materials.append(mat)
    ob.rotation_euler = rot
    bpy.context.view_layer.update()
    if ob.dimensions.x > 0:
        f = width / ob.dimensions.x; ob.scale = (f, f, f)
    ob.location = loc
    return ob


def helix(name, p0, p1, radius, turns, tube_r, mat, col, steps_per_turn=30):
    p0 = Vector(p0); p1 = Vector(p1); u = (p1 - p0).normalized(); L = (p1 - p0).length
    a = Vector((0, 1, 0)).cross(u)
    if a.length < 1e-5: a = Vector((1, 0, 0)).cross(u)
    a.normalize(); b = u.cross(a).normalized()
    N = turns * steps_per_turn
    pts = []
    for i in range(N + 1):
        t = i / N; ang = 2 * math.pi * turns * t
        p = p0 + u * (L * t) + a * (radius * math.cos(ang)) + b * (radius * math.sin(ang))
        pts.append(tuple(p))
    return tube_curve(name, pts, tube_r, mat, col, kind='POLY', res=3)


def disc_dots(name, cx, cz, ys, specs, mat, col, seg=12):
    """Petits disques sombres sur les faces d'un disque de frein (perçages simulés)."""
    verts = []; faces = []
    for y in ys:
        for rr, num, phase in specs:
            for k in range(num):
                a = 2 * math.pi * k / num + phase
                c = Vector((cx + rr * math.cos(a), y, cz + rr * math.sin(a)))
                base = len(verts)
                for j in range(seg):
                    b = 2 * math.pi * j / seg
                    verts.append((c.x + .0065 * math.cos(b), y, c.z + .0065 * math.sin(b)))
                faces.append(tuple(range(base, base + seg)))
    return add_mesh(name, verts, faces, mat, col, smooth=False, recalc=False)


# ---------------------------------------------------------------------------
# ROUES
# ---------------------------------------------------------------------------
FRONT = (0.690, 0.322)
REAR = (-0.675, 0.322)
FRONT_R = 0.322
REAR_R = 0.322


def wheel_rim(name, cx, cz, rear=False):
    yw = 0.065 if rear else 0.055
    # pneu : tore à méplat, profil elliptique
    Rc = .268; a = .054; b = yw
    prof = []
    for j in range(40):
        v = 2 * math.pi * j / 40
        prof.append((Rc + a * math.cos(v), b * math.sin(v)))
    add_mesh_ob = revolve_y(name + '_Pneu', prof, 0, cx, cz, M_PNEU, COL_NAME['01_ROUES'], sides=144)
    # flancs : deux rainures très fines (petits anneaux noirs mats)
    for k, yy in enumerate((-.038, -.018, .018, .038) if not rear else (-.045, -.021, .021, .045)):
        if abs(yy) > yw - .003: continue
        rr = math.sqrt(max(.0001, 1 - (yy / b) ** 2)) * a + Rc
        prof2 = [(rr - .0013, yy - .0014), (rr + .0013, yy - .0014),
                 (rr + .0013, yy + .0014), (rr - .0013, yy + .0014)]
        revolve_y(name + '_Rainure_%d' % k, prof2, 0, cx, cz, M_TROU, COL_NAME['01_ROUES'], sides=144)
    # jante : cerclage creusé
    prof_rim = [(.201, -.061), (.222, -.064), (.232, -.054), (.232, .054),
                (.222, .064), (.201, .061), (.197, .051), (.197, -.051)]
    revolve_y(name + '_Jante', prof_rim, 0, cx, cz, M_JANTE, COL_NAME['01_ROUES'], sides=120, bevel=.0015)
    # liserés rouge sur les deux bords de jante
    for s in (-1, 1):
        la = s * (.0605 if s < 0 else .0605)
        # rectangle fermé (r, y)
        rr0, rr1 = .2275, .2330
        profile = [(rr0, la), (rr1, la), (rr1, la + s * .0038), (rr0, la + s * .0038)]
        revolve_y(name + '_Liseré_rouge_' + ('D' if s < 0 else 'G'), profile, 0, cx, cz,
                  M_ROUGE, COL_NAME['01_ROUES'], sides=120)
    # moyeu
    hubp = [(.020, -.077 if rear else -.067), (.046, -.072 if rear else -.062),
            (.058, -.046), (.058, .046), (.046, .072 if rear else .062), (.020, .077 if rear else .067)]
    revolve_y(name + '_Moyeu', hubp, 0, cx, cz, M_FONTE, COL_NAME['01_ROUES'], sides=48, bevel=.002)
    # axe et écrous
    axa = .155 if rear else .102
    cyl_between(name + '_Axe', (cx, -axa, cz), (cx, axa, cz), .0135, M_ACIER, COL_NAME['01_ROUES'], segs=18)
    for s in (-1, 1):
        y1 = s * (axa + .001); y2 = s * (axa + .021)
        cyl_between(name + '_Écrou_axe_' + ('D' if s < 0 else 'G'), (cx, y1, cz), (cx, y2, cz),
                    .023, M_ARGENT, COL_NAME['01_ROUES'], segs=6)
        cyl_between(name + '_Capuchon_' + ('D' if s < 0 else 'G'), (cx, y2, cz), (cx, y2 + s * .007, cz),
                    .015, M_OR, COL_NAME['01_ROUES'], segs=18)
    # bâtons en Y, 5 branches
    verts = []; faces = []
    arm = [(.042, .004), (.080, .011), (.155, .034), (.218, .062),
           (.218, .029), (.160, .002), (.090, -.011), (.042, -.010)]
    for k in range(5):
        ang = k * 2 * math.pi / 5 + .18
        ca, sa = math.cos(ang), math.sin(ang)
        for sign in (-1, 1):
            poly = [(r, sign * t) for r, t in arm]
            # conversion (r,t) -> (x,z) : t est tangentiel positif = (-sin,cos)
            pts2 = [(cx + r * ca - t * sa, cz + r * sa + t * ca) for r, t in poly]
            n = len(pts2); base = len(verts); yf = .011
            for yy in (-yf, yf):
                for x, z in pts2: verts.append((x, yy, z))
            faces.append(tuple(range(base, base + n))[::-1])
            faces.append(tuple(range(base + n, base + 2 * n)))
            for j in range(n):
                k2 = (j + 1) % n
                faces.append((base + j, base + k2, base + n + k2, base + n + j))
    add_mesh(name + '_Bâtons_Y', verts, faces, M_JANTE, COL_NAME['01_ROUES'], smooth=False,
             bevel=.0035, recalc=True)
    # petit tendeur de valve
    a = R(32); rr = .212
    cyl_between(name + '_Valve', (cx + rr * math.cos(a), -.044, cz + rr * math.sin(a)),
                (cx + rr * math.cos(a), -.066, cz + rr * math.sin(a)), .006, M_OR, COL_NAME['01_ROUES'], segs=10)


def build_wheels():
    wheel_rim('ZEN_Roue_AV', FRONT[0], FRONT[1], rear=False)
    wheel_rim('ZEN_Roue_AR', REAR[0], REAR[1], rear=True)


# ---------------------------------------------------------------------------
# FREINS, FOURCHE, AMORTISSEUR
# ---------------------------------------------------------------------------
def offset_from_line(p_top, p_bot, z):
    t = (z - p_top[2]) / (p_bot[2] - p_top[2])
    return (Vector(p_top) + (Vector(p_bot) - Vector(p_top)) * t)


def build_front_brake_fork():
    cx, cz = FRONT
    # disque avant côté droit visible
    disc_y = -.0575
    annulus_y('ZEN_Disque_AV', cx, cz, .076, .170, disc_y - .006, disc_y, M_ALU, COL_NAME['02_FREINS_FOURCHE'], sides=128)
    # bol central du disque
    annulus_y('ZEN_Disque_bol', cx, cz, .030, .075, disc_y - .007, disc_y + .002, M_FONTE, COL_NAME['02_FREINS_FOURCHE'], sides=48)
    for k in range(5):
        a = 2 * math.pi * k / 5
        bx, bz = cx + .052 * math.cos(a), cz + .052 * math.sin(a)
        cyl_between('ZEN_Boulon_disque_%d' % k, (bx, disc_y - .010, bz), (bx, disc_y - .002, bz), .0065,
                    M_ARGENT, COL_NAME['02_FREINS_FOURCHE'], segs=6)
    disc_dots('ZEN_Perçages_disque_AV', cx, cz, (disc_y - .008,),
              [(.095, 10, .12), (.118, 14, .05), (.142, 16, .0), (.159, 12, .08)],
              M_TROU, COL_NAME['02_FREINS_FOURCHE'])
    # étrier radial or, à l'arrière du disque
    a = R(162); rr = .146
    cxp = cx + rr * math.cos(a); czp = cz + rr * math.sin(a)
    box('ZEN_Étrier_or_corps', (cxp, -.089, czp), (.112, .052, .070), M_OR, COL_NAME['02_FREINS_FOURCHE'],
        rot=(0, R(72), 0), bevel=.013, seg=3)
    box('ZEN_Étrier_or_capot', (cxp, -.118, czp), (.082, .018, .047), M_OR, COL_NAME['02_FREINS_FOURCHE'],
        rot=(0, R(72), 0), bevel=.008, seg=2)
    for i, off in enumerate((-.033, .033)):
        px = cxp + off * math.cos(a + math.pi / 2); pz = czp + off * math.sin(a + math.pi / 2)
        cyl_between('ZEN_Vis_étrier_%d' % i, (px, -.130, pz), (px, -.105, pz), .008, M_ACIER,
                    COL_NAME['02_FREINS_FOURCHE'], segs=6)
    # patte de fixation anodisée (entre étrier et tube de fourche)
    box('ZEN_Support_étrier', (cxp + .025, -.058, czp + .045), (.073, .022, .042), M_ALU,
        COL_NAME['02_FREINS_FOURCHE'], rot=(0, R(70), 0), bevel=.006)
    # fourche inversée gauche/droite
    top = Vector((.575, 0, .955)); bot = Vector((.690, 0, .322))
    for s in (-1, 1):
        yy = s * .091
        # tube chromé supérieur (côté té supérieur)
        pa = offset_from_line((top.x, yy, top.z), (bot.x, yy, bot.z), .94)
        pb = offset_from_line((top.x, yy, top.z), (bot.x, yy, bot.z), .565)
        cyl_between('ZEN_Fourche_tube_chrome_' + ('D' if s < 0 else 'G'), pa, pb, .023, M_CHROME,
                    COL_NAME['02_FREINS_FOURCHE'], segs=22)
        # fourreau inférieur noir
        pc = offset_from_line((.575, yy, .955), (.690, yy, .322), .565)
        pd = offset_from_line((.575, yy, .955), (.690, yy, .322), .342)
        cyl_between('ZEN_Fourche_fourreau_' + ('D' if s < 0 else 'G'), pc, pd, .032, M_ACIER,
                    COL_NAME['02_FREINS_FOURCHE'], r2=.029, segs=22, bevel=.0025)
        cyl_between('ZEN_Fourche_joint_' + ('D' if s < 0 else 'G'), pc + (pc - pd).normalized() * .005,
                    pc - (pc - pd).normalized() * .020, .034, M_OR, COL_NAME['02_FREINS_FOURCHE'], segs=22)
        # patte d'axe
        cyl_between('ZEN_Fourche_pied_axe_' + ('D' if s < 0 else 'G'), (bot.x, yy - .034, bot.z), (bot.x, yy + .034, bot.z),
                    .025, M_ACIER, COL_NAME['02_FREINS_FOURCHE'], segs=18)
        # vis de pince inférieure
        cyl_between('ZEN_Fourche_vis_inf_' + ('D' if s < 0 else 'G'), (pd.x + .029, pd.y, pd.z + .016),
                    (pd.x + .043, pd.y, pd.z + .016), .006, M_ARGENT, COL_NAME['02_FREINS_FOURCHE'], segs=6)
    # tés de fourche
    for i, (tx, tz) in enumerate(((.580, .952), (.603, .986))):
        box('ZEN_Té_fourche_%d' % i, (tx, 0, tz), (.060, .245, .030), M_ACIER, COL_NAME['02_FREINS_FOURCHE'],
            rot=(0, R(-34), 0), bevel=.009, seg=2)
        for s in (-1, 1):
            cyl_between('ZEN_Boulon_té_%d_%d' % (i, s), (tx - .017, s * .101, tz - .008), (tx - .017, s * .101, tz + .020),
                        .0085, M_ARGENT, COL_NAME['02_FREINS_FOURCHE'], segs=6)
    # colonne de direction
    cyl_between('ZEN_Colonne_direction', (.566, 0, .900), (.598, 0, 1.010), .018, M_ACIER, COL_NAME['02_FREINS_FOURCHE'], segs=18)
    # durite de frein avant (petit tube noir depuis le maître-cylindre)
    tube_curve('ZEN_Durite_freins_AV',
               [(.566, -.283, 1.080), (.640, -.200, .973), (.710, -.150, .804), (.704, -.118, .580), (.640, -.118, .411), (.575, -.105, .392)],
               .0034, M_CAOUTCHOUC, COL_NAME['02_FREINS_FOURCHE'], kind='BEZIER', res=2)


def build_shock_swingarm():
    # bras oscillant (deux bras) + traverse
    piv = Vector((-.255, 0, .365)); ax = Vector((-.675, 0, .322))
    for s in (-1, 1):
        yy = s * .137
        box_between('ZEN_Bras_oscillant_' + ('D' if s < 0 else 'G'),
                    (piv.x, yy, piv.z), (ax.x, yy, ax.z), .032, .070, M_ACIER, COL_NAME['02_FREINS_FOURCHE'], bevel=.009)
        # patte d'axe arrière
        cyl_between('ZEN_Axe_AR_patte_' + ('D' if s < 0 else 'G'), (ax.x, yy - .026, ax.z), (ax.x, yy + .026, ax.z),
                    .037, M_FONTE, COL_NAME['02_FREINS_FOURCHE'], segs=22)
    box('ZEN_Bras_oscillant_traverse', (-.405, 0, .346), (.050, .300, .045), M_ACIER, COL_NAME['02_FREINS_FOURCHE'],
        rot=(0, R(6.7), 0), bevel=.009)
    # pivot central
    cyl_between('ZEN_Axe_pivot_bras', (-.255, -.175, .365), (-.255, .175, .365), .027, M_FONTE, COL_NAME['02_FREINS_FOURCHE'], segs=24)
    for s in (-1, 1):
        cyl_between('ZEN_Capuchon_pivot_' + ('D' if s < 0 else 'G'), (-.255, s * .176, .365), (-.255, s * .187, .365), .021, M_ARGENT, COL_NAME['02_FREINS_FOURCHE'], segs=18)
    # amortisseur central à ressort rouge, côté droit
    pt = Vector((-.205, -.147, .695)); pb = Vector((-.438, -.147, .392))
    u = (pb - pt).normalized(); L = (pb - pt).length
    # corps d'amortisseur noir + tige chromée
    cyl_between('ZEN_Amortisseur_corps', pt + u * .10, pt + u * .50, .025, M_ACIER, COL_NAME['02_FREINS_FOURCHE'], segs=22)
    cyl_between('ZEN_Amortisseur_tige', pt + u * .49, pb - u * .015, .011, M_CHROME, COL_NAME['02_FREINS_FOURCHE'], segs=18)
    # ressort hélicoïdal rouge (9 spires), fil de 4.8 mm
    helix('ZEN_Amortisseur_ressort_rouge', pt + u * .085, pt + u * .64, .038, 9, .0052,
          M_ROUGE, COL_NAME['02_FREINS_FOURCHE'])
    # coupelles / bagues de précharge or
    for i, tt in enumerate((.075, .100, .620, .648)):
        cen = pt + u * tt
        cyl_between('ZEN_Amortisseur_bague_%d' % i, cen - u * .007, cen + u * .007, .040, M_OR if i in (0, 3) else M_ACIER,
                    COL_NAME['02_FREINS_FOURCHE'], segs=30, bevel=.0025)
    # attaches sup. et inf.
    box('ZEN_Amortisseur_attache_sup', tuple(pt + Vector((0, 0, .008))), (.048, .065, .036), M_ACIER, COL_NAME['02_FREINS_FOURCHE'],
        rot=(0, R(-46), 0), bevel=.01)
    box('ZEN_Amortisseur_attache_inf', tuple(pb + Vector((0, 0, .005))), (.047, .055, .027), M_ACIER, COL_NAME['02_FREINS_FOURCHE'],
        rot=(0, R(-42), 0), bevel=.008)
    cyl_between('ZEN_Amortisseur_vis_sup', (pt.x, -.187, pt.z + .008), (pt.x, -.114, pt.z + .008), .009, M_ARGENT,
                COL_NAME['02_FREINS_FOURCHE'], segs=6)
    # garde-boue arrière, lèche-roue noir
    fender_ribbon('ZEN_Garde_boue_AR_interne', REAR[0], REAR[1], .342, R(78), R(148), 12, .082, .020,
                  M_NOIR_MAT, COL_NAME['02_FREINS_FOURCHE'], y0=.0, solidify=.009)
    # chaîne et couronne côté gauche (visible en tournant)
    for i, rr in enumerate((.070, .086)):
        annulus_y('ZEN_Couronne_AR_%d' % i, REAR[0], REAR[1], rr - .007, rr, .151 + i * .004, .156 + i * .004,
                  M_ACIER, COL_NAME['02_FREINS_FOURCHE'], sides=64)
    # deux brins de chaîne simplifiés
    tube_curve('ZEN_Chaine_brin_haut', [(-.675, .158, .413), (-.39, .158, .422), (-.088, .158, .399)], .0065, M_ACIER,
               COL_NAME['02_FREINS_FOURCHE'], kind='POLY')
    tube_curve('ZEN_Chaine_brin_bas', [(-.675, .158, .231), (-.39, .158, .233), (-.088, .158, .231)], .0065, M_ACIER,
               COL_NAME['02_FREINS_FOURCHE'], kind='POLY')
    annulus_y('ZEN_Couronne_AV_vis', -.068, .312, .040, .054, .150, .156, M_ACIER, COL_NAME['02_FREINS_FOURCHE'], sides=48)
    # étrier de frein arrière (côté gauche, discret)
    annulus_y('ZEN_Disque_AR', REAR[0], REAR[1], .070, .168, .057, .063, M_ALU, COL_NAME['02_FREINS_FOURCHE'], sides=96)
    # disque arrière droit, moyeu et perçages (visibles sous le silencieux)
    annulus_y('ZEN_Disque_AR_Droit', REAR[0], REAR[1], .067, .152, -.067, -.061, M_ALU, COL_NAME['02_FREINS_FOURCHE'], sides=100)
    disc_dots('ZEN_Perçages_disque_AR', REAR[0], REAR[1], (-.069,),
              [(.089, 8, .2), (.112, 12, .1), (.135, 14, .0)], M_TROU, COL_NAME['02_FREINS_FOURCHE'])
    box('ZEN_Étrier_AR_or', (REAR[0] - .104, -.090, REAR[1] + .070), (.064, .038, .040), M_OR,
        COL_NAME['02_FREINS_FOURCHE'], rot=(0, R(55), 0), bevel=.009)
    box('ZEN_Étrier_AR_support', (REAR[0] - .101, -.066, REAR[1] + .073), (.038, .050, .024), M_ACIER,
        COL_NAME['02_FREINS_FOURCHE'], rot=(0, R(55), 0), bevel=.006)


def fender_ribbon(name, cx, cz, rad, a0, a1, steps, width, drop, mat, col, y0=0.0, solidify=.01):
    cols = [-1.0, -.55, 0.0, .55, 1.0]
    verts = []; faces = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        for c in cols:
            verts.append((cx + rad * math.cos(a), y0 + c * width, cz + rad * math.sin(a) - drop * (abs(c) ** 2)))
    nc = len(cols)
    for i in range(steps):
        for j in range(nc - 1):
            a = i * nc + j; b = a + 1; c = (i + 1) * nc + j + 1; d = (i + 1) * nc + j
            faces.append((a, b, c, d))
    return add_mesh(name, verts, faces, mat, col, smooth=True, recalc=False, solidify=solidify, bevel=.002)


def build_front_fender():
    cx, cz = FRONT
    fender_ribbon('ZEN_Garde_boue_AV_jaune', cx, cz, .362, R(38), R(154), 20, .081, .025,
                  M_JAUNE, COL_NAME['02_FREINS_FOURCHE'], solidify=.011)
    fender_ribbon('ZEN_Garde_boue_AV_pointe_noire', cx, cz, .363, R(17), R(40), 6, .060, .020,
                  M_NOIR, COL_NAME['02_FREINS_FOURCHE'], solidify=.010)
    # fin liseré rouge sur le sommet du garde-boue
    pts = []
    for i in range(14):
        a = R(55) + (R(132) - R(55)) * i / 13
        pts.append((cx + .375 * math.cos(a), 0.0, cz + .375 * math.sin(a)))
    tube_curve('ZEN_Garde_boue_filet_rouge', pts, .0026, M_ROUGE, COL_NAME['02_FREINS_FOURCHE'], kind='POLY', res=1)
    # fixation garde-boue à la fourche
    for s in (-1, 1):
        cyl_between('ZEN_Garde_boue_vis_' + str(s), (cx - .091, s * .083, .520), (cx - .094, s * .100, .520), .006, M_ARGENT,
                    COL_NAME['02_FREINS_FOURCHE'], segs=6)


# ---------------------------------------------------------------------------
# MOTEUR, CADRE, REPOSES-PIEDS, BÉQUILLE
# ---------------------------------------------------------------------------
def build_engine_frame():
    C = COL_NAME['03_MOTEUR_CADRE']
    # bloc moteur principal fondu gris
    box('ZEN_Moteur_carter', (.015, 0, .315), (.345, .195, .220), M_FONTE, C, bevel=.032, seg=3)
    box('ZEN_Moteur_bas', (.015, 0, .205), (.285, .170, .035), M_NOIR_MOTEUR, C, bevel=.014, seg=2)
    # culasse inclinée vers l'avant et ailettes de refroidissement
    ang = R(-28)
    box('ZEN_Moteur_cylindre', (.120, 0, .420), (.162, .170, .205), M_FONTE, C, rot=(0, ang, 0), bevel=.015, seg=2)
    box('ZEN_Moteur_culasse', (.158, 0, .540), (.160, .180, .060), M_ALU, C, rot=(0, ang, 0), bevel=.010, seg=2)
    # 7 ailettes horizontales (décalées le long de la culasse)
    for i in range(7):
        zc = .355 + i * .029
        xc = .100 + (zc - .355) * .20
        box('ZEN_Ailette_culasse_%d' % i, (xc, 0, zc), (.176, .195, .0075), M_ALU, C,
            rot=(0, R(-28), 0), bevel=.0025)
    # cache d'allumage / bouchon
    cyl_between('ZEN_Bouchon_culasse', (.156, -.033, .572), (.172, -.033, .604), .018, M_OR, C, segs=20)
    # couvercles latéraux : embrayage (gauche, partiellement visible) et allumage (droite)
    for s in (-1, 1):
        y0 = s * .104
        prof = [(.0, y0), (.078, y0), (.085, y0 + s * .013), (.070, y0 + s * .030), (.022, y0 + s * .035), (.0, y0 + s * .035)]
        # profil revolution = solide plein ; on utilise un ellipsoïde aplati pour le galbe
        ellipsoid('ZEN_Carter_bouclier_' + ('D' if s < 0 else 'G'), (-.012, y0 + s * .009, .323),
                  (.092, .020, .088), M_FONTE, C, seg=32, rings=12)
        ellipsoid('ZEN_Carter_centre_' + ('D' if s < 0 else 'G'), (-.012, y0 + s * .028, .323),
                  (.055, .010, .052), M_ALU, C, seg=28, rings=10)
        # 6 vis périphériques sur le carter
        for k in range(8):
            a = 2 * math.pi * k / 8 + .35
            bx = -.012 + .073 * math.cos(a); bz = .323 + .070 * math.sin(a)
            cyl_between('ZEN_Vis_carter_%d_%d' % (s, k), (bx, y0 + s * .032, bz), (bx, y0 + s * .038, bz), .0055,
                        M_ARGENT, C, segs=6)
        # logo Z en relief sur le carter central
        if s < 0:
            text_obj('ZEN_Logo_Z_carter', 'Z', .080, (-.012, y0 - .038, .322), M_NOIR, C,
                     font='C:/Windows/Fonts/ariblk.ttf', rot=(R(90), 0, 0), extrude=.002)
    # radiateur (derrière la roue avant, sous le carénage)
    box('ZEN_Radiateur', (.300, 0, .455), (.075, .265, .155), M_NOIR_MOTEUR, C, rot=(0, R(-18), 0), bevel=.008)
    for i in range(9):
        box('ZEN_Radiateur_ailette_%d' % i, (.297 - i * .001, 0, .385 + i * .017), (.003, .255, .004),
            M_ACIER, C, rot=(0, R(-18), 0), bevel=0.0008)
    # durites / faisceaux
    tube_curve('ZEN_Durite_refroidissement_A', [(.205, -.075, .520), (.290, -.07, .508), (.34, -.065, .480), (.30, -.10, .400), (.14, -.12, .360)],
               .012, M_CAOUTCHOUC, C, kind='BEZIER', res=3)
    tube_curve('ZEN_Durite_refroidissement_B', [(.318, -.045, .390), (.30, .018, .40), (.16, .05, .365), (.08, .08, .38)],
               .007, M_CAOUTCHOUC, C, kind='BEZIER', res=2)
    # cadre avant / berceau (parties visibles)
    for s in (-1, 1):
        yy = s * .116
        box_between('ZEN_Cadre_tube_inf_' + str(s), (.195, yy, .495), (.385, yy, .390), .026, .037, M_ACIER, C, bevel=.007)
        box_between('ZEN_Cadre_tube_sup_' + str(s), (-.13, yy, .585), (.44, yy, .66), .022, .030, M_ACIER, C, bevel=.006)
    # platines repose-pieds avant
    for s in (-1, 1):
        yy = s * .119
        box('ZEN_Platine_repose_pied_' + ('D' if s < 0 else 'G'), (-.155, yy, .305), (.092, .018, .105), M_ACIER, C,
            rot=(0, R(-10), 0), bevel=.012, seg=2)
        cyl_between('ZEN_Repose_pied_rider_' + ('D' if s < 0 else 'G'), (-.155, s * .130, .294), (-.155, s * .272, .292),
                    .0125, M_CAOUTCHOUC, C, segs=18, bevel=.002)
        for j in range(3):
            cyl_between('ZEN_Repose_pied_rainure_%d_%d' % (s, j), (-.155, s * (.185 + j * .029), .292),
                        (-.155, s * (.185 + j * .029 + .010), .292), .0145, M_NOIR_MOTEUR, C, segs=18)
    # levier de frein au pied droit
    tube_curve('ZEN_Pédale_frein_AR', [(-.145, -.126, .305), (-.015, -.163, .281), (.060, -.196, .268), (.085, -.228, .278)],
               .0085, M_ALU, C, kind='BEZIER', res=3)
    box('ZEN_Patin_pédale_frein', (.088, -.238, .279), (.058, .045, .016), M_ALU, C,
        rot=(R(-10), R(15), R(-18)), bevel=.006)
    # sélecteur de vitesses gauche
    tube_curve('ZEN_Sélecteur_vitesses_G', [(-.135, .127, .292), (-.010, .163, .270), (.055, .198, .262), (.082, .226, .275)],
               .0075, M_ALU, C, kind='BEZIER', res=3)
    # béquille latérale (côté droit visible)
    cyl_between('ZEN_Béquille_tube', (-.125, -.124, .298), (-.300, -.225, .020), .0135, M_ACIER, C, segs=14, bevel=.002)
    box('ZEN_Béquille_pied', (-.313, -.231, .012), (.055, .025, .016), M_ACIER, C, rot=(0, R(12), R(15)), bevel=.006)
    cyl_between('ZEN_Béquille_ressort', (-.126, -.142, .320), (-.260, -.196, .105), .007, M_ACIER, C, segs=10)
    # suspension arrière : renvoi / supports déjà couverts


# ---------------------------------------------------------------------------
# ÉCHAPPEMENT
# ---------------------------------------------------------------------------
def build_exhaust():
    C = COL_NAME['04_ECHAPPEMENT']
    # collecteur : tube d'acier depuis la culasse, passant sous le moteur
    tube_curve('ZEN_Collecteur_echappement', [(.172, -.072, .535), (.205, -.10, .478), (.245, -.13, .325),
                                              (.180, -.145, .242), (.045, -.150, .225), (-.12, -.150, .250), (-.25, -.155, .315)],
               .0255, M_ACIER, C, kind='BEZIER', res=4)
    # collerette bride à la sortie de culasse
    cyl_between('ZEN_Collecteur_bride', (.170, -.074, .545), (.197, -.094, .497), .035, M_ALU, C, segs=24)
    # silencieux principal en forme de tube octogonal aplati, incliné vers le haut
    p1 = Vector((-.86, -.148, .355)); p2 = Vector((-.145, -.148, .410))
    # segments ellipsoïdes enchaînés : corps principal long
    box_between('ZEN_Echappement_corps', p1, p2, .128, .122, M_ACIER, C, bevel=.027)
    # extrémités chanfreinées : cône/embout côté arrière et bague avant
    u = (p2 - p1).normalized()
    cyl_between('ZEN_Echappement_entrée', p2 - u * .035, p2 + u * .035, .050, M_ACIER, C, segs=28, bevel=.005)
    cyl_between('ZEN_Echappement_sortie_noire', p1 - u * .043, p1 - u * .005, .055, M_NOIR_MAT, C, segs=28, bevel=.006)
    cyl_between('ZEN_Echappement_sortie_buse', p1 - u * .065, p1 - u * .043, .044, M_CHROME, C, segs=28)
    # protection thermique argent brossé, plaque trapézoïdale facettée sur le flanc visible
    # on la pose à y=-.222 pour qu'elle soit bien visible depuis le côté droit
    shield = [(-.755, .460), (-.615, .495), (-.345, .504), (-.185, .485),
              (-.170, .410), (-.305, .385), (-.600, .378), (-.760, .402)]
    # le polygone ci-dessus est en (x,z) ; on le construit par facettes avec deux épaisseurs
    y_top = -.214; y_in = -.198
    vv = [(x, y_top, z) for x, z in shield] + [(x, y_in, z) for x, z in shield]
    n = len(shield)
    ff = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        ff.append((i, j, n + j, n + i))
    add_mesh('ZEN_Echappement_bouclier_argent', vv, ff, M_ALU, C, bevel=.010, bevel_seg=3, recalc=True)
    # insert sombre et trois encoches sportives sur le bouclier
    shield2 = [(-.700, .462), (-.640, .477), (-.520, .480), (-.470, .462), (-.475, .427), (-.600, .416), (-.705, .421)]
    vv2 = [(x, y_top - .006, z) for x, z in shield2]
    pp2 = [Vector((x, 0, z)) for x, z in shield2]
    add_mesh('ZEN_Echappement_bouclier_insert', vv2, tessellate_polygon([pp2]), M_CARBONE, C, recalc=False)
    for i, xx in enumerate((-.655, -.595, -.535)):
        box('ZEN_Echappement_encoche_%d' % i, (xx, y_top - .008, .448), (.027, .004, .062), M_TROU, C,
            rot=(0, R(-5), 0), bevel=.004)
    # logo sur le bouclier
    text_obj('ZEN_Logo_Z_echappement', 'Z', .080, (-.600, y_top - .011, .439), M_ACIER, C,
             font='C:/Windows/Fonts/ariblk.ttf', rot=(R(90), 0, 0), extrude=.001)
    # virgules / lignes d'échappement sur le carter d'embrayage (détails), attaches de silencieux
    for xx in (-.295, -.690):
        box('ZEN_Echappement_patte_%s' % str(xx), (xx, -.112, .385), (.035, .072, .025), M_ACIER, C, bevel=.007)
        cyl_between('ZEN_Echappement_vis_%s' % str(xx), (xx, -.162, .390), (xx, -.140, .390), .011, M_ARGENT, C, segs=6)


# ---------------------------------------------------------------------------
# CARROSSERIE, SOUPAPES D'ADMISSION, SELLE, RÉSERVOIR
# ---------------------------------------------------------------------------
# Le grand carénage avant, en profil (x,z) : il englobe le tablier et le museau.
NOSE_STATIONS = [
    (.105, .620, .800, .087),
    (.175, .580, .846, .108),
    (.260, .510, .896, .139),
    (.350, .427, .952, .170),
    (.455, .366, .997, .194),
    (.545, .367, 1.016, .204),
    (.625, .523, 1.025, .204),
    (.710, .611, 1.015, .197),
    (.805, .666, .987, .180),
    (.900, .723, .948, .146),
    (.968, .777, .908, .100),
    (1.012, .822, .874, .055),
]
REAR_STATIONS = [
    (-.910, .600, .790, .060),
    (-.830, .550, .825, .082),
    (-.725, .515, .845, .100),
    (-.605, .500, .851, .116),
    (-.455, .487, .827, .128),
    (-.285, .451, .803, .139),
    (-.110, .432, .782, .144),
    (.045, .445, .767, .129),
    (.155, .528, .790, .106),
    (.225, .603, .819, .078),
]
SEAT_STATIONS = [
    (-.580, .820, .857, .070),
    (-.510, .803, .858, .088),
    (-.385, .788, .858, .102),
    (-.245, .762, .844, .118),
    (-.095, .744, .821, .133),
    (.030, .735, .797, .126),
    (.105, .725, .772, .111),
    (.172, .712, .745, .081),
]


def build_body():
    C = COL_NAME['05_CARROSSERIE']
    nose = loft_x('ZEN_Carénage_avant', NOSE_STATIONS, M_NOIR, C, n=30, exponent=2.65)
    rear = loft_x('ZEN_Corps_arriere', REAR_STATIONS, M_NOIR, C, n=28, exponent=2.45)
    # tubulure centrale de remplissage noir satiné entre selle et carénage
    box('ZEN_Dos_carénage', (.23, 0, .828), (.25, .06, .03), M_NOIR_MAT, C, rot=(0, R(19), 0), bevel=.012, seg=2)
    # plastron de fourche en carbone, juste sous le té inférieur
    box('ZEN_Plastron_fourche', (.556, 0, .885), (.038, .190, .035), M_CARBONE, C, rot=(0, R(-23), 0), bevel=.011, seg=2)
    return nose, rear


def build_seat():
    C = COL_NAME['06_SELLE_ARRIERE']
    seat = loft_x('ZEN_Selle', SEAT_STATIONS, M_CUIR, C, n=28, exponent=2.35)
    # lignes de surpiqûre rouges latérales (partie centrale de la selle)
    for s in (-1, 1):
        pts = [(-.54, s * .072, .842), (-.38, s * .094, .837), (-.22, s * .109, .825),
               (-.05, s * .118, .805), (.06, s * .106, .781), (.135, s * .085, .754)]
        tube_curve('ZEN_Selle_surpiqûre_' + str(s), pts, .0028, M_CUIR_ROUGE, C, kind='BEZIER', res=2)
        # seconde surpiqûre plus basse
        pts2 = [(x, y * .94, z - .022) for x, y, z in pts]
        tube_curve('ZEN_Selle_surpiqûre_basse_' + str(s), pts2, .0024, M_CUIR_ROUGE, C, kind='BEZIER', res=2)
    # coutures transversales discrètes (sellier)
    for i, xx in enumerate((-.47, -.36, -.25, -.14, -.03, .06)):
        ww = .073 + (xx + .5) * .13
        zc = .857 - (xx + .58) * .072
        tube_curve('ZEN_Selle_couture_%d' % i,
                   [(xx, -ww, zc - .016), (xx, -ww * .66, zc + .002), (xx, 0, zc + .008),
                    (xx, ww * .66, zc + .002), (xx, ww, zc - .016)], .0016, M_CUIR_ROUGE, C, kind='BEZIER', res=1)
    # embase de selle noire satinée
    box('ZEN_Selle_embase', (-.17, 0, .711), (.56, .22, .045), M_NOIR_MAT, C, rot=(0, R(-2), 0), bevel=.024, seg=2)
    # poignée passager en aluminium (arceau en U)
    tube_curve('ZEN_Poignée_passager', [(-.585, -.085, .872), (-.700, -.090, .889), (-.840, -.078, .886),
                                         (-.880, 0, .889), (-.840, .078, .886), (-.700, .090, .889), (-.585, .085, .872)],
               .011, M_ALU, C, kind='BEZIER', res=4)
    # porte-bagages / support arrière argent brossé
    box('ZEN_Porte_bagages', (-.728, 0, .906), (.230, .160, .014), M_ALU, C, rot=(0, R(3), 0), bevel=.007, seg=2)
    for s in (-1, 1):
        tube_curve('ZEN_Porte_bagages_rail_' + str(s), [(-.835, s * .075, .900), (-.835, s * .075, .867), (-.602, s * .078, .858)],
                   .007, M_ALU, C, kind='BEZIER', res=3)
    # béquille de porte-bagages
    for xx in (-.80, -.66):
        for s in (-1, 1):
            cyl_between('ZEN_Porte_bagages_vis_%d_%d' % (int(-xx * 1000), s), (xx, s * .064, .915), (xx, s * .064, .919),
                        .005, M_ACIER, C, segs=6)


# ---------------------------------------------------------------------------
# DÉCORS DE CARROSSERIE (plaques minces épousant les flancs par lancer de rayon)
# ---------------------------------------------------------------------------
def build_livery(nose, rear):
    C = COL_NAME['08_GRAPHISMES']
    bvh_n = bvh_for(nose); bvh_r = bvh_for(rear)
    # couleurs de base : jaune inférieur / blanc nacre / rouge racing
    YEL = [(.095, .430), (.170, .625), (.270, .710), (.360, .748), (.445, .735), (.535, .672),
           (.630, .610), (.610, .548), (.525, .522), (.455, .488), (.392, .420), (.300, .352),
           (.215, .355), (.135, .385)]
    WHT = [(.310, .797), (.380, .862), (.470, .903), (.555, .951), (.650, .961), (.735, .953),
           (.822, .924), (.900, .898), (.842, .906), (.750, .925), (.648, .927), (.560, .914),
           (.476, .876), (.399, .825), (.335, .767)]
    RED = [(.270, .790), (.345, .852), (.441, .896), (.525, .929), (.613, .950), (.645, .959),
           (.610, .933), (.521, .901), (.434, .863), (.360, .818), (.300, .750)]
    # le blanc et le rouge passent au-dessus du jaune : offsets croissants
    for sd in (-1, 1):
        tag = 'D' if sd < 0 else 'G'
        decal_xz('ZEN_Flanc_jaune_' + tag, YEL, sd, nose, .006, M_JAUNE, C, bvh=bvh_n, solidify=.002)
        decal_xz('ZEN_Flanc_blanc_' + tag, WHT, sd, nose, .012, M_BLANC, C, bvh=bvh_n, solidify=.002)
        decal_xz('ZEN_Flanc_rouge_' + tag, RED, sd, nose, .017, M_ROUGE, C, bvh=bvh_n, solidify=.002)
        # écope d'admission noire carbone sur le jaune
        intake = [(.292, .459), (.367, .553), (.472, .559), (.447, .514), (.367, .451), (.320, .431)]
        decal_xz('ZEN_Écope_carbone_' + tag, intake, sd, nose, .021, M_CARBONE, C, bvh=bvh_n, solidify=.002)
        # grille fine horizontale dans l'écope
        for i in range(4):
            xc = .345 + i * .028; zc = .493 + i * .012
            box('ZEN_Écope_grille_%s_%d' % (tag, i), (xc, sd * .197, zc), (.048, .004, .007), M_NOIR_MAT, C,
                rot=(0, R(-18), 0), bevel=.0015)
        # tête de fourche LED : feu principal en amande bordé de noir
        led = [(.794, .833), (.834, .862), (.889, .885), (.925, .891), (.910, .863), (.867, .833),
               (.824, .812), (.788, .801), (.764, .806)]
        led_big = [(sum(x for x, _ in led) / len(led) + (x - sum(a for a, _ in led) / len(led)) * 1.22,
                    sum(z for _, z in led) / len(led) + (z - sum(b for _, b in led) / len(led)) * 1.22) for x, z in led]
        decal_xz('ZEN_Optique_LED_cadre_' + tag, led_big, sd, nose, .015, M_NOIR, C, bvh=bvh_n, solidify=.002)
        decal_xz('ZEN_Optique_LED_' + tag, led, sd, nose, .019, M_LED, C, bvh=bvh_n, solidify=.002)
        # lame bleue secondaire (sourcil LED supérieur)
        led2 = [(.748, .904), (.803, .932), (.867, .951), (.916, .951), (.878, .932), (.827, .909), (.781, .884)]
        led2_big = [(sum(x for x, _ in led2) / len(led2) + (x - sum(a for a, _ in led2) / len(led2)) * 1.25,
                     sum(z for _, z in led2) / len(led2) + (z - sum(b for _, b in led2) / len(led2)) * 1.25) for x, z in led2]
        decal_xz('ZEN_Optique_LED_haut_cadre_' + tag, led2_big, sd, nose, .017, M_NOIR, C, bvh=bvh_n, solidify=.002)
        decal_xz('ZEN_Optique_LED_haut_' + tag, led2, sd, nose, .021, M_LED_FROID, C, bvh=bvh_n, solidify=.002)
        # clignotant ambre fin sur le bord du museau
        amb = [(.885, .694), (.950, .741), (.979, .775), (.957, .762), (.903, .706)]
        decal_xz('ZEN_Clignotant_AV_' + tag, amb, sd, nose, .019, M_AMBRE, C, bvh=bvh_n, solidify=.002)
        # écusson / grand Z rouge sur le carénage
        if sd < 0:
            text_obj('ZEN_Z_carénage_blanc', 'Z', .195, (.430, -.191, .790), M_BLANC, C,
                     font='C:/Windows/Fonts/ariblk.ttf', rot=(R(90), R(-16), 0), extrude=.001)
            text_obj('ZEN_Z_carénage_rouge', 'Z', .165, (.430, -.195, .790), M_ROUGE, C,
                     font='C:/Windows/Fonts/ariblk.ttf', rot=(R(90), R(-16), 0), extrude=.001)
    # décor arrière : lames jaune / blanc / rouge sur le capot de queue
    tail_white = [(-.882, .780), (-.790, .812), (-.660, .850), (-.548, .848), (-.526, .797),
                  (-.616, .806), (-.736, .777), (-.846, .741)]
    tail_red = [(-.820, .746), (-.708, .792), (-.575, .788), (-.565, .764), (-.694, .753), (-.811, .712)]
    tail_yel = [(-.795, .688), (-.650, .731), (-.565, .692), (-.555, .608), (-.635, .614), (-.730, .646)]
    tail_black = [(-.560, .756), (-.470, .804), (-.420, .780), (-.430, .668), (-.520, .642)]
    for sd in (-1, 1):
        tag = 'D' if sd < 0 else 'G'
        decal_xz('ZEN_Queue_blanche_' + tag, tail_white, sd, rear, .005, M_ARGENT, C, bvh=bvh_r, solidify=.002)
        decal_xz('ZEN_Queue_rouge_' + tag, tail_red, sd, rear, .010, M_ROUGE, C, bvh=bvh_r, solidify=.002)
        decal_xz('ZEN_Queue_jaune_' + tag, tail_yel, sd, rear, .015, M_JAUNE, C, bvh=bvh_r, solidify=.002)
        decal_xz('ZEN_Queue_noire_' + tag, tail_black, sd, rear, .020, M_NOIR, C, bvh=bvh_r, solidify=.002)
        # liseré diagonal blanc / rouge sur le flanc noir central
        stripe1 = [(-.415, .605), (-.270, .652), (-.095, .574), (-.048, .512), (-.176, .565), (-.345, .586)]
        stripe2 = [(-.388, .618), (-.288, .659), (-.130, .599), (-.112, .578), (-.270, .630)]
        decal_xz('ZEN_Flanc_noir_blanc_' + tag, stripe1, sd, rear, .006, M_BLANC, C, bvh=bvh_r, solidify=.002)
        decal_xz('ZEN_Flanc_noir_rouge_' + tag, stripe2, sd, rear, .010, M_ROUGE, C, bvh=bvh_r, solidify=.002)
        # grand Z de marque sur le milieu de flanc
        if sd < 0:
            text_obj('ZEN_Z_flanc_blanc', 'Z', .132, (.015, -.151, .618), M_BLANC, C,
                     font='C:/Windows/Fonts/ariblk.ttf', rot=(R(90), R(-14), 0), extrude=.001)
            text_obj('ZEN_Z_flanc_rouge', 'Z', .111, (.015, -.154, .618), M_ROUGE, C,
                     font='C:/Windows/Fonts/ariblk.ttf', rot=(R(90), R(-14), 0), extrude=.001)
            text_obj('ZEN_ZENVORA_flanc', 'ZENVORA', .246, (-.365, -.147, .715), M_BLANC, C,
                     font='C:/Windows/Fonts/arialbi.ttf', rot=(R(90), 0, 0), extrude=.001)
            text_obj('ZEN_ZENVORA_sous_selle', 'ZENVORA', .166, (-.235, -.143, .602), M_BLANC, C,
                     font='C:/Windows/Fonts/arialbi.ttf', rot=(R(90), R(-7), 0), extrude=.0008)
        else:
            text_obj('ZEN_ZENVORA_flanc_G', 'ZENVORA', .246, (-.365, .147, .715), M_BLANC, C,
                     font='C:/Windows/Fonts/arialbi.ttf', rot=(R(90), 0, R(180)), extrude=.001)
            text_obj('ZEN_ZENVORA_sous_selle_G', 'ZENVORA', .166, (-.235, .143, .602), M_BLANC, C,
                     font='C:/Windows/Fonts/arialbi.ttf', rot=(R(90), R(-7), R(180)), extrude=.0008)
    # nom de marque sur la selle
    text_obj('ZEN_ZENVORA_sur_selle', 'ZENVORA', .127, (-.300, -.101, .791), M_BLANC, C,
             font='C:/Windows/Fonts/arialbi.ttf', rot=(R(90), R(-4), 0), extrude=.0008)
    # devise discrète sur le carénage noir
    text_obj('ZEN_RIDE_THE_FUTURE', 'RIDE THE FUTURE', .132, (.170, -.151, .735), M_ARGENT, C,
             font='C:/Windows/Fonts/arialbd.ttf', rot=(R(90), R(-12), 0), extrude=.0006)


def build_front_face():
    # optique centrale de face (avant) et prises d'air
    C = COL_NAME['08_GRAPHISMES']
    # lentille principale bleutée, ellipse écrasée en X
    ellipsoid('ZEN_Phare_central_lentille', (1.011, 0, .846), (.022, .043, .036), M_LED_FROID, C, seg=28, rings=12)
    ellipsoid('ZEN_Phare_central_lentille_2', (1.010, -.018, .862), (.017, .022, .021), M_LED, C, seg=24, rings=10)
    ellipsoid('ZEN_Phare_central_lentille_3', (1.010, .018, .862), (.017, .022, .021), M_LED, C, seg=24, rings=10)
    # cadre noir du phare
    ellipsoid('ZEN_Phare_cadre', (1.005, 0, .846), (.020, .060, .052), M_NOIR, C, seg=28, rings=12)
    # grille d'admission basse sous le phare
    box('ZEN_Grille_admission_centrale', (1.006, 0, .762), (.018, .062, .045), M_NOIR_MAT, C, rot=(0, R(10), 0), bevel=.010)
    for i in range(4):
        box('ZEN_Grille_admission_barre_%d' % i, (1.017, 0, .744 + i * .011), (.006, .052, .004), M_ACIER, C, bevel=.0015)
    # petit becquet / lèvre supérieure du museau
    box('ZEN_Bec_museau', (1.002, 0, .893), (.023, .064, .016), M_NOIR, C, rot=(0, R(12), 0), bevel=.007)


def build_rear_light_plate():
    C = COL_NAME['06_SELLE_ARRIERE']
    # feu arrière : lame rouge en V sur la pointe de la coque
    for i, sd in enumerate((-1, 1)):
        box('ZEN_Feu_arrière_lame_%d' % i, (-.925, sd * .037, .782), (.022, .068, .020), M_FEU_ROUGE, C,
            rot=(R(sd * 7), R(-12), R(sd * 20)), bevel=.007)
    box('ZEN_Feu_arrière_support', (-.916, 0, .770), (.030, .125, .039), M_NOIR_MAT, C, rot=(0, R(-12), 0), bevel=.012)
    # clignotants arrière ambre
    for sd in (-1, 1):
        ellipsoid('ZEN_Clignotant_AR_' + str(sd), (-.900, sd * .104, .755), (.036, .021, .018), M_AMBRE, C,
                  seg=20, rings=10, rot=(0, R(-15), R(sd * 18)))
        ellipsoid('ZEN_Clignotant_AR_base_' + str(sd), (-.893, sd * .093, .757), (.025, .014, .012), M_NOIR_MAT, C,
                  seg=16, rings=8, rot=(0, R(-15), R(sd * 18)))
    # support de plaque en acier noir, incliné
    box('ZEN_Support_plaque', (-.919, 0, .649), (.025, .200, .120), M_NOIR_MAT, C, rot=(0, R(20), 0), bevel=.012, seg=2)
    box('ZEN_Plaque_immatriculation', (-.933, 0, .622), (.011, .151, .094), M_NOIR, C, rot=(0, R(20), 0), bevel=.008, seg=2)
    box('ZEN_Plaque_liseret_blanc', (-.939, 0, .628), (.004, .142, .080), M_BLANC, C, rot=(0, R(20), 0), bevel=.004)
    box('ZEN_Plaque_fond_noir', (-.942, 0, .628), (.004, .136, .074), M_NOIR, C, rot=(0, R(20), 0), bevel=.003)
    # texte de plaque (côté arrière) - lecture dans le sens de la rue depuis l'arrière
    text_obj('ZEN_Plaque_texte', 'ZENVORA', .112, (-.946, 0, .640), M_BLANC, C,
             font='C:/Windows/Fonts/arialbd.ttf', rot=(R(90), R(20), R(90)), extrude=.0005)
    text_obj('ZEN_Plaque_texte_pays', 'CI · 07', .058, (-.946, 0, .608), M_BLANC, C,
             font='C:/Windows/Fonts/arialbd.ttf', rot=(R(90), R(20), R(90)), extrude=.0005)
    # feu de plaque minuscule
    ellipsoid('ZEN_Feu_plaque', (-.920, 0, .704), (.014, .035, .010), M_LED_FROID, C, seg=16, rings=8)
    # clignotants et support feu


# ---------------------------------------------------------------------------
# COMMANDES : GUIDON, LEVIERS, MIROIRS, RÉSERVOIR DE LIQUIDE
# ---------------------------------------------------------------------------
def build_cockpit():
    C = COL_NAME['07_COMMANDES']
    # pontet / guidon cintré (un seul tube plié)
    tube_curve('ZEN_Guidon', [(.487, -.352, 1.058), (.521, -.287, 1.050), (.557, -.183, 1.020),
                               (.566, 0, 1.009), (.557, .183, 1.020), (.521, .287, 1.050), (.487, .352, 1.058)],
               .014, M_ACIER, C, kind='BEZIER', res=4)
    # pontets de fixation
    for yy in (-.108, .108):
        box('ZEN_Pontet_guidon_' + ('D' if yy < 0 else 'G'), (.557, yy, 1.015), (.075, .042, .038), M_ACIER, C,
            rot=(0, R(-8), 0), bevel=.011, seg=2)
        for dx in (-.016, .016):
            cyl_between('ZEN_Vis_pontet_%d_%d' % (int(yy * 1000), int(dx * 1000)), (.557 + dx, yy, 1.034), (.557 + dx, yy, 1.044),
                        .007, M_ARGENT, C, segs=6)
    # poignées en caoutchouc et embouts
    for s in (-1, 1):
        cy = s * .316
        cyl_between('ZEN_Poignée_' + ('D' if s < 0 else 'G'), (.493, s * .284, 1.054), (.485, s * .372, 1.058),
                    .0185, M_CAOUTCHOUC, C, segs=22)
        for j in range(6):
            cyy = s * (.292 + j * .014)
            cyl_between('ZEN_Poignée_rainure_%d_%d' % (s, j), (.493, cyy - .002, 1.054), (.493, cyy + .002, 1.054),
                        .0205, M_CAOUTCHOUC, C, segs=22)
        cyl_between('ZEN_Embout_guidon_' + ('D' if s < 0 else 'G'), (.485, s * .372, 1.058), (.483, s * .386, 1.059),
                    .021, M_OR, C, segs=22)
        # commodos (bloc de commande)
        box('ZEN_Commodo_' + ('D' if s < 0 else 'G'), (.507, s * .269, 1.055), (.049, .045, .038), M_NOIR_MAT, C,
            rot=(0, R(-6), 0), bevel=.012, seg=2)
        box('ZEN_Commodo_bouton_' + ('D' if s < 0 else 'G'), (.504, s * .292, 1.055), (.016, .012, .017), M_ROUGE if s > 0 else M_ARGENT, C,
            rot=(0, R(-6), 0), bevel=.004)
    # maître-cylindre de frein avant (droite) avec bocal
    box('ZEN_Maître_cylindre_corps', (.548, -.263, 1.064), (.070, .036, .030), M_ACIER, C, rot=(0, R(-5), R(10)), bevel=.010, seg=2)
    box('ZEN_Maître_cylindre_bocal', (.580, -.239, 1.080), (.030, .060, .024), M_VERRE, C, rot=(0, R(-5), R(10)), bevel=.010, seg=3)
    box('ZEN_Maître_cylindre_bouche', (.580, -.239, 1.094), (.030, .064, .009), M_ACIER, C, rot=(0, R(-5), R(10)), bevel=.006)
    for i in range(2):
        cyl_between('ZEN_Maître_cylindre_vis_%d' % i, (.566, -.250 + i * .023, 1.086), (.566, -.250 + i * .023, 1.096),
                    .005, M_ARGENT, C, segs=6)
    # levier de frein avant galbé, aluminium
    tube_curve('ZEN_Levier_frein_AV', [(.526, -.264, 1.066), (.548, -.294, 1.075), (.596, -.343, 1.066), (.632, -.350, 1.048)],
               .0063, M_ALU, C, kind='BEZIER', res=3)
    ellipsoid('ZEN_Boule_extrémité_levier_AV', (.632, -.350, 1.048), (.010, .010, .008), M_ALU, C, seg=16, rings=8)
    cyl_between('ZEN_Pivot_levier_AV', (.540, -.277, 1.064), (.540, -.249, 1.064), .012, M_ACIER, C, segs=14)
    # poignée d'embrayage gauche miroir (simplifiée)
    tube_curve('ZEN_Levier_embrayage_G', [(.526, .264, 1.060), (.548, .294, 1.066), (.596, .343, 1.058), (.632, .350, 1.046)],
               .0060, M_ALU, C, kind='BEZIER', res=3)
    # rétroviseurs : tiges, coques noires et miroirs
    for s in (-1, 1):
        tag = 'D' if s < 0 else 'G'
        yb = s * .263
        mir_c = Vector((.454, s * .344, 1.232))
        tube_curve('ZEN_Rétroviseur_tige_' + tag,
                   [(.536, yb, 1.066), (.534, s * .288, 1.120), (.512, s * .326, 1.182), tuple(mir_c)],
                   .0085, M_ACIER, C, kind='BEZIER', res=3)
        # coque : ellipsoïde aplati et incliné
        ellipsoid('ZEN_Rétroviseur_coque_' + tag, tuple(mir_c), (.079, .031, .050), M_NOIR, C, seg=36, rings=16,
                  rot=(R(s * -8), R(-10), R(s * 17)))
        # glace : disque ovale légèrement en avant de la coque
        ellipsoid('ZEN_Rétroviseur_glace_' + tag, (mir_c.x - .008, mir_c.y + s * -.025, mir_c.z + .005),
                  (.065, .009, .038), M_CHROME, C, seg=32, rings=12, rot=(R(s * -8), R(-10), R(s * 17)))
        # clignotant intégré au dos de la coque (ambre, côté extérieur)
        if s < 0:
            ellipsoid('ZEN_Rétroviseur_led', (mir_c.x - .047, mir_c.y - .006, mir_c.z + .012), (.022, .012, .010), M_AMBRE, C, seg=20, rings=10)
    # petit saute-vent fumé au-dessus du museau
    cu = bpy.data.curves.new('ZEN_Saute_vent', 'CURVE'); cu.dimensions = '3D'
    # petite plaque courbée via 2 courbes horizontales et une surface : plus simple, un ellipsoïde très aplati
    ellipsoid('ZEN_Saute_vent', (.690, 0, 1.034), (.135, .105, .021), M_VERRE, C, seg=36, rings=10, rot=(0, R(-10), 0))
    # petit cabochon / écran du tableau de bord
    ellipsoid('ZEN_Compteur_coque', (.606, 0, 1.025), (.070, .080, .032), M_NOIR, C, seg=28, rings=10, rot=(0, R(-46), 0))
    ellipsoid('ZEN_Compteur_verre', (.590, 0, 1.034), (.058, .067, .022), M_VERRE, C, seg=28, rings=10, rot=(0, R(-46), 0))


# ---------------------------------------------------------------------------
# VISSERIE DE CARROSSERIE
# ---------------------------------------------------------------------------
def build_fasteners():
    C = COL_NAME['09_VISSERIE']
    # vis de carénage sur les flancs (côté droit et gauche)
    for s in (-1, 1):
        for i, (x, z) in enumerate(((.250, .690), (.320, .800), (.550, .810), (.700, .760), (.830, .800), (.890, .866), (.200, .610))):
            yy = s * (.185 if x < .7 else .145 if x < .9 else .095)
            ellipsoid('ZEN_Vis_carénage_%d_%d' % (s, i), (x, yy, z), (.0085, .0035, .0085), M_ARGENT, C, seg=12, rings=6)
    # vis du support de plaque et des commodos
    for s in (-1, 1):
        for i, (x, y, z) in enumerate(((.50, s * .279, 1.054), (.590, s * .301, 1.049))):
            ellipsoid('ZEN_Vis_commande_%d_%d' % (s, i), (x, y, z), (.006, .004, .006), M_ARGENT, C, seg=12, rings=6)
    # têtes de boulons moteur (couvercle d'allumage droit)
    for k in range(6):
        a = 2 * math.pi * k / 6
        ellipsoid('ZEN_Boulon_moteur_%d' % k, (-.012 + .060 * math.cos(a), -.147, .323 + .058 * math.sin(a)),
                  (.006, .003, .006), M_ARGENT, C, seg=12, rings=6)


# ---------------------------------------------------------------------------
# STUDIO
# ---------------------------------------------------------------------------
def build_studio():
    # sol
    verts = [(-8, -8, 0), (8, -8, 0), (8, 8, 0), (-8, 8, 0)]
    floor_mat = pbr('ZEN_Sol_ardoise', srgb(23, 26, 31), metal=.35, rough=.28, coat=.25,
                    bump=(55, .22, .0015, 4, .7))
    add_mesh('RENDU_Sol', verts, [(0, 1, 2, 3)], floor_mat, RENDU, recalc=False)
    # monde : léger dégradé bleu nuit
    world = bpy.data.worlds.new('Monde_Zenvora'); S.world = world; world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements
    e[0].position = .0; e[0].color = (0.008, .012, .020, 1)
    e[1].position = .70; e[1].color = (0.030, .050, .080, 1)
    el = ramp.color_ramp.elements.new(.50); el.color = (0.10, .060, .038, 1)
    el2 = ramp.color_ramp.elements.new(.58); el2.color = (0.022, .030, .060, 1)
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .42

    def area(name, loc, target, power, size, color, shape='RECTANGLE', size_y=None):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = color
        ld.shape = shape; ld.size = size
        if size_y is not None and shape == 'RECTANGLE': ld.size_y = size_y
        ob = bpy.data.objects.new(name, ld); RENDU.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return ob
    area('Lumière_cle_chaude', (2.6, -3.3, 3.4), (0, 0, .55), 800, 2.6, (1.0, .86, .72))
    area('Lumière_fill_froide', (-3.2, -2.4, 2.0), (0, 0, .55), 420, 3.0, (.48, .68, 1.0))
    area('Lumière_rim_chaude', (-1.0, 3.0, 2.7), (.4, 0, .65), 900, 2.4, (1.0, .46, .20))
    area('Lumière_rim_froide', (3.0, 2.8, 2.4), (0, 0, .65), 750, 2.2, (.35, .62, 1.0))
    area('Lumière_toit', (0, 0, 4.2), (0, 0, .6), 300, 3.5, (1.0, .96, .90))
    # bandelettes lumineuses en arrière-plan (halo)
    for i, (x, y, z, colr, s) in enumerate([(-1.9, 2.4, .8, (1.0, .26, .07, 1.0), .040),
                                            (2.1, 2.3, 1.1, (.12, .35, .8, 1.0), .035)]):
        m = pbr('ZEN_Néon_%d' % i, colr, emission=colr, e_strength=7.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=s, location=(x, y, z))
        ob = bpy.context.object; ob.name = 'RENDU_Néon_%d' % i
        for c in list(ob.users_collection): c.objects.unlink(ob)
        RENDU.objects.link(ob); ob.data.materials.append(m)
    # caméras
    def cam(name, loc, target, lens=55, dof=None, fstop=4.0, ortho=None, res=(1600, 1000)):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
        cd.clip_start = .03; cd.clip_end = 500
        if ortho:
            cd.type = 'ORTHO'; cd.ortho_scale = ortho
        ob = bpy.data.objects.new(name, cd); RENDU.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        if dof is not None:
            cd.dof.use_dof = True; cd.dof.focus_distance = (Vector(dof) - Vector(loc)).length; cd.dof.aperture_fstop = fstop
        ob['resolution_x'] = res[0]; ob['resolution_y'] = res[1]
        return ob
    c1 = cam('Cam_Hero_34', (2.95, -4.05, 1.55), (.02, 0, .62), lens=64, dof=(0, 0, .65), fstop=6.3)
    c2 = cam('Cam_Profil_Droit', (-.02, -5.8, .86), (-.02, 0, .63), lens=84, ortho=None, dof=(-.02, 0, .63), fstop=9.0)
    c3 = cam('Cam_Arriere_34', (-3.05, -3.45, 1.58), (-.05, 0, .64), lens=58, dof=(-.05, 0, .65), fstop=6.3)
    c4 = cam('Cam_Detail_Avant', (1.95, -2.55, 1.22), (.25, 0, .68), lens=68, dof=(.3, 0, .68), fstop=6.3)
    S.camera = c1
    S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = True; S.cycles.device = 'CPU'
    S.render.resolution_x = 1600; S.render.resolution_y = 1000; S.render.resolution_percentage = 100
    S.render.image_settings.file_format = 'PNG'; S.render.film_transparent = False
    S.view_settings.view_transform = 'Standard'
    S.view_settings.look = 'None'
    S.view_settings.exposure = -0.95
    S.render.image_settings.color_mode = 'RGB'
    return c1, c2, c3, c4


# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------
build_wheels()
build_front_brake_fork()
build_front_fender()
build_shock_swingarm()
build_engine_frame()
build_exhaust()
nose, rear = build_body()
build_seat()
build_livery(nose, rear)
build_front_face()
build_rear_light_plate()
build_cockpit()
build_fasteners()
cams = build_studio()

# vue d'ouverture du .blend : cadrée sur la moto, avec un clip adapté à l'échelle humanoïde
def setup_viewport():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                for sp in area.spaces:
                    if sp.type == 'VIEW_3D':
                        sp.clip_start = .01; sp.clip_end = 100
                        sp.region_3d.view_location = (0, 0, .62)
                        # vue de la caméra héro
                        sp.region_3d.view_distance = 5.7
                        sp.region_3d.view_rotation = cams[0].rotation_euler.to_quaternion()
                        sp.region_3d.view_perspective = 'PERSP'
                        sp.shading.type = 'MATERIAL'
                        sp.overlay.show_overlays = False
    print('ZEN_VIEWPORT_OK')

setup_viewport()

# exporter le .blend + le GLB (tous les objets de la moto uniquement)
S.camera = cams[0]
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'Zenvora.blend'), compress=True)
for o in bpy.context.scene.objects: o.select_set(False)
for o in COL.all_objects: o.select_set(True)
bpy.context.view_layer.objects.active = ROOT_OB
bpy.ops.export_scene.gltf(filepath=str(ROOT / 'Zenvora.glb'), export_format='GLB',
                          use_selection=True, export_apply=True, export_yup=True, export_image_format='AUTO')
print('ZENVORA_BUILD_OK', len(bpy.data.objects))
