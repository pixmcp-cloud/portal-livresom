"""Original procedural weather illustrations, not recordings or observations."""
from pathlib import Path
import subprocess, math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R=Path(__file__).resolve().parents[1]; out=R/'weather-clips';out.mkdir(exist_ok=True)
W,H=480,270; FPS=20; N=80
rng=np.random.default_rng(42)
Y,X=np.mgrid[0:H,0:W];Y=Y/H;X=X/W
def field(w,h):
 a=rng.integers(0,256,(h,w),dtype=np.uint8)
 im=Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC)
 return np.asarray(im,dtype=np.float32)/255
f1=field(9,5);f2=field(24,13)
# Seamless drift by using horizontal sinusoidal displacement rather than abrupt resets.
def mix(a,b,t):return a*(1-t[...,None])+np.array(b)*t[...,None]
def blob(cx,cy,rx,ry):return np.exp(-(((X-cx)/rx)**2+((Y-cy)/ry)**2)*2)
states={
'sun':((32,91,158),(121,191,223)), 'partly':((36,83,139),(111,160,190)),
'night':((9,18,48),(37,55,92)), 'partly-night':((14,24,53),(55,68,99)),
'cloud':((45,65,88),(105,124,144)), 'drizzle':((28,58,79),(82,109,127)),
'rain':((20,44,69),(62,92,119)), 'storm':((12,21,42),(57,67,90)),
'fog':((67,83,98),(156,171,178)), 'wind':((40,73,96),(98,144,162)),
'snow':((52,86,119),(137,168,189)), 'sleet':((35,62,89),(104,132,155))}
particles=rng.random((190,4));stars=rng.random((36,3))
for k,(top,bottom) in states.items():
 target=out/(k+'.mp4')
 p=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
 for i in range(N):
  t=i/N; phase=2*math.pi*t
  a=np.broadcast_to(np.array(top,dtype=float),(H,W,3)).copy();a=mix(a,bottom,Y*.85)
  if k in ('sun','partly'):
   a=mix(a,(255,206,118),np.clip(blob(.78,.31,.34,.44)*.78,0,1));a=mix(a,(255,239,180),np.clip(blob(.78,.31,.11,.19)*2,0,1))
  if k in ('night','partly-night'):
   a=mix(a,(135,163,216),blob(.78,.29,.22,.32)*.42);a=mix(a,(234,239,251),np.clip(blob(.78,.29,.085,.15)*2,0,1))
  if k not in ('sun','night'):
   q=np.roll(f1,int(36*math.sin(phase)),axis=1)*.75+np.roll(f2,int(20*math.cos(phase)),axis=1)*.25
   strength={'partly':.62,'partly-night':.44,'fog':.74,'storm':.66}.get(k,.6)
   mask=np.clip((q-.40)*2.7,0,1)*strength
   a=mix(a,(190,204,215) if k not in ('storm','partly-night') else (100,113,138),mask)
  if k=='fog':
   for j in range(3):
    layer=np.exp(-((Y-(.30+j*.25+.035*math.sin(phase+j)))/.13)**2)*(.26+.13*np.sin(9*X+phase+j))
    a=mix(a,(217,224,227),np.clip(layer,0,.6))
  if k=='storm':
   pulse=max(0,1-abs(t-.57)/.10)**2
   a=mix(a,(151,164,193),np.full((H,W),pulse*.27))
  im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
  if k in ('night','partly-night'):
   for sx,sy,sz in stars:
    x=int(sx*W);y=int(sy*H*.55);d.ellipse((x,y,x+1,y+1),fill=(215,235,255,int(80+100*abs(math.sin(phase+sz*8)))))
  if k in ('rain','drizzle','storm','sleet','snow'):
   count={'drizzle':65,'rain':125,'storm':180,'sleet':110,'snow':90}[k]
   for j,(px,py,pz,pw) in enumerate(particles[:count]):
    if k=='snow' or (k=='sleet' and j%2==0):
     x=int(((px+.018*math.sin(phase+pz*6))%1)*W);y=int(((py+t)%1)*H);rad=1+int(pz*2)
     d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=(234,245,255,int(70+125*pw)))
    else:
     speed=2 if k=='drizzle' else 4 if k=='rain' else 5
     x=int(((px-t*1)%1)*W);y=int(((py+t*speed)%1)*H);length=int((6 if k=='drizzle' else 15)+pz*12)
     d.line((x,y,x-5,y+length),fill=(170,222,255,int(65+pw*120)),width=1 if k=='drizzle' else 2)
  if k=='wind':
   for j,(px,py,pz,pw) in enumerate(particles[:22]):
    x=int(((px+t*2)%1)*W);y=int(py*H);d.line((x,y,x+35+int(pz*45),y-3),fill=(209,233,240,75),width=1)
  if k=='storm' and .54<t<.60:
   d.line([(374,30),(351,84),(369,82),(337,139)],fill=(245,237,194,170),width=3)
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0,k
 print(k,target.stat().st_size,flush=True)
print('Clips generated:',len(states),'bytes:',sum(p.stat().st_size for p in out.glob('*.mp4')),flush=True)
