import numpy as np, json, cv2
from paths import WORK
P=WORK
L=json.load(open(P+'layout.json')); F=L['f']; CX,CY=756.,1008.
IM={c:cv2.imread(P+'ph/%s.png'%c).astype(np.float32) for c in ('w','nw','n','s','e')}
def cam(c):
    v=L['cams'][c]; y,p,r=v[3:]; f=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),-np.sin(p)]); ri=np.array([np.cos(y),-np.sin(y),0.]); up=np.cross(ri,f)
    co,s=np.cos(r),np.sin(r); return np.array(v[:3]),f,co*ri+s*up,-s*ri+co*up
def proj(c,X):
    C,f,r,u=cam(c); q=X-C; z=q@f; return np.stack([CX+F*(q@r)/z, CY-F*(q@u)/z],-1),z
def ortho(c,O,U,V,wm,hm,ppm):
    """sample plane: origin O (top-left), U dir (right), V dir (down) in metres"""
    W,H=int(round(wm*ppm)),int(round(hm*ppm)); a,b=np.meshgrid((np.arange(W)+.5)/ppm,(np.arange(H)+.5)/ppm)
    X=np.array(O,float)+a[...,None]*np.array(U,float)+b[...,None]*np.array(V,float); uv,z=proj(c,X)
    m=cv2.remap(IM[c],uv[...,0].astype(np.float32),uv[...,1].astype(np.float32),cv2.INTER_CUBIC,borderValue=(0,0,0)); return np.clip(m,0,255)
def quad(c,pts,w,h):
    M=cv2.getPerspectiveTransform(np.float32(pts),np.float32([[0,0],[w,0],[w,h],[0,h]])); return np.clip(cv2.warpPerspective(IM[c],M,(w,h),flags=cv2.INTER_CUBIC),0,255)
if __name__=='__main__':
    ppm=420
    sw=ortho('s',[2.75,0.0,2.45],[-1,0,0],[0,0,-1],2.75,1.5,ppm); cv2.imwrite(P+'o_s.png',sw)
    ww=ortho('w',[0.0,0.0,2.54],[0,1,0],[0,0,-1],2.6,1.6,ppm); cv2.imwrite(P+'o_w.png',ww)
    nw=ortho('n',[2.5,4.485,2.5],[1,0,0],[0,0,-1],2.0,1.6,ppm); cv2.imwrite(P+'o_n.png',nw)
    for n,i in (('s',sw),('w',ww),('n',nw)): cv2.imwrite(P+'o_%s.jpg'%n,i,[1,90])
