"""Reconstruction du premier héros à partir de la fiche et des extraits anatomiques MakeHuman."""
import json, struct, math, pathlib
from math import sin, cos, pi
import numpy as np

dossier = pathlib.Path(__file__).resolve().parent
anatomie = np.load(dossier/'anatomie.npz')
V = anatomie['points']
F = anatomie['faces']
def joint(n):
 return anatomie[n]

rng=np.random.default_rng(29)
out=dossier.parent
asset={'asset':{'version':'2.0','generator':'Babi Life · Eliel Poster Studio / 01','copyright':'Reference originale fournie par le projet. Anatomie MakeHuman CC0.'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[],'accessors':[],'bufferViews':[],'materials':[],'meshes':[],'textures':[{'source':0}]}
buf=bytearray()
def view(b):
 i=len(asset['bufferViews']);asset['bufferViews'].append(dict(buffer=0,byteLength=len(b),byteOffset=len(buf)))
 buf.extend(b);buf.extend(b'\0'*(-len(buf)%4));return i
def acc(a,dtype='f',typ=None,mm=False):
 a=np.asarray(a,dtype=dtype)
 t=typ or ('VEC'+str(a.shape[1]) if a.ndim>1 else 'SCALAR')
 d=dict(bufferView=view(a.tobytes()),count=len(a),componentType={'f':5126,'H':5123,'I':5125}[dtype],type=t)
 if mm:d.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
 asset['accessors'].append(d);return len(asset['accessors'])-1
asset['images']=[dict(bufferView=view((out/'Reference.png').read_bytes()),mimeType='image/png')]
bones=[];joints=[]
def bone(name,xyz,parent=None):
 if parent:
  parent=bones.index(parent);asset['nodes'][parent].setdefault('children',[]).append(len(bones))
 bones.append(name);joints.append(np.array(xyz,float));asset['nodes'].append(dict(name=name))
bone('Hips',[0,577,0]);bone('Spine',[0,472,0],'Hips');bone('Chest',[0,329,0],'Spine')
bone('Neck',[0,208,0],'Chest');bone('Head',[0,135,4],'Neck')
for i,s in [(1,'L'),(-1,'R')]:
 bone('Arm'+s,[126*i,270,0],'Chest')
 bone('Elbow'+s,[173*i,434,-8],'Arm'+s)
 bone('Hand'+s,[196*i,594,19],'Elbow'+s)
 bone('Thigh'+s,[67*i,560,2],'Hips');bone('Shin'+s,[81*i,867,7],'Thigh'+s);bone('Foot'+s,[94*i,1155,0],'Shin'+s)
def mat(name,color,tex=False,rough=.74,metal=0):
 m=dict(baseColorFactor=[*color,1],metallicFactor=metal,roughnessFactor=rough)
 if tex:m.update(baseColorTexture={'index':0})
 asset['materials'].append(dict(name=name,pbrMetallicRoughness=m,doubleSided=True))
 return len(asset['materials'])-1
photo=mat('Coton CI',[1,1,1],True)
face=mat('Visage',[1,1,1],True,.7)
skin=mat('Peau',[.092,.036,.022],False,.64)
black=mat('Cargo',[.018,.015,.018],False,.89)
seam=mat('Coutures',[.032,.027,.032])
cotton=mat('Ourlets',[.75,.72,.73])
sole=mat('Semelles',[.74,.71,.73])
leather=mat('Cuir blanc',[.76,.74,.77],False,.49)
grey=mat('Empiecements',[.42,.40,.41])
chrome=mat('Argent',[.67,.67,.69],False,.26,.86)
rubber=mat('Montre',[.009,.011,.014],False,.5)
glass=mat('Cadran',[.034,.05,.065],False,.19,.42)
hair=[mat('Boucles '+str(i),[v*1.04,v*.92,v],False,.99) for i,v in enumerate([.001,.002,.0035,.005])]
def mix(a,b,k):
 if k<=0:return a
 if k>=1:return b
 return {a:1-k,b:k}
def torso(y):return mix('Chest','Spine',(y-363)/90) if y<454 else mix('Spine','Hips',(y-474)/80)
def norm(x):return x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-12)
meshes={}
def poly(name,m,verts,idx,w,uv=None):
 P,I,Wts,Tex=meshes.setdefault((name,m),([],[],[],[]));offset=len(P)
 P.extend(verts);I.extend(np.array(idx,dtype=int).reshape(-1,3)+offset)
 Wts.extend([w]*len(verts) if isinstance(w,(str,dict)) else w)
 if uv is not None:Tex.extend(uv)
