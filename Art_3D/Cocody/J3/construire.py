"""Babi Life · Cocody, volumes du jour 3. Exécuter hors éditeur avec bpy et shapely."""
import bpy, shapely as s, math, json
from pathlib import Path
from mathutils import Vector
from math import cos, sin, radians, hypot
OUT=Path(__file__).resolve().parent
# Coordonnées sur la carte Higgsfield lue à 50 %. Origine au passage piéton.
def xy(x,y):return ((x-552)*.36,(218-y)*.42)
def uv(x,y):return (x/.36+552,218-y/.42)
def line(points):return s.LineString([xy(*a) for a in points])
def poly(points):return s.Polygon([xy(*a) for a in points])
def disc(pt,r):return s.Point(*xy(*pt)).buffer(r,quad_segs=12)
def rect(x,y,w,d,a=-19):
    u,v=xy(x,y);c=cos(radians(a));t=sin(radians(a))
    return s.Polygon([(u+i*w*.18*c-j*d*.21*t,v+i*w*.18*t+j*d*.21*c) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.name='Cocody · J3'
def group(label):
    global col
    col=bpy.data.collections.new(label)
    scene.collection.children.link(col)
colors={'socle':'b8a78a','rive':'e7cea0','sol':'dfd9c8','eau':'62a7b1','voie':'717983','filet':'faf5dc','chemin':'f8efdb','vert':'b0bd98','pelouse':'92ae87','masse':'e9e5db','toit':'fbf8ed','vide':'adaca3','campus':'9cbcd0','bleu':'376c96','residence':'b6a5c8','violet':'75558a','boutique':'df9a77','rouge':'b55539','arret':'eca83e','ombre':'625c4f','repere':'c86732'}
mats={}
for name,h in colors.items():
    m=bpy.data.materials.new(name)
    def channel(i):
        u=int(h[i:i+2],16)/255
        return u/12.92 if u<.04045 else ((u+.055)/1.055)**2.4
    m.diffuse_color=(*[channel(k) for k in (0,2,4)],1)
    m.roughness=.94;mats[name]=m
    bsdf=m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=m.diffuse_color
    bsdf.inputs['Roughness'].default_value=.94

def solid(name,shape,z,h,mat):
    shape=s.set_precision(shape,.001)
    if shape.is_empty:raise ValueError(name)
    vertices=[];faces=[];ids={}
    def pt(xy,k):
        key=(round(xy[0],4),round(xy[1],4),k)
        if key not in ids:
            ids[key]=len(vertices);vertices.append(key)
        return ids[key]
    for p in s.get_parts(shape):
        if p.area<.0001: continue
        p=s.orient_polygons(p)
        for tri in s.get_parts(s.constrained_delaunay_triangles(p)):
            ring=list(s.orient_polygons(tri).exterior.coords)[:-1]
            faces.append([pt(q,z+h) for q in ring])
            faces.append([pt(q,z) for q in ring[::-1]])
        for r in [p.exterior,*p.interiors]:
            for a,b in zip(r.coords,r.coords[1:]):
                faces.append([pt(a,z),pt(b,z),pt(b,z+h),pt(a,z+h)])
    u,v=shape.centroid.coords[0]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(a-u,b-v,c-z) for a,b,c in vertices],[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    obj.location=(u,v,z);col.objects.link(obj);mesh.materials.append(mats[mat])
    return obj
def box(name,x,y,w,d,h,mat,z=.12,a=-19):
    return solid(name,rect(x,y,w,d,a),z,h,mat)
def stripe(name,pts,width,mat='chemin',z=.075,h=.045):
    return solid(name,line(pts).buffer(width/2,cap_style=2,join_style=2),z,h,mat)
def pad(name,l,z,h,m):
    return solid(name,s.union_all(l),z,h,m)

group('01 · Emprise et lagune')
frame=poly([(0,0),(1248,0),(1248,832),(0,832)])
coast=[(1248,114),(1206,154),(1183,168),(1161,204),(1149,243),(1146,282),(1137,297),(1132,354),(1115,384),(1108,416),(1090,449),(1058,486),(1048,508),(1044,550),(1033,576),(1013,604),(1015,639),(992,675),(986,706),(966,749),(935,783),(923,810),(901,832)]
water=poly(coast+[(1248,832)])
land=frame.difference(water)
solid('Socle 449 x 349 m',frame,-5,3.2,'socle')
solid('Lagune Ebrie',water,-1.8,1.15,'eau')
solid('Berge',land,-1.8,1.52,'rive')
inland=land.difference(line(coast).buffer(4.2))
solid('Plateau',inland,-.28,.28,'sol')
group('02 · Voirie et carrefours')
A=(278,126);B=(93,461);C=(691,262);D=(849,309);E=(645,422);F=(598,590);G=(798,470);H=(742,640)
edges=[
 [(344,-28),A,(179,314),B,(-18,673)],
 [(-25,279),(179,314)],[A,(552,218),C,D,(905,192),(693,136)],
 [B,F,H,(988,718)],[C,E,F],[D,G,H,(682,852)],[E,G,(1060,493)]]
roads=s.union_all([line(row).buffer(5.8 if i in (0,2,3,5) else 4.9,join_style=1) for i,row in enumerate(edges)]+[disc(p,13) for p in [G,H]])
roads=roads.intersection(inland)
solid('Rubans de voirie',roads,0,.045,'voie')
shoulder=roads.buffer(1.85,quad_segs=4).difference(roads).intersection(inland)
solid('Bords de voie',shoulder,0,.105,'chemin')
for i,p in enumerate([G,H]):
    solid('Anneau '+str(i+1),disc(p,7.15),.045,.22,'sol')
    solid('Ilot '+str(i+1),disc(p,6.25),.265,.29,'pelouse')
dashes=[]
for row in edges:
    for a,b in zip(row,row[1:]):
        l=line([a,b]);gap=15 if a in [G,H] else 7;end=15 if b in [G,H] else 7
        while gap<l.length-end:
            dashes.append(s.LineString([l.interpolate(gap),l.interpolate(gap+2.9)]).buffer(.108,cap_style=2))
            gap+=6.9
solid('Axe des voies',s.union_all(dashes).intersection(roads.buffer(-.25)),.045,.013,'filet')
pad('Passage pieton nord',[rect(552+i*1.25,218-i*3.1,14,1.55) for i in range(-4,5)],.046,.02,'filet')
group('03 · Ilots')
green=inland.difference(roads.buffer(2.1,quad_segs=3))
solid('Emprises vegetales',green,0,.068,'vert')
paths=[[(552,218),(511,320),(489,314),(470,365),(409,347),(346,528)],[(303,233),(262,322),(302,335),(280,410),(458,467),(495,377)],[(259,359),(349,389),(382,336),(483,360)],[(309,157),(294,204),(316,210),(270,334)],[(507,453),(568,475)],[(532,268),(306,198)],[(558,197),(570,170),(553,157),(580,36)],[(562,196),(642,222),(662,149)],[(662,164),(792,198)],[(866,347),(1005,392)],[(834,416),(917,438),(951,449)],[(922,422),(904,478)],[(510,-10),(434,155)],[(814,-10),(794,145)],[(827,205),(790,278)],[(130,497),(411,566),(693,657)],[(201,482),(150,630)],[(327,523),(267,669)],[(460,559),(400,705)],[(563,589),(499,748)],[(624,599),(570,773)],[(56,604),(637,809)],[(800,587),(963,634)],[(742,756),(917,814)]]
pathshape=s.union_all([line(row).buffer(2.25 if i in (0,1,7) else 1.55,cap_style=2,join_style=2) for i,row in enumerate(paths)]).intersection(green)
ilot=col
buildings=[]
def mass(name,x,y,w,d,h,m='masse',a=-19,cap=False):
    footprint=rect(x,y,w,d,a)
    buildings.append((name,footprint))
    solid(name,footprint,.068,h,m)
    if cap:solid(name+' · dalle',footprint.buffer(.24,join_style=2),h+.068,.34,'toit')
def batch(prefix,data,mat='masse',cap=False):
    for i,row in enumerate(data):
        mass(prefix+' '+str(i+1).zfill(2),*row[:5],mat,row[5] if len(row)>5 else -19,cap)
group('04 · Campus')
batch('Aile',[(275,273,29,90,9,-24),(234,365,28,70,8,-24),(302,352,76,19,5),(387,294,148,32,10),(519,350,20,88,5),(498,450,28,62,7),(598,322,65,30,10),(571,489,44,104,14,-16)],'campus',True)
# Le porche et la galerie restent ouverts au niveau du sol.
box('Galerie',488,315,57,17,1.9,'bleu',4.1)
for x,y in [(469,309),(510,322)]:
    box('Appui',x,y,3,13,4,'campus')
box('Auvent du hall',386,315,77,13,1,'bleu',3.7)
for x,y in [(355,306),(416,325)]:
    box('Appui du hall',x,y,3,3,3.6,'bleu')
for x,y in [(516,252),(553,265)]:
    box('Montant entree',x,y,4,6,4.56,'bleu',.064)
box('Entree du campus',534.5,258.5,42,7,1.1,'bleu',4.6)
terrain=rect(430,422,85,86)
solid('Terrain de sport',terrain,.12,.05,'pelouse')
pad('Trace terrain',[terrain.boundary.buffer(.11),rect(430,422,85,.6),disc((430,422),4).boundary.buffer(.105)],.17,.025,'filet')
group('05 · Residence')
batch('Logement',[(710,222,109,34,8),(609,189,52,31,8),(602,117,70,40,15,-13),(748,109,112,22,6,-15)],'residence',True)
box('Hall residence',713,243,27,9,4.1,'violet')
box('Entree residence',713,245,37,12,.65,'violet',4.2)
group('06 · Commerce')
batch('Boutique',[(930,402,62,40,5),(989,416,56,41,9),(886,390,20,41,6)],'boutique',True)
box('Auvent marche',920,426,66,17,.82,'rouge',3.48)
for x,y in [(892,419),(945,436)]:
    box('Appui auvent',x,y,2.3,2.3,3.45,'rouge')
group('07 · Arrets')
def stop(name,x,y,angle):
    def local(s,t):
        a=radians(angle);u,v=xy(x,y)
        return uv(u+s*cos(a)-t*sin(a),v+s*sin(a)+t*cos(a))
    box(name+' · quai',x,y,24,8,.18,'chemin',.105,angle)
    box(name+' · abri',x,y,19,6.5,.32,'arret',3.05,angle)
    for d in [-2.9,2.9]:box(name+' · support',*local(d,.82),.95,1,2.78,'ombre',.28,angle)
    box(name+' · banc',*local(0,.56),13,1.6,.50,'arret',.28,angle)
    box(name+' · poteau',*local(-4.6,0),.68,.57,3.3,'ombre',.1,angle)
    box(name+' · signal',*local(-4.6,0),3.1,.8,1.2,'arret',2.4,angle)
stop('Nord',532,189,-19)
stop('Ouest',152,402,64)
stop('Sud',628,627,161)
stop('Est',857,427,-13)
group('08 · Contexte')
# Îlots de contexte, sans façades, mobilier ni textures.
lots=[
(370,99,24,60,5,-24),(416,96,66,20,5),(434,120,21,32,5),(465,15,87,44,6),
(180,203,29,23,4),(90,130,51,70,6),(152,53,50,30,8),(215,19,61,25,5),
(50,334,72,28,4,-14),(25,432,53,35,6),(22,381,38,23,4),
(470,115,22,30,4),(517,148,29,18,4),(702,45,50,37,6),(756,40,48,23,6),(856,34,34,63,5),(885,106,30,23,5),
(322,205,28,20,5),(415,256,61,26,5),(580,393,19,29,4),(603,399,20,31,6),(594,416,13,14,3),
(719,356,41,31,7),(764,402,39,29,8),(766,338,19,23,5),(798,353,21,27,5),(704,409,31,13,4),
(675,493,26,24,4),(708,491,24,30,6),(687,535,76,10,3),(724,563,10,42,3),
(928,275,37,28,7),(1024,300,78,51,15,-16),(918,313,25,23,6),(936,363,40,19,6),(807,231,21,28,4),(830,250,18,20,5),
(840,533,26,39,5),(882,524,28,32,5),(910,534,28,29,5),(958,546,24,31,4),(811,610,41,16,4),(896,624,71,39,13),
(808,722,27,21,4),(849,743,30,22,6),(811,787,28,28,5),(765,768,21,32,4),
(126,553,52,23,5),(104,588,34,35,5),(169,596,24,25,5),(211,565,41,33,6),(207,630,41,18,5),
(299,585,41,28,6),(273,645,24,27,5),(321,656,37,16,5),(359,610,31,24,5),
(411,613,32,33,7),(473,638,32,36,7),(521,653,20,27,5),(452,696,29,25,6),
(615,683,59,29,6),(586,745,55,39,6),(106,713,32,49,7),(227,738,43,47,7),
(360,774,49,31,5),(302,801,50,27,6),(400,806,34,28,5)]
for i,row in enumerate(lots):
    x,y,w,d,h,*other=row;a=other[0] if other else -19
    shape=rect(x,y,w,d,a)
    if green.contains(shape) and shape.distance(rect(530,190,25,9))>2 and not any(shape.distance(b)<.75 for _,b in buildings):
        mass('Ilot '+str(i+1).zfill(2),x,y,w,d,h,'masse',a)
col=ilot
pathshape=pathshape.difference(s.union_all([p for _,p in buildings]))
solid('Circulations schematiques',pathshape,.068,.043,'chemin')
print('Volumes principaux et contexte',len(buildings))
for i,(name,p) in enumerate(buildings):
    for name2,q in buildings[:i]:
        if p.intersection(q).area>.05:print('CONTACT',name,name2,round(p.intersection(q).area,2))
    if p.intersection(roads).area>.01:print('ROUTE',name,round(p.intersection(roads).area,2))
    if p.intersection(pathshape).area>2:print('ALLEE',name,round(p.intersection(pathshape).area,2))
group('09 · Reperes et vues')
views=[('Ensemble',(624,416),0,534,(0,-.68,1)),('Campus',(415,350),3,185,(.45,-.88,.85)),('Residence',(677,186),3,128,(.41,-1,.69)),('Commerce',(929,402),2,109,(-.4,-1,.71)),('Arret',(549,218),1.5,83,(-.64,1,.47))]
for name,pt,height,width,direction in views:
    loc=Vector((*xy(*pt),height))
    data=bpy.data.cameras.new(name)
    data.type='ORTHO';data.ortho_scale=width;data.clip_end=1600
    camera=bpy.data.objects.new('Vue '+name,data)
    col.objects.link(camera)
    camera.location=loc+Vector(direction).normalized()*600
    camera.rotation_euler=(loc-camera.location).to_track_quat('-Z','Y').to_euler()
    if name=='Ensemble':scene.camera=camera
refs=[('Arret nord',(540,192)),('Passage',(552,218)),('Entree campus',(534.5,258.5)),('Cour',(425,341)),('Residence',(713,251)),('Commerce',(920,441)),('Terrain',(430,422))]
for name,pt in refs:
    ob=bpy.data.objects.new('Point '+name,None);col.objects.link(ob)
    ob.location=(*xy(*pt),.2);ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.9
    ob['position_plan_px']=[2*t for t in pt]
# Deux repères de gabarit, hauteur 1,80 m.
for i,pt in enumerate([(545,193),(479,302)]):
    solid('Echelle 180 cm '+str(i+1),disc(pt,.27),.13,1.8,'repere')
scene.world=bpy.data.worlds.new('Ambiance')
scene.world.color=(.67,.72,.8)
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs['Color'].default_value=(.88,.89,.94,1)
sky.inputs['Strength'].default_value=.84
scene.view_settings.view_transform='AgX'
sun=bpy.data.lights.new('Soleil','SUN');sun.energy=2.8;sun.angle=.14
obj=bpy.data.objects.new('Soleil',sun);col.objects.link(obj)
obj.rotation_euler=(radians(28),radians(-32),radians(-22))
scene.render.resolution_x=1920;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.render.use_file_extension=True
scene['Phase']='Mani · J3 · implantation provisoire · aucune finition'
scene['Echelle']='Origine au passage pieton, est +X, nord +Y. Unites en metres, valeurs de travail.'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.clip_end=2800;v.clip_start=.05;v.overlay.show_overlays=False
            v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.show_cavity=True
            v.region_3d.view_distance=365;v.region_3d.view_location=Vector((*xy(624,416),0))
            v.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            v.region_3d.view_perspective='ORTHO'
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//Perspective.png'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Cocody-J3.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'Cocody-J3.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_extras=True)
(OUT/'reperes.json').write_text(json.dumps({'unite':'m','origine':'passage nord','axes':'Blender X est, Y nord','points':[dict(nom=n,pixel=[x*2,y*2],xy=[round(a,3) for a in xy(x,y)]) for n,(x,y) in refs]},ensure_ascii=False,indent=2),encoding='utf-8')
print('OK Blender',bpy.app.version_string,'objets',len(scene.objects))
