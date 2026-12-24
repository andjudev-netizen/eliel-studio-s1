import obstacles from './obstacles.json' with {type:'json'}
export function libre(x,y,r=.34){
 if(x < -18.85||x>18.85||y< -10.4||y>58.8)return false
 return !obstacles.some(([l,t,d,b])=>Math.hypot(Math.max(l-x,0,x-d),Math.max(t-y,0,y-b))<r)
}
export function avance(p,dx,dy){
 const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.085))
 for(let i=0;i<n;i++){
   if(libre(p.x+dx/n,p.y))p.x+=dx/n
   if(libre(p.x,p.y+dy/n))p.y+=dy/n
 }
}
export const route=[[5.65,-7.6],[1,-7.6],[0,-6.4],[0,6.6],[0,11.8],[0,20.6],[1,23.2],[5.4,27.1],[8.5,28.35],[12.4,28.35]]
export function hauteur(y){return 1.6+.09+Math.max(0,Math.min(1,(Math.abs(y)-5.67)/.55))*.12}
