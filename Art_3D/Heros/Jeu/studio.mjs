import {preparerVisage} from './visage.mjs'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import fichierTripo from '../Personnage/Heros-Tripo-Leger.glb'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {chargerHeros} from './heros.mjs'
async function start(){
 const $=s=>document.querySelector(s)
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.025,20)
 const r=new T.WebGLRenderer({canvas:$('canvas'),alpha:true,antialias:true,preserveDrawingBuffer:true})
 r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
 const pmrem=new T.PMREMGenerator(r)
 scene.environment=pmrem.fromScene(new RoomEnvironment(),.04).texture
 scene.environmentIntensity=.28
 pmrem.dispose()
 function lamp(x,y,z,c,str,cast=false){
   const l=new T.DirectionalLight(c,str)
   l.position.set(x,y,z);l.castShadow=cast
   if(cast){Object.assign(l.shadow.camera,{left:-1.5,right:1.5,top:2.5,bottom:-1.5,far:16});l.shadow.mapSize.set(2048,2048);l.shadow.normalBias=.002;l.shadow.bias=-.00032}
   scene.add(l)
 }
 lamp(-2.5,4.8,3.4,0xfff3e6,1.63,true);lamp(3,2,2,0xc7d9ff,.63);lamp(1,3,-3,0xfff6de,1.16)
 scene.add(new T.HemisphereLight(0xe4efff,0xf7ebed,.72))
 const floor=new T.Mesh(new T.PlaneGeometry(15,15),new T.ShadowMaterial({opacity:.29}))
 floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor)
 const a=await chargerHeros();scene.add(a.root);a.ombre.visible=false

 const {scene:modele}=await new GLTFLoader().parseAsync(fichierTripo.buffer,'')
 modele.traverse(o=>{
   if(!o.isMesh)return
   o.castShadow=o.receiveShadow=true
   if(o.material.map)o.material.map.anisotropy=8
 })
 const ajuster=await preparerVisage(modele)
 const portrait=$('#portrait')
 portrait.onclick=()=>{
   const actif=portrait.classList.toggle('on')
   portrait.setAttribute('aria-pressed',actif);ajuster(actif)
 }
 const tripo=new T.Group()

 tripo.add(modele)
 const box=new T.Box3().setFromObject(modele,true)
 const rapport=1.80/(box.max.y-box.min.y)
 tripo.scale.setScalar(rapport)
 tripo.position.set(-(box.max.x+box.min.x)/2,-box.min.y,-(box.max.z+box.min.z)/2).multiplyScalar(rapport)
 scene.add(tripo)
 const orbit=new OrbitControls(cam,r.domElement);orbit.enablePan=false
 orbit.minDistance=.42;orbit.maxDistance=13;orbit.minPolarAngle=.66;orbit.maxPolarAngle=1.93
 let active='Face',walking=false,mode='duo'
 function select(sel,key,value){
   document.querySelectorAll(sel).forEach(el=>{
     const on=el.dataset[key]===value
     el.classList.toggle('on',on);el.setAttribute('aria-pressed',on)
   })
 }
 function distance(){
   const close=active==='Visage'
   const marge=innerHeight<570?1.47:innerWidth<690?1.55:1.43
   const largeur=close?.36:1.04
   return Math.max((close?.78:3.92)*marge,largeur/(cam.aspect*2*Math.tan(13*Math.PI/180)))
 }
 function look(id){
   active=id
   const angle={Face:0,Profil:Math.PI/2,Dos:Math.PI,Visage:.07}[id]
   const y=id==='Visage'?1.64:.9,d=distance()
   cam.position.set(d*Math.sin(angle),y+.03,d*Math.cos(angle))
   orbit.target.set(0,y,0);orbit.update()
   select('[data-view]','view',id)
 }
 function size(){
   cam.aspect=innerWidth/innerHeight/(mode==='duo'?2:1);cam.updateProjectionMatrix()
   r.setPixelRatio(Math.min(2,devicePixelRatio));r.setSize(innerWidth,innerHeight,false)
   look(active)
 }
 size();addEventListener('resize',size)
 for(const el of document.querySelectorAll('[data-view]'))el.onclick=()=>look(el.dataset.view)
 function setWalk(value){
   walking=value
   $('#marche').classList.toggle('on',value)
   $('#marche').textContent=value?'Arrêter':'Marcher'
 }
 for(const el of document.querySelectorAll('[data-mode]'))el.onclick=()=>{
   const ratio=orbit.getDistance()/distance()
   mode=el.dataset.mode
   select('[data-mode]','mode',mode)
   $('main').classList.toggle('duo',mode==='duo')
   $('#legende').hidden=mode!=='duo'
   portrait.disabled=mode==='local'
   if(mode==='tripo')setWalk(false)
   $('#marche').disabled=mode==='tripo'
   cam.aspect=innerWidth/innerHeight/(mode==='duo'?2:1);cam.updateProjectionMatrix()
   cam.position.sub(orbit.target).setLength(ratio*distance()).add(orbit.target)
   orbit.update()
 }
 select('[data-mode]','mode',mode)
 $('#marche').onclick=()=>setWalk(!walking)
 $('#tour').onclick=()=>{orbit.autoRotate=!orbit.autoRotate;$('#tour').classList.toggle('on',orbit.autoRotate)}
 orbit.autoRotateSpeed=2.3
 let then=0
 r.setScissorTest(true)
 function show(local,x,w){
   a.root.visible=local;tripo.visible=!local
   r.setViewport(x,0,w,innerHeight);r.setScissor(x,0,w,innerHeight)
   r.render(scene,cam)
 }
 r.setAnimationLoop(t=>{
   a.pose(t*.001,walking?1:0,t*.0058)
   orbit.update(Math.min(.06,(t-then)/1000));then=t
   if(mode==='duo'){
     const w=Math.floor(innerWidth/2)
     show(true,0,w);show(false,w,innerWidth-w)
   }else show(mode==='local',0,innerWidth)
   $('#chargement').hidden=true
 })
}
start().catch(e=>{console.error(e);document.querySelector('#chargement').textContent='Erreur de chargement. Ouvre ce fichier dans Chrome ou Edge avec WebGL 2.'})
