"""Babi Life | J4. Génère la scène de travail depuis la copie J3 en lecture seule."""
import bpy, json, random, math
from math import sin,cos,pi,radians
from mathutils import Vector as V, Matrix
from pathlib import Path
from collections import defaultdict
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out.parent/'J3/Cocody-J3.blend'))
S=bpy.context.scene
S.name='Cocody - Campus vert et blanc J4'
S['Phase']='Mani / J4 - implantation et test piéton'
S['Echelle']='Mètres provisoires. Passage nord en (0,0).'
rot=Matrix.Rotation(radians(161),4,'Z')
for o in list(S.objects):
    if o.name.startswith(('Aile 05','Aile 07','Galerie','Appui.00','Montant entree','Entree du campus','Echelle 180','Passage pieton nord','Point Entree','Point Cour','Ilot 20')) or o.name=='Appui':
        bpy.data.objects.remove(o,do_unlink=True)
random.seed(104)
R=random.uniform
palette=dict(vitrage='779b9e',bois='aa734a',plafond='ede9da',chaux='f5f3e9',craie='fffef7',porcelaine='e5e6df',vertJ='00503d',pin='003b30',bouteille='08604a',verre='173342',reflet='426271',rideau='223d48',acier='172122',nuit='0e1717',metal='8e9999',lum='fff1c0',ocre='e6aa49',terre='5c4831',jardin='76a436',tronc='70503a',tronc2='876249',olive='75972d',feuille='365d1d',frais='518320',mousse='244f21',citron='9db834',sapin='163d24',corail='ee5630',jaune='ffc143',orangeCI='f68021',vertCI='00855d',parvis='d5c8b4',carreau='c6bba9',sable='e3d8c6',joint='9e9384',beton='b7b8b1',enrobe='64636a',marque='f3eee0',couloir='a6aba5',cadre='cdd0ca')
M={}
for n,code in palette.items():
    m=bpy.data.materials.new(n);M[n]=m
    def rgb(i):
        f=int(code[i:i+2],16)/255
        return f/12.92 if f<.04045 else ((f+.055)/1.055)**2.4
    m.diffuse_color=(*[rgb(i) for i in (0,2,4)],1)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=.23 if n in ['verre','reflet','acier'] else .84
    if n=='vitrage':
        b.inputs['Alpha'].default_value=.26
        b.inputs['Roughness'].default_value=.13
        m.surface_render_method='BLENDED'
    if n=='lum':
        b.inputs['Emission Color'].default_value=m.diffuse_color
        b.inputs['Emission Strength'].default_value=2.5

def group(name):
    global C
    C=bpy.data.collections.new(name);S.collection.children.link(C)
batch=defaultdict(lambda:[[],[],[]])
def mesh(pts,faces,mat):
    vs,fs,ms=batch[C]
    k=len(vs);vs.extend(pts);fs.extend(tuple(i+k for i in face) for face in faces)
    ms.extend([mat]*len(faces))
def q(a,b,c,d,m):
    mesh([a,b,c,d],[(0,1,2,3)],m)
def cube(x,y,z,w,d,h,m,a=0):
    u=cos(a);v=sin(a)
    mesh([(x+i*u-j*v,y+i*v+j*u,z+k) for k in [0,h] for i,j in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def rod(a,b,r,m,r2=None,N=7):
    a,b=V(a),V(b)
    n=(b-a).normalized();u=n.orthogonal().normalized();v=n.cross(u)
    pts=[p+(u*cos(i*2*pi/N)+v*sin(i*2*pi/N))*rr for p,rr in [(a,r),(b,r if r2 is None else r2)] for i in range(N)]
    mesh(pts,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,N*2))],m)
