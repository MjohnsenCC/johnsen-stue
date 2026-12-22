import numpy as np, cv2, sys, time
import os; from paths import WORK; os.makedirs(WORK+'tex',exist_ok=True); os.chdir(WORK)   # reads and writes in the work folder
from rect import *
t0=time.time(); job=sys.argv[1]
S2L=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
L2S=lambda l:np.where(l<.0031308,l*12.92,1.055*np.clip(l,1e-9,None)**(1/2.4)-.055)
def save(n,lin,scale=1): cv2.imwrite('tex/%s.png'%n,(np.clip(L2S(np.clip(lin,0,1)),0,1)*255+.5).astype(np.uint8))
def up(i,w,h,a=.8,s=1.6):
    b=cv2.resize(i,(w,h),interpolation=cv2.INTER_LANCZOS4); return np.clip(b+a*(b-cv2.GaussianBlur(b,(0,0),s)),0,255)
def flatten(lin,sig,target):
    lo=cv2.GaussianBlur(lin,(0,0),sig,borderType=cv2.BORDER_REFLECT); return lin/np.maximum(lo,1e-4)*np.array(target)[::-1]
if job=='wall':
    a=cv2.imread('tex/wall.png').astype(np.float32)/255; l=S2L(a); W=l.shape[1]; g=np.ones(W,np.float32)*1.0
    for x0,x1,v in ((-160,26,.44),(26,165,.88),(165,323,.93),(323,525,1.04),(525,680,.70),(680,872,1.04),(872,1060,.44)): g[max(0,x0):min(W,x1)]=v
    g=np.convolve(np.pad(g,6,'wrap'),np.ones(5)/5,'same')[6:-6]; m=l.mean((0,1)); d=(g<.6)[None,:,None]
    l=np.where(d,.26*(l/.26)**1.35,l)*g[None,:,None]; l=l*np.where(g<.6,1,1)[None,:,None]; save('wall',l*1.04)
if job=='dogs':
    i=ortho('s',[2.15-.026,0,2.225-.026],[-1,0,0],[0,0,-1],.546-.052,.755-.052,900); l=S2L(up(i,620,884,1.0,1.5)/255); save('dogs',np.clip(l*1.05,0,1))
if job=='painting':
    M=cv2.getPerspectiveTransform(np.float32([[307,320],[540,322],[543,533],[316,526]]),np.float32([[0,0],[896,0],[896,768],[0,768]])); b=cv2.warpPerspective(IM['w'],M,(896,768),flags=cv2.INTER_LANCZOS4)
    b=np.clip(b+.7*(b-cv2.GaussianBlur(b,(0,0),2.5)),0,255); l=S2L(b/255); 
    # lighting: divide by a smooth fit of the paper-coloured border
    H,W=l.shape[:2]; yy,xx=np.mgrid[:H,:W]; bd=((xx<70)|(xx>W-70)|(yy<60)|(yy>H-45))&(l.min(-1)>.12); A=np.stack([np.ones_like(xx),xx/W,yy/H,(xx/W)**2,(yy/H)**2,xx*yy/W/H],-1).astype(np.float64)
    out=[]; 
    for c,t in zip(range(3),(.60,.68,.72)):
        k=np.linalg.lstsq(A[bd],np.log(l[...,c][bd]),rcond=None)[0]; out.append(l[...,c]/np.exp(A@k)*t)
    save('painting',np.clip(np.stack(out,-1),0,.86))
if job=='ships':
    from itertools import count
    p=1500; e=.027
    N=lambda a0,a1,h0,h1:ortho('n',[a0,4.485,h1],[1,0,0],[0,0,-1],a1-a0,h1-h0,p)
    E=lambda n0,n1,h0,h1:ortho('n',[4.52,n1,h1],[0,-1,0],[0,0,-1],n1-n0,h1-h0,p)
    z=lambda x0,y0,x1,y1:N(2.5+x0/600,2.5+x1/600,2.52-y1/600,2.52-y0/600)
    L=[z(171,410,343,527),z(408,384,522,527),z(589,414,733,529),z(791,409,964,529),E(3.923+e,4.24-e,1.962+e,2.242-e),E(3.538+e,3.87-e,1.80+e,2.07-e),E(3.964+e,4.335-e,1.593+e,1.88-e)]
    cv2.imwrite('z6.jpg',np.hstack([cv2.copyMakeBorder(i.astype(np.uint8),0,480-i.shape[0],0,8,cv2.BORDER_CONSTANT) for i in L]))
    import pickle; pickle.dump(L,open('ships.pkl','wb'))
