import numpy as np, cv2, time
import os; from paths import WORK; os.makedirs(WORK+'tex',exist_ok=True); os.chdir(WORK)   # reads and writes in the work folder
t0=time.time(); z=np.load('tile_in.npz'); fs,ms=z['fs'],z['ms']; P=645
# find clean window on S wall; find precise periods around it
g=fs.mean(-1); x0=int((2.62-1.555)*1200); print('x0',x0,'mask free', ms[340:1500,x0:x0+P+70].mean())
def best(a,b,r=26):
    a=cv2.GaussianBlur(a,(0,0),1.2); b=cv2.GaussianBlur(b,(0,0),1.2); res=cv2.matchTemplate(b,a[r:-r,r:-r],cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(res); return v,p[0]-r,p[1]-r
A=g[360:760,x0:x0+P]; r=[(best(A,g[360+q:760+q,x0:x0+P]),q) for q in range(740,830,20) if 760+q<=g.shape[0]]; print(r)
v=max(r); Q=v[1]+v[0][2]; sx=v[0][1]; print('Q',Q,'shear',sx, Q/1200)
B=best(g[400:1300,x0:x0+110],g[400:1300,x0+P:x0+P+110],20); print('px',B); P2=P+B[1]
M=70; y0=g.shape[0]-Q-M-6; f=fs
X,Y=np.meshgrid(np.arange(P2+M,dtype=np.float32),np.arange(Q+M,dtype=np.float32))
src=cv2.remap(f,x0+X+sx*Y/Q,y0+Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
s=lambda n:(lambda t:t*t*(3-2*t))(np.linspace(0,1,n,dtype=np.float32))
T=src[:Q].copy(); 
# align strip in y with flow
def ali(ref,mov):
    q=lambda a:np.clip((a.mean(-1))*90+140,0,255).astype(np.uint8); fl=cv2.calcOpticalFlowFarneback(q(ref),q(mov),None,.5,3,31,4,7,1.5,0); fl=cv2.GaussianBlur(fl,(0,0),12)
    yy,xx=np.mgrid[:ref.shape[0],:ref.shape[1]].astype(np.float32); return cv2.remap(mov,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
top,bot=src[:M],ali(src[:M],src[Q:Q+M]); w=s(M)[:,None,None]; T[:M]=top*w+bot*(1-w)
L,R=T[:,:M],ali(T[:,:M],T[:,P2:P2+M]); w=s(M)[None,:,None]; U=T[:,:P2].copy(); U[:,:M]=L*w+R*(1-w)
# level residual illumination: remove very low-frequency per tile along the boards (keep board means)
lo=cv2.GaussianBlur(np.tile(U,(3,3,1))[::8,::8],(0,0),30); U=U-cv2.resize(lo,(P2*3,Q*3))[Q:2*Q,P2:2*P2]*0.7
np.save('wall_tile_log.npy',U.astype(np.float32)); W,H=1024,int(round(1024*Q/P2)); print('tile m',P2/1200*1.0,Q/1200,'->',W,H)
big=cv2.resize(np.tile(U,(3,3,1)),(W*3,H*3),interpolation=cv2.INTER_LANCZOS4)
sh=big+0.85*(big-cv2.GaussianBlur(big,(0,0),2.6))+0.35*(big-cv2.GaussianBlur(big,(0,0),7)); sh=sh[H:2*H,W:2*W]
# grain detail: tileable noise stretched along the boards
rng=np.random.default_rng(4)
def tn(sx,sy):
    n=rng.standard_normal((H,W)).astype(np.float32); fx=np.fft.fftfreq(W)[None];fy=np.fft.fftfreq(H)[:,None]; n=np.fft.ifft2(np.fft.fft2(n)*np.exp(-2*np.pi**2*((fx*sx)**2+(fy*sy)**2))).real; return n/n.std()
det=.5*tn(.7,22)+.35*tn(1.6,60)+.35*tn(.6,.9); lum=sh.mean(-1); amp=.022+.05*np.clip(-lum,0,1)
sh=sh+(det*amp)[...,None]
alb=np.array([.455,.515,.56])  # BGR linear mean albedo (warm off-white mix)
lin=np.exp(sh*1.55)*alb; lin=np.clip(lin,.02,.80); srgb=np.where(lin<.0031308,lin*12.92,1.055*lin**(1/2.4)-.055)
out=(np.clip(srgb,0,1)*255).astype(np.uint8); cv2.imwrite('tex/wall.png',out); cv2.imwrite('z5.jpg',np.tile(out,(2,2,1))[::1,::1][:1600]); print('t',round(time.time()-t0,1))
