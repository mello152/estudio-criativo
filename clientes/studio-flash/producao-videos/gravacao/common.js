const fs=require('fs');
async function outs(p){return await p.$$eval('[href*="/outputs/"],[src*="/outputs/"]',es=>es.map(e=>e.href||e.src));}
async function waitNew(p,before,timeout=240000){const t=Date.now();while(Date.now()-t<timeout){const o=await outs(p);const n=o.filter(x=>!before.includes(x));if(n.length){await p.waitForTimeout(2500);return (await outs(p)).filter(x=>!before.includes(x));}await p.waitForTimeout(1000);}throw new Error('timeout gen');}
async function next(R,txt='Próximo'){const l=R.p.locator('button:visible',{hasText:txt}).first();await R.tap(l);await R.wait(900);}
async function upload(R,files,id){const inp=R.p.locator('#'+id);const zone=inp.locator('xpath=..');let tgt=zone;if(!(await zone.isVisible().catch(()=>false)))tgt=R.p.locator('label[for="'+id+'"]:visible').first();
 if(await tgt.count()&&await tgt.isVisible().catch(()=>false)){const l=await R.show(tgt);await l.evaluate(e=>e.classList.add('__hl'));await R.wait(600);await l.evaluate(e=>e.classList.remove('__hl'));}
 await inp.setInputFiles(files);await R.wait(1500);}
function save(name,list){fs.writeFileSync('outs_'+name+'.json',JSON.stringify([...new Set(list)]));}
module.exports={outs,waitNew,next,upload,save};
async function selOpt(R,sel,re){const lbl=await R.p.$eval(sel,(s,r)=>{const o=[...s.options].find(o=>new RegExp(r,'i').test(o.text));return o?o.text:null},re);if(lbl)await R.select(sel,lbl);else console.log('no opt',sel,re);}
module.exports.selOpt=selOpt;
async function dump(p,tag){const els=await p.$$eval('button,input,select,textarea',es=>es.filter(e=>e.offsetParent&&!/^tab-btn|btn-conta/.test(e.id)).map(e=>[e.tagName,e.type||'',e.id||'',(e.tagName=='SELECT'?[...e.options].map(o=>o.text).join(' / '):(e.innerText||e.placeholder||e.value||'')).trim().replace(/\s+/g,' ').slice(0,90)].join('|')));require('fs').writeFileSync('dump_'+tag+'.txt',els.join('\n'));}
module.exports.dump=dump;