def post(x,y,z,r,h,m,N=10):rod((x,y,z),(x,y,z+h),r,m,N=N)
def sign(txt,x,y,z,w,h,m,side=False):
    c=bpy.data.curves.new(txt,'FONT')
    c.body=txt;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.009;c.bevel_depth=.0015;c.bevel_resolution=1;c.resolution_u=5
    c.font=font
    o=bpy.data.objects.new(txt,c);C.objects.link(o)
    bpy.context.view_layer.update()
    scale=min(w/o.dimensions.x,h/o.dimensions.y)
    o.scale=(scale,scale,scale)
    o.location=rot@V((x,y,z));o.rotation_euler=(pi/2,0,radians(161)-side*pi/2)
    o.data.materials.append(M[m])
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    bpy.ops.object.convert(target='MESH');o.select_set(False)
def book(x,y,z,w,m,side=False):
    def p(i,j):return (x if side else x+w*i,y-w*i if side else y,z+w*j)
    for k in [-1,1]:
        def curve(t):return .16*(1-(1-t)**2)
        for i in range(8):
            a=i/8;b=(i+1)/8
            def leaf(t,dh):return p(k*(.025+.39*t),curve(t)+dh)
            q(leaf(a,-.25),leaf(b,-.25),leaf(b,.205),leaf(a,.205),m)
            rod(p(k*a*.5,curve(a)-.37),p(k*b*.5,curve(b)-.37),.023*w,m)
        rod(p(k*.5,-.21),p(k*.5,.25),.021*w,m)
font=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
def arch(x,y,z,r,H,depth,trim):
    # Tableau réellement ouvert sous le cintre
    for i in range(16):
        a=pi*i/16;b=pi*(i+1)/16
        def pt(t,l,j):return (x+l*cos(t),y+j,z+l*sin(t))
        A,B=pt(a,r,0),pt(b,r,0);U,W=(A[0],y,H),(B[0],y,H)
        q(A,U,W,B,'chaux')
        q(A,B,pt(b,r,depth),pt(a,r,depth),'couloir')
        q(pt(a,r,-.024),pt(a,r+trim,-.024),pt(b,r+trim,-.024),pt(b,r,-.024),'vertJ')
def glass(x,y,z,w,h):
    # Châssis en retrait, dormant, imposte et ouvrants
    for k in (-1,1):
        cube(x+k*(w-.08)/2,y,z,.08,.16,h,'acier')
        cube(x,y,z+(h-.08)*(k+1)/2,w,.15,.08,'acier')
    cube(x,y,z+h*.73,w,.135,.067,'acier')
    for k in (-1,1):
        cube(x+k*w/6,y,z,.056,.14,h,'nuit')
    for k in (-1,0,1):
        cube(x+k*w/3,y+.025,z+.05,w/3-.036,.026,h-.1,'verre' if k else 'rideau')
    cube(x,y-.11,z-.064,w+.16,.53,.064,'craie')
    cube(x,y-.30,z-.082,w+.10,.034,.02,'couloir')
def rail(x,y,z,w):
    cube(x,y,z,w,.24,.13,'craie')
    cube(x,y,z+.86,w,.25,.105,'vertJ')
    n=round(w/.315)
    for i in range(n):
        xx=x-w/2+(i+.5)*w/n
        for a,b,r,t in [(.12,.26,.071,.065),(.26,.40,.065,.108),(.40,.69,.108,.051),(.69,.79,.051,.079),(.79,.86,.079,.079)]:
            rod((xx,y,z+a),(xx,y,z+b),r,'chaux',t,N=7)
obs=[]
def block(x,y,w,d,tag):
    obs.append([round(x-w/2,3),round(y-d/2,3),round(x+w/2,3),round(y+d/2,3),tag])
group('10 · Passage et trottoirs')
cube(0,0,.066,56,11.66,.022,'enrobe')
for k in range(-4,5):cube(0,1.28*k,.089,5.45,.61,.009,'marque')
for k in [-1,1]:
    cube(k*14,0,.089,21,.13,.008,'marque')
    cube(0,k*7.98,.11,51,4.28,.08,'joint')
    for j in range(4):
        for i in range(-21,21):
            cube((i+.5)*1.21,k*(6.367+j*1.067),.185,1.198,1.056,.021,random.choice(['parvis','parvis','carreau','sable']))
    for i in range(-25,25):
        if abs(i+.5)>3:cube(i+.5,k*5.91,.075,.986,.23,.152,'beton')
    # Bateau de trottoir entre la chaussée et le chemin principal
    cube(0,k*6.25,.202,6.05,.87,.01,'parvis')
    q((-3,k*5.70,.09),(3,k*5.70,.09),(3,k*5.85,.217),(-3,k*5.85,.217),'parvis')
