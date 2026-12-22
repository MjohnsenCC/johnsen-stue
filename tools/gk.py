"""Small geometry kit: every function returns a Part (or a list of Parts) in metres, y up, +z towards the viewer."""
import numpy as np, pickle, os
from paths import WORK,GAME
pi=np.pi; sin,cos=np.sin,np.cos
A=lambda *a:np.array(a,float)
def lin(h):
    if isinstance(h,str): h=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    h=np.array(h,float); return np.where(h<=.04045,h/12.92,((h+.055)/1.055)**2.4)
def smooth(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
class Part:
    def __init__(s,v,f,uv=None,mat='paint',ang=42,c=None,pm=None):
        s.v=np.asarray(v,float).reshape(-1,3); s.f=np.asarray(f,int); 
        if s.f.ndim==2 and s.f.shape[1]==3: s.f=np.hstack([s.f,-np.ones((len(s.f),1),int)])
        s.uv=None if uv is None else np.asarray(uv,float); s.mat=mat; s.ang=ang; n=len(s.v)
        s.c=np.ones((n,4)) if c is None else np.asarray(c,float); s.pm=np.tile(A(.5,0,0,0),(n,1)) if pm is None else np.asarray(pm,float)
    def cp(s): return Part(s.v.copy(),s.f.copy(),None if s.uv is None else s.uv.copy(),s.mat,s.ang,s.c.copy(),s.pm.copy())
    def t(s,x=0,y=0,z=0): s.v=s.v+A(x,y,z); return s
    def s_(s,x=1,y=None,z=None):
        y=x if y is None else y; z=x if z is None else z; s.v=s.v*A(x,y,z)
        if x*y*z<0: s.flip()
        return s
    def flip(s):
        q=s.f[:,3]>=0; g=s.f.copy(); g[q]=s.f[q][:,::-1]; g[~q,0],g[~q,2]=s.f[~q,2],s.f[~q,0]
        if s.uv is not None: u=s.uv.copy(); u[q]=s.uv[q][:,::-1]; u[~q,0],u[~q,2]=s.uv[~q,2],s.uv[~q,0]; s.uv=u
        s.f=g; return s
    def R(s,M): s.v=s.v@np.asarray(M).T; return s
    def rx(s,d): return s.R(rot('x',d))
    def ry(s,d): return s.R(rot('y',d))
    def rz(s,d): return s.R(rot('z',d))
    def m(s,name): s.mat=name; return s
    def col(s,rgb,k=1): s.c[:,:3]=lin(rgb)*k; return s
    def tint(s,k): s.c[:,:3]*=k; return s
    def pbr(s,rough=.5,metal=0,emis=0,x=0): s.pm[:]=A(rough,metal,emis,x); return s
    def a(s,d): s.ang=d; return s
    def fn(s,g): s.v=np.asarray(g(s.v.copy())); return s
    def cfn(s,g): s.c[:,:3]=np.clip(g(s.v,s.c[:,:3].copy()),0,4); return s
    def uvbox(s,k=1.,rotz=0,off=(0,0)):   # cube projected uv in metres; grain (v) follows the longest box side unless told otherwise
        n=fnorm(s); a=np.abs(n).argmax(1); w=s.v[np.maximum(s.f,0)]; uv=np.zeros((len(s.f),4,2)); ax={0:(2,1),1:(0,2),2:(0,1)}
        for i in range(3): q=a==i; uv[q]=w[q][:,:,list(ax[i])]*[(1,1),(1,-1),(1,1)][i]
        if rotz: uv=uv[...,::-1].copy()
        s.uv=uv*k+A(*off); return s
    def grain(s,axis,off=None):            # wood: v runs along the given axis
        n=fnorm(s); a=np.abs(n).argmax(1); w=s.v[np.maximum(s.f,0)]; uv=np.zeros((len(s.f),4,2))
        for i in range(3):
            q=a==i; o=[k for k in range(3) if k!=i]
            if axis in o: v=axis; u=[k for k in o if k!=axis][0]
            else: u,v=o
            uv[q,:,0]=w[q][:,:,u]; uv[q,:,1]=w[q][:,:,v]
        o=A(*(off if off is not None else (hash((round(float(s.v.sum()),4),len(s.v)))%97/97.,hash((round(float(s.v[0,0]),4),7))%89/89.))); s.uv=uv+o; return s
    def rect(s,x0,y0,w,h,W=2048,H=1024,axis='z',flipu=False):   # map the xy (or xz / zy) bounds onto a rectangle of an atlas
        i,j={'z':(0,1),'y':(0,2),'x':(2,1)}[axis]; p=s.v[:,[i,j]]; lo,hi=p.min(0),p.max(0); q=(p-lo)/np.maximum(hi-lo,1e-9)
        if axis=='y': q[:,1]=1-q[:,1]
        if flipu: q[:,0]=1-q[:,0]
        u=(x0+q[:,0]*w)/W; v=1-(y0+(1-q[:,1])*h)/H; s.uv=np.stack([u,v],-1)[np.maximum(s.f,0)]; return s
def fnorm(s):
    w=s.v[np.maximum(s.f,0)]; q=s.f[:,3]>=0; n=np.where(q[:,None],np.cross(w[:,2]-w[:,0],w[:,3]-w[:,1]),np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0])); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-20)