def sheet(name,m,h,n,fn,reverse=False):
 pts=[];weights=[];uv=[];tri=[]
 for j in range(h+1):
  for i in range(n+1):
   row=fn(j,i)
   pts.append(row[0]);weights.append(row[1])
   if len(row)>2:uv.append(row[2])
   if j<h and i<n:
    a=j*(n+1)+i;b=a+n+1
    tri.extend([(a,b,a+1),(a+1,b,b+1)])
 poly(name,m,pts,np.array(tri)[:,::-1] if reverse else tri,weights,uv if uv else None)
def ball(name,m,c,r,w,N=12,H=8,rot=None):
 def point(j,i):
  t=i*2*pi/N;v=pi*(j/H-.5)
  d=np.array([sin(t)*cos(v),sin(v),cos(t)*cos(v)])*r
  return (np.array(c)+(d if rot is None else rot@d),w)
 sheet(name,m,H,N,point)
def tube(name,m,path,r,w,N=7):
 path=np.asarray(path);t=norm(np.gradient(path,axis=0))
 a=np.cross(t,[0,0,1]) if abs(t[0,2])<.8 else np.cross(t,[0,1,0])
 for j in range(1,len(t)):a[j]=a[j-1]-t[j]*np.dot(t[j],a[j-1])
 a=norm(a);b=np.cross(t,a)
 def point(j,i):
  z=i*2*pi/N
  return path[j]+(r if np.isscalar(r) else r[j])*(a[j]*cos(z)+b[j]*sin(z)),(w[j] if isinstance(w,list) else w)
 sheet(name,m,len(path)-1,N,point)
def loft(name,m,rows,N,point):
 sheet(name,m,len(rows)-1,N,lambda j,i:point(rows[j],i*2*pi/N))
def signed(t,k):return np.sign(t)*abs(t)**k
def smoothrows(rows,sub=3):
 # Interpolation locale des plis
 a=np.array(rows,float);g=np.gradient(a,axis=0)
 return [a[j]*(2*t**3-3*t*t+1)+a[j+1]*(3*t*t-2*t**3)+g[j]*(t**3-2*t*t+t)+g[j+1]*(t**3-t*t) for j in range(len(a)-1) for t in np.arange(sub)/sub]+[a[-1]]