block(10.8,-9.52,8.85,2.4,'Abri nord')
group('11 · Mur, portail et enseigne')
for k in [-1,1]:
    cube(14.1*k,10.25,.12,21.6,.41,3.45,'chaux')
    cube(14.1*k,10.25,3.53,21.6,.54,.16,'craie')
    for i in range(5):cube(14.1*k,10.22,3.79+i*.181,21.6,.13,.095,'acier')
    for x in (3.62,7.98,12.55,17.15,21.75,24.65):
        cube(x*k,10.19,.12,.67,.70,4.55,'vertJ');cube(x*k,10.19,4.67,.73,.78,.09,'craie')
    cube(k*2.61,10.24,.13,1.35,1.45,5.54,'vertJ')
    cube(k*2.61,9.46,3.06,.2,.14,.81,'nuit')
    cube(k*2.61,9.375,3.41,.156,.025,.40,'lum')
    cube(k*2.61,9.375,3.065,.15,.025,.055,'lum')
    block(k*13.5,10.2,23.15,1.44,'Enceinte')
    cube(k*2.61,10.24,.17,1.41,1.52,.21,'pin')
    cube(k*2.61,10.24,5.35,1.49,1.59,.15,'pin')
    group('11 · Vantail '+('gauche' if k<0 else 'droit'))
    # Deux vantaux entrouverts avec une largeur utile de 2,86 m
    a=pi/2+k*.245
    cx=k*1.89+cos(a)*.94;cy=10.35+k*sin(a)*.94
    for j in range(15):cube(cx,cy,.36+j*.254,1.90,.11,.104 ,'acier',a)
    for j in [-1,1]:
        cube(cx+j*.92*cos(a),cy+j*.92*sin(a),.29,.11,.13,3.73,'nuit',a)
    for z in [.31,1.91,3.64]:
        post(k*1.893,10.35,z,.078,.27,'metal')
        cube(k*1.945,10.35,z+.02,.16,.23,.22,'acier')
    for side in (-1,1):
        hx=cx+.76*cos(a);hy=cy+.76*sin(a)
        X=hx-side*.17*sin(a);Y=hy+side*.17*cos(a)
        cube(hx,hy,.32,.067,.12,3.65,'nuit',a)
        post(X,Y,1.23,.027,.94,'metal')
        for z in [1.31,2.09]:rod((hx,hy,z),(X,Y,z),.019,'metal')
    cube(cx,cy,.29,1.91,.132,.16,'nuit',a)
    group('11 · Portique' if k>0 else '11 · Mur droit')
    block(k*1.69,11.28,.56,2.08,'Grille ouverte')
cube(0,11.9,5.52,10.86,5.88,.3,'craie')
cube(0,8.91,5.53,10.84,.24,1.68,'vertJ')
cube(0,9.01,7.21,10.96,.39,.055,'bouteille')
book(-3.86,8.747,6.42,1.26,'craie')
sign('CAMPUS UNIVERSITAIRE',1.04,8.736,6.63,7.18,.56,'craie')
sign("Ensemble pour une éducation d'excellence",1.04,8.742,6.05,7.32,.285,'craie')
book(5.87,9.925,2.35,1.71,'vertJ')
for x in [-3.75,-2,0,2,3.75]:
    for y in [9.64,11.72,13.85]:post(x,y,5.49,.105,.045,'lum')
group('12 · Façade et galeries')
for k in (-1,1):
    block(11.95*k,17.4,19,7.8,'Accueil')
    cube(11.95*k,21.13,.16,19,.34,4.84,'chaux')
    cube(21.25*k,17.4,.16,.4,7.8,4.84,'chaux')
    cube(11.95*k,13.72,.16,19,.44,1.92,'chaux')
    cube(11.95*k,13.72,4.39,19,.44,.59,'chaux')
    for i in range(5):
        x=(4.35+i*3.8)*k
        glass(x,13.81,2.08,2.63,2.31)
        for j in (-1,1):cube(x+1.605*j,13.72,2.08,.59,.44,2.31,'chaux')
    cube(2.49*k,17.5,.17,.25,8.1,4.76,'chaux')
    cube(2.34*k,17.5,.19,.06,8.11,.29,'pin')
    for y in (14.22,17.48,20.74):
        for j in range(-3,4):cube(2.32*k,y+.123*j,.48,.09,.078,4.36,'vertJ')
        cube(2.24*k,y,2.39,.12,.23,.59,'acier')
        cube(2.17*k,y,2.46,.03,.19,.45,'lum')
    cube(20.96*k,18.45,5.07,.65,6.2,4.99,'chaux')
for y in (14.8,17.5,20.2):
    for k in (-1,1):post(1.47*k,y,4.812,.13,.034,'lum')