if job=='tap':
    rng=np.random.default_rng(3); a=IM['nw'][1003:1118,232:432]; b=IM['w'][830:962,1200:1392]; K=3.2; src=[]
    for q,t in ((a,1),(b,1)):
        q=up(q,int(q.shape[1]*K),int(q.shape[0]*K),1.1,2.2); l=S2L(q/255); l=flatten(l,95,(.235,.165,.115)); src.append(l.astype(np.float32))
    T=768; B=168; O=48; st=B-O; n=int(np.ceil(T/st)); st=T//n; O=B-st; cv=np.zeros((T+B,T+B,3),np.float32)
    def cost(s,t,m): 
        c=cv2.matchTemplate(s,t,cv2.TM_SQDIFF,mask=np.repeat(m[...,None],3,-1).astype(np.float32)); return c
    def cut(e):  # vertical min-cut
        c=e.copy()
        for y in range(1,c.shape[0]):
            p=np.pad(c[y-1],1,constant_values=1e9); c[y]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
        m=np.zeros(e.shape,np.float32); x=c[-1].argmin()
        for y in range(c.shape[0]-1,-1,-1):
            if y<c.shape[0]-1: lo=max(0,x-1); x=lo+c[y,lo:x+2].argmin()
            m[y,x:]=1
        return m
    G=np.zeros((T,T,3),np.float32); F=np.zeros((T,T),np.float32)
    for j in range(n):
        for i in range(n):
            Y,X=np.arange(j*st,j*st+B)%T,np.arange(i*st,i*st+B)%T; t=G[np.ix_(Y,X)]; f=F[np.ix_(Y,X)]
            if f.max()==0: s=src[0]; y,x=rng.integers(0,s.shape[0]-B),rng.integers(0,s.shape[1]-B); pt=s[y:y+B,x:x+B]
            else:
                cs=[]; 
                for k,s in enumerate(src):
                    c=cost(s,t,f); c=c/f.sum(); cs.append((c,k))
                mn=min(c.min() for c,_ in cs); cand=[(k,y,x) for c,k in cs for y,x in zip(*np.where(c<=max(mn,1e-7)*1.12))]; k,y,x=cand[rng.integers(len(cand))]; pt=src[k][y:y+B,x:x+B]
            e=((pt-t)**2).sum(-1); m=np.ones((B,B),np.float32)
            if f[:, :O].min()>0 and i>0 or f[B//2,:O].min()>0: m[:,:O]=np.minimum(m[:,:O],cut(e[:,:O]))
            if f[:O,B//2].min()>0: m[:O]=np.minimum(m[:O],cut(e[:O].T).T)
            if f[B//2,-O:].min()>0: m[:,-O:]=np.minimum(m[:,-O:],1-cut(e[:,-O:]))
            if f[-O:,B//2].min()>0: m[-O:]=np.minimum(m[-O:],1-cut(e[-O:].T).T)
            m=np.where(f>0,cv2.GaussianBlur(m,(0,0),1.5),1)[...,None]; G[np.ix_(Y,X)]=t*(1-m)+pt*m; F[np.ix_(Y,X)]=1
    # woven micro detail
    yy,xx=np.mgrid[:T,:T]; wv=(np.sin(xx*np.pi/1.5)*.5+np.sin(yy*np.pi/2)*.5)*.05+rng.standard_normal((T,T))*.05
    save('tapestry',G*(1+wv[...,None])*1.12); v=cv2.imread('tex/tapestry.png'); cv2.imwrite('z7.jpg',np.tile(v,(2,2,1)))
if job=='cush':
    M=cv2.getPerspectiveTransform(np.float32([[893,843],[1012,848],[956,999],[832,980]]),np.float32([[0,0],[512,0],[512,512],[0,512]])); b=cv2.warpPerspective(IM['w'],M,(512,512),flags=cv2.INTER_LANCZOS4); b=np.clip(b+1.0*(b-cv2.GaussianBlur(b,(0,0),2.6)),0,255); l=S2L(b/255); save('cushblue',l*1.7)
if job=='carpet':
    a=ortho('s',[1.36,1.5,0],[-1,0,0],[0,1,0],.62,.62,1000); b=ortho('n',[1.6,2.5,0],[1,0,0],[0,-1,0],1.2,.9,900); cv2.imwrite('z8.jpg',np.hstack([np.clip(a*2.2,0,255),cv2.resize(np.clip(b*3,0,255),(826,620))]))
print(job,round(time.time()-t0,1))
