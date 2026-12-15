const {chromium}=require('playwright');const fs=require('fs');
const CSS=`#__tap{position:fixed;z-index:2147483647;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,225,74,.55);border:3px solid #0E1014;pointer-events:none;transform:scale(0);transition:transform .18s ease-out,opacity .35s}
.__hl{outline:5px solid #FFE14A!important;outline-offset:3px!important;box-shadow:0 0 0 9px rgba(14,16,20,.9)!important;transition:outline .2s}`;
async function start(name,opts={}){
 const vp=opts.desktop?{width:1440,height:900}:{width:390,height:844};
 const b=await chromium.launch();const c=await b.newContext({viewport:vp,deviceScaleFactor:opts.desktop?1.5:3,isMobile:!opts.desktop,hasTouch:!opts.desktop,storageState:__dirname+'/state.json',acceptDownloads:true});
 await c.addInitScript(css=>{addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent=css;document.head.appendChild(s);const t=document.createElement('div');t.id='__tap';document.body.appendChild(t);});},CSS);
 const p=await c.newPage();const dir=__dirname+'/rec/'+name;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 const cdp=await c.newCDPSession(p);let n=0;const idx=[];let on=true;
 cdp.on('Page.screencastFrame',async f=>{cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{});if(!on)return;const fn=`${dir}/${String(n++).padStart(5,'0')}.jpg`;fs.writeFileSync(fn,Buffer.from(f.data,'base64'));idx.push([fn,Date.now()/1000]);});
 const R={b,c,p,dir,marks:[],t0:0,
  async go(url){await p.goto(url,{waitUntil:'networkidle'});},
  async rec(){await cdp.send('Page.startScreencast',{format:'jpeg',quality:88,everyNthFrame:1});R.t0=Date.now()/1000;},
  mark(label){R.marks.push([label,Date.now()/1000-R.t0]);console.log('mark',label,(Date.now()/1000-R.t0).toFixed(1));},
  async wait(ms){await p.waitForTimeout(ms);},
  async show(sel){const l=typeof sel=='string'?p.locator(sel).first():sel;await l.scrollIntoViewIfNeeded();await l.evaluate(e=>e.scrollIntoView({behavior:'smooth',block:'center'}));await p.waitForTimeout(700);return l;},
  async tap(sel,{hl=true,pause=650}={}){const l=await R.show(sel);if(hl){await l.evaluate(e=>e.classList.add('__hl'));await p.waitForTimeout(pause);}
   const bx=await l.boundingBox();await p.evaluate(([x,y])=>{const t=document.getElementById('__tap');if(!t)return;t.style.left=x+'px';t.style.top=y+'px';t.style.opacity=1;t.style.transform='scale(1)';setTimeout(()=>{t.style.transform='scale(1.6)';t.style.opacity=0;},260);},[bx.x+bx.width/2,bx.y+bx.height/2]);
   await p.waitForTimeout(220);await l.click();await l.evaluate(e=>e.classList.remove('__hl')).catch(()=>{});await p.waitForTimeout(400);return l;},
  async type(sel,text,delay=38){const l=await R.show(sel);await l.evaluate(e=>e.classList.add('__hl'));await l.click();await l.fill('');await l.pressSequentially(text,{delay});await p.waitForTimeout(300);await l.evaluate(e=>e.classList.remove('__hl'));},
  async select(sel,label){const l=await R.show(sel);await l.evaluate(e=>e.classList.add('__hl'));await p.waitForTimeout(500);await l.selectOption({label});await p.waitForTimeout(500);await l.evaluate(e=>e.classList.remove('__hl'));},
  async files(trigger,files){const [fc]=await Promise.all([p.waitForEvent('filechooser'),R.tap(trigger)]);await fc.setFiles(files);await p.waitForTimeout(1200);},
  async stop(){on=false;await cdp.send('Page.stopScreencast').catch(()=>{});idx.push([null,Date.now()/1000]);
   let s='ffconcat version 1.0\n';for(let i=0;i<idx.length-1;i++){if(!idx[i][0])continue;s+=`file '${idx[i][0]}'\nduration ${Math.max(0.001,idx[i+1][1]-idx[i][1]).toFixed(3)}\n`;}
   s+=`file '${idx[idx.length-2][0]}'\n`;fs.writeFileSync(dir+'/list.txt',s);fs.writeFileSync(dir+'/marks.json',JSON.stringify(R.marks));
   await c.storageState({path:__dirname+'/state.json'});await b.close();}
 };return R;}
module.exports={start};
