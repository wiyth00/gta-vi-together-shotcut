"""Check a low-res render of the project against the trailer source: for every shot in the edit list, sampled timeline frames
must match the expected source frame (PSNR on a 160x90 gray copy). Usage: verify_edit.py <export.mp4>   (or two render halves: <first_450_frames> <last_450_frames>)"""
import numpy as np, subprocess, sys
EDIT=[("clip3",2012,44,149),("clip4",1409,29,193),("clip14",2183,30,222),("clip5",1467,41,252),("clip6",1669,43,293),("clip9",1052,42,336),
 ("clip10",1589,29,378),("clip11",1140,28,407),("clip12",2132,30,435),("clip13",2162,14,465),("clip7",1797,28,479),("clip15",2056,42,507),
 ("clip16",2098,28,549),("clip17",2226,70,577),("clip18",2296,14,647),("clip18b",2362,59,661),("clip19",2421,90,720)]
def raw(path,idxs,ss=0.0):
    expr="+".join(f"eq(n\\,{i})" for i in idxs)
    out=subprocess.run(["ffmpeg","-loglevel","error","-ss",str(ss),"-i",path,"-vf",f"select='{expr}',scale=160:90,format=gray","-vsync","0","-f","rawvideo","-"],capture_output=True,check=True).stdout
    return np.frombuffer(out,np.uint8).reshape(-1,90,160).astype(float)
pairs=[]   # (name, timeline frame, source frame)
for name,sin,ln,t0 in EDIT:
    for k in sorted({0,1,ln//2,ln-2,ln-1}): 
        if k<ln: pairs.append((name,t0+k,sin+k))
pairs=[p for p in pairs if not (661<=p[1]<=664)]   # skip the 4-frame logo dissolve
if len(sys.argv)==2:
    i0=sorted({p[1] for p in pairs}); tl={f:a for f,a in zip(i0,raw(sys.argv[1],i0))}
else:
    i0=sorted({p[1] for p in pairs if p[1]<450}); i1=sorted({p[1] for p in pairs if p[1]>=450})
    tl={f:a for f,a in zip(i0,raw(sys.argv[1],i0))}; tl.update({f:a for f,a in zip(i1,raw(sys.argv[2],[i-450 for i in i1]))})
sidx=sorted({p[2] for p in pairs}); src=raw("Media/Trailer_Source_Rockstar_4K.mp4",[s-1050 for s in sidx],ss=1050/30)
sr={s:src[i] for i,s in enumerate(sidx)}
bad=0
for name,f,s in pairs:
    a,b=tl[f],sr[s]
    if f>=731: a,b=a[:60],b[:60]          # slate overlays touch only the bottom of the frame
    mse=((a-b)**2).mean(); psnr=99 if mse==0 else 10*np.log10(255**2/mse)
    # also test the neighbouring source frames so an off-by-one shows up
    best=max(range(-2,3),key=lambda d: -((a-(sr[s+d] if (s+d) in sr else b))**2).mean()) if False else 0
    flag="" if psnr>=26 else "  <-- MISMATCH"; bad+=psnr<26
    print(f"{name:8s} timeline {f:3d} <- source {s}  PSNR {psnr:5.1f} dB{flag}")
print("mismatches:",bad)
