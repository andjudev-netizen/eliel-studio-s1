import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {Group, Mesh, CircleGeometry, MeshBasicMaterial} from 'three'
import mesh from '../Personnage/Heros.glb'

export async function chargerHeros(){
  const {scene}=await new GLTFLoader().parseAsync(mesh.buffer,'')
  const root=new Group()
  root.add(scene)
  const bones={}
  scene.traverse(o=>{
    if(o.isBone)bones[o.name]=o
    if(o.isMesh){
      o.castShadow=o.receiveShadow=true
      o.frustumCulled=false
      if(o.material.map)o.material.map.anisotropy=8
    }
  })
  const ombre=new Mesh(new CircleGeometry(1,48),new MeshBasicMaterial({color:0x201713,transparent:true,opacity:.18,depthWrite:false}))
  ombre.rotation.x=-Math.PI/2;ombre.scale.set(.225,.145,1);ombre.position.y=.023
  root.add(ombre)
  const origin=bones.Hips.position.clone()
  function pose(t,motion=0,cycle=0,ride=false){
    const wave=Math.sin(cycle)*motion,breath=Math.sin(2.56*t)
    bones.Hips.position.copy(origin)
    bones.Hips.position.y+=ride?.032:.002*breath+motion*(.039*Math.abs(Math.sin(cycle))-.012)
    bones.Hips.rotation.y=-wave*.10
    bones.Spine.rotation.x=ride?.31:motion*.105+.009*breath
    bones.Chest.rotation.y=wave*.19
    bones.Head.rotation.set(ride?-.19:.009*breath,.025*Math.sin(t*.97)-wave*.071,0)
    for(const [i,s] of [[1,'L'],[-1,'R']]){
      const a=wave*i,st=Math.max(0,i*Math.cos(cycle))*motion
      bones['Thigh'+s].rotation.set(ride?-1.32:.57*a-.064*motion,0,ride?i*.19:0)
      bones['Shin'+s].rotation.x=ride?1.52:st*.85+.055*motion
      bones['Foot'+s].rotation.x=ride?-.18:-.21*a-.39*st
      bones['Arm'+s].rotation.set(ride?-1.11:-a*.52+.035*breath,0,-i*(ride?.15:.065))
      bones['Elbow'+s].rotation.x=ride?-.18:-.25*motion-.015*breath
    }
  }
  return {root,scene,pose,ombre}
}
