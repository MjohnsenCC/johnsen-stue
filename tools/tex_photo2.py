import numpy as np, cv2, sys, time, pickle
import os; from paths import WORK; os.makedirs(WORK+'tex',exist_ok=True); os.chdir(WORK)   # reads and writes in the work folder
from rect import *
t0=time.time(); job=sys.argv[1]; rng=np.random.default_rng(3)
S2L=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
L2S=lambda l:np.where(l<.0031308,l*12.92,1.055*np.clip(l,1e-9,None)**(1/2.4)-.055)
def save(n,lin): cv2.imwrite('tex/%s.png'%n,(np.clip(L2S(np.clip(lin,0,1)),0,1)*255+.5).astype(np.uint8))
def sharp(b,a,s): return np.clip(b+a*(b-cv2.GaussianBlur(b,(0,0),s)),0,255)
def warp(c,q,w,h): return np.clip(cv2.warpPerspective(IM[c],cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h),flags=cv2.INTER_LANCZOS4),0,255)
def flatten(lin,sig,target):
    lo=cv2.GaussianBlur(lin,(0,0),sig,borderType=cv2.BORDER_REFLECT); return lin/np.maximum(lo,1e-4)*np.array(target)[::-1]
def quilt(src,T,B,O,tol=1.12,ch=3):
    st=B-O; n=int(np.ceil(T/st)); ps=[int(round(q*T/n)) for q in range(n)]; O=B-int(np.ceil(T/n)); G=np.zeros((T,T,ch),np.float32); F=np.zeros((T,T),np.float32)
    def cut(e):
        c=e.copy()
        for y in range(1,c.shape[0]): p=np.pad(c[y-1],1,constant_values=1e9); c[y]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
        m=np.zeros(e.shape,np.float32); x=int(c[-1].argmin())
        for y in range(c.shape[0]-1,-1,-1):
            if y<c.shape[0]-1: lo=max(0,x-1); x=lo+int(c[y,lo:x+2].argmin())
            m[y,x:]=1
        return m
    for j in range(n):
        for i in range(n):
            Y,X=np.arange(ps[j],ps[j]+B)%T,np.arange(ps[i],ps[i]+B)%T; t=G[np.ix_(Y,X)]; f=F[np.ix_(Y,X)]
            if f.max()==0: s=src[0]; y,x=rng.integers(0,s.shape[0]-B+1),rng.integers(0,s.shape[1]-B+1); pt=s[y:y+B,x:x+B]
            else:
                cs=[(cv2.matchTemplate(s,t,cv2.TM_SQDIFF,mask=np.repeat(f[...,None],ch,-1)).reshape(s.shape[0]-B+1,s.shape[1]-B+1)/f.sum(),k) for k,s in enumerate(src)]
                mn=min(np.nanmin(c) for c,_ in cs); cand=[(k,y,x) for c,k in cs for y,x in zip(*np.where(c<=max(mn,1e-7)*tol))]; k,y,x=cand[rng.integers(len(cand))]; pt=src[k][y:y+B,x:x+B]
            e=((pt-t)**2).sum(-1); m=np.ones((B,B),np.float32)
            if f[B//2,:O].min()>0: m[:,:O]=np.minimum(m[:,:O],cut(e[:,:O]))
            if f[:O,B//2].min()>0: m[:O]=np.minimum(m[:O],cut(e[:O].T).T)
            if f[B//2,-O:].min()>0: m[:,-O:]=np.minimum(m[:,-O:],1-cut(e[:,-O:]))
            if f[-O:,B//2].min()>0: m[-O:]=np.minimum(m[-O:],1-cut(e[-O:].T).T)
            m=np.where(f>0,cv2.GaussianBlur(m,(0,0),1.5),1)[...,None]; G[np.ix_(Y,X)]=t*(1-m)+pt*m; F[np.ix_(Y,X)]=1
    return G
if job=='painting':
    b=sharp(warp('w',[[309,324],[528,329],[532,528],[318,523]],896,784),.7,2.5); l=S2L(b/255); H,W=l.shape[:2]; yy,xx=np.mgrid[:H,:W]
    bd=((xx<60)|(xx>W-50)|(yy<50)|(yy>H-30))&(l.min(-1)>.1); A=np.stack([np.ones_like(xx),xx/W,yy/H,(xx/W)**2,(yy/H)**2,xx*yy/W/H],-1).astype(np.float64); out=[]
    for c,t in zip(range(3),(.58,.66,.70)): k=np.linalg.lstsq(A[bd],np.log(l[...,c][bd]),rcond=None)[0]; out.append(l[...,c]/np.exp(A@k)*t)
    save('painting',np.clip(np.stack(out,-1),0,.86))
if job=='ships':
    L=pickle.load(open('ships.pkl','rb')); q=[([[910,435],[974.5,411],[975.5,494],[912,516]],1.18),([[1014.5,468],[1091,441],[1096,533],[1019.5,555]],1.13),([[889.5,598],[964.5,578],[966.5,664],[890.5,680]],1.24)]
    R=[]
    for i in L[:4]: R.append(i)
    for a,r in q: R.append(warp('n',a,330,int(330/r)))
    at=np.full((768,1024,3),200,np.uint8); pos=[(0,0,336,240),(0,250,250,330),(336+8,0,336,250),(688,0,336,240),(260,260,250,212),(520,260,240,212),(770,260,250,202)]; meta=[]
    for i,(x,y,w,h) in zip(R,pos):
        b=sharp(cv2.resize(i,(w,h),interpolation=cv2.INTER_LANCZOS4),1.1,1.7); l=S2L(b/255); g=l.mean(-1); 
        lo=cv2.GaussianBlur(cv2.dilate(l.astype(np.float32),np.ones((15,15))),(0,0),38,borderType=cv2.BORDER_REFLECT); r=l/np.maximum(lo,1e-3); r=np.clip((r-.18)/.82,0,1)
        warm=(l[...,2].mean()/l[...,0].mean()); tint=np.array([.44,.58,.70]) if warm>2.6 else np.array([.60,.68,.72]); at[y:y+h,x:x+w]=(L2S(np.clip(r**1.25*tint,0,1))*255).astype(np.uint8); meta.append((x,y,w,h))
    cv2.imwrite('tex/ships.png',at); print(meta)
if job=='tap':
    K=3.2; src=[]
    for c,(x0,y0,x1,y1) in (('nw',(228,1003,440,1125)),('nw',(1085,1112,1200,1235)),('w',(1196,828,1395,966))):
        a=IM[c][y0:y1,x0:x1]; k=K if c!='nw' or x0<900 else K*.82; q=sharp(cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4),1.1,2.2); l=S2L(q/255); l=flatten(l,190,(.245,.175,.135)); src.append(l.astype(np.float32))
    print([s.shape for s in src]); G=quilt(src,768,236,64,1.25); T=768; yy,xx=np.mgrid[:T,:T]
    wv=(np.sin(xx*np.pi/1.5)*.5+np.sin(yy*np.pi/2)*.5)*.05+rng.standard_normal((T,T))*.05; m=G.mean(-1,keepdims=True); G=np.clip(m+(G-m)*1.12,0,1); save('tapestry',G*(1+wv[...,None])*1.25)
if job=='cush':
    b=sharp(warp('w',[[894,844],[1007,848],[950,997],[833,979]],640,640),.9,3); l=S2L(b/255); save('cushblue',l*1.8)
if job=='carpet':
    p=1400; a=ortho('s',[1.345,1.52,0],[-1,0,0],[0,1,0],.165,.40,p); g=S2L(a/255).mean(-1); g=g/cv2.GaussianBlur(g,(0,0),40,borderType=cv2.BORDER_REFLECT); g=np.log(np.clip(g,.05,20)); g=cv2.GaussianBlur(g,(0,0),1.2); s=g.astype(np.float32)[...,None]
    s2=np.concatenate([s,s],0); src=[s,s[::-1,::-1].copy()]; G=quilt(src,768,150,46,1.3,1)[...,0]; G=G/G.std(); n=rng.standard_normal((768,768)); 
    fx=np.fft.fftfreq(768)[None];fy=np.fft.fftfreq(768)[:,None]; n=np.fft.ifft2(np.fft.fft2(n)*np.exp(-2*np.pi**2*((fx*1.0)**2+(fy*1.0)**2))).real; n/=n.std(); H=G+.45*n
    cv2.imwrite('tex/h_carpet.png',np.clip(118+H*38,0,255).astype(np.uint8))
print(job,round(time.time()-t0,1))
