import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import fichier from './Campus-J4.glb'
import {libre,avance,route,hauteur} from './marche.mjs'
const $=s=>document.querySelector(s),views=[...document.querySelectorAll('nav button')]
const noms=['Arrêt nord','Entrée du campus','Cour centrale','Scolarité','Vue du campus']
const spots=[[5.65,-7.6,-.34,.115],[0,-9.22,0,.15],[-.7,21.52,.19,.069],[2,23.6,1.124,.141],[0,-18,0,-.92]]
async function start(){
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(48,1,.043,660)
 const renderer=new T.WebGLRenderer({canvas:$('canvas'),antialias:true,powerPreference:'high-performance'})
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 const sun=new T.DirectionalLight(0xffefd5,2.32)
 sun.position.set(-40,52,-1);sun.target.position.set(0,0,-28)
 sun.castShadow=true;sun.shadow.mapSize.set(Math.min(renderer.capabilities.maxTextureSize,3072),Math.min(renderer.capabilities.maxTextureSize,3072))
 Object.assign(sun.shadow.camera,{left:-49,right:49,top:45,bottom:-45,near:.1,far:154})
 sun.shadow.bias=-.00015;sun.shadow.normalBias=.023;sun.shadow.radius=2
 scene.add(sun,sun.target,new T.HemisphereLight(0xe5f2ff,0xf8e0be,1.70))
 scene.fog=new T.FogExp2(0xd0e4ec,.0038)
 const sky=new T.Mesh(new T.SphereGeometry(385,48,32),new T.ShaderMaterial({
   side:T.BackSide,depthWrite:false,
   vertexShader:'varying vec3 world;void main(){world=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`varying vec3 world;
   float hash(vec2 p){return fract(sin(dot(p,vec2(123.4,243.5)))*43758.54);}
   float n(vec2 p){vec2 j=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(j),hash(j+vec2(1,0)),f.x),mix(hash(j+vec2(0,1)),hash(j+vec2(1)),f.x),f.y);}
   void main(){vec3 d=normalize(world);float a=max(d.y,.01);
   vec3 col=mix(vec3(.75,.87,.95),vec3(.095,.37,.81),smoothstep(-.15,.6,a));
   vec2 uv=d.xz/(a+.12)*2.3;float v=n(uv)*.52+n(uv*2.1)*.24+n(uv*4.4)*.13+n(uv*9.1)*.07+n(uv*18.6)*.04;
   col=mix(col,vec3(.99,.99,1.),smoothstep(.51,.72,v)*.83);
   gl_FragColor=vec4(col,1.);
   #include <colorspace_fragment>
   }`
 }))
 scene.add(sky)
 const model=(await new GLTFLoader().parseAsync(fichier.buffer,'')).scene
 model.rotation.y=T.MathUtils.degToRad(-161)
 const cache=new Set()
 model.traverse(o=>{
   if(!o.isMesh)return
   let m=o.material
   o.castShadow=!['sol','socle','Emprises','enrobe','parvis','sable','joint','carreau','voie','marque','vert'].includes(m.name)
   o.receiveShadow=true
   if(m.name==='vitrage'){m.transparent=true;m.depthWrite=false;o.castShadow=false}
   if(cache.has(m))return
   cache.add(m)
   const verre=['verre','rideau','reflet'].includes(m.name),stone=['enrobe','parvis','carreau','sable','beton','chaux','craie','vertJ','acier','jardin','tronc','tronc2'].includes(m.name)
   if(verre||stone){
     const factor=m.name==='enrobe'?.32:m.name==='jardin'?.25:.085
     m.customProgramCacheKey=()=>m.name
     m.onBeforeCompile=shader=>{
       shader.vertexShader='varying vec3 wp;\n'+shader.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nwp=(modelMatrix*vec4(transformed,1.)).xyz;')
       shader.fragmentShader='varying vec3 wp;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
        float grit=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
        float g2=fract(45.47*fract(dot(floor(wp*73.),vec3(.2731,.3117,.133))));
        diffuseColor.rgb*=1.+${factor}*(grit+g2-1.2);`+(verre?`
        vec3 dir=reflect(normalize(wp-cameraPosition),normalize(inverseTransformDirection(normalize(vNormal),viewMatrix)));
        float k=clamp(dir.y+.23,0.,1.);
        diffuseColor.rgb=mix(diffuseColor.rgb*.49,vec3(.18,.32,.40),k*.78);
        `:''))
     }
   }
 })
 scene.add(model)
 let p={x:0,y:0},yaw=0,pitch=0,index=1,step=0,drag=null,dirty=true,walking=0,stick=[0,0],prev=0
 const pressed=new Set()
 function size(){
   cam.aspect=innerWidth/innerHeight
   cam.fov=index===4?50:T.MathUtils.clamp(T.MathUtils.radToDeg(2*Math.atan((index===2?1.18:index===3?.96:.79)/cam.aspect)),44,88)
   cam.updateProjectionMatrix();renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));renderer.setSize(innerWidth,innerHeight,false);dirty=true
 }
 function stop(){step=0;$('#go').textContent='Parcours à pied →'}
 function info(i){
   index=i;views.forEach((b,k)=>b.classList.toggle('on',i===k))
   $('#titre').textContent=noms[i];$('#ref').href='References/'+(i===2||i===3?'cour':'facade')+'.png'
 }
 function go(i){stop();pressed.clear();info(i);[p.x,p.y,yaw,pitch]=spots[i];size()}
 views.forEach((v,i)=>v.onclick=()=>go(i))
 $('#go').onclick=()=>{
   if(step){stop();return}
   go(0);step=1;$('#go').textContent='Arrêter la marche'
 }
 function toggle(){document.body.classList.toggle('sans')}
 $('#clean').onclick=toggle
 addEventListener('keydown',e=>{
   const k=e.key.toLowerCase()
   if(k==='escape'){document.body.classList.remove('sans');go(1)}
   if(k==='h'&&!e.repeat)toggle()
   if(['z','w','a','q','s','d','arrowup','arrowdown','arrowleft','arrowright'].includes(k)){
      e.preventDefault();stop();if(index===4)go(1);pressed.add(k)
   }
 })
 addEventListener('keyup',e=>pressed.delete(e.key.toLowerCase()))
 addEventListener('blur',()=>{pressed.clear();drag=null;stick=[0,0]})
 const c=$('canvas')
 c.onpointerdown=e=>{stop();drag=[e.clientX,e.clientY];c.setPointerCapture(e.pointerId)}
 c.onpointermove=e=>{if(!drag)return
   yaw-=(e.clientX-drag[0])*.004;pitch=T.MathUtils.clamp(pitch+(e.clientY-drag[1])*.004,-1.5,1.37);drag=[e.clientX,e.clientY];dirty=true}
 c.onpointerup=c.onpointercancel=()=>drag=null
 c.ondblclick=()=>document.body.classList.remove('sans')
 const joy=$('#stick')
 joy.onpointerdown=e=>{if(index===4)go(1);stop();joy.setPointerCapture(e.pointerId);joy.onpointermove(e)}
 joy.onpointermove=e=>{if(!joy.hasPointerCapture(e.pointerId))return
   const box=joy.getBoundingClientRect(),dx=e.clientX-box.left-41,dy=e.clientY-box.top-41,scale=Math.max(28,Math.hypot(dx,dy))
   stick=[dx/scale,-dy/scale];$('#stick i').style.transform='translate('+28*stick[0]+'px,'+(-28*stick[1])+'px)'}
 joy.onpointerup=joy.onpointercancel=()=>{stick=[0,0];$('#stick i').style.transform=''}
 addEventListener('resize',size)
 const key=(...ks)=>ks.some(k=>pressed.has(k))?1:0
 function tick(t){
   const dt=Math.min(.085,(t-prev)/1000);prev=t
   let forward=key('z','w','arrowup')-key('s','arrowdown')+stick[1]
   let side=key('d')-key('a','q')+stick[0]
   let turn=key('arrowright')-key('arrowleft')
   let dx=0,dy=0
   if(step){
      const [u,v]=route[step];let dist=Math.hypot(u-p.x,v-p.y),k=Math.min(1,dt*2.72/(dist||1))
      dx=(u-p.x)*k;dy=(v-p.y)*k
      const target=step<3?-.47:Math.atan2(u-p.x,v-p.y)
      yaw+=Math.atan2(Math.sin(target-yaw),Math.cos(target-yaw))*Math.min(1,dt*4)
      pitch+=((p.y<7?.123:.055)-pitch)*dt*3
      if(dist<.035&&++step>=route.length){stop();dx=dy=0;info(3);$('#titre').textContent='Arrivée à la scolarité'}
      dirty=true
   }else if(forward||side||turn){
      yaw+=turn*dt*1.88;let k=dt*3.7/Math.max(1,Math.hypot(forward,side))
      dx=(side*Math.cos(yaw)+forward*Math.sin(yaw))*k;dy=(forward*Math.cos(yaw)-side*Math.sin(yaw))*k;dirty=true
   }
   if(!dirty)return
   avance(p,dx,dy);walking+=Math.hypot(dx,dy)*3.4
   if(index!==4&&(dx||dy))info(p.y< -5&&p.x>3?0:p.y<20?1:p.x>8&&p.y<35?3:2)
   cam.position.set(p.x,index===4?78:hauteur(p.y)+Math.sin(walking)*.018,-p.y)
   cam.rotation.set(pitch,-yaw,0,'YXZ')
   sky.position.copy(cam.position)
   renderer.render(scene,cam);renderer.shadowMap.autoUpdate=false;dirty=false
   $('#etat').hidden=true
 }
 go(1);renderer.setAnimationLoop(tick)
}
start().catch(err=>{console.error(err);$('#etat').textContent='La visite nécessite WebGL 2. Ouvre ce fichier dans Chrome ou Edge.'})

