// Conversion de la sortie Tripo de ce héros, avec conservation des trois textures.
import {MeshoptSimplifier as meshopt} from 'meshoptimizer'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const file=readFileSync(new URL('../Heros-Tripo.glb',import.meta.url))
const end=20+file.readUInt32LE(12)
const doc=JSON.parse(file.toString('utf8',20,end))
const parts=doc.bufferViews.map(v=>file.subarray(end+8+v.byteOffset,end+8+v.byteOffset+v.byteLength))
assert.deepEqual(doc.accessors.map(a=>a.bufferView),[0,1,2,3,7])
assert.deepEqual(doc.accessors.map(a=>a.componentType),[5125,5126,5126,5126,5120])
const read=(id,Type=Float32Array)=>new Type(parts[id].buffer,parts[id].byteOffset,parts[id].byteLength/Type.BYTES_PER_ELEMENT)
const indices=read(0,Uint32Array),pos=read(1),uv=read(2),n=read(3)
const count=pos.length/3
const attr=new Float32Array(count*5)
for(let i=0;i<count;i++){
 for(let j=0;j<3;j++)attr[5*i+j]=n[i*3+j]
 attr[5*i+3]=uv[i*2];attr[5*i+4]=uv[i*2+1]
}
await meshopt.ready
const [tri,error]=meshopt.simplifyWithAttributes(indices,pos,3,attr,5,[.004,.004,.004,.14,.14],null,120000*3,.005,['RegularizeLight'])
const [remap,size]=meshopt.compactMesh(tri)
const dst=Buffer.from(tri.buffer,tri.byteOffset,tri.byteLength)
parts[0]=dst
doc.accessors[0].count=tri.length
delete doc.accessors[0].min;delete doc.accessors[0].max
for(const a of doc.accessors.slice(1)){
 const src=parts[a.bufferView],stride=src.byteLength/count
 const dest=Buffer.alloc(size*stride)
 for(let i=0;i<count;i++)if(remap[i]<size)src.copy(dest,remap[i]*stride,i*stride,(i+1)*stride)
 parts[a.bufferView]=dest
 a.count=size
 delete a.min;delete a.max
}
const p=read(1),position=doc.accessors[1]
position.min=[Infinity,Infinity,Infinity];position.max=[-Infinity,-Infinity,-Infinity]
for(let i=0;i<p.length;i++){
 position.min[i%3]=Math.min(position.min[i%3],p[i])
 position.max[i%3]=Math.max(position.max[i%3],p[i])
}
// Orientation face à +Z et hauteur de 1,80 m dans le fichier léger.
const k=1.8/(position.max[1]-position.min[1])
Object.assign(doc.nodes[0],{rotation:[0,-Math.SQRT1_2,0,Math.SQRT1_2],scale:[k,k,k],translation:[0,-position.min[1]*k,0]})
let offset=0
const blocks=[]
const pad=n=>(4-n%4)%4
parts.forEach((b,i)=>{
 Object.assign(doc.bufferViews[i],{byteOffset:offset,byteLength:b.length})
 blocks.push(b,Buffer.alloc(pad(b.length)))
 offset+=b.length+pad(b.length)
})
doc.buffers[0].byteLength=offset
let json=Buffer.from(JSON.stringify(doc))
json=Buffer.concat([json,Buffer.alloc(pad(json.length),32)])
const header=Buffer.alloc(20),bin=Buffer.alloc(8)
header.write('glTF');header.writeUInt32LE(2,4);header.writeUInt32LE(28+json.length+offset,8)
header.writeUInt32LE(json.length,12);header.write('JSON',16)
bin.writeUInt32LE(offset);bin.write('BIN',4)
writeFileSync(new URL('../Heros-Tripo-Leger.glb',import.meta.url),Buffer.concat([header,json,bin,...blocks]))
console.log(indices.length/3,'→',tri.length/3,'triangles,',size,'sommets, erreur',error)
