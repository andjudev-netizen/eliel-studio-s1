"""Finition du campus. Les coordonnées sont exprimées en mètres dans le repère du portail."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from math import ceil,sqrt
from functools import lru_cache

# Une échelle de pose identique sur toutes les pièces évite les étirements.
revet={}
def surface(noms,nom,taille,relief):
    for m in noms.split():revet[m]=(nom,taille,relief)
surface('enrobe marque','asphalt_02',4.7,.68)
surface('parvis carreau sable beton joint','concrete_floor_02',4.8,.42)
surface('chaux craie vertJ bouteille pin couloir porcelaine','plastered_wall_02',3.8,.25)
surface('tronc tronc2','bark_brown_02',1.7,.9)
surface('jardin','leafy_grass',2.8,.68)
@lru_cache(None)
def image_locale(filename):
    im=bpy.data.images.load(str(out/'Matieres'/filename))
    if '_nor_gl_' in filename:im.colorspace_settings.name='Non-Color'
    im.pack()
    return im
def branche(m,nom,offset):
    t=m.node_tree.nodes.new('ShaderNodeTexImage')
    t.image=image_locale(nom)
    t.location=(-980,offset)
    return t
def materiaux():
    for n,(asset,_,force) in revet.items():
        m=M[n];nt=m.node_tree;connect=nt.links.new
        b=nt.nodes.get('Principled BSDF')
        tex=branche(m,asset+'_diff_1k.jpg',470)
        nor=branche(m,asset+'_nor_gl_1k.jpg',-80)
        nm=nt.nodes.new('ShaderNodeNormalMap');nm.location=(-480,-100)
        nm.inputs['Strength'].default_value=force
        connect(nor.outputs[0],nm.inputs['Color']);connect(nm.outputs[0],b.inputs['Normal'])
        connect(tex.outputs[0],b.inputs['Base Color'])
    for n in ('verre','rideau','reflet','acier','metal'):
        b=M[n].node_tree.nodes.get('Principled BSDF')
        b.inputs['Roughness'].default_value=.14 if n not in ('metal','acier') else .32
        b.inputs['Metallic'].default_value=.32 if n not in ('metal','acier') else .69

# Découpe des grandes surfaces pour l'ombrage indirect par sommet.
def panneaux(pts,fs,limite):
    verts=[];faces=[]
    for face in fs:
        a,b,c,d=[V(pts[q]) for q in face]
        w=(b-a).length;h=(d-a).length
        if max(w,h)<1.12 or (a+c-b-d).length>.05:
            k=len(verts);verts.extend((a,b,c,d));faces.append((k,k+1,k+2,k+3));continue
        nx=max(1,ceil(w/limite));ny=max(1,ceil(h/limite))
        for j in range(ny+1):
            p=a.lerp(d,j/ny);r=b.lerp(c,j/ny)
            for i in range(nx+1):
                k=len(verts);verts.append(p.lerp(r,i/nx))
                if i and j:faces.append((k-nx-2,k-nx-1,k,k-1))
    return verts,faces

def projection(me,scale):
    uv=me.uv_layers.new(name='Metres')
    for f in me.polygons:
        n=f.normal
        horizontal=abs(n.z)>.68
        along=abs(n.y)>abs(n.x)
        for j in f.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            u,v=(x,y) if horizontal else ((x,z) if along else (y,z))
            uv.data[j].uv=(u/scale,v/scale)

def ombrage():
    points=[];indices=[];surfaces=[]
    for o in S.objects:
        if o.type!='MESH' or not o.get('zone'):continue
        mat=o.data.materials[0].name
        if mat in ('vitrage','lum'):continue
        me=o.data
        offset=len(points)
        points.extend(v.co.copy() for v in me.vertices)
        indices.extend(tuple(offset+j for j in p.vertices) for p in me.polygons)
        if mat in revet and mat not in ('enrobe','marque','tronc','tronc2','joint'):
            surfaces.append(me)
    accel=BVHTree.FromPolygons(points,indices)
    rays=[]
    for i in range(24):
        phi=i*2.39996
        z=sqrt((i+.5)/24)
        t=sqrt(1-z*z)
        rays.append(V((cos(phi)*t,sin(phi)*t,z)))
    memo={}
    def attenuation(p,n):
        key=tuple(round(x,2) for x in (*p,*n))
        if key in memo:return memo[key]
        turn=V((0,0,1)).rotation_difference(n)
        orig=p+n*.032
        total=0.
        for r in rays:
            hit=accel.ray_cast(orig,turn@r,4.25)[3]
            if hit is not None:total+=1-sqrt(hit/4.25)
        val=max(.21,1.-1.53*total/len(rays))
        memo[key]=val
        return val
    for me in surfaces:
        col=me.color_attributes.new(name='Contact',type='BYTE_COLOR',domain='CORNER')
        me.color_attributes.active_color=col
        for f in me.polygons:
            n=f.normal
            if n.length<.1:continue
            center=f.center
            for j in f.loop_indices:
                p=me.vertices[me.loops[j].vertex_index].co
                p=p+(center-p).normalized()*.021
                v=attenuation(p,n)
                col.data[j].color=(v,v,v,1)
    print('Points de contact',len(memo),flush=True)

def lumiere():
    world=bpy.data.worlds.new('Abidjan · jour')
    S.world=world
    if not world.node_tree:world.use_nodes=True
    env=world.node_tree.nodes.new('ShaderNodeTexEnvironment')
    env.image=image_locale('kloofendal_48d_partly_cloudy_puresky_2k.hdr')
    env.location=(-530,10)
    bg=world.node_tree.nodes.get('Background')
    world.node_tree.links.new(env.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=.55
    for o in list(S.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
    soleil=bpy.data.lights.new('Soleil','SUN');soleil.energy=3.15;soleil.angle=.033
    obj=bpy.data.objects.new('Jour · Cocody',soleil);C.objects.link(obj)
    obj.rotation_euler=(rot@V((.74,.51,-1))).to_track_quat('-Z','Y').to_euler()
    for x in (-2.61,2.61):
        for z in (3.04,3.85):
            l=bpy.data.lights.new('Applique','SPOT')
            l.energy=29;l.color=(1,.74,.39);l.spot_size=1.36;l.spot_blend=.87
            o=bpy.data.objects.new('Applique',l);C.objects.link(o)
            o.location=rot@V((x,9.29,z))
            o.rotation_euler=(rot@V((0,.34,1 if z>3.3 else -1))).to_track_quat('-Z','Y').to_euler()
    S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True

def teinte_blender():
    for n,(asset,_,force) in revet.items():
        nt=M[n].node_tree
        connect=nt.links.new
        b=nt.nodes.get('Principled BSDF')
        tex=b.inputs['Base Color'].links[0].from_socket
        factor={'asphalt_02':(1.12,1.08,1.14),'concrete_floor_02':(3.10,3.23,3.84),'plastered_wall_02':(1.63,1.82,2.1),'bark_brown_02':(1.2,1.04,.95),'leafy_grass':(.34,.69,.16)}[asset]
        color=M[n].diffuse_color
        scale=1.
        if n in ('vertJ','pin','bouteille'):scale=1.15
        mult=nt.nodes.new('ShaderNodeVectorMath');mult.operation='MULTIPLY'
        mult.location=(-430,380)
        mult.inputs[1].default_value=tuple(v*scale*(color[i] if asset=='plastered_wall_02' else 1.) for i,v in enumerate(factor))
        connect(tex,mult.inputs[0]);connect(mult.outputs[0],b.inputs['Base Color'])
        if n=='marque':
            mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-240,580)
            mix.inputs[0].default_value=.74;mix.inputs[2].default_value=(.94,.91,.8,1)
            connect(mult.outputs[0],mix.inputs[1]);connect(mix.outputs[0],b.inputs['Base Color'])

