import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import source from './Cocody-J3.glb'
const $=id=>document.querySelector(id)
const pos=(x,y,z)=>new T.Vector3((x-552)*.36,z,(y-218)*.42)
const views=[
 ['Ensemble',624,416,0,489,0,.94,1],
 ['Campus',410,350,3,182,.27,1,.94,'#24547e',390,295,11],
 ['Résidence',680,181,4,140,.25,.85,1,'#704982',711,223,9],
 ['Commerce',929,409,3,111,-.35,.71,1,'#a5472a',927,400,6],
 ['Arrêt nord',546,222,1.5,74,-.6,.5,-1,'#95590b',532,189,3.5]]
async function start(){
 const r=new T.WebGLRenderer({antialias:true,canvas:$('canvas'),alpha:true})
 r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,1,2100)
 const ctl=new OrbitControls(cam,r.domElement)
 ctl.maxPolarAngle=1.47;ctl.minPolarAngle=.035;ctl.minZoom=.45;ctl.maxZoom=8
 const model=(await new GLTFLoader().parseAsync(source.buffer,'')).scene
 model.traverse(o=>{if(o.isMesh){o.castShadow=!["sol","eau","vert","chemin","socle","voie","pelouse","rive","filet"].includes(o.material.name);o.receiveShadow=true;o.material.side=T.FrontSide}})
 scene.add(model)
 const sun=new T.DirectionalLight(0xffeed9,2.18)
 sun.position.set(-215,390,180)
 sun.castShadow=true
 Object.assign(sun.shadow.camera,{left:-295,right:295,top:334,bottom:-334,near:.1,far:950})
 sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00036;sun.shadow.normalBias=.09
 scene.add(sun,new T.HemisphereLight(0xf8faff,0xd0c5ae,1.88))
 const shade=new T.Mesh(new T.PlaneGeometry(1800,1800),new T.ShadowMaterial({opacity:.14}))
 shade.rotation.x=-Math.PI/2;shade.position.y=-5.1;shade.receiveShadow=true;scene.add(shade)
 let active=0,show=true
 const pins=[]
 function draw(){
   r.render(scene,cam)
   for(const p of pins){
     const q=p.loc.clone().project(cam),x=(q.x+1)*innerWidth/2,y=(1-q.y)*innerHeight/2
     p.el.classList.toggle("offset",active===0&&p.i===4&&innerWidth<600);p.el.hidden=!show||x<44||x>innerWidth-44||y<70||y>innerHeight-72||(active!==0&&active!==p.i)
     p.el.style.left=x+'px';p.el.style.top=y+'px'
   }
 }
 function size(){
   const aspect=innerWidth/innerHeight
   const width=views[active][4]*Math.max(1,aspect*(active===0?.72:.73))
   cam.left=-width/2;cam.right=width/2;cam.top=width/2/aspect;cam.bottom=-cam.top
   cam.updateProjectionMatrix()
   r.setPixelRatio(Math.min(devicePixelRatio,2));r.setSize(innerWidth,innerHeight,false)
   draw()
 }
 function look(i){
   active=i;document.body.classList.toggle("detail",i!==0)
   const [,x,y,z,w,dx,dy,dz]=views[i]
   ctl.target.copy(pos(x,y,z))
   cam.position.copy(ctl.target).add(new T.Vector3(dx,dy,dz).normalize().multiplyScalar(700))
   cam.zoom=1
   ctl.update();size()
   document.querySelectorAll('nav button').forEach((b,k)=>b.setAttribute('aria-pressed',k===i))
 }
 views.forEach(([name,,,,,,,,c,x,y,z],i)=>{
   const b=document.createElement('button');b.textContent=name;b.onclick=()=>look(i)
   $('nav').append(b)
   if(i){
     b.style.setProperty('--c',c)
     const p=b.cloneNode(true);p.className='pin';p.onclick=b.onclick;p.setAttribute('aria-label','Centrer sur '+name);$('#pins').append(p)
     pins.push({el:p,i,loc:pos(x,y,z)})
   }
 })
 $('#labels').onclick=()=>{$('#labels').setAttribute('aria-pressed',show=!show);draw()}
 ctl.addEventListener('change',draw)
 addEventListener('resize',size)
 addEventListener('keydown',e=>{if(e.key==='Escape'||e.key==='0')look(0)})
 look(0);r.shadowMap.autoUpdate=false;$('#status').hidden=true
}
start().catch(e=>{console.error(e);$('#status').textContent='Ouvre la maquette dans Chrome ou Edge avec WebGL 2.'})
