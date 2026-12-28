import subprocess,numpy as np,wave,json
SR=48000
def L(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-map","0:a:0","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16).astype(float)/32768
F=L("public/clips/fuji-ryokan.mp4");W=L("ryokan-word.m4a"  # Phil phone recording, Dec 28 10:35)
s=lambda t:int(t*SR)
i0,i1=s(5.0),s(5.4)
print(' '.join(f"{5.0+k*.01:.2f}:{20*np.log10(np.sqrt((F[i0+k*480:i0+(k+1)*480]**2).mean())):.0f}" for k in range(40)))
w=W[s(.99):s(1.68)].copy()
# spectral match, gentle, in broad bands
def lt(x):
  n=2048;fr=np.array([x[i:i+n]*np.hanning(n) for i in range(0,len(x)-n,n//2)]);p=(np.abs(np.fft.rfft(fr))**2).mean(1)
  e=(np.abs(np.fft.rfft(fr[p>np.percentile(p,40)]))**2).mean(0);return e
f=np.fft.rfftfreq(2048,1/SR);ref=lt(np.concatenate([F[s(3.96):s(5.8)],F[s(6.9):s(8.8)],F[s(21.6):s(23.1)]]));src=lt(w)
c=np.geomspace(100,12000,14);g=[]
for k in c:
  m=(f>k/1.35)&(f<k*1.35);g.append(10*np.log10(ref[m].mean()/src[m].mean()))
g=np.array(g);g-=np.average(g[2:9]);g=np.clip(g,-7,7);print('eq',dict(zip(c.round(),g.round(1))))
X=np.fft.rfft(w);ff=np.fft.rfftfreq(len(w),1/SR);w=np.fft.irfft(X*10**(np.interp(np.log(ff+1),np.log(c),g)/20),len(w))
# light compression: lift the soft "kan"
env=np.sqrt(np.convolve(w**2,np.ones(1440)/1440,'same'))+1e-6;pk=env.max();w*=np.clip((env/pk)**-.35,1,1.75)
sp=F[s(4.1):s(5.5)];rm=lambda x:np.sqrt(np.sort(x**2)[len(x)//2:].mean())
w*=rm(sp)/rm(w)*1.0
q=F[s(20.80):s(21.06)];q=q-q.mean()
# loop room tone with overlaps
N=len(w)+s(.12);bed=np.zeros(N+len(q));h=s(.06);p=0;fd=np.sqrt(np.linspace(0,1,h));u=q.copy();u[:h]*=fd;u[-h:]*=fd[::-1]
while p<N: 
  bed[p:p+len(u)]+=u[:len(bed)-p];p+=len(u)-h
seg=bed[:N].copy();x=s(.008);w[:x]*=np.linspace(0,1,x);w[-s(.03):]*=np.linspace(1,0,s(.03));seg[:len(w)]+=w
import sys
J=float(sys.argv[1]);h=s(.012);a=F[s(3.5):s(J)].copy();r=np.linspace(0,1,h)
o=np.concatenate([a[:-h],a[-h:]*(1-r)+seg[:h]*r,seg[h:]])
print('end',3.5*0+len(o)/SR, 'peak',abs(o).max())
wv=wave.open('/tmp/w.wav','wb');wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(SR);wv.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes());wv.close()
