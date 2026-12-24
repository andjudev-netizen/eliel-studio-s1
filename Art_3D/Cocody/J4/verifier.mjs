import assert from 'node:assert/strict'
import {libre, avance, route} from './marche.mjs'
const p={x:route[0][0], y:route[0][1]}
let distance=0
for (const [x,y] of route.slice(1)){
    const dx=x-p.x,dy=y-p.y
    const len=Math.hypot(dx,dy),n=Math.ceil(len/.05)
    distance+=len
    for(let j=0;j<n;j++){
        avance(p,dx/n,dy/n)
        assert(libre(p.x,p.y,.44), 'Marge insuffisante '+JSON.stringify(p))
    }
    assert(Math.hypot(x-p.x,y-p.y)<.001)
}
for(const k of [-1,1]){
    for(let y=8;y<=22;y+=.05)assert(libre(k,y))
    assert(!libre(k*1.84,11))
    assert(!libre(k*7,10))
}
assert(!libre(0,34.4))
avance(p,5,0)
assert(p.x<13.94 && p.x>13.4)
console.log('Parcours libre sur '+distance.toFixed(1)+' m. Grilles, mur, massif et vitrine bloquants.')
