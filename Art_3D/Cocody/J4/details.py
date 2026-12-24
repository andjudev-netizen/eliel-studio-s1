# Détails réservés au modèle éditable et aux rendus Cycles.
random.seed(211)
batch=defaultdict(lambda:[[],[],[]])
group('20 · Portail et jardin · détails')

# Pied des murs, joints creux, bavettes du couronnement
for k in (-1,1):
    cube(k*14.12,10.02,.207,21.5,.106,.22,'beton')
    cube(k*14.12,9.974,3.531,21.5,.026,.031,'couloir')
    for x in (3.62,7.98,12.55,17.15,21.75,24.65):
        cube(k*x,10.19,.17,.758,.79,.194,'pin')
    for x in (5.84,10.23,14.8,19.38):
        cube(k*x,10.05,3.675,.055,.081,.858,'acier')
    # Paumelles, butées et platines
    for z in (.53,2.12,3.82):
        cube(1.95*k,10.24,z,.075,.42,.23,'acier')
        for j in (-1,1):rod((1.888*k,10.18,z+.11+j*.073),(1.94*k,10.18,z+.11+j*.073),.023,'metal',N=6)
    for j in range(3):
        cube(2.61*k,9.514,1.33+1.25*j,1.342,.009,.008,'pin')
    cube(k*2.50,8.94,1.21,.735,.78,.014,'terre')
    cube(11.18,28.35+k*3.92,1.08,.792,.792,.013,'terre')
    for x in (4.5,7.2,11.6,16.1):
        post(k*x,8.79,.38,.089,.19,'nuit',16)
        post(k*x,8.79,.57,.071,.012,'lum',16)
    # Grilles d’évacuation dans le fil d’eau
    for x in (4.7,10.65,16.35):
        cube(k*x,5.53,.091,.86,.36,.014,'nuit')
        for j in range(16):cube(k*x-.398+j*.053,5.53,.105,.019,.352,.012,'acier')
        for j in (-1,1):cube(k*x,5.53+j*.17,.106,.85,.024,.012,'metal')
for x in (-4.95,4.95):
    for z in (5.69,7.05):rod((x,8.765,z),(x,8.792,z),.024,'metal',N=12)
cube(0,8.77,5.54,10.83,.052,.035,'pin')
cube(0,8.781,7.18,10.83,.048,.028,'pin')
for x in (-3.75,-2,0,2,3.75):
    for y in (9.64,11.72,13.85):post(x,y,5.495,.135,.028,'metal',24)
# Sous-faces de galerie et véritables baies en profondeur
group('21 · Coursives et menuiseries')
for x,y,a,count in ((0,59,0,10),(-20.42,40.52,pi/2,9),(20.42,46.65,-pi/2,6)):
    u,v=cos(a),sin(a)
    def pose(i,j,z,w,d,h,m):cube(x+i*u-j*v,y+i*v+j*u,z,w,d,h,m,a)
    for niveau in range(3):
        z=.22+3.55*niveau
        pose(0,-.307,z+.057,count*4.1,.039,.038,'couloir')
        pose(0,1.859,z+.48,count*4.1,.081,.106,'couloir')
        for i in range(count):
            t=(i+.5-count*.5)*4.1
            pose(t,1.942,z+2.78,3.52,.074,.043,'acier')
            for k in (-1,1):
                pose(t+k*1.678,1.955,z+.56,.087,.102,2.48,'acier')
            if i%2==0:
                pose(t,1.07,z+3.47,1.22,.26,.064,'cadre')
                pose(t,1.07,z+3.45,1.18,.21,.024,'lum')
            if i%3==0:
                pose(t-1.22,1.89,z+.49,.879,.14,2.39,'pin')
                pose(t-1.22,1.8,z+1.49,.67,.035,1.24,'verre')
                pose(t-.92,1.76,z+1.35,.046,.044,.24,'metal')
                pose(t-.97,1.723,z+1.47,.15,.06,.043,'metal')
            if niveau and i%3==2:
                for k in range(12):pose(t+.34,1.924,z+2.33-k*.061,1.43,.087,.022,'couloir')
    for k in (-1,1):
        t=(count*.50-.052)*4.1*k
        rod((x+t*u+.215*v,y+t*v-.215*u,.3),(x+t*u+.215*v,y+t*v-.215*u,10.69),.051,'vertJ',N=12)
        for z in (1,4.56,8.13,10.55):pose(t,-.213,z,.131,.124,.06,'pin')
