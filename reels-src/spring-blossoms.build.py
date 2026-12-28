"""Voice-only Reel: Phil's Dec 28 11:33 recording over his April 2025 blossom photos and Nov 2026 clips.
Run from studio/: build.py <recording.m4a> <photo dir> > props.json"""
import sys,json,subprocess,wave,glob,numpy as np
from PIL import Image
rec,pd=sys.argv[1:3];SR=48000
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",rec,"-map","0:a:0","-af","highpass=f=75,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=1.5","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True).stdout,np.int16).astype(float)/32768
# (start, end) in the recording, captions [(text, start)]
L=[(2.90,4.52,None),(4.76,5.62,[("Get out of the city.",4.86)]),
 (5.88,8.66,[("Everyone's going to",5.92),("Tokyo and Kyoto",6.68),("for the cherry blossoms.",7.44)]),
 (8.95,9.86,[("Get on a train.",9.0)]),(9.98,11.50,[("Go stay a night",10.0),("somewhere smaller.",10.50)]),
 (11.72,13.32,[("You'll see the same",11.76),("cherry blossoms,",12.36)]),(13.38,14.16,[("way fewer people,",13.44)]),
 (14.18,14.40,None),(14.46,16.24,[("and you'll",14.48),("actually relax.",14.76)])]
L=[l for l in L if l[1]-l[0]>.3]
out=[];caps=[];at=[];n=0
for a,b,c in L:
  f=round((b-a)*30);s=x[int(a*SR):int(a*SR)+f*SR//30].copy();k=int(.006*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k)
  t=n/30;at.append((t,f/30));out.append(s)
  if c:
    for i,(w,st) in enumerate(c): caps.append({'text':w,'start':round(t+max(0,st-a),3),'end':round(t+(c[i+1][1]-a if i+1<len(c) else f/30),3),'box':True})
  n+=f
v=wave.open('public/clips/spring-voice.wav','wb');v.setnchannels(1);v.setsampwidth(2);v.setframerate(SR);v.writeframes((np.clip(np.concatenate(out+[np.zeros(SR//5)]),-1,1)*32767).astype(np.int16).tobytes());v.close()
def ph(key,name,cx):   # portrait window centred at cx (0..1) of a 3840x2160 photo
  im=Image.open(glob.glob(f'{pd}/*{key}*.jpg')[0]).convert('RGB');W,H=im.size;w=1300;l=int(min(max(cx*W-w/2,0),W-w));im.crop((l,0,l+w,H)).resize((1300,2160)).save(f'public/clips/{name}.jpg',quality=93)
ph('6725','sp-pink',.52);ph('6934','sp-city',.60);ph('058023' if False else '205802320','sp-room',.55);ph('6679','sp-deer',.57);ph('6757','sp-avenue',.52);ph('DJI_0985','sp-fuji',.45)
im=lambda s,i,z0,z1,p0=(0,0),p1=(0,0):{'type':'image','src':f'clips/{s}.jpg','at':at[i][0],'dur':at[i][1],'zoom':z0,'zoomTo':z1,'panFrom':list(p0),'panTo':list(p1)}
vid=lambda s,a,d,st:{'src':f'clips/{s}.mp4','at':a,'dur':d,'start':st,'volume':0}
c3=at[2];h=1.6
clips=[im('sp-pink',0,1.06,1.18),im('sp-city',1,1.08,1.12),vid('kyoto-c1',c3[0],h,.1),vid('kyoto-c2',c3[0]+h,round((c3[1]-h)*30)/30,2.55),
 vid('fuji-train',at[3][0],at[3][1],.25),im('sp-room',4,1.05,1.14),im('sp-deer',5,1.12,1.12,(40,0),(-40,0)),im('sp-avenue',6,1.05,1.12),im('sp-fuji',7,1.12,1.12,(-45,0),(45,0))]
caps.insert(0,{'text':'Planning a trip to Japan this spring?','start':0,'end':at[0][1],'style':'hook','red':['SPRING?']})
caps[-1]['end']=round(at[-1][0]+1.42,3)   # caption leaves with the word; the Fuji shot holds a beat
json.dump({'clips':clips,'captions':caps,'audio':[{'src':'clips/spring-voice.wav'}],'captionY':1100,'hookY':720,'endCard':{'text':'Send this to a friend going to Japan.','sub':'FOLLOW @PHIL_MCMAN FOR MORE','dur':2.2}},sys.stdout,indent=1)
