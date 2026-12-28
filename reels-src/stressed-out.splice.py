"""Phil's re-recorded line, matched to the lake take. Run from studio/: splice.py <phone recording> <start> <end> <semitones> <out.wav>
Levels the phrase out, shifts pitch toward the lake voice, matches the EQ, and lays lake room tone under it."""
import subprocess,sys,wave,numpy as np
SR=48000
def L(f,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-map","0:a:0","-af",af,"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True).stdout,np.int16).astype(float)/32768
s=lambda t:int(t*SR)
f,a,b,st,out=sys.argv[1],*map(float,sys.argv[2:5]),sys.argv[5]
CUT=float(sys.argv[6]) if len(sys.argv)>6 else 7   # most EQ cut in dB; deeper muffles the k in ryokan
F=L("public/clips/fuji-ryokan.mp4")
w=L(f,f"highpass=f=80,atrim={a}:{b},asetpts=PTS-STARTPTS,rubberband=pitch={2**(st/12)}:formant=preserved:pitchq=quality")
def frames(x):
  n=2048;return np.abs(np.fft.rfft(np.array([x[i:i+n]*np.hanning(n) for i in range(0,len(x)-n,n//2)])))**2
def lt(x):
  p=frames(x);e=p.sum(1);return p[e>np.percentile(e,40)].mean(0)
# level: slow gain toward an even speech level, so "ryokan" doesn't fade away
env=np.sqrt(np.convolve(w**2,np.hanning(s(.09))/np.hanning(s(.09)).sum(),'same'))+1e-7
tgt=np.percentile(env,85);g=np.clip((env/tgt)**-.65,.5,5);g[env<tgt*.03]=1
g=np.convolve(np.pad(g,s(.02),'edge'),np.ones(s(.04))/s(.04),'same')[s(.02):-s(.02)];w=w*g[:len(w)]
# EQ to the lake voice, two passes
c=np.geomspace(110,9000,18);ff=np.fft.rfftfreq(2048,1/SR);ref=lt(np.concatenate([F[s(3.96):s(5.8)],F[s(6.9):s(8.8)],F[s(21.6):s(23.1)]]))
tot=0;raw=w.copy()
for _ in range(2):
  src=lt(w);e=np.array([10*np.log10(ref[(ff>k/1.25)&(ff<k*1.25)].mean()/src[(ff>k/1.25)&(ff<k*1.25)].mean()) for k in c])
  e-=e[4:12].mean();e=np.clip(np.convolve(np.pad(e,1,'edge'),[.25,.5,.25],'valid'),-10,8);tot=tot+e
  X=np.fft.rfft(w);h=np.fft.rfftfreq(len(w),1/SR);w=np.fft.irfft(X*10**(np.interp(np.log(h+1),np.log(c),e)/20),len(w))
tot=np.clip(tot,-CUT,5);X=np.fft.rfft(raw);h=np.fft.rfftfreq(len(raw),1/SR);w=np.fft.irfft(X*10**(np.interp(np.log(h+1),np.log(c),tot)/20),len(raw))
print('eq',dict(zip(c.astype(int).tolist(),tot.round(1).tolist())))
rm=lambda x:np.sqrt(np.sort(x**2)[len(x)//2:].mean());w*=rm(F[s(4.1):s(8.8)])/rm(w)
N=len(w)+s(.1);q=F[s(20.80):s(21.06)];h=s(.06);u=q.copy();r=np.sqrt(np.linspace(0,1,h));u[:h]*=r;u[-h:]*=r[::-1];bed=np.zeros(N+2*len(q));p=0
while p<N+h: bed[p:p+len(u)]+=u;p+=len(u)-h
seg=bed[h:h+N].copy();k=s(.012);w[:k]*=np.linspace(0,1,k);w[-s(.04):]*=np.linspace(1,0,s(.04));seg[:len(w)]+=w
print('len',N/SR,'peak',abs(seg).max())
v=wave.open(out,'wb');v.setnchannels(1);v.setsampwidth(2);v.setframerate(SR);v.writeframes((np.clip(seg,-1,1)*32767).astype(np.int16).tobytes());v.close()