def rot(ax,d):
    a=np.radians(d); c,s=np.cos(a),np.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def flat(L):
    o=[]
    for p in L: o+=flat(p) if isinstance(p,(list,tuple)) else [p]
    return o
def each(L,g): L=flat([L]); [g(p) for p in L]; return L
def merge(L):
    L=flat(L); v,f,uv,c,pm=[],[],[],[],[]; n=0
    for p in L:
        if p.uv is None: p.uvbox()
        g=p.f.copy(); g[g>=0]+=n; v.append(p.v);f.append(g);uv.append(p.uv);c.append(p.c);pm.append(p.pm); n+=len(p.v)
    return Part(np.vstack(v),np.vstack(f),np.concatenate(uv),L[0].mat,L[0].ang,np.vstack(c),np.vstack(pm))
def box(w,h,d,b=.003):   # chamfered box, centred
    if b<=0:
        s=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); f=[[1,5,7,3],[4,0,2,6],[5,4,6,7],[0,1,3,2],[3,7,6,2],[0,4,5,1]]; return Part(s*A(w,h,d)/2,f)
    C=[(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; H=A(w,h,d)/2; V=[]; ix={}
    for i,c in enumerate(C):
        for a in range(3): e=np.ones(3); e[a]=0; ix[i,a]=len(V); V.append(A(*c)*(H-b*e))
    V=np.array(V); F=[]
    for a in range(3):
        o=[k for k in range(3) if k!=a]
        for s in(-1,1):
            q=[]
            for p in((-1,-1),(1,-1),(1,1),(-1,1)): c=[0]*3; c[a]=s; c[o[0]]=p[0]; c[o[1]]=p[1]; q.append(ix[C.index(tuple(c)),a])
            F.append(q)
        for p in((-1,-1),(-1,1),(1,-1),(1,1)):
            c0=[0]*3;c1=[0]*3; c0[a],c1[a]=-1,1
            for k in(0,1): c0[o[k]]=c1[o[k]]=p[k]
            i,j=C.index(tuple(c0)),C.index(tuple(c1)); F.append([ix[i,o[0]],ix[j,o[0]],ix[j,o[1]],ix[i,o[1]]])
    F+= [[ix[i,0],ix[i,1],ix[i,2],-1] for i in range(8)]
    P=Part(V,F); n=fnorm(P); w_=P.v[np.maximum(P.f,0)]; ctr=np.where((P.f[:,3]>=0)[:,None],w_.mean(1),w_[:,:3].mean(1)); bad=(n*ctr).sum(1)<0; g=P.f.copy(); q=bad&(P.f[:,3]>=0); g[q]=P.f[q][:,::-1]; t=bad&(P.f[:,3]<0); g[t,0],g[t,2]=P.f[t,2],P.f[t,0]; P.f=g; return P
def rbox(w,h,d,r,n=3,sub=(1,1,1),faces='xXyYzZ'):
    """rounded box from six patches; returns dict face->Part whose uv is arc length in metres measured from the patch centre"""
    H=A(w,h,d)/2; r=min(r,H.min()*.999); out={}; T=np.radians(np.linspace(0,45,n+1)); gid=object()
    def ax(i,k):
        a=H[i]-r; fl=np.linspace(-a,a,k+1) if a>1e-6 else A(0.); o=a+r*np.tan(T[1:]); s=np.concatenate([-o[::-1],fl,o]); ar=np.concatenate([-(a+r*T[1:])[::-1],fl,a+r*T[1:]]); return s,ar
    for fc in faces:
        a={'x':0,'y':1,'z':2}[fc.lower()]; s=1 if fc.isupper() else -1; u,v={0:(2,1),1:(0,2),2:(0,1)}[a]; su,au=ax(u,sub[u]); sv,av=ax(v,sub[v]); U,V=np.meshgrid(su,sv); q=np.zeros(U.shape+(3,)); q[...,u]=U;q[...,v]=V;q[...,a]=s*H[a]
        inn=np.clip(q,-(H-r),H-r); dr=q-inn; dr/=np.maximum(np.linalg.norm(dr,axis=-1,keepdims=True),1e-12); p=inn+r*dr; ny,nx=U.shape; id=np.arange(nx*ny).reshape(ny,nx); f=np.stack([id[:-1,:-1],id[:-1,1:],id[1:,1:],id[1:,:-1]],-1).reshape(-1,4); AU,AV=np.meshgrid(au,av); uv=np.stack([AU,AV],-1).reshape(-1,2)
        P=Part(p.reshape(-1,3),f,uv[f],ang=60); nn=fnorm(P); 
        if (nn[len(nn)//2]*A(*[s if k==a else 0 for k in range(3)])).sum()<0: P.flip()
        P.grp=gid; P.arc=uv; P.ext=(au[-1],av[-1]); out[fc]=P
    return out
def grid(fn,nu,nv,cu=False,cv=False,uvs=(1,1),u=(0,1),v=(0,1)):
    a=np.linspace(u[0],u[1],nu+1); b=np.linspace(v[0],v[1],nv+1); U,V=np.meshgrid(a,b); p=np.asarray(fn(U,V)); 
    if p.ndim==3 and p.shape[-1]!=3: p=np.moveaxis(p,0,-1)
    idx=np.arange((nu+1)*(nv+1)).reshape(nv+1,nu+1); uv=np.stack([U*uvs[0],V*uvs[1]],-1).reshape(-1,2); f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4); UV=uv[f]
    g=idx.copy()
    if cu: g[:,-1]=g[:,0]
    if cv: g[-1]=g[0]
    f=g.reshape(-1)[f]; P=Part(p.reshape(-1,3),f,UV,ang=60); return P
def lathe(prof,n=24,ang=50,uvk=1.,a0=0,a1=360):   # prof: (r,y) bottom->top gives outward normals
    pr=np.array(prof,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]; full=abs(a1-a0)>=359.9; th=np.radians(np.linspace(a0,a1,n+1)); m=len(pr); rm=pr[:,0].max(); v=[];uv=[]
    for j in range(m):
        for t in th: v.append([pr[j,0]*np.sin(t),pr[j,1],pr[j,0]*np.cos(t)]); uv.append([t*rm*uvk,s[j]*uvk])
    v=np.array(v);uv=np.array(uv); id=np.arange(m*(n+1)).reshape(m,n+1); f=np.stack([id[:-1,:-1],id[:-1,1:],id[1:,1:],id[1:,:-1]],-1).reshape(-1,4); U=uv[f]; g=id.copy()
    if full: g[:,-1]=g[:,0]
    for j in range(m):
        if pr[j,0]<1e-7: g[j]=g[j,0]
    f=g.reshape(-1)[f]; return Part(v,f,U,ang=ang)
def _frames(P,closed):
    P=np.asarray(P,float); T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-12); a=A(0,1,0) if abs(T[0,1])<.9 else A(1,0,0); N=[np.cross(T[0],a)]; N[0]/=np.linalg.norm(N[0])
    for i in range(1,len(P)):
        ax=np.cross(T[i-1],T[i]); s=np.linalg.norm(ax); n=N[-1]
        if s>1e-9: ax/=s; th=np.arctan2(s,T[i-1]@T[i]); n=n*np.cos(th)+np.cross(ax,n)*np.sin(th)+ax*(ax@n)*(1-np.cos(th))
        n=n-T[i]*(n@T[i]); N.append(n/np.linalg.norm(n))
    N=np.array(N); return P,T,N,np.cross(T,N)
def tube(path,r,n=8,closed=False,cap=True,flat_=1.,ang=60):
    P,T,N,B=_frames(path,closed); m=len(P); r=np.broadcast_to(np.asarray(r,float),(m,)); th=np.linspace(0,2*pi,n+1); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    if closed:   # untwist
        n0=N[0]; ne=N[-1]; tw=np.arctan2((np.cross(ne,n0)@T[0]),ne@n0); w=np.linspace(0,1,m)[:,None]*tw; N,B=N*np.cos(w)+B*np.sin(w),B*np.cos(w)-N*np.sin(w); P=np.vstack([P,P[:1]]);N=np.vstack([N,N[:1]]);B=np.vstack([B,B[:1]]);r=np.r_[r,r[:1]]; L=np.r_[L,L[-1]+np.linalg.norm(P[-1]-P[-2])]; m+=1
    v=(P[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*N[:,None]+flat_*np.sin(th)[None,:,None]*B[:,None])).reshape(-1,3); uv=np.stack(np.meshgrid(th*r.mean(),L),-1).reshape(-1,2); id=np.arange(m*(n+1)).reshape(m,n+1); f=np.stack([id[:-1,:-1],id[:-1,1:],id[1:,1:],id[1:,:-1]],-1).reshape(-1,4); U=uv[f]; g=id.copy(); g[:,-1]=g[:,0]
    if closed: g[-1]=g[0]
    f=g.reshape(-1)[f]; Q=Part(v,f,U,ang=ang); o=[Q]
    if cap and not closed:
        for k,s in((0,-1),(m-1,1)):
            c=np.vstack([v[id[k,:-1]],P[k]+T[k]*r[k]*.35*s]); F=[[i,(i+1)%n,n] if s>0 else [(i+1)%n,i,n] for i in range(n)]; o.append(Part(c,F,ang=80).uvbox())
        w=merge(o); w.ang=ang; return w
    return Q
def ears(p):   # ear clipping, p ccw
    p=np.asarray(p,float); ix=list(range(len(p))); T=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); g=0
    while len(ix)>3 and g<4*len(p)**2:
        g+=1; best=None
        for k in range(len(ix)):
            i,j,l=ix[k-1],ix[k],ix[(k+1)%len(ix)]; a,b,c=p[i],p[j],p[l]; q=cr(a,b,c)
            if q<=1e-14: continue
            if any(cr(a,b,p[m])>=-1e-14 and cr(b,c,p[m])>=-1e-14 and cr(c,a,p[m])>=-1e-14 for m in ix if m not in(i,j,l)): continue
            e=min(np.linalg.norm(b-a),np.linalg.norm(c-b))/max(np.linalg.norm(c-a),1e-9); 
            if best is None or e<best[0]: best=(e,k,(i,j,l))
        if best is None: break
        T.append(best[2]); ix.pop(best[1])
    if len(ix)==3: T.append(tuple(ix))
    return T
def area2(p): p=np.asarray(p); q=np.roll(p,-1,0); return (p[:,0]*q[:,1]-q[:,0]*p[:,1]).sum()/2
def offset(p,d):
    p=np.asarray(p,float); a=p-np.roll(p,1,0); b=np.roll(p,-1,0)-p; a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-12); b/=np.maximum(np.linalg.norm(b,axis=1,keepdims=True),1e-12); n=np.stack([a[:,1]+b[:,1],-(a[:,0]+b[:,0])],-1); l=np.linalg.norm(n,axis=1,keepdims=True); n/=np.maximum(l,1e-9); k=1/np.maximum(l/2,.45); return p+n*d*k