group('27 · Mobilier de cour')
for x,y,a in ((-8.66,25.9,1),(-10.75,39.1,1),(10.25,41.4,-1)):
    for j in range(6):
        cube(x+(j-2.5)*.085,y,.663,.077,1.91,.044,'bois')
    for j in range(4):
        cube(x-a*(.242+j*.012),y,.79+.095*j,.047,1.91,.082,'bois')
    for k in (-1,1):
        yy=y+k*.705
        cube(x,yy,.598,.544,.059,.066,'acier')
        cube(x-a*.261,yy,.57,.068,.060,.569,'acier')
        for i in (-1,1):
            cube(x+.192*i,yy,.21,.063,.073,.394,'acier')
            cube(x+.192*i,yy,.21,.126,.132,.023,'metal')
        for j in range(6):post(x+(j-2.5)*.085,yy,.707,.008,.003,'metal')
for x,y in ((-8.61,27.56),(10.14,43.4)):
    post(x,y,.21,.197,.79,'acier',28)
    for j in range(20):
        a=j*pi/10
        cube(x+.201*cos(a),y+.201*sin(a),.31,.029,.05,.68,'bois',a)
    for z in (.29,.95):post(x,y,z,.224,.03,'pin',32)
    for k in (-1,1):post(x,y+.18*k,.98,.014,.184,'acier')
    post(x,y,1.16,.241,.047,'vertJ',32)
# Lames et montants en retrait derrière les arcades hautes
for x in (-14.25,-11.75,-9.25,-6.75):
    cube(x,20.732,10.53,2.18,.139,3.34,'verre')
    for k in (-1,0,1):cube(x+1.083*k,20.62,10.5,.075,.135,3.39,'acier')
    cube(x,20.60,13.06,2.23,.11,.081,'acier')
    for z in (10.55,13.91):cube(x,20.59,z,2.26,.137,.083,'cadre')
# Encadrement des menuiseries de l'étage, lumière réfléchie sur les vitrages
for x in (-18.45,-14.35,-10.25,-6.15,-2.05,2.05,6.15,10.25,14.35,18.45):
    for k in (-1,1):cube(x+k*1.70,15.67,5.79,.081,.166,3.79,'acier')
for y in (14.35,17.49,20.72):
    for k in (-1,1):cube(k*2.232,y,3.012,.045,.268,.039,'acier')
# Joints de couronnement et goutte d'eau sur les piliers
for x in (-2.61,2.61):
    cube(x,9.424,3.045,.264,.054,.873,'acier')
    for z in (3.03,3.864):cube(x,9.359,z,.245,.125,.038,'nuit')
for k in (-1,1):
    cube(k*2.61,9.52,.39,1.349,.024,.032,'pin')
    for j in range(7):
        cube(k*2.605,10.91+.34*j,5.505,1.22,.023,.016,'couloir')
# Repères de l’accueil, paillasson encastré, lignes de sécurité
group('22 · Scolarité · seuil')
cube(13.12,28.35,.214,1.42,2.98,.017,'acier')
for i in range(42):cube(12.43+i*.0335,28.35,.232,.015,2.94,.009,'couloir')
for y in (24.15,25.35,26.55,27.75,28.95,30.15,31.35,32.55):
    for z in (1.29,1.36):cube(13.989,y,z,.011,1.117,.021,'cadre')
    cube(13.938,y,2.76,.039,1.16,.023,'metal')
for y in (25.7,31.0):
    cube(16.43,y,1.95,.16,.127,.48,'lum')
for i in range(14):
    cube(15.657,29.442,1.338+.005*i,.29,.215,.004,'craie' if i%3 else 'sable')
# Plaque boulonnée et drisse du mât
for x in (-3.71,3.71):
    for z in (.56,2.09):rod((x,34.33,z),(x,34.363,z),.028,'metal',N=12)
post(-6.75,37.55,.38,.168,.24,'acier',20)
post(-6.75,37.55,.62,.118,.31,'metal',20)
post(-6.87,37.55,1.41,.009,7.28,'craie',6)
for z in (1.41,8.68):rod((-6.87,37.55,z),(-6.75,37.55,z),.018,'metal')