def glb():
 P=np.concatenate([x[0] for x in meshes.values()]);minimum=P[:,1].min();maximum=P[:,1].max()
 def xyz(q):return (np.array(q)-[0,maximum,0])*[1,-1,1]*(1.8/(maximum-minimum))
 print('hauteur',minimum,maximum,len(P),'sommets')
 J=xyz(joints)
 inv=[]
 for i,n in enumerate(asset['nodes']):
  parent=next((k for k,o in enumerate(asset['nodes']) if i in o.get('children',[])),None)
  n['translation']=(J[i]-(J[parent] if parent!=None else 0)).tolist()
  a=np.eye(4);a[:3,3]=-J[i];inv.append(a.T.flatten())
 asset['skins']=[dict(name='Squelette',joints=list(range(len(bones))),skeleton=0,inverseBindMatrices=acc(inv,typ='MAT4'))]
 for (name,m),(P,I,Ws,U) in meshes.items():
  pos=xyz(P);ix=np.array(I);t=pos[ix];normals=np.zeros_like(pos)
  fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
  valid=np.linalg.norm(fn,axis=1)>1e-12
  ix=ix[valid];fn=fn[valid]
  for i in range(3):np.add.at(normals,ix[:,i],fn)
  # Weld normals at UV seams
  _,k=np.unique(pos.round(6),axis=0,return_inverse=True);k=k.ravel()
  tmp=np.zeros_like(pos);np.add.at(tmp,k,normals);normals=norm(tmp[k])
  normals[np.linalg.norm(normals,axis=1)<.85]=[0,1,0];normals/=np.linalg.norm(normals,axis=1)[:,None]
  ids=np.zeros((len(pos),4),np.uint16);weights=np.zeros((len(pos),4))
  for j,w in enumerate(Ws):
   for l,(key,amount) in enumerate(({w:1} if isinstance(w,str) else w).items()):ids[j,l]=bones.index(key);weights[j,l]=amount
  data=dict(POSITION=acc(pos,mm=True),NORMAL=acc(normals),JOINTS_0=acc(ids,'H'),WEIGHTS_0=acc(weights))
  if U:data['TEXCOORD_0']=acc(np.array(U)/[1214,1295])
  primitive=dict(attributes=data,indices=acc(ix.flatten(),'H' if len(P)<65536 else 'I'),material=m)
  asset['scenes'][0]['nodes'].append(len(asset['nodes']))
  asset['nodes'].append(dict(name=name,skin=0,mesh=len(asset['meshes'])))
  asset['meshes'].append(dict(name=name,primitives=[primitive]))
 asset['animations']=[]
 for walking in [0,1]:
  anim=dict(name='Marche' if walking else 'Repos',channels=[],samplers=[])
  a=np.linspace(0,2*pi,33)
  key=acc(a/(2*pi)*(1.08 if walking else 3.1),mm=True)
  def channel(name,prop,values):
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=bones.index(name),path=prop)))
   anim['samplers'].append(dict(input=key,output=acc(values),interpolation='LINEAR'))
  def rotation(name,X=0,Y=0,Z=0):
   x,y,z=[(a*0+t)*.5 for t in (X,Y,Z)]
   sx,sy,sz=np.sin([x,y,z]);cx,cy,cz=np.cos([x,y,z])
   channel(name,'rotation',np.stack([sx*cy*cz+cx*sy*sz,cx*sy*cz-sx*cy*sz,cx*cy*sz+sx*sy*cz,cx*cy*cz-sx*sy*sz],1))
  cycle=np.sin(a);wave=cycle*walking
  channel('Hips','translation',J[0]+np.outer(.002*cycle+walking*(.039*abs(cycle)-.012),[0,1,0]))
  rotation('Hips',Y=-.10*wave);rotation('Spine',X=walking*.105+.009*cycle)
  rotation('Chest',Y=.19*wave);rotation('Head',.009*cycle,.025*cycle-.071*wave)
  for sign,suffix in [(1,'L'),(-1,'R')]:
   swing=wave*sign;lift=np.maximum(0,sign*np.cos(a))*walking
   rotation('Thigh'+suffix,X=.57*swing-.064*walking)
   rotation('Shin'+suffix,X=.85*lift+.055*walking)
   rotation('Foot'+suffix,X=-.21*swing-.39*lift)
   rotation('Arm'+suffix,X=-.52*swing+.035*cycle,Z=-sign*.065)
   rotation('Elbow'+suffix,X=-.25*walking-.015*cycle)
  asset['animations'].append(anim)
 asset['buffers']=[{'byteLength':len(buf)}];js=json.dumps(asset,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 (out/'Heros.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def subset(name,m,test,transform):
 ids={};tris=[];v=[];u=[];w=[]
 for f in F:
  if not all(test(*V[i]) for i in f):continue
  a=[]
  for i in f:
   if i not in ids:
    ids[i]=len(v);point,b,tex=transform(*V[i]);v.append(point);w.append(b);u.append(tex)
   a.append(ids[i])
  for j in range(1,len(a)-1):tris.append([a[0],a[j],a[j+1]])
 if m==face:
  # Déplier les tempes indépendamment de l’avant pour éviter de prélever le sourcil.
  corrected=[];cache={}
  for tri in tris:
   if np.ptp(np.array([u[i][1] for i in tri]))>19 or np.ptp(np.array([u[i][0] for i in tri]))>32:
    new=[]
    for i in tri:
     if i not in cache:
      cache[i]=len(v);v.append(v[i]);w.append(w[i])
      u.append([324+v[i][0]*.30,184+v[i][1]*.027])
     new.append(cache[i])
    corrected.append(new)
   else:corrected.append(tri)
  tris=corrected
 poly(name,m,v,tris,w,u if m==face else None)
def head(x,y,z):
 Y=np.interp(y,[7.04,7.6,7.68,8.125,8.34,8.85,9.15,9.96],[233,174,166,136,120,96,78,26])
 X=x*70.3;Z=(z-.43)*62
 if y<7.7:X*=np.interp(y,[7.1,7.45,7.7],[.63,.84,1])
 # Repères du nez, de la bouche et des yeux reportés sur le volume anatomique
 u=324+x*70
 v=Y
 if 83<Y<111 and z>1.18 and abs(x)<.55:v=96+(Y-96)*.95
 if z<.96 or y<7.64:
  u=323+np.clip(x*29,-24,24)
  v=np.clip(182+(8.1-y)*8,178,200)
 elif abs(x)>.58:
  u=324+np.sign(x)*min(41,abs(x)*69)
  v=max(69,min(129,Y))
 elif Y>148:u=324+x*min(69, max(20,69-(Y-148)*3));v=min(Y,161)
 if z<1 and y<8.55 and y>7.6:v=188;u=323
 if z<1.02 and y>8.54:v=192;u=324
 if z>1.04 and y>8.5 and abs(x)>.585:v=98;u=324+np.sign(x)*40
 return [X,Y,Z],mix('Neck','Head',(y-7.25)/.46),[u,v]
subset('Visage et cou',face,lambda x,y,z:y>6.99,head)
for sign in [-1,1]:
 def eyept(j,i):
  a=i*2*pi/24;b=(j/12-.5)*pi
  x=sign*20.7+12.3*cos(b)*sin(a);y=96+10*sin(b);z=53.2+10.8*cos(b)*cos(a)
  return [x,y,z],'Head',[324+x,y]
 sheet('Yeux',face,12,24,eyept)
# Dégradé et petites mèches en volume
def cap(j,i):
 t=i*pi/24;low=105-48*cos(t)-14*abs(sin(t))
 a=(j/15)*math.acos(np.clip((83-low)/62,-.99,.99))
 return [53.5*sin(t)*sin(a),83-62*cos(a),2+68*cos(t)*sin(a)],'Head'
sheet('Degrade',hair[0],15,48,cap)
for k in range(735):
 a=rng.uniform(0,2*pi);b=math.acos(rng.uniform(-.14,1))
 x=54*sin(a)*sin(b);y=68-45*cos(b)-20*max(0,cos(a))*sin(b)**2;z=65*cos(a)*sin(b)
 if y>66 and cos(a)>-.38:continue
 r=rng.uniform(3.45,6.6);c=np.array([x,y,z])
 ball('Cheveux',hair[int(rng.integers(0,3))],c,[r,r*.95,r],'Head',8,5)
 for l in range(2):
  ball('Meches',hair[int(rng.integers(0,4))],c+rng.uniform(-.68,.68,3)*r,[r*.59,r*.57,r*.61],'Head',5,3)
for i in range(90):
 x=rng.uniform(-16,16)
 ball('Menton',hair[i%2],[x,165.2-abs(x)*.18,64.6-x*x*.025],[1.3,rng.uniform(1,2.3),1.4],'Head',6,4)
# T-shirt ample avec un empiècement UV pour chaque face
shirt=[[196,47,48,0],[203,73,60,0],[219,106,70,0],[241,132,79,0],[271,131,84,0],[305,125,85,0],[358,112,79,0],[407,105,77,0],[459,105,78,0],[484,106,80,0],[504,105,77,0],[520,109,81,0],[530,113,84,0],[545,117,87,0],[552,121,87,0],[564,123,88,0],[586,119,87,0]]
def body(row,t):
 y,r,d,_=row;u=sin(t);v=cos(t)
 f=np.clip((y-439)/110,0,1)
 x=r*signed(u,.82);z=d*signed(v,.86)
 fold=(1.8*sin(y*.093+t*7)+.88*sin(t*17+y*.026))*(.31+.69*f)
 y2=y-17*u*u*np.clip((y-505)/78,0,1)+10*v*max(0,(227-y)/35)
 x+=u*fold;z+=v*fold
 return [x,y2,z],torso(y),[324+np.clip(x*.91,-97,97),np.clip(y2,223,578)]
rows=smoothrows(shirt,4)
for front in [True,False]:
 def shirtpt(j,i):
  t=pi*(i/48-.5)+(0 if front else pi)
  xyz,w,uv=body(rows[j],t)
  if not front:uv=[862-np.clip(xyz[0]*.79,-84,84), min(595,max(253,230+(xyz[1]-202)*1.04))]
  else:
   x,y,z=xyz
   uv=[324+np.clip(x,-82,82),min(554,max(y,224))]
   if y<268:uv=[388+x*.16,260+z*.12]
   if 315<y<513 and abs(x)>80:uv=[324+np.sign(x)*73,y]
  return xyz,w,uv
 sheet('Tee shirt CI',photo,len(rows)-1,48,shirtpt)
for row,rad in [(shirt[-1],1.42),(shirt[0],3.2)]:
 line=[body(row,t)[0] for t in np.linspace(0,2*pi,101)]
 tube('Col et ourlets',cotton,line,rad,torso(row[0]))
def chain(t):
 u=sin(t);v=cos(t)
 y=196+61*max(0,v)**1.45+9*max(0,-v)
 x=48*u
 row=min(rows,key=lambda r:abs(r[0]-y+9*max(0,v)))
 z=(1 if v>=0 else -1)*(row[2]*(max(0,1-abs(x/row[1])**2.44)**.43)+6)
 if abs(v)<.27:z*=abs(v)/.27
 return np.array([x,y,z])
for i in range(88):
 a=i*pi/44;c=chain(a);u=norm(chain(a+.01)-chain(a-.01));v=norm(np.cross(u,[0,1,0]));v=v if i%2 else norm(np.cross(v,u))
 tube('Chaine',chrome,[c+4.04*cos(b)*u+1.88*sin(b)*v for b in np.linspace(0,pi*2,11)],1.02,'Chest',5)
# Sourcils et iris en relief
dark=mat('Iris',[.032,.012,.006],False,.42)
pupil=mat('Pupille',[.003,.002,.002],False,.26)
glint=mat('Reflet',[.72,.69,.66])
for k in [-1,1]:
 for j in range(9):
  pts=[]
  for l in range(19):
   u=l/18
   x=8+28*u+.88*cos(j*3.1)
   y=75.9+.572*j+.28*sin(j*5+u*8)+6*max(0,3*u-2)**1.6-1.35*sin(pi*u)
   z=69.52-.0083*x*x+.23*sin(j*3)
   pts.append([k*x,y,z])
  tube('Sourcil',hair[1],pts,[.14+.38*(sin(.125+q*pi/18)*.61+.39)*(1-q/39) for q in range(19)],'Head',6)
 ball('Iris',dark,[k*20.55,95.7,63.2],[4.65,4.42,1.42],'Head',24,12)
 ball('Pupilles',pupil,[k*20.55,95.7,64.41],[2.47,2.52,.46],'Head',16,10)
 ball('Eclat',glint,[k*20.55-1.65,94.26,64.83],[.59,.57,.21],'Head',9,6)
for k,s in [(1,'L'),(-1,'R')]:
 arm='Arm'+s;el='Elbow'+s;hand='Hand'+s
 def sleeve(row,t):
  y,x,r,d=row;u=sin(t);v=cos(t)
  return [k*x+r*u,y-k*u*9,d*v-4],mix('Chest',arm,(y-235)/70),[323+k*(116+(y-250)*.165)+12*u,np.clip(y,268,392)]
 sr=smoothrows([[239,105,11,35],[253,119,26,48],[288,132,38,54],[343,149,39,47],[393,164,42,45]],5)
 loft('Manches',photo,sr,44,sleeve)
 tube('Bord de manche',cotton,[sleeve(sr[-1],a)[0] for a in np.linspace(0,2*pi,48)],1.3,arm)
 A=joint('lowerarm01.L');B=joint('wrist.L')
 direction=norm(B-A);e1=norm(np.cross(joint('finger1-3.L')-B,direction));e2=-np.cross(e1,direction)
 axis=norm(A-joint('upperarm01.L'));a1=norm(np.array([-axis[1],axis[0],0.]));a2=-np.cross(a1,axis)
 def lower(x,y,z):
  v=np.array([abs(x),y,z])-A
  h=np.dot(v,axis);q=np.dot(v,direction)
  blend=np.clip((q+h+.55)/1.1,0,1)
  # Courbure de l’avant-bras, coude en continuité
  l=(blend*q+(1-blend)*h)
  a=(1-blend)*a1+blend*e1
  b=(1-blend)*a2+blend*e2
  u=np.dot(v,norm(a))*57;f=np.dot(v,norm(b))*57
  if l<-.1:
   f*=max(.64,1+l*.33)
   u*=max(.79,1+l*.25)
  c=[k*(170+8.4*min(l,3)+u),434+54*l,-8+7*max(l,-.1)+f]
  return c,mix(arm,el,(l+.60)/1.2) if l<2 else mix(el,hand,(l-2.7)/.47),[0,0]
 subset('Avant bras et mains '+s,skin,lambda x,y,z:x*k>2.42 and 1.1<y<5.65,lower)
 if k==1:
  loft('Bracelet',rubber,[[555,24],[558,26],[580,26],[583,23]],40,lambda r,t:([191+r[1]*sin(t),r[0],16+r[1]*1.09*cos(t)],el))
  for name,m,x,r in [('Montre',rubber,217,19),('Boitier',chrome,221,15),('Cadran',glass,222,13)]:
   ball(name,m,[x,568,16],[3.5,r,r],el,26,14)
  for i in range(12):ball('Heures',cotton,[225.15,568+10*sin(i*pi/6),16+10*cos(i*pi/6)],[.56,.67,.65],el,5,4)

# Coupe cargo, poches rapportées et baskets
loft('Bassin',black,smoothrows([[489,82,48],[527,91,55],[565,105,61],[600,110,61],[625,92,52],[640,50,40],[650,1,1]]),56,lambda a,t:([a[1]*signed(sin(t),.82),a[0],a[2]*cos(t)-3],'Hips'))
for k,s in [(1,'L'),(-1,'R')]:
 th='Thigh'+s;sh='Shin'+s;foot='Foot'+s
 def legw(y):
  if y<622:return mix('Hips',th,(y-535)/87)
  return mix(th,sh,(y-801)/121)
 legs=smoothrows([[541,47,43,45],[581,53,57,64],[620,60,65,69],[681,69,64,68],[750,74,62,62],[803,79,58,58],[850,80,58,56],[864,81,54,57],[891,81,59,59],[916,84,57,52],[979,88,55,54],[1016,90,57,55],[1043,92,56,58],[1067,92,60,56],[1082,93,53,52],[1096,92,57,58],[1111,94,54,55],[1128,94,59,53],[1150,94,53,51],[1173,94,54,56]],4)
 def pant(r,t):
  y,x,rx,d=r
  u=sin(t);v=cos(t)
  f=math.exp(-((y-1086)/61)**2)+.45*math.exp(-((y-868)/40)**2)
  fold=4.6*f*sin(y*.162+4*t+k)+1.32*sin(t*9+y*.021)+1.3*cos(y*.047+t*3)
  return [x*k+(rx+fold)*signed(u,.86),y+f*5*sin(2*t+.11*y)+.115*u*k*max(0,y-1090),-5+9*math.exp(-((y-830)/120)**2)+(d+fold)*signed(v,.91)],legw(y)
 loft('Cargo',black,legs,48,pant)
 for t in [k*pi/2-.025,k*pi/2+.025]:
  tube('Surpiqures',seam,[pant(row,t)[0] for row in legs],.82,[legw(r[0]) for r in legs],4)
 def pocket(y,a,extra=0):
  theta=a*k*pi/3
  return [k*(71+.057*(y-681)+64*cos(theta)+extra+1.8*sin(6*a)),y+4*a,66*sin(theta)+7]
 for y1,y2,edge in [(675,802,5),(671,712,10)]:
  sheet('Poches',black,14,20,lambda j,i:(pocket(y1+(y2-y1)*j/14,(i-10)/10,edge),th),k<0)
  for a in [-1,1]:
   sheet('Soufflet',black,8,3,lambda j,i:(pocket(y1+(y2-y1)*j/8,a,edge-i*5),th))
  for y in [y1,y2]:
   tube('Rabat',seam,[pocket(y,i,edge) for i in np.linspace(-1,1,22)],1.36,th)
   sheet('Couture',black,4,20,lambda j,i:(pocket(y,(i-10)/10,edge-j*4),th))
 def shoept(x,y,z):
  return [k*94+x+k*.19*z,y,z]
 for name,m,rows in [('Semelle',sole,[[1208,47,92,26],[1215,48,95,26],[1231,48,96,26],[1236,46,94,26],[1237,1,1,25]]),('Baskets',leather,[[1131,31,36,-12],[1153,39,53,2],[1170,42,66,11],[1188,45,80,19],[1199,46,90,24],[1214,46,93,25]])]:
  def sneaker(row,t):
   y,r,d,z=row
   return shoept(r*signed(sin(t),.81),y,z+d*signed(cos(t),.89)),foot
  loft(name,m,smoothrows(rows),48,sneaker)
  tube('Bordure',grey,[sneaker(rows[-2],t)[0] for t in np.linspace(0,pi*2,60)],1,foot)
 for i in range(6):
  y=1166+i*5
  tube('Lacets',cotton,[shoept(x,y+2*sin(x*.12),78+i*5.2-x*x*.011) for x in np.linspace(-20,20,14)],2.0,foot)
 for j in range(3):
  for i in range(-3,4):
   ball('Perforations',grey,shoept(6*i,1191+j*3,105+j*3-i*i*.58),[1,1,1],foot,6,4)
 for side in [-1,1]:
  sheet('Renfort',grey,4,20,lambda j,i:(shoept(side*(43+2*sin(i*pi/20)-.002*(i*5-48)**2),1170+j*3+18*sin(pi*i/21),i*5-41),foot))
glb()