cube(0,17.5,4.84,42.9,8.2,.6,'chaux')
cube(0,21.28,5.44,42.8,.39,4.63,'chaux')
cube(0,18.51,9.61,42.88,6.27,.48,'chaux')
cube(0,15.76,5.44,41.4,.47,.36,'chaux')
for i in range(10):
    x=-18.45+i*4.1
    glass(x,15.88,5.80,3.46,3.81)
    for k in (-1,1):cube(x+1.89*k,15.76,5.80,.32,.47,3.81,'chaux')
cube(-9.6,13.69,5.39,19.12,2.86,1.03,'chaux')
for i in range(6):
    x=-17.32+3.0*i
    arch(x,12.28,7.89,1.36,9.85,.36,.1)
    cube(x-1.5,12.44,6.36,.296,.39,3.49,'craie')
    cube(x+.01,12.28,6.36,2.75,.1,.08,'vertJ')
cube(-.79,12.53,6.1,1.35,.56,3.79,'chaux')
cube(-9.72,13.92,9.82,19.48,3.35,.49,'chaux')
cube(-9.72,12.18,10.26,19.48,.26,.14,'vertJ')
cube(.09,12.34,6.12,3.76,.55,4.13,'pin')
for i in range(13):cube(-1.6+i*.285,11.95,6.16,.108,.46,4.11,'bouteille')
# Bandeau courbe continu, retours et sous-face
def balcon(z,h,offset,back,m):
    pts=[];faces=[]
    for i in range(41):
        t=i/40;x=1.8+t*17.1;y=11.95+3.6*(t-.45)**2
        pts.extend([(x,y+offset,z),(x,back or y+.03,z),(x,back or y+.03,z+h),(x,y+offset,z+h)])
        if i:
            for k in range(4):
                j=(k+1)%4;n=i*4
                faces.append((n-4+k,n-4+j,n+j,n+k))
    mesh(pts,faces+[(3,2,1,0),(160,161,162,163)],m)
balcon(9.65,.42,-.30,15.42,'chaux')
balcon(9.97,.84,-.48,None,'vertJ')
balcon(10.81,.058,-.53,None,'pin')
balcon(5.03,.46,-.34,15.42,'chaux')
for i in range(6):post(3.55+i*2.68,13.02,9.622,.105,.033,'lum')
rail(10.2,12.45,5.47,16.58)
for x in [2.24,10.6,18.1]:
    cube(x,13.24,5.33,.68,1.67,4.39,'chaux')
rail(-9.7,12.43,10.32,19.16)
for i in range(4):
    x=-14.25+i*2.50
    arch(x,13.31,12.8,1.119,14.35,.42,.08)
    cube(x-1.25,13.49,12.8,.269,.42,1.55,'chaux')
    post(x-1.25,13.49,10.25,.161,2.67,'chaux')
    cube(x-1.25,13.49,12.68,.41,.48,.18,'craie')
post(-5.5,13.49,10.31,.19,2.59,'chaux')
cube(-10.5,17.65,14.3,10.58,8.91,.57,'chaux')
cube(-10.5,13.15,14.78,10.73,.28,.14,'vertJ')
rail(-10.5,13.47,14.86,10.32)
cube(-10.5,21,10,10.2,.41,4.4,'chaux')
cube(-5.5,13.49,12.8,.269,.42,1.55,'chaux')
for i in range(5):
    x=-15.5+i*2.5
    for z,r,h in [(10.28,.25,.16),(10.44,.21,.09),(12.56,.19,.08),(12.64,.225,.07)]:
        post(x,13.49,z,r,h,'craie',16)
    cube(x,12.45,10.26,.39,.38,1.11,'craie')
for x in (-15.47,-5.53):
    cube(x,17.47,10.20,.27,7.79,1.02,'chaux')
    for y in (16.06,18.56,20.76):post(x,y,11.2,.167,3.17,'chaux')
