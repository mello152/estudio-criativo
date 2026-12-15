const {start}=require('./rec');const {outs,waitNew,next,upload,save,selOpt,dump}=require('./common');
(async()=>{const R=await start('carousel');const p=R.p;
await R.go('https://studioflash.oliveirasys.tech/');await R.rec();await R.wait(1000);
R.mark('aba');await R.tap('#tab-btn-carousel');await R.wait(800);
R.mark('passo1');await R.select('#carousel-niche','Supermercado & Varejo');
await R.type('#carousel-theme','4 ofertas da semana do Mercado Bom Preço');
await R.type('#carousel-details','Café Torrado 500g de 24,90 por 18,90; Arroz Tipo 1 5kg 24,90; Sabão em Pó 1kg de 12,49 por 9,99; Leite Integral 1L 4,79 (limite 6 por cliente). WhatsApp (11) 98888-7777.',18);
await upload(R,['fotos_real/cafe.jpg','fotos_real/arroz.jpg','fotos_real/sabao.jpg','fotos_real/leite.jpg'],'carousel-photos');await R.wait(1500);
R.mark('passo2');await next(R);await dump(p,'c2');await p.screenshot({path:'dbg_c2.png',fullPage:true});
const m=p.locator('button:visible',{hasText:/^\s*Nota\s*$|Caderno/}).first();if(await m.count())await R.tap(m);
R.mark('passo3');await next(R);await dump(p,'c3');
R.mark('passo4');await next(R);await dump(p,'c4');await p.screenshot({path:'dbg_c4.png',fullPage:true});
for(const s of await p.$$eval('select',ss=>ss.filter(s=>s.offsetParent).map(s=>'#'+s.id))){const t=await p.$eval(s,x=>[...x.options].map(o=>o.text).join('|'));if(/4:5/.test(t))await selOpt(R,s,'4:5');else if(/slides/i.test(t))await selOpt(R,s,'^\\s*6');}
const before=await outs(p);R.mark('gerar');const tg=Date.now();await R.tap(p.locator('button:visible',{hasText:'Gerar Carrossel'}).first());
const n=await waitNew(p,before);console.log('gen secs',(Date.now()-tg)/1000);R.mark('pronto');save('carousel',n);
await R.show(p.locator('[src*="/outputs/"]:visible').first());await R.wait(2500);
for(let i=0;i<5;i++){const nx=p.locator('button:visible[aria-label*="róx"],button:visible:has-text("›"),button:visible:has-text("→")').first();if(await nx.count()){await R.tap(nx,{hl:false,pause:100});await R.wait(1300);}}
await p.mouse.wheel(0,500);await R.wait(2500);R.mark('fim');await p.screenshot({path:'dbg_c5.png',fullPage:true});await R.stop();})().catch(e=>{console.error(e.message);process.exit(1)});