def extrude(poly,d,b=.002,ang=40,seg=1):   # xy polygon, thickness d along z (centred), chamfer b
    p=np.asarray(poly,float); p=p if area2(p)>0 else p[::-1]; n=len(p); rings=[(offset(p,-b),d/2),(p,d/2-b),(p,-d/2+b),(offset(p,-b),-d/2)] if b>0 else [(p,d/2),(p,-d/2)]
    v=np.vstack([np.c_[q,np.full(n,z)] for q,z in rings]); F=[]
    for k in range(len(rings)-1):
        for i in range(n): j=(i+1)%n; F.append([k*n+j,k*n+i,(k+1)*n+i,(k+1)*n+j][::-1][::-1])
    E=ears(rings[0][0]); F+=[[a,b_,c,-1] for a,b_,c in E]; o=(len(rings)-1)*n; F+=[[o+c,o+b_,o+a,-1] for a,b_,c in E]; P=Part(v,F,ang=ang); 
    # orientation check on the side walls
    nn=fnorm(P)[0]; i=0; mid=(v[0]+v[1])/2; ed=v[1]-v[0]; outw=np.cross(ed,A(0,0,1)); 
    if (nn@outw)<0: P.f[:len(P.f)-2*len(E)]=P.f[:len(P.f)-2*len(E)][:,::-1]
    return P.uvbox()
