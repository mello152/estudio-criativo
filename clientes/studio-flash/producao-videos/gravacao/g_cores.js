const {start}=require('./rec');
(async()=>{const R=await start('cores');const p=R.p;
await R.go('https://studioflash.oliveirasys.tech/');await R.rec();await R.wait(1000);
R.mark('empresas');await R.tap(p.locator('button:visible',{hasText:'Gerenciar empresas'}).first());await R.wait(1200);
await R.tap(p.locator('button:visible',{hasText:'Editar'}).first());await R.wait(1200);
for(const s of ['#emp-nome','#emp-whats','#emp-endereco']){await R.show(s);await R.wait(900);}
R.mark('logo');await R.show(p.locator('button:visible',{hasText:'Escolher logo'}).first());await R.wait(1500);
await R.show('#emp-cores-on');await R.wait(1200);await R.show('#emp-estilo');await R.wait(1200);
R.mark('salvar');await R.tap('#emp-salvar');await R.wait(2000);
await p.evaluate(()=>{const m=document.querySelector('#modal-empresas-fechar');if(m&&m.offsetParent)m.click();});await R.wait(800);
R.mark('historico');await R.show('#historico-box');await R.wait(2500);
const g=p.locator('#historico-grid > *');const n=await g.count();console.log('hist items',n);
for(let i=0;i<Math.min(n,6);i++){await R.show(g.nth(i));await R.wait(700);}
R.mark('baixar');const dl=p.locator('#historico-grid a:visible, #historico-grid button:visible',{hasText:/Baixar|Download/}).first();if(await dl.count()){await R.show(dl);await dl.evaluate(e=>e.classList.add('__hl'));await R.wait(1200);await dl.evaluate(e=>e.classList.remove('__hl'));}
R.mark('igual');await R.tap(p.locator('#historico-grid button:visible',{hasText:'Fazer outro igual'}).first());await R.wait(3500);
R.mark('fim');await p.screenshot({path:'dbg_cores.png',fullPage:false});await R.stop();})().catch(e=>{console.error(e.message);process.exit(1)});
