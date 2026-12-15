const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const [tlf,out]=process.argv.slice(2);const tl=JSON.parse(fs.readFileSync(tlf));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:tl.W,height:tl.H},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/template.html');await p.evaluate(t=>init(t),tl);await p.evaluate(()=>document.fonts.ready);
const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-r','30',out],{stdio:['pipe','inherit','inherit']});
const N=Math.round(tl.dur*30);
for(let i=0;i<N;i++){await p.evaluate(async t=>{seek(t);await Promise.all([...document.images].filter(im=>im.src).map(im=>im.decode().catch(()=>{})));},i/30);
 const buf=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
 if(i%300==0)process.stdout.write(`${i}/${N} `);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done');})();