def sweep(prof,path,normal,closed=False,ang=35):   # prof: closed loop of (a,b): a along side vector, b along `normal`; mitred at corners
    P=np.asarray(path,float); nrm=np.asarray(normal,float); m=len(P); pr=np.asarray(prof,float); k=len(pr); R=[]; L=0; Ls=[]
    for i in range(m):
        a=P[i]-P[i-1] if (i>0 or closed) else P[1]-P[0]; b=P[(i+1)%m]-P[i] if (i<m-1 or closed) else P[-1]-P[-2]; a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); sa,sb=np.cross(nrm,a),np.cross(nrm,b); s=sa+sb; s/=np.linalg.norm(s); s/=max(.2,s@sa); R.append(P[i]+pr[:,:1]*s+pr[:,1:2]*nrm); Ls.append(L); L+=np.linalg.norm(P[(i+1)%m]-P[i])
    if closed: R.append(R[0]); Ls.append(L); m+=1
    per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([pr,pr[:1]]),axis=0),axis=1))]; v=np.vstack(R); F=[];U=[]
    for i in range(m-1):
        for j in range(k): jj=(j+1)%k; F.append([i*k+j,i*k+jj,(i+1)*k+jj,(i+1)*k+j]); U.append([[per[j],Ls[i]],[per[j+1],Ls[i]],[per[j+1],Ls[i+1]],[per[j],Ls[i+1]]])
    Q=Part(v,F,U,ang=ang); 
    if area2(pr)*1<0: Q.flip()
    if not closed:
        E=ears(pr if area2(pr)>0 else pr[::-1]); r=np.arange(k) if area2(pr)>0 else np.arange(k)[::-1]
        T0=P[1]-P[0]; caps=[[r[a],r[b],r[c],-1] for a,b,c in E]; c2=[[r[a]+(m-1)*k,r[b]+(m-1)*k,r[c]+(m-1)*k,-1] for a,b,c in E]; n0=sum(np.cross(v[x[1]]-v[x[0]],v[x[2]]-v[x[0]]) for x in caps); fl=lambda L:[[x[2],x[1],x[0],-1] for x in L]; T1=P[-1]-P[-2]; n1=sum(np.cross(v[x[1]]-v[x[0]],v[x[2]]-v[x[0]]) for x in c2); caps=fl(caps) if n0@T0>0 else caps; c2=fl(c2) if n1@T1<0 else c2; Q.f=np.vstack([Q.f,caps,c2]); Q.uv=np.concatenate([Q.uv,np.zeros((2*len(E),4,2))])
    return Q
