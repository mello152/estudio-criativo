const {start}=require('./rec');const {outs,waitNew,save,selOpt,dump}=require('./common');
const PR=[['Café Torrado 500g','18,90','24,90','cafe'],['Arroz Tipo 1 5kg','24,90','','arroz'],['Sabão em Pó 1kg','9,99','12,49','sabao'],['Leite Integral 1L','4,79','','leite']];
(async()=>{const R=await start('placas');const p=R.p;
await R.go('https://studioflash.oliveirasys.tech/');await R.rec();await R.wait(1000);
R.mark('aba');await R.tap('#tab-btn-placas');await R.wait(800);
R.mark('modelo');await selOpt(R,'#placas-modelo','Selo Estourado');await selOpt(R,'#placas-niche','Supermercado');await selOpt(R,'#placas-grade','2×2');
R.mark('produtos');let first=true;
for(const [nome,val,ant,f] of PR){await R.type('#placas-nome',nome,first?40:12);await R.type('#placas-valor',val,30);if(ant)await R.type('#placas-antigo',ant,30);
 await R.type('#placas-validade','Válido até 21/12',first?30:8);
 if(f=='cafe'){await R.tap('#placas-promo-sim');await R.wait(500);const c=p.locator('input:visible[id*=condic], input:visible[placeholder*="Leve"]').first();if(await c.count())await R.type(c,'Leve 3 pague 2');}
 if(f=='leite'){await R.tap('#placas-promo-sim');const c=p.locator('input:visible[id*=condic], input:visible[placeholder*="Leve"]').first();if(await c.count())await R.type(c,'Limite 6 por cliente',15);}
 await p.locator('#placas-foto-file').setInputFiles('fotos_real/'+f+'.jpg');await R.wait(800);
 await R.tap('#btn-placas-add');await R.wait(1200);first=false;}
await dump(p,'pl');await p.screenshot({path:'dbg_pl1.png',fullPage:true});
R.mark('previa');await R.wait(2500);
const before=await outs(p);R.mark('gerar');const tg=Date.now();await R.tap('#btn-placas-gerar');
const n=await waitNew(p,before,180000).catch(()=>[]);console.log('gen secs',(Date.now()-tg)/1000,n.length);R.mark('pronto');save('placas',n);
await R.wait(3000);R.mark('salvar');await R.tap('#btn-placas-salvar-prefs');await R.wait(2000);R.mark('fim');await p.screenshot({path:'dbg_pl2.png',fullPage:true});await R.stop();})().catch(e=>{console.error(e.message);process.exit(1)});
