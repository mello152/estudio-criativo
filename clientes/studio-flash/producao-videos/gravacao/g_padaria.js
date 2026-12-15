const {start}=require('./rec');const {outs,waitNew,next,upload,save,selOpt}=require('./common');
(async()=>{const R=await start('padaria');const p=R.p;
await R.go('https://studioflash.oliveirasys.tech/');await R.rec();await R.wait(1000);
R.mark('aba');await R.tap('#tab-btn-promo');await R.wait(800);
R.mark('passo1');await R.select('#promo-niche','Padaria & Confeitaria');
await R.select('#promo-modo',await p.$eval('#promo-modo',s=>[...s.options].find(o=>o.text.startsWith('Destaque')).text));
await R.type('#promo-product','Bolo de baunilha com recheio de chocolate');
await R.type('#promo-benefits','De 14,90 por 10,90. Só hoje, no café da manhã.',30);
await upload(R,['fotos_real/bolo.jpg'],'promo-photos');await R.wait(1200);await p.screenshot({path:'dbg_p1.png',fullPage:true});
R.mark('passo2');await next(R);await R.wait(800);await p.screenshot({path:'dbg_p2.png',fullPage:true});
await selOpt(R,'#promo-layout','De/Por');await R.wait(800);
R.mark('passo3');await next(R);await p.screenshot({path:'dbg_p3.png',fullPage:true});
R.mark('passo4');await next(R);await p.screenshot({path:'dbg_p4.png',fullPage:true});
for(const lbl of ['Status','Post','Quadrado','Banner']){const cb=p.locator(`label:visible:has-text("${lbl}") input[type=checkbox]`).first();if(await cb.count()&&!(await cb.isChecked())){await R.tap(cb,{pause:300});}}
const before=await outs(p);R.mark('gerar');const tg=Date.now();await R.tap(p.locator('button:visible',{hasText:'Gerar Promoção'}).first());
const n=await waitNew(p,before);console.log('gen secs',(Date.now()-tg)/1000);R.mark('pronto');save('padaria',n);
const img=p.locator('[src*="/outputs/"]:visible').first();await R.show(img);await R.wait(3000);
await p.mouse.wheel(0,600);await R.wait(2500);await p.mouse.wheel(0,600);await R.wait(2500);R.mark('fim');
await p.screenshot({path:'dbg_p5.png',fullPage:true});await R.stop();})().catch(e=>{console.error(e.message);process.exit(1)});
