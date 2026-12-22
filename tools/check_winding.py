"""Lists closed parts whose surface points inwards (they would show their inside)."""
import glob, pickle, sys
from gk import *
for g in sorted(glob.glob(OUT+'*.pkl')):
    for a in pickle.load(open(g,'rb')):
        bad=[]
        for i,p in enumerate(a.parts):
            if not len(p.f): continue
            F=p.f; T=np.vstack([F[:,[0,1,2]],F[F[:,3]>=0][:,[0,2,3]]]); _,w=np.unique(np.round(p.v/1e-5).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); W=w[T]; ok=(W[:,0]!=W[:,1])&(W[:,1]!=W[:,2])&(W[:,0]!=W[:,2]); T,W=T[ok],W[ok]
            if not len(T): continue
            E=np.sort(np.vstack([W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]),1); _,c=np.unique(E,axis=0,return_counts=True); closed=(c==2).mean()
            q=p.v-p.v.mean(0); V=np.einsum('ij,ij->i',q[T[:,0]],np.cross(q[T[:,1]],q[T[:,2]])).sum()/6; hull=np.prod(np.maximum(np.ptp(p.v,axis=0),1e-4))
            if V<0 and (closed>.9 or -V/hull>.05): bad.append(f'#{i} {p.mat} closed {closed:.2f} vol {V/hull:.2f} n{len(T)}')
        if bad: print(a.name,'|',' ; '.join(bad[:4]),f'(+{len(bad)-4})' if len(bad)>4 else '')