# Végétation en volume. Rameaux et touffes liés pour garder la scène modifiable.
def assembler(collection):
    points,faces,mat=batch.pop(collection)
    noms=list(dict.fromkeys(mat))
    me=bpy.data.meshes.new(collection.name)
    me.from_pydata(points,[],faces);me.update()
    for n in noms:me.materials.append(M[n])
    for f,m in zip(me.polygons,mat):f.material_index=noms.index(m)
    return me
def instance(me,p,scale=1,angle=0):
    ob=bpy.data.objects.new(me.name,me);C.objects.link(ob)
    ob.location=rot@V(p);ob.rotation_euler.z=radians(161)+angle
    ob.scale=(scale,)*3
    return ob
for coll in list(batch):
    ob=instance(assembler(coll),(0,0,0))
    projection(ob.data,3.8)
    mod=ob.modifiers.new('Arêtes finies','BEVEL');mod.width=.004;mod.segments=2;mod.harden_normals=True
def lame(p,d,h,retombee,w,m,N=6):
    p=V(p);d=V(d)
    lat=V((-d.y,d.x,0)).normalized()
    verts=[];faces=[]
    for j in range(N+1):
        t=j/N
        axe=p+d*t+V((0,0,h*t-retombee*t*t))
        l=w*(.017+sin(pi*t)**.73)
        normal=V((0,0,l*.28))
        verts.extend([axe-lat*l-normal,axe,axe+lat*l-normal])
        if j:
            k=j*3
            faces.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
    mesh(verts,faces,m)
def touffe(taille,nb):
    for i in range(nb):
        a=i*2.399+R(-.16,.16)
        e=R(.18,.88)*taille
        s=R(.65,1.24)*taille
        b=V((cos(a),sin(a),0))
        lame(b*R(.01,.09),b*e,s*1.56,s*(.32+.91*e/taille),R(.018,.044)*taille,random.choice(('olive','feuille','frais','mousse','frais','citron')),8)
group('23 · Cordylines')
for j in range(3):
    touffe(1.1,46)
    plante=assembler(C)
    for x,y,z in [(-2.5,8.94,1.222),(2.5,8.94,1.222),(11.18,24.43,1.096),(11.18,32.27,1.096)]:
        instance(plante,(x+R(-.12,.12),y+R(-.12,.12),z),R(.53,.85) if y<12 else R(.85,1.38),R(0,6.28))
    for x,y in [(-6.5,38),(5.34,38),(-11,27),(-15.3,25),(-13,32),(13.45,38),(-5.3,47),(4,47)]:
        instance(plante,(x+R(-.38,.38),y+R(-.38,.38),.419),R(.54,1.17),R(0,6.28))

group('24 · Haies · ixoras')
def rameau(p,d,h,nb):
    tip=p+d+V((0,0,h))
    rod(p,tip,.008,'feuille',.002,5)
    for j in range(nb):
        a=j*2.399+R(-.3,.3)
        e=R(.065,.14)
        lame(p.lerp(tip,(j+1)/nb),V((cos(a)*e,sin(a)*e,0)),e*R(.55,1.46),e*.57,e*.265,random.choice(('frais','olive','feuille','citron') if j>nb*.59 else ('mousse','feuille','sapin')),4)
    return tip
for i in range(3):
    for j in range(41):
        p=V((R(-.21,.21),R(-.19,.19),0))
        t=rameau(p,V((R(-.092,.092),R(-.092,.092),0)),R(.23,.45),9)
        if j%12==0:
            for a in range(8):
                centre=t+V((R(-.037,.037),R(-.03,.03),.068+R(-.016,.019)))
                for k in range(4):
                    u=V((cos(k*pi/2),sin(k*pi/2),0))*.016
                    v=V((-u.y,u.x,.005))
                    q(centre,centre+u-v*.66,centre+u*1.48,centre+u+v*.66,'corail' if i else 'jaune')
    plante=assembler(C)
    for k in (-1,1):
        for j in range(13):instance(plante,((3.66+.46*(j*3+i))*k,9.17+R(-.08,.08),.42),R(.95,1.19),R(0,6.28))
        for j in range(6):
            instance(plante,(k*7.08,33.11+(j*3+i)*.439,.42),R(.83,1.08),R(0,6.28))
    for j in range(11):
        x=-7+.438*(j*3+i)
        instance(plante,(x,32.56,.421),R(.68,.83),R(0,6.28))
        instance(plante,(x,40.88,.421),R(.85,1.14),R(0,6.28))