def bez(p,n=16):   # catmull-rom through points
    P=np.asarray(p,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=P[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-2][None]])
def sphere(r=1,n=16,m=10,sq=(1,1,1)): return lathe([(max(0,r*np.sin(t)) if 0<i<m else 0,-r*np.cos(t)) for i,t in enumerate(np.linspace(0,pi,m+1))],n,80).s_(*sq)
def cyl(r,h,n=20,b=.002,r2=None): r2=r if r2 is None else r2; return lathe([(0,0),(r-b,0),(r,b),(r2,h-b),(r2-b,h),(0,h)],n,40)
def pillow(w,h,t,n=14,pinch=.06,pw=.42):
    o=[]
    for s in(1,-1):
        def g(U,V):
            x,y=U*2-1,V*2-1; e=(np.clip(1-np.abs(x)**2.6,0,1)*np.clip(1-np.abs(y)**2.6,0,1))**pw; k=1-pinch*(1-np.abs(y)**2)*np.abs(x)**3; l=1-pinch*(1-np.abs(x)**2)*np.abs(y)**3; return np.stack([x*w/2*k,y*h/2*l,s*t/2*e],-1)
        a=(1-np.cos(np.linspace(0,pi,n+1)))/2; P=grid(g,n,n); U,V=np.meshgrid(a*.5+np.linspace(0,1,n+1)*.5,a*.5+np.linspace(0,1,n+1)*.5); P.v=g(U,V).reshape(-1,3); uv=np.stack([U if s>0 else 1-U,V],-1).reshape(-1,2); f=np.arange((n+1)**2).reshape(n+1,n+1); f=np.stack([f[:-1,:-1],f[:-1,1:],f[1:,1:],f[1:,:-1]],-1).reshape(-1,4); P.uv=uv[f]
        if s<0: P.flip()
        P.ang=75; o.append(P)
    return o
