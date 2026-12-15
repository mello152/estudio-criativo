TEMPO=1.08
import json,sys,os,subprocess,hashlib,re,wave,urllib.request,math,time,shutil
HERE=os.path.dirname(os.path.abspath(__file__));SF=os.path.dirname(HERE)
CACHE=HERE+'/cache';os.makedirs(CACHE,exist_ok=True)
def sh(c):subprocess.run(c,shell=True,check=True)
def dur(f):return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def tts(text,voice='Puck'):
    spoken=text.replace('*','')
    h=hashlib.md5((voice+spoken).encode()).hexdigest()[:12];out=f'{CACHE}/v_{h}.wav'
    if os.path.exists(out):return out
    for m in ['gemini/gemini-2.5-flash-preview-tts','gemini/gemini-3.1-flash-tts-preview']:
        for a in range(2):
            try:
                req=urllib.request.Request('https://9router.oliveirasys.tech/v1/audio/speech',data=json.dumps({'model':m,'voice':voice,'input':spoken}).encode(),headers={'Content-Type':'application/json'})
                b=urllib.request.urlopen(req,timeout=120).read()
                if b[:4]==b'RIFF':
                    open(out+'.raw.wav','wb').write(b)
                    sh(f'ffmpeg -loglevel error -y -i "{out}.raw.wav" -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={TEMPO}" -ar 48000 -ac 1 "{out}"');print('tts',m.split('/')[1][:20],round(dur(out),2),spoken[:50]);return out
            except Exception as e: print('tts err',m,str(e)[:120]);time.sleep(4)
    # fallback piper
    print('PIPER fallback:',spoken[:50])
    p=subprocess.run([sys.executable,'-m','piper','-m',SF+'/voz/pt_BR-faber-medium.onnx','-f',out+'.raw.wav','--length-scale','0.88'],input=spoken.encode(),capture_output=True)
    sh(f'ffmpeg -loglevel error -y -i "{out}.raw.wav" -ar 48000 -ac 1 "{out}"');return out
def frames(src,t0,t1,w=1080):
    h=hashlib.md5(f'{src}{t0}{t1}{w}'.encode()).hexdigest()[:12];d=f'{CACHE}/f_{h}'
    if not os.path.exists(d+'/done'):
        os.makedirs(d,exist_ok=True)
        if src.lower().endswith(('.jpg','.png','.jpeg')): sh(f'ffmpeg -loglevel error -y -i "{src}" -vf "scale={w}:-2" -q:v 3 "{d}/00001.jpg"')
        else: sh(f'ffmpeg -loglevel error -y -ss {t0} -i "{src}" -t {t1-t0} -vf "fps=30,scale={w}:-2" -q:v 3 "{d}/%05d.jpg"')
        open(d+'/done','w').write('1')
    n=len([f for f in os.listdir(d) if f.endswith('.jpg')])
    from PIL import Image;im=Image.open(f'{d}/00001.jpg');ar=im.size[1]/im.size[0]
    return {'dir':d,'n':n,'fps':30,'ar':ar,'t0':0}
def recmp4(name):
    out=f'{SF}/rec/{name}.mp4';lst=f'{SF}/rec/{name}/list.txt'
    if not os.path.exists(out) or os.path.getmtime(out)<os.path.getmtime(lst):
        sh(f'ffmpeg -loglevel error -y -f concat -safe 0 -i "{lst}" -vf "fps=30,scale=1080:-2,format=yuv420p" -c:v libx264 -crf 18 -preset veryfast "{out}"')
    return out
def mk(name,m):
    M=dict(json.load(open(f'{SF}/rec/{name}/marks.json')));return M[m]
def clipref(c,scdur):
    if 'rec' in c:
        c=dict(c);c['src']=recmp4(c['rec'])
        if 'm0' in c:c['from']=mk(c['rec'],c['m0'])+c.get('o0',0)
        if 'm1' in c:c['to']=mk(c['rec'],c['m1'])+c.get('o1',0)
        elif 'len' in c:c['to']=c['from']+c['len']
    src=c['src'] if c['src'].startswith('/') else SF+'/'+c['src'];t0=c.get('from',0);t1=c.get('to',t0+scdur)
    fr=frames(src,t0,t1,c.get('w',1080));span=t1-t0
    fr['speed']=c.get('speed', span/scdur if c.get('fit',True) else 1.0);return fr
def chunks(text,a,b,maxw=6):
    ws=text.split();n=max(1,math.ceil(len(ws)/maxw));per=math.ceil(len(ws)/n);parts=[' '.join(ws[i:i+per]) for i in range(0,len(ws),per)]
    # balance bold markers
    fixed=[];carry=False
    for p in parts:
        if carry:p='*'+p
        if p.count('*')%2: p=p+'*';carry=True
        else: carry=False
        fixed.append(p)
    L=[len(p) for p in fixed];tot=sum(L);out=[];t=a
    for p,l in zip(fixed,L):e=t+(b-a)*l/tot;out.append({'text':p,'a':t,'b':e});t=e
    return out
