const fs=require('node:fs'),path=require('node:path')
const root=path.resolve(__dirname,'../..')
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8')
const html=read('page.html').replace('/*ENGINE*/',()=>read('engine.js')+'\n'+read('ui.js'))+'\n</script></html>\n'
fs.writeFileSync(path.join(root,'docs','自动化与政治选择.html'),html)
