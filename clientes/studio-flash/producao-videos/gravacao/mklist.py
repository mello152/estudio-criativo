import os,sys,glob,json
d=sys.argv[1];fs=sorted(glob.glob(os.path.abspath(d)+'/*.jpg'));ts=[os.path.getmtime(f) for f in fs]
s='ffconcat version 1.0\n'
for i,f in enumerate(fs[:-1]): s+=f"file '{f}'\nduration {max(0.001,ts[i+1]-ts[i]):.3f}\n"
s+=f"file '{fs[-1]}'\n";open(d+'/list.txt','w').write(s);print(len(fs),round(ts[-1]-ts[0],1))