def build(spec_file,fmt):
    global TEMPO
    S=json.load(open(spec_file));RS=json.load(open(SF+'/resolve.json'))
    def rv(x):
        if isinstance(x,str) and x.startswith('OUT:'):return RS[x[4:]]
        return x
    for sc in S['scenes']:
        for key in ('items',):
            if isinstance(sc.get(key),str):sc[key]=json.loads(json.dumps(RS[sc[key]]))
        if 'clip' in sc and isinstance(sc['clip'].get('src'),str):sc['clip']['src']=rv(sc['clip']['src'])
        for it in sc.get('items',[]):
            if isinstance(it,dict) and 'img' in it:it['img']=rv(it['img'])
        for f in ('9x16','1x1','16x9','4x5'):
            if isinstance(sc.get(f,{}).get('items'),str):sc[f]['items']=RS[sc[f]['items']]
    W,H={'9x16':(1080,1920),'1x1':(1080,1080),'16x9':(1920,1080),'4x5':(1080,1350)}[fmt]
    TEMPO=S.get('tempo',1.08)
    voice=S.get('voz','Puck');t=0;scenes=[];caps=[];voices=[]
    for i,sc in enumerate(S['scenes']):
        sc=dict(sc);sc.update(sc.get(fmt,{}))
        vd=0
        if sc.get('say'):
            v=tts(sc['say'],voice);vd=dur(v);voices.append((v,t+sc.get('lead',.12)))
            if not sc.get('nocap'):caps+=chunks(sc.get('cap',sc['say']),t+sc.get('lead',.12),t+sc.get('lead',.12)+vd,S.get('capw',6))
        d=max(sc.get('dur',0),vd+sc.get('lead',.12)+sc.get('tail',.3))
        if sc.get('clipaudio'):
            c=sc['clip'];src=c['src'] if c['src'].startswith('/') else SF+'/'+c['src'];ca=f'{CACHE}/ca_{i}_{os.path.basename(src)}.wav'
            sh(f'ffmpeg -loglevel error -y -ss {c.get("from",0)} -i "{src}" -t {d} -vn -ar 48000 -ac 1 "{ca}"');voices.append((ca,t))
        sc['t0']=t;sc['dur']=d;sc['i']=i
        if 'clip' in sc: sc['clip']=clipref(sc['clip'],d)
        for it in sc.get('items',[]) if isinstance(sc.get('items'),list) else []:
            if isinstance(it,dict) and 'clip' in it: it['clip']=clipref(it['clip'],d)
            if isinstance(it,dict) and 'img' in it and not it['img'].startswith(('file:','/')): it['img']='file://'+SF+'/'+it['img']
            elif isinstance(it,dict) and 'img' in it and it['img'].startswith('/'): it['img']='file://'+it['img']
        scenes.append(sc);t+=d
    tl={'W':W,'H':H,'dur':t,'scenes':scenes,'caps':caps,'capY':S.get('capY',{'9x16':.665,'1x1':.80,'16x9':.82,'4x5':.78}[fmt]),'capSize':S.get('capSize',54 if fmt=='9x16' else 46)}
    name=S['name'].replace('{fmt}',fmt).replace('{dur}',f'{round(t)}s');od=SF+'/final';os.makedirs(od,exist_ok=True)
    tlf=f'{CACHE}/tl_{name}.json';json.dump(tl,open(tlf,'w'))
    silent=f'{CACHE}/{name}_v.mp4';sh(f'node {HERE}/render.js {tlf} {silent}')
    # music
    mus=f'{CACHE}/mus_{name}.wav';json.dump({'estilo':S.get('musica','house'),'seed':S.get('seed',3),'duracao':math.ceil(t)+1,'drop_s':S.get('drop',min(6,t/3)),'saida':mus},open(mus+'.json','w'))
    sh(f'python3 /home/user/estudio-criativo/squad/squad.py trilha --spec {mus}.json > /dev/null')
    # voice track
    inputs=''.join(f' -i "{v}"' for v,_ in voices);dl=''.join(f'[{k+1}:a]adelay={int(s*1000)}|{int(s*1000)}[d{k}];' for k,(v,s) in enumerate(voices))
    mix=''.join(f'[d{k}]' for k in range(len(voices)))
    vo=f'{CACHE}/vo_{name}.wav'
    sh(f'ffmpeg -loglevel error -y -f lavfi -t {t} -i anullsrc=r=48000:cl=mono{inputs} -filter_complex "{dl}[0:a]{mix}amix=inputs={len(voices)+1}:normalize=0,apad,atrim=0:{t}[o]" -map "[o]" "{vo}"')
    out=f'{od}/{name}.mp4'
    sh(f'ffmpeg -loglevel error -y -i "{silent}" -i "{mus}" -i "{vo}" -filter_complex "[1:a]atrim=0:{t},afade=t=out:st={t-1.2}:d=1.2,volume=0.55,aformat=channel_layouts=stereo[m];[2:a]aformat=channel_layouts=stereo,asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[md];[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "{out}"')
    print('OUT',out,round(t,1))
if __name__=='__main__':
    for f in sys.argv[2:]: build(sys.argv[1],f)