group('13 · Bâtiments de cours')
def wing(x,y,a,count,levels=3):
    c=cos(a);t=sin(a)
    w=count*4.1
    def b(u,v,z,W,D,H,m):
        cube(x+u*c-v*t,y+u*t+v*c,z,W,D,H,m,a)
    b(0,5.31,0,w,6.3,levels*3.55+.3,'chaux')
    block(x-5.31*t,y+5.31*c,abs(w*c)+abs(6.3*t),abs(w*t)+abs(6.3*c),'Salles')
    for j in range(levels):
        z=.22+3.55*j
        b(0,1.1,z,w+.25,2.8,.27,'chaux')
        for i in range(count):
            u=-w/2+2.05+i*4.1
            for k in (-1,1):
                b(u+k*1.815,1.985,z+.49,.157,.39,2.68,'chaux')
            b(u,1.94,z+.47,3.72,.46,.09,'craie')
            b(u,1.93,z+3.07,3.75,.45,.31,'couloir')
            b(u,2.074,z+.56,3.51,.15,2.51,'verre')
            for k in [-1,0,1]:
                b(u+k*.8,1.98,z+.57,.053,.09,2.49,'acier')
            b(u,1.98,z+2.4,3.49,.08,.065,'acier')
            b(u,.21,z+.29,3.84,.18,.13,'cadre')
            if j:
                for k in range(4):b(u,.19,z+.52+k*.236,3.88,.072,.05,'acier')
                for k in [-1,1]:b(u+k*1.28,.19,z+.36,.056,.069,.89,'acier')
        for i in range(count+1):
            u=-w/2+i*4.1
            b(u,.07,z+.18,.51 if i%5==0 else .28,.5,3.45,'vertJ' if i%5==0 else 'chaux')
            if j==0:block(x+u*c-.07*t,y+u*t+.07*c,.55,.55,'Poteau')
    b(0,4,levels*3.55+.08,w+.55,9,.32,'craie')
    b(0,-.52,levels*3.55+.29,w+.6,.28,.78,'vertJ')
wing(0,59,0,10)
wing(-20.42,40.52,pi/2,9)
wing(20.42,46.65,-pi/2,6)
group('14 · Scolarité')
block(20.44,28.28,12.4,13.8,'Scolarité')
cube(20.44,28.28,3.60,12.4,13.8,3.59,'chaux')
cube(20.38,28.36,7.19,13,14.15,.47,'vertJ')
cube(21.6,28.28,.16,10,13.8,3.44,'plafond')
cube(15.46,28.35,.21,3.28,9.74,.048,'porcelaine')
for k in (-1,1):
    cube(15.4,28.35+k*5.86,.1,2.94,2.1,3.5,'chaux')
for j in range(6):
    y=23.55+j*1.92
    cube(14.2,y,4.88,.14,1.48,1.72,'verre')
    for k in (-1,1):cube(14.10,y+k*.72,4.86,.14,.071,1.78,'acier')
    cube(14.1,y,6.06,.18,1.44,.061,'acier')
    cube(14.05,y,4.78,.45,1.58,.085,'craie')
# Menuiserie vitrée et double porte
for j in range(8):
    y=24.15+j*1.2
    cube(14.01,y,.26,.025,1.16,3.24,'vitrage')
    for z in (.26,2.76,3.46):cube(13.99,y,z,.135,1.2,.085,'acier')
    if j in (3,4):
        yy=28.35+(.16 if j==4 else -.16)
        post(13.78,yy,1.01,.027,.88,'metal')
        for z in (1.1,1.8):rod((13.78,yy,z),(14,yy,z),.021,'metal')
    else:cube(13.98,y,.33,.13,1.2,.13,'nuit')
for j in range(9):cube(13.99,23.55+j*1.2,.24,.14,.077,3.36,'acier')
block(14.10,28.35,.35,9.65,'Vitrine')
group('14 · Accueil')
cube(15.64,28.35,.245,.74,5.76,1.01,'bois')
cube(15.64,28.35,1.255,.92,5.9,.08,'craie')
cube(15.27,28.35,.27,.05,5.77,.11,'acier')
for i in range(57):cube(15.252,25.55+.1*i,.38,.067,.035,.87,'bois')
cube(16.56,28.35,1.24,.13,5.54,1.65,'pin')
sign('ACCUEIL',16.45,28.35,2.28,2.45,.28,'craie',True)
for y in (26.67,30.03):
    cube(15.72,y,1.33,.15,.34,.055,'nuit')
    post(15.72,y,1.35,.031,.26,'acier')
    cube(15.72,y,1.51,.073,.69,.38,'acier')
