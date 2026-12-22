const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {readFileSync}=require('node:fs')

function glb(nom){
  const data=readFileSync('Personnage/'+nom+'.glb')
  assert.equal(data.toString('ascii',0,4),'glTF')
  assert.equal(data.readUInt32LE(4),2)
  assert.equal(data.readUInt32LE(8),data.length)
  const model=JSON.parse(data.toString('utf8',20,20+data.readUInt32LE(12)))
  assert.ok(model.meshes.length)
  assert.ok(model.images?.every(im=>im.bufferView!=null || im.uri.startsWith('data:')))
  console.log(nom,model.skins?.[0]?.joints.length??0,'os',model.animations?.map(a=>a.name)??[])
  return model
}

async function run(){
  const local=glb('Heros')
  assert.equal(local.skins[0].joints.length,17)
  assert.deepEqual(local.animations.map(a=>a.name),['Repos','Marche'])
  const source=glb('Heros-Tripo'),leger=glb('Heros-Tripo-Leger')
  assert.ok(leger.accessors[0].count<source.accessors[0].count)
  assert.equal(leger.images.length,3)
  const browser=await chromium.launch({channel:'chrome',headless:true})
  try{
    const page=await browser.newPage({viewport:{width:1400,height:900},offline:true})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,150))})
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Requête en ligne')})
    await page.goto(pathToFileURL(process.cwd()+'/Personnage.html').href)
    await page.waitForSelector('#chargement[hidden]',{state:'attached',timeout:30000}).catch(e=>{throw Error(errors.join(' / ')||e.message)})
    const click=name=>page.getByRole('button',{name,exact:true}).click()
    for(const view of ['Face','Profil','Dos','Visage']){
      await click(view)
      await page.waitForTimeout(460)
      if(process.argv.includes('--captures') && (view==='Face'||view==='Visage'))await page.screenshot({path:'Personnage/'+view+'.jpg',quality:93})
    }
    await click('Visage ajusté')
    assert.equal(await page.locator('#portrait').getAttribute('aria-pressed'),'false')
    await click('Visage ajusté')
    await click('Tripo')
    assert.ok(await page.locator('#marche').isDisabled())
    await click('Animé')
    await click('Marcher')
    await click('Arrêter')
    await click('Comparer')
    await click('Face')
    await click('Rotation')
    await page.setViewportSize({width:390,height:844})
    await click('Rotation')
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390)
    assert.deepEqual(errors,[])
    console.log('Comparaison, vues et mouvements vérifiés hors ligne')
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
