"""Tileable height map of brushed fleece, 16 cm wide: short fibres lying every way, small pills, a hint of loft. The folds are geometry."""
import numpy as np, cv2, json, os
from paths import WORK,GAME
S=512; T=WORK+'tex/'; O=GAME; rng=np.random.default_rng(12); fx=np.fft.fftfreq(S)[None]*S; fy=np.fft.fftfreq(S)[:,None]*S; fr=np.hypot(fx,fy)
def noise(f0,bw=.45,an=None):
    n=np.fft.fft2(rng.standard_normal((S,S))); f=fr
    if an is not None: c,s=np.cos(an[0]),np.sin(an[0]); u=fx*c+fy*s; v=-fx*s+fy*c; f=np.hypot(u*an[1],v)
    w=np.exp(-.5*(np.log(np.maximum(f,1e-6)/f0)/bw)**2); w[0,0]=0; o=np.fft.ifft2(n*w).real; return o/o.std()
fib=sum(np.maximum(0,noise(95,.35,(a,3.2)))*(noise(9,.5)>-.2+.3*i) for i,a in enumerate((.3,1.2,2.1,2.9))); fib/=fib.std(); pill=np.clip(noise(42,.35),0,3)**1.4; pill/=pill.std(); h=fib*.55+pill*.50+noise(10,.5)*.45+noise(4,.5)*.35
np.save(T+'h_fleece.npy',(h*50).astype(np.float32)); tu=.16; mm=.85; a,b=np.percentile(h,[1,99]); hm=(h-a)/(b-a)*mm*1e-3; d=tu/S; sx=(np.roll(hm,-1,1)-np.roll(hm,1,1))/(2*d); sy=(np.roll(hm,1,0)-np.roll(hm,-1,0))/(2*d); m=float(np.percentile(np.abs(np.r_[sx.ravel(),sy.ravel()]),99.3)); st=np.vstack([sx/m*127+128,sy/m*127+128,np.clip((h-a)/(b-a),0,1)*255]); cv2.imwrite(O+'tex/n_fleece.webp',np.clip(st,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,74]); J=json.load(open(O+'data/tex.json')); J['nrm']['fleece']={'t':[tu,tu],'s':round(m,4)}; json.dump(J,open(O+'data/tex.json','w'),separators=(',',':')); print('fleece slope',round(m,3),os.path.getsize(O+'tex/n_fleece.webp')//1024,'KB')