group('25 · Frondaisons')
# Branches secondaires raccordées aux houppiers existants
branches=[o for o in S.objects if o.get('zone','').startswith('18') and o.type=='MESH' and o.data.materials[0].name=='tronc2']
buds=[]
for ob in branches:
    for f in ob.data.polygons:
        if len(f.vertices)>4 and f.normal.z>.12:buds.append(f.center.copy())
attaches=[]
for j in range(3):
    for i in range(12):
        a=i*2.4
        e=R(.43,1.57);p=V((cos(a)*e,sin(a)*e,R(-.49,.79)))
        rod(V((0,0,0)),p,.025,'tronc',.006,5)
        for k in range(5):
            t=a+R(-1.76,1.76)
            b=V((cos(t),sin(t),0))
            tip=rameau(p.lerp(V((0,0,0)),R(.02,.48)),b*R(.27,.65),R(-.1,.45),10)
            for l in range(7):
                u=t+l*2.4
                lame(tip,V((cos(u),sin(u),0))*R(.14,.29),R(.05,.21),R(.11,.33),R(.027,.069),random.choice(('olive','feuille','frais','mousse')),4)
    me=assembler(C)
    for p in buds[j::3]:instance(me,p,R(.91,1.36),R(-pi,pi))
    for x in (-7.51,8.93):
        for k in range(5):instance(me,(x,9.17,3.57+1.15*k+j*.34),R(.36,.61),R(-pi,pi))
    for x,y in [(-12.9,7.71),(14.6,8.2),(-10.6,25.4)]:
        for i in range(8):
            a=i*2.4+j*.81
            pt=V((x+3.7*cos(a),y+3.02*sin(a),R(6.4,8.4)))
            source=min(buds,key=lambda b:(b-pt).length_squared)
            attaches.append((source,pt))
            instance(me,pt,R(.95,1.54),a)
for b,t in attaches:
    mid=b.lerp(t,.6)+V((0,0,.24))
    rod(b,mid,.042,'tronc',.027,7);rod(mid,t,.027,'tronc',.01,6)
rameaux=assembler(C);projection(rameaux,1.7);instance(rameaux,(0,0,0))
group('26 · Au sol')
for i in range(51):
    a=R(-pi,pi);d=V((cos(a),sin(a),0))
    lame(d*R(.004,.134),d*R(.018,.092),R(.093,.21),R(.02,.099),R(.002,.006),random.choice(('feuille','frais','olive')),3)
grass=assembler(C)
for x,y,w,d in [(0,36.86,15.3,9.5),(-13.9,26.89,9.05,8.7),(14.4,45,6.8,17.8)]:
    for i in range(183):
        instance(grass,(x+R(-.479,.479)*w,y+R(-.47,.47)*d,.414),R(.54,1.1),R(0,6.28))
for j in range(4):
    for i in range(7):
        a=R(0,6.28)
        lame((R(-.6,.6),R(-.25,.25),.004),(.14*cos(a),.14*sin(a),0),.031,.027,.024,random.choice(('ocre','tronc2','olive')),4)
    me=assembler(C)
    for k in (-1,1):
        for i in range(5):instance(me,(k*R(4.5,14.7),R(6.69,8.22),.207),R(.52,1.16),R(0,6.28))
        for i in range(6):instance(me,(k*R(2,8.6),R(22.21,30.3),.212),R(.58,.92),R(0,6.28))
# Finitions et réponse physique à la lumière
for name in ('vertJ','bouteille','pin','acier','nuit','metal'):
    surf=M[name].node_tree.nodes.get('Principled BSDF')
    surf.inputs['Roughness'].default_value=.32 if name in ('acier','nuit','metal') else .53
    surf.inputs['Coat Weight'].default_value=.23
for name in ('frais','citron','olive','feuille','mousse','sapin','vertCI','orangeCI'):
    nt=M[name].node_tree
    surf=nt.nodes.get('Principled BSDF')
    surf.inputs['Roughness'].default_value=.43
    mix=nt.nodes.new('ShaderNodeMixShader')
    trans=nt.nodes.new('ShaderNodeBsdfTranslucent')
    trans.inputs[0].default_value=M[name].diffuse_color
    mix.inputs[0].default_value=.24
    nt.links.new(surf.outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
for n in ('verre','rideau','reflet','vitrage'):
    b=M[n].node_tree.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value=.068
    b.inputs['Coat Weight'].default_value=.57
    b.inputs['Coat Roughness'].default_value=.067
    if n=='vitrage':
        b.inputs['Alpha'].default_value=1.
        b.inputs['Transmission Weight'].default_value=.975
        b.inputs['Base Color'].default_value=(.83,.91,.87,1.)
        b.inputs['IOR'].default_value=1.45
for n in ('parvis','carreau','sable','beton','joint'):
    nt=M[n].node_tree
    m=nt.nodes.get('Vector Math')
    b=nt.nodes.get('Principled BSDF')
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs[0].default_value=.54
    mix.inputs[2].default_value=M[n].diffuse_color
    nt.links.new(b.inputs['Base Color'].links[0].from_socket,mix.inputs[1]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])
