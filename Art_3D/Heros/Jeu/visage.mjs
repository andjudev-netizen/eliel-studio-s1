import * as T from 'three'
import portrait from '../Personnage/Vues/01-face.png'

// Deuxième jeu de coordonnées sur la zone frontale du visage Tripo.
// Le matériau de démonstration laisse le maillage et les fichiers GLB intacts.
export async function preparerVisage(modele){
 const blob=URL.createObjectURL(new Blob([portrait],{type:'image/png'}))
 let texture
 try{texture=await new T.TextureLoader().loadAsync(blob)}
 finally{URL.revokeObjectURL(blob)}
 texture.colorSpace=T.SRGBColorSpace
 texture.anisotropy=8
 const corriger={value:1}
 modele.updateMatrixWorld(true)
 modele.traverse(o=>{
   if(!o.isMesh)return
   const pos=o.geometry.attributes.position
   const uv=new Float32Array(3*pos.count),v=new T.Vector3()
   for(let i=0;i<pos.count;i++){
     v.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
     const x=v.x*1000,y=v.y*1000,z=v.z*1000
     const smooth=T.MathUtils.smoothstep
     const profil=1-smooth(Math.abs(x),51,68)
     const haut=smooth(y,1553,1582)*(1-smooth(y,1702,1723))
     const zone=profil*haut*smooth(z,30,56)
     const u=494+x*(.79+.09*smooth(Math.abs(x),35,66))
     const h=127+(1661-y)*.81
     uv.set([u/992,1-h/1586,zone],i*3)
   }
   o.geometry.setAttribute('portraitUV',new T.BufferAttribute(uv,3))
   o.material.onBeforeCompile=s=>{
     s.uniforms.portrait={value:texture}
     s.uniforms.corriger=corriger
     s.vertexShader='attribute vec3 portraitUV; varying vec3 zoneUV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nzoneUV=portraitUV;')
     s.fragmentShader='uniform sampler2D portrait; uniform float corriger; varying vec3 zoneUV;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
       vec3 peau = texture2D(portrait,zoneUV.xy).rgb;
       diffuseColor.rgb = mix(diffuseColor.rgb,peau*.84,zoneUV.z*corriger);`)
       .replace('#include <normal_fragment_maps>',`vec3 avant=normal;
         #include <normal_fragment_maps>
         normal=normalize(mix(normal,avant,zoneUV.z*corriger*.90));`)
   }
 })
 return actif=>{corriger.value=actif?1:0}
}
