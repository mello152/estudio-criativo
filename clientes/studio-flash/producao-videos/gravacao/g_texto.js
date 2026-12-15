const {start}=require('./rec');
(async()=>{const R=await start('texto');const p=R.p;
await R.go('https://studioflash.oliveirasys.tech/');await R.rec();await R.wait(1000);
await R.tap('#tab-btn-promo');await R.wait(800);await R.select('#promo-niche','Padaria & Confeitaria');
R.mark('vazio');await p.fill('#promo-product','');await R.tap('#assist-promo-product');await p.waitForFunction(()=>document.querySelector('#promo-product').value.length>5,null,{timeout:60000});await R.wait(2500);
R.mark('erro');await R.type('#promo-benefits','promoçao de pao frances so essa semana, ligue pro zap',45);await R.wait(800);
R.mark('corrigir');const old=await p.inputValue('#promo-benefits');await R.tap('#assist-promo-benefits');await p.waitForFunction(o=>document.querySelector('#promo-benefits').value!==o,old,{timeout:60000});await R.wait(3500);
console.log('fixed:',await p.inputValue('#promo-benefits'));R.mark('fim');await R.stop();})().catch(e=>{console.error(e.message);process.exit(1)});