# Patine distincte du béton et de la peinture de chaussée.
for n in ('marque','chaux','bouteille','vertJ','pin','enrobe','bois'):
    nt=M[n].node_tree;b=nt.nodes.get('Principled BSDF')
    tex=nt.nodes.new('ShaderNodeTexCoord')
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=27 if n=='marque' else 2.6
    noise.inputs['Detail'].default_value=5.
    noise.inputs['Roughness'].default_value=.72
    nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    e,f=ramp.color_ramp.elements
    e.position=.335;f.position=.57
    base={'marque':.22,'enrobe':.65,'bois':.61}.get(n,.87)
    e.color=(base,base*.98,base*.93,1)
    nt.links.new(noise.outputs[0],ramp.inputs[0])
    mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.
    nt.links.new(ramp.outputs[0],mul.inputs[2])
    if b.inputs[0].is_linked:nt.links.new(b.inputs[0].links[0].from_socket,mul.inputs[1])
    else:mul.inputs[1].default_value=M[n].diffuse_color
    nt.links.new(mul.outputs[0],b.inputs[0])
    tex.location=(-1500,-680);noise.location=(-1250,-680);ramp.location=(-920,-680);mul.location=(-320,60)
# Bords arrondis sur la menuiserie et les chants de dalles
for o in list(S.objects):
    zone=o.get('zone','')[:2]
    if zone in ('10','11','12','13','14','15','16') and o.type=='MESH':
        ident=o.data.materials[0].name
        if ident in ('chaux','craie','acier','nuit','bouteille','pin','vertJ','parvis','carreau','sable','beton','metal'):
            mod=o.modifiers.new('Rayon du chant','BEVEL')
            mod.width=.004 if ident in ('acier','metal','nuit') else .012
            mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.55;mod.harden_normals=True
    if o.type=='LIGHT' and o.data.type=='SUN':
        o.data.energy=4.42;o.data.angle=.051
        o.rotation_euler=(rot@V((.70,.87,-1))).to_track_quat('-Z','Y').to_euler()
    elif o.type=='LIGHT' and o.data.type=='SPOT':o.data.energy=74
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.85
S.render.resolution_x=2560;S.render.resolution_y=1440;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.cycles.samples=144;S.cycles.preview_samples=24;S.cycles.use_preview_denoising=True
S.cycles.adaptive_threshold=.017
S.cycles.max_bounces=9
S.view_settings.exposure=.38
S.view_settings.look='AgX - Medium High Contrast'
S['Phase']='Mani · Campus J4 · étude de matériaux et de volumes'
S.render.filepath='//Campus-Cycles.png'
# Décalage optique pour conserver les verticales
for name,origin,focus,lens,shift in [('Portail',(-1.53,-10.2,1.72),(-1.21,10,1.72),22.3,.11),('Jardin',(-.87,20.87,1.75),(8.27,42.9,1.75),14.15,.063),('Scolarité',(1.51,24.4,1.74),(12,28.7,1.74),22.3,.103),('Détail',(4.78,3.9,1.65),(.37,10.2,2.99),34,.024)]:
    o=bpy.data.objects.get('J4 '+name)
    if not o:
        cam=bpy.data.cameras.new(name)
        o=bpy.data.objects.new('J4 '+name,cam)
        bpy.data.collections['19 · Parcours J4'].objects.link(o)
    o.location=rot@V(origin);o.rotation_euler=(rot@V(focus)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;o.data.shift_y=shift
    o.data.dof.use_dof=True;o.data.dof.focus_distance=(V(focus)-V(origin)).length;o.data.dof.aperture_fstop=7.1
    if name=='Portail':S.camera=o
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=5
        sp.shading.type='RENDERED';sp.shading.use_scene_world_render=True
        sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
print('Scène Cycles',len(S.objects),'objets',flush=True)