for y in (24.6,27.1,29.6,32.1):cube(15.3,y,3.54,1.02,.38,.066,'lum')
group('14 · Auvent de la scolarité')
cube(12.76,28.34,3.44,3.4,11.2,.27,'craie')
cube(11.11,28.34,3.70,.38,11.17,1.54,'vertJ')
cube(12.92,28.34,5.24,4.25,11.65,.26,'craie')
cube(10.87,28.34,5.5,.2,11.66,.34,'vertJ')
book(10.872,31.71,4.49,1.22,'craie',True)
sign('SCOLARITÉ',10.865,27.35,4.48,6.74,.79,'craie',True)
for y in [23.37,33.32]:
    cube(12.2,y,.145,1.6,.74,5.14,'bouteille')
    for i in range(3):cube(11.35,y-.24+.24*i,.21,.21,.097,4.98,'vertJ')
    block(12.2,y,1.9,.88,'Scolarité')
for y in [24,26,28,30,32]:post(11.8,y,3.42,.105,.033,'lum')
group('15 · Cour-jardin')
cube(-1.6,39.77,.12,38.5,39.34,.06,'joint')
for i in range(-9,10):
    for j in range(19):cube(-1.6+i*2.02,21.11+2.07*j,.179,2.009,2.058,.032,random.choice(['sable','parvis','parvis','parvis','carreau']))