# ---------- implicit modelling for soft, organic things
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def sdf(fn,lo,hi,res,tris=None,smooth_it=2):
    """fn(X)->(distance, colour index array) ; returns welded Part with vertex colours chosen by fn's palette"""
    from skimage.measure import marching_cubes
    lo,hi=A(*lo),A(*hi); n=np.ceil((hi-lo)/res).astype(int)+1; g=np.stack(np.meshgrid(*[lo[i]+res*np.arange(n[i]) for i in range(3)],indexing='ij'),-1); d=fn(g)[0]; v,f,_,_=marching_cubes(d,0.0,spacing=(res,)*3); v=v+lo; f=f[:,::-1] 
    P=Part(v,f,ang=80); 
    nn=fnorm(P); c=v[f].mean(1); e=fn(c+nn*res*.5)[0]-fn(c-nn*res*.5)[0]
    if np.median(e)<0: P.flip()
    if tris and len(f)>tris: P=decimate(P,tris)
    P.ang=80; P.uvbox(); return P
def decimate(P,tris):
    import bpy
    me=bpy.data.meshes.new('d'); q=P.f[:,3]>=0; F=[list(x) if k else list(x[:3]) for x,k in zip(P.f,q)]; me.from_pydata(P.v.tolist(),[],F); ob=bpy.data.objects.new('d',me); bpy.context.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); nt=sum(len(x)-2 for x in F); m.ratio=min(1,tris/nt); m.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh(); v=np.array([x.co[:] for x in e.vertices]); f=np.array([list(x.vertices) for x in e.polygons]); bpy.data.objects.remove(ob); return Part(v,f,ang=80)
# ---------- assets
class Asset:
    def __init__(s,name,parts,col=None,mass=1.,pos=(0,0,0),yaw=0,**k):
        s.name=name; s.parts=flat(parts); s.col=col or []; s.mass=mass; s.pos=pos; s.yaw=yaw; s.k=k
        for p in s.parts:
            if p.uv is None: p.uvbox()
    def tris(s): return int(sum((p.f[:,3]>=0).sum()*2+(p.f[:,3]<0).sum() for p in s.parts))
B=lambda cx,cy,cz,w,h,d,rx=0,ry=0,rz=0:['b',cx,cy,cz,w/2,h/2,d/2,rx,ry,rz]
Cy=lambda cx,cy,cz,r,h,rx=0,rz=0:['c',cx,cy,cz,h/2,r,rx,0,rz]
Sp=lambda cx,cy,cz,r:['s',cx,cy,cz,r]
def Hu(pts,n=28):
    p=np.asarray(pts,float); 
    if len(p)>n:   # keep extreme points along a set of directions
        i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=pi*(1+5**.5)*i; D=np.stack([cos(th)*sin(ph),cos(ph),sin(th)*sin(ph)],-1); p=p[np.unique((p@D.T).argmax(0))]
    return ['h']+[round(float(x),4) for x in p.ravel()]
OUT=WORK+'assets/'
def save(group,L):
    os.makedirs(OUT,exist_ok=True); pickle.dump(L,open(OUT+group+'.pkl','wb')); print(group,len(L),'assets',sum(a.tris() for a in L),'tris',{a.name:a.tris() for a in L})
