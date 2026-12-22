import {build} from 'esbuild'
import {readFileSync,writeFileSync,copyFileSync} from 'node:fs'

const bundle=await build({
  entryPoints:['Jeu/studio.mjs'],loader:{'.glb':'binary','.png':'binary'},
  bundle:true,minify:true,write:false,format:'iife',legalComments:'inline'
})
const html=readFileSync('Jeu/studio.html','utf8')
writeFileSync('Personnage.html',html.replace('/* JEU */',()=>bundle.outputFiles[0].text.replaceAll('</script','<\\/script')))
copyFileSync('node_modules/three/LICENSE','Jeu/LICENCE-Three.txt')