cube(0,15.13,.12,5.02,10.27,.092,'sable')
for j in range(8):cube(0,10.2+j*1.34,.212,4.9,.012,.002,'joint')
# Plaque centrale et mât
cube(0,35.1,.18,8.35,1.18,2.25,'vertJ')
cube(0,34.46,.42,7.67,.18,1.8,'craie')
book(0,34.34,1.92,.69,'vertJ')
sign('CAMPUS UNIVERSITAIRE',0,34.305,1.40,6.8,.375,'vertJ')
sign("ENSEMBLE POUR UNE ÉDUCATION D’EXCELLENCE",0,34.31,1.04,6.81,.185,'pin')
post(-6.75,37.55,.25,.081,8.48,'metal')
post(-6.75,37.55,8.73,.116,.17,'ocre')
for i in range(24):
    def fp(j,z):return (-6.75+j*.117,37.55+.20*sin(j*.42),8.53-z-.19*sin(j*.18)-.009*j)
    q(fp(i,0),fp(i,1.7),fp(i+1,1.7),fp(i+1,0),['orangeCI','craie','vertCI'][i//8])
group('16 · Massifs et bordures')
def bed(x,y,w,d):
    cube(x,y,.2,w,d,.174,'craie')
    cube(x,y,.372,w-.19,d-.19,.043,'jardin')
    block(x,y,w,d,'Massif')
for v in [(0,36.86,15.3,9.5),(0,48.76,15.3,8.9),(-15,43.5,6.7,21.12),(14.4,45,6.8,17.8),(-13.9,26.89,9.05,8.7)]:
    bed(*v)
for k in [-1,1]:
    bed(12.65*k,9.23,18.7,1.04)
    cube(k*2.5,8.94,.21,.81,.86,1,'craie');block(k*2.5,8.94,.85,.86,'Bac')
    cube(11.18,28.35+k*3.92,.21,.86,.86,.87,'craie')
    block(11.18,28.35+k*3.92,.86,.86,'Bac')
for x,y in [(-8.75,25),(-8.75,28.6),(-8,36),(-8,41.6),(8.05,36),(8.05,42),(8.05,50),(-8,50),(-8,31)]:
    post(x,y,.17,.112,.91,'acier')
    post(x,y,1.08,.095,.24,'lum')
    post(x,y,1.32,.114,.065,'acier')
    block(x,y,.24,.24,'Borne')
# Limites piétonnes du périmètre J4
block(-20.9,39.5,1,40,'Galerie ouest')
block(20.9,47,1,24,'Galerie est')
block(0,59.85,41,1,'Galerie du fond')
block(17,35,7,1,'Aile droite')
group('17 · Plantations')
def leaf(P,D,w,m):
    P=V(P);D=V(D);a=V((-D.y,D.x,0)).normalized()*w
    A=P+D*.47
    q(P,A+a,P+D,A-a,m)
def hedge(x,y,w,d,h,flowers=False):
    cube(x,y,.38,w*.99,d*.89,h*.56,'mousse')
    for _ in range(int(73*w*d+18*w)):
        u,v=R(-.5,.5),R(-.5,.5)
        if random.random()<.47:v=random.choice([-.5,.5])
        p=(x+w*u,y+d*v,.33+h*R(.34,1.0))
        t=R(0,6.29)
        leaf(p,(.125*cos(t),.125*sin(t),R(.09,.21)),.056,random.choice(['frais','mousse','feuille','olive','citron']))
        if flowers and random.random()<.11:
            leaf((p[0],p[1],.34+h),(.1*cos(t),.1*sin(t),.09),.06,random.choice(['corail','jaune']))
for k in [-1,1]:
    hedge(k*12.7,9.19,18.33,.69,.53)
    if k<0:
        for y in [32.68,40.8,45,52.45]:hedge(0,y,14.4,.57,.38 if y<33 else .55,True)
    for x,y,d in [(7.04*k,37.1,7.8),(7.04*k,48.8,7.1),(-12.4 if k<0 else 11.76,45,16.1)]:
        for j in range(round(d)):hedge(x,y-d/2+j+.5,.59,.96,.53)
hedge(0,33.97,9,.49,.37,True)
def palm(x,y,z,r):
    for i in range(13):
        t=i*2.4+R(-.14,.14);side=V((-sin(t),cos(t),0))
        u=V((cos(t),sin(t),0));length=r*R(.86,1.29)
        rise=R(1.96,3.03); drop=R(1.48,1.94)
        def knot(a):return V((x,y,z))+u*(length*a)+V((0,0,r*(a*rise-drop*a*a)))
        shade=random.choice(['frais','olive','feuille','mousse'])
        for j in range(6):rod(knot(j/6),knot((j+1)/6),.012*r*(1-j/7),'olive',N=4)
        for j in range(16):
            a=.14+j*.053;p=knot(a)
            for k in (-1,1):
                l=r*R(.94,1.29)*(.08+.23*sin(a*3.1))
                end=p+l*(side*k+u*(.43+a*.7)+V((0,0,.08-a*.94)))
                mid=p.lerp(end,.46)+V((0,0,.038*r))
                d=u*(.026*r)
                mesh([p,mid-d,end,mid+d],[(0,1,3),(1,2,3)],shade)
for k in [-1,1]:
    for x in [4.64,10.66,15.72,19.76]:palm(k*x,9.11,.43,1.23)
    palm(2.5*k,8.94,1.17,.76);palm(11.18,28.35+k*3.92,1.06,1.46)
for x,y,r in [(0,39.3,2.6),(4.9,37.9,1.85),(-4.9,38.5,1.9),(-4,48,2.5),(4,49,2.9),(14,42,1.84),(-14,41,2.32)]:
    post(x,y,.38,.21,r*.63,'tronc')
    palm(x,y,r*.63+.33,r)
group('18 · Arbres')
def leafy(p,rx,ry,rz,n):
    for _ in range(n):
        t=R(0,2*pi);r=R(0,1)**.48
        h=R(-1,1)*(1-r*r)**.5
        b=p+V((rx*r*cos(t),ry*r*sin(t),rz*h))
        a=R(0,2*pi);l=R(.17,.39)
        leaf(b,(cos(a)*l,sin(a)*l,R(-.4,.19)),l*.31,random.choice(['frais','olive','feuille'] if h>.12 else ['mousse','sapin','feuille']))
def tree(x,y,r):
    base=V((x,y,.18));top=V((x+.19,y-.32,4.2))
    rod(base,top,.50,'tronc',.29,11)
    for i in range(10):
        t=i*2.4+R(-.32,.32)
        start=base.lerp(top,R(.57,.99))
        knee=top+V((cos(t)*r*R(.22,.42),sin(t)*r*R(.23,.44),R(.53,2.6)))
        bend=start.lerp(knee,.47)+V((R(-.4,.4),R(-.3,.3),.26))
        rod(start,bend,.196,'tronc',.141)
        rod(bend,knee,.148,'tronc',.107)
        tip=knee+V((cos(t)*r*R(.18,.57),sin(t)*r*R(.18,.57),R(.36,2.3)))
        rod(knee,tip,.112,'tronc2',.038)
        for q0 in range(3):
            p=tip+V((R(-1.58,1.58),R(-1.58,1.58),R(-.3,1.22)))
            rod(tip,p,.053,'tronc',.014,5)
            for j in range(4):
                a=t+j*1.6
                bud=p+V((1.03*cos(a),.86*sin(a),R(-.41,.64)))
                rod(p,bud,.028,'tronc2',.007,5)
                leafy(bud,1.19,1.02,.85,91)
    for i in range(5):
        t=i*1.257
        rod(base+V((0,0,1.06)),base+V((.76*cos(t),.76*sin(t),-.02)),.21,'tronc',.052)
for x,y,r in [(-12.9,7.71,7.98),(14.6,8.2,6.15),(-10.6,25.4,8.65),(14.2,48,5),(-15.7,51,5.56)]:
    tree(x,y,r);block(x,y,1.22,1.22,'Arbre')
for x in (-7.51,8.93):
    post(x,9.21,.36,.154,8.55,'tronc')
    for i in range(12):
        t=i*2.4
        leafy(V((x+.33*cos(t),9.17+.29*sin(t),3.8+i*.49)),.91,.71,1.5,201)

exec(compile((out/'finition.py').read_text(encoding='utf-8-sig'),'finition.py','exec'))
materiaux()
# Une maille par matériau et par groupe, origine de la rue partagée avec J3.
for coll,(pts,faces,ms) in batch.items():
    ids=defaultdict(list)
    for i,m in enumerate(ms):ids[m].append(i)
    for m,indices in ids.items():
        remap={};fs=[]
        for i in indices:fs.append([remap.setdefault(j,len(remap)) for j in faces[i]])
        name=coll.name.split(' · ')[-1]+' / '+m
        me=bpy.data.meshes.new(name)
        coords=[pts[i] for i in remap]
        if m in revet and m not in ('enrobe','marque','tronc','tronc2','joint') and all(len(f)==4 for f in fs):
            coords,fs=panneaux(coords,fs,.56 if m in ('chaux','sable','parvis','carreau') else .46)
        me.from_pydata(coords,[],fs);me.update()
        if m in revet:projection(me,revet[m][1])
        o=bpy.data.objects.new(name,me);coll.objects.link(o)
        o.rotation_euler.z=radians(161);me.materials.append(M[m])
        o['zone']=coll.name
# Ne conserver aucun lien externe à la police après conversion du texte en maillages.
bpy.data.fonts.remove(font)
group('19 · Parcours J4')
for n,p,t,lens in [('Portail',(0,-9.2,1.79),(0,10,4.69),22.8),('Jardin',(-.7,21.52,1.79),(3,41,2.92),15.2),('Scolarité',(2,23.6,1.79),(12,28.4,3.21),19),('Implantation',(-15,-20,67),(0,30,0),26)]:
    d=bpy.data.cameras.new(n)
    d.lens=lens;d.clip_end=750
    o=bpy.data.objects.new('J4 '+n,d);C.objects.link(o)
    o.location=rot@V(p);o.rotation_euler=(rot@V(t)-o.location).to_track_quat('-Z','Y').to_euler()
    if n=='Portail':S.camera=o
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
S.render.resolution_x=1600;S.render.resolution_y=900
S.render.filepath='//VueJ4.png'
S['Phase']='J4 : volumes, trottoirs, passage piéton et accès à la scolarité'
bpy.context.preferences.filepaths.save_version=0
ombrage()
bpy.ops.export_scene.gltf(filepath=str(out/'Campus-J4.glb'),export_format='GLB',export_yup=True,export_extras=True,export_animations=False,export_vertex_color="ACTIVE",export_image_format="AUTO")
# Restituer les teintes des peintures en glTF après l'export des cartes neutres.
def pigmenter(f):
    import struct
    raw=f.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size].decode())
    for mat in doc['materials']:
        n=mat.get('name')
        if n not in revet:continue
        p=mat['pbrMetallicRoughness']
        if n=='marque':
            p.pop('baseColorTexture',None)
        if revet[n][0]=='plastered_wall_02' or n=='marque':
            p['baseColorFactor']=list(M[n].diffuse_color)
        if n=='jardin':p['baseColorFactor']=[.36,.87,.19,1]
    blob=json.dumps(doc,separators=(',',':')).encode()
    blob+=b' '*((-len(blob))%4)
    head=raw[:8]+struct.pack('<II',len(raw)-size+len(blob),len(blob))+raw[16:20]
    f.write_bytes(head+blob+raw[20+size:])
pigmenter(out/'Campus-J4.glb')
lumiere()
teinte_blender()
exec(compile((out/'details.py').read_text(encoding='utf-8-sig'),'details.py','exec'))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Campus-J4.blend'),compress=True)
(out/'obstacles.json').write_text(json.dumps(obs,ensure_ascii=False,indent=1),encoding='utf8')
print('J4',len(obs),'obstacles',len(S.objects),'objets')

