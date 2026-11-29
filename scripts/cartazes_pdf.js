// Gera os cartazes A4 (um por região) em PDF, um arquivo por estado.
// Uso: node scripts/cartazes_pdf.js [UF ...]   (sem UF = os 27)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const D=path.join(__dirname,'..','diagramacao'), OUT=path.join(__dirname,'..','cartazes');
fs.mkdirSync(OUT,{recursive:true});
let html=fs.readFileSync(D+'/cartaz_modelo.html','utf8');
const sprite=fs.readFileSync(D+'/ilustracoes_sprite.svg.html','utf8');
const ufs=fs.readFileSync(D+'/almanaque_brasil.html','utf8').match(/^const UFS=.*$/m)[0];
const fontes=fs.readFileSync(D+'/fontes/fontes_local.css','utf8');
html=html.replace('<!--SPRITE-->',sprite).replace('/*UFS*/',ufs).replace(/<link rel="stylesheet"[^>]*>/,'<style>'+fontes+'</style>');
fs.writeFileSync(D+'/cartaz_regiao.html',html);
const lista=process.argv.slice(2).length?process.argv.slice(2):Object.keys(JSON.parse(fs.readFileSync(D+'/calendario_fogo_BR.json')));
(async()=>{const b=await chromium.launch();const p=await b.newPage();p.on('pageerror',e=>console.log('ERRO',e.message));
await p.route('http://x/**',r=>{const f=decodeURIComponent(new URL(r.request().url()).pathname.slice(1));
  const t=f.endsWith('.json')?'application/json':f.endsWith('.woff2')?'font/woff2':'text/html; charset=utf-8';
  try{r.fulfill({body:fs.readFileSync(D+'/'+f),contentType:t})}catch(e){r.fulfill({status:404,body:''})}});
for(const uf of lista){
  await p.goto('about:blank');await p.goto('http://x/cartaz_regiao.html#'+uf);await p.waitForSelector('body[data-pronto]',{state:'attached',timeout:60000});
  // confere se algum cartaz passou da altura da folha
  const est=await p.evaluate(()=>[...document.querySelectorAll('.folha')].filter(f=>f.scrollHeight>f.clientHeight+1).map(f=>f.querySelector('h1').textContent));
  if(est.length) console.log('ESTOURO',uf,est);
  const fx=await p.evaluate(()=>document.fonts.check('800 20px "Bricolage Grotesque"')&&document.fonts.check('500 12px "IBM Plex Mono"'));if(!fx)console.log('FONTES?',uf);
  await p.pdf({path:`${OUT}/almanaque_fogo_cartazes_${uf}.pdf`,format:'A4',printBackground:true,preferCSSPageSize:true});
  console.log(uf,await p.locator('.folha').count());
}
await b.close();})();
