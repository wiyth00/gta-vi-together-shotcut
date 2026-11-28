"""Pull the trailer's own sound effects (pool splash, logo hit) out of its mix by subtracting the aligned studio song.
Usage: extract_sfx.py <out_dir> [t0 t1]  -> <out_dir>/sfx_logo.f32 (48 kHz stereo float32, trailer time t0..t1)
Song = trailer + 95.40 s in this part of the trailer. A per-channel Wiener filter fitted on the quiet tail (77.6-79.0 s,
logo settled, no effects) models the trailer's EQ/level on the song; residual = trailer - H*song."""
import numpy as np, subprocess, sys
from scipy.signal import csd, welch, stft, istft
O=sys.argv[1]; T0=float(sys.argv[2]) if len(sys.argv)>2 else 73.5; T1=float(sys.argv[3]) if len(sys.argv)>3 else 79.5; R=48000
def rd(p,extra=()):
    raw=subprocess.run(["ffmpeg","-loglevel","error",*extra,"-i",p,"-f","f32le","-ac","2","-ar","48000","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).astype(np.float64)
def ix(t): return int(round(t*R))
tr=rd("Media/Trailer_Source_Rockstar_4K.mp4",("-vn","-ss",str(T0-1),"-t",str(T1-T0+2))); so=rd("Media/Flower_In_A_Hurricane.flac",("-ss",str(T0-1+95.4-0.5),"-t",str(T1-T0+3)))
tr=tr[ix(1):]; so=so[ix(1+0.0):]
# fine alignment on the quiet tail
a=ix(77.6-T0); b=ix(79.0-T0); x=tr[a:b].mean(1); best=(-1,0)
for d in range(-480+ix(0.5),480+ix(0.5)+1,2):
    y=so[a+d:b+d].mean(1)
    c=np.dot(x,y)/np.sqrt(np.dot(x,x)*np.dot(y,y)); best=max(best,(c,d))
d=best[1]; print("alignment r",round(best[0],4),"lag samples",d-ix(0.5))
n=ix(T1-T0); y=tr[:n]; xs=so[d:d+n]; out=np.zeros_like(y)
for ch in range(2):
    _,Sxy=csd(xs[a:b,ch],y[a:b,ch],fs=R,nperseg=4096); _,Sxx=welch(xs[a:b,ch],fs=R,nperseg=4096); H=Sxy/(Sxx+1e-12)
    _,_,X=stft(xs[:,ch],fs=R,nperseg=4096); _,_,Y=stft(y[:,ch],fs=R,nperseg=4096)
    _,r=istft(Y-H[:,None]*X,fs=R,nperseg=4096); out[:,ch]=r[:n]
out.astype(np.float32).tofile(f"{O}/sfx_logo.f32")
rms=lambda z: 10*np.log10((z**2).mean()+1e-12)
print("trailer",round(rms(y),1),"dB -> residual",round(rms(out),1),"dB")
print("residual 0.1 s levels (dB), trailer time:"," ".join(f"{T0+t:.1f}:{rms(out[ix(t):ix(t+0.1)]):.0f}" for t in np.arange(0,T1-T0-0.1,0.2)))
