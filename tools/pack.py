"""Collects modelled assets, computes normals + self occlusion and writes game/data/room.json (geometry deflated, base64)."""
import sys, glob, json, zlib, base64, subprocess, struct, time
from gk import *
WK=WORK; OUTD=os.path.join(os.path.dirname(__file__),'../game/data/')
SPECIAL={'crystal':1,'jar':2,'glass':2,'screen':3,'glassN':4,'glassW':5}   # drawn by their own shaders, so they come last
def corner_normals(parts):
    """area weighted, angle limited normals per triangle corner; parts sharing .grp are smoothed together"""
    G={}
    for i,p in enumerate(parts): G.setdefault(id(getattr(p,'grp',None)) if getattr(p,'grp',None) is not None else -i-1,[]).append(i)
    out=[None]*len(parts)
    for ids in G.values():
        V=[];Fs=[];ang=[];n0=0;own=[]
        for i in ids: p=parts[i]; g=p.f.copy(); g[g>=0]+=n0; V.append(p.v);Fs.append(g);ang.append(np.full(len(g),p.ang)); own.append(np.full(len(g),i)); n0+=len(p.v)
        V=np.vstack(V);F=np.vstack(Fs);ang=np.concatenate(ang);own=np.concatenate(own); _,w=np.unique(np.round(V/2e-5).astype(np.int64),axis=0,return_inverse=True); w=w.ravel()
        q=F[:,3]>=0; P=V[np.maximum(F,0)]; N=np.where(q[:,None],np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))/2; ar=np.linalg.norm(N,axis=1); U=N/np.maximum(ar,1e-20)[:,None]
        fi=np.repeat(np.arange(len(F)),4); ci=np.tile(np.arange(4),len(F)); ok=F.ravel()>=0; fi,ci=fi[ok],ci[ok]; vi=w[F.ravel()[ok]]
        # corner angle
        nc=np.where(q,4,3)[fi]; prv=P[fi,(ci-1)%nc]; nxt=P[fi,(ci+1)%nc]; me=P[fi,ci]; a,b=prv-me,nxt-me; ca=(a*b).sum(1)/np.maximum(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1),1e-20); wt=np.arccos(np.clip(ca,-1,1))*ar[fi]
        o=np.argsort(vi,kind='stable'); vs=vi[o]; st=np.r_[0,np.flatnonzero(np.diff(vs))+1]; cnt=np.diff(np.r_[st,len(vs)]); rep=np.repeat(cnt,cnt); s0=np.repeat(st,cnt); A_=np.repeat(np.arange(len(vs)),rep); off=np.arange(len(A_))-np.repeat(np.r_[0,np.cumsum(rep)[:-1]],rep); B_=np.repeat(s0,rep)+off
        ca_=o[A_]; cb=o[B_]; dt=(U[fi[ca_]]*U[fi[cb]]).sum(1); lim=np.cos(np.radians(np.minimum(ang[fi[ca_]],ang[fi[cb]]))); k=(dt>=lim-1e-6)|(ca_==cb); R=np.zeros((len(fi),3)); np.add.at(R,ca_[k],U[fi[cb[k]]]*wt[cb[k],None]); R/=np.maximum(np.linalg.norm(R,axis=1,keepdims=True),1e-20)
        full=np.zeros((len(F),4,3)); full[fi,ci]=R
        for i in ids: out[i]=full[own==i]
    return out
def build(asset):
    parts=[p for p in asset.parts if len(p.f)]; N=corner_normals(parts); mats=[]; [mats.append(p.mat) for p in parts if p.mat not in mats]; mats.sort(key=lambda m:SPECIAL.get(m,0)); vs=[];tri=[];pr=[];nv=0;ni=0
    for m in mats:
        pos,nr,uv,co,pm=[],[],[],[],[]
        for p,n in zip(parts,N):
            if p.mat!=m: continue
            q=p.f[:,3]>=0; T=np.vstack([np.c_[np.flatnonzero(q),np.zeros(q.sum(),int),np.ones(q.sum(),int),np.full(q.sum(),2)],np.c_[np.flatnonzero(q),np.zeros(q.sum(),int),np.full(q.sum(),2),np.full(q.sum(),3)],np.c_[np.flatnonzero(~q),np.zeros((~q).sum(),int),np.ones((~q).sum(),int),np.full((~q).sum(),2)]]); T=T[np.argsort(T[:,0],kind='stable')]; f=T[:,0]
            for j in(1,2,3): pass
            c=T[:,1:]; vi=p.f[f[:,None],c]; P=p.v[vi]; ok=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-12; f,c,vi=f[ok],c[ok],vi[ok]
            pos.append(p.v[vi].reshape(-1,3));nr.append(n[f[:,None],c].reshape(-1,3));uv.append(p.uv[f[:,None],c].reshape(-1,2));co.append(p.c[vi].reshape(-1,4));pm.append(p.pm[vi].reshape(-1,4))
        pos,nr,uv,co,pm=[np.vstack(x) for x in(pos,nr,uv,co,pm)]; key=np.c_[np.round(pos*2e4),np.round(nr*60),np.round(uv*2e4),np.round(co*200),np.round(pm*200)].astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
        # keep first-use order for locality
        order=np.full(len(fi),-1); r=np.argsort(fi); order[r]=np.arange(len(r)); idx=order[inv]; sel=fi[r]; vs.append([x[sel] for x in(pos,nr,uv,co,pm)]); tri.append(idx+nv); pr.append([m,ni,len(idx)]); nv+=len(sel); ni+=len(idx)
    V=[np.vstack([v[k] for v in vs]) for k in range(5)]; return V,np.concatenate(tri),pr
def planes(a):   # delta + zigzag + byte planes over rows
    a=a.astype(np.int64); d=np.diff(a,axis=0,prepend=np.zeros((1,)+a.shape[1:],np.int64)); d=((d+32768)&65535)-32768; z=np.where(d>=0,2*d,-2*d-1)&65535; return (z&255).astype(np.uint8).T.tobytes()+(z>>8).astype(np.uint8).T.tobytes()
def main():
    t0=time.time(); L=[]
    for g in sorted(glob.glob(OUT+'*.pkl')): L+=pickle.load(open(g,'rb'))
    M={}
    for a in L:
        k=a.k.get('mesh') or a.name
        if k not in M: M[k]=(build(a),a)
    names=list(M); 
    with open(WK+'ao.in','wb') as f:
        f.write(struct.pack('i',len(names)))
        for k in names:
            (V,I,pr),a=M[k]; md=a.k.get('ao',.25); f.write(struct.pack('iiif',len(I)//3,len(V[0]),a.k.get('aor',96),md)); f.write(V[0][I].astype('f4').tobytes()+V[0].astype('f4').tobytes()+V[1].astype('f4').tobytes())
    subprocess.run([WK+'ao',WK+'ao.in',WK+'ao.out'],check=True); ao=np.fromfile(WK+'ao.out','f4'); q=0; blob=b''; J={'meshes':{},'assets':[]}
    for k in names:
        (V,I,pr),a=M[k]; n=len(V[0]); o=ao[q:q+n].copy(); q+=n
        for mm in pr:
            ii=I[mm[1]:mm[1]+mm[2]]
            if mm[0] in('print','ships','dogs','painting'): o[ii]=.94
            elif mm[0]=='velvet': o[ii]=np.minimum(1,.50+.55*ao[q-n:q][ii])
        pos,nr,uv,co,pm=V; lo,hi=pos.min(0),pos.max(0); ex=np.maximum(hi-lo,1e-6); ul,uh=uv.min(0),uv.max(0); ue=np.maximum(uh-ul,1e-6)
        s=np.abs(nr).sum(1,keepdims=True); oc=nr/np.maximum(s,1e-9); w=np.where((oc[:,2:]<0),(1-np.abs(oc[:,[1,0]]))*np.where(oc[:,:2]>=0,1,-1),oc[:,:2]); c8=np.c_[np.sqrt(np.clip(co[:,:3],0,1)),np.clip(o*co[:,3],0,1)]; haspm=any(m[0] in('paint','glass','crystal','jar','leaf','flower') for m in pr); raw=[planes(np.round((pos-lo)/ex*65535)),planes(np.round(w*127)+128),planes(np.round((uv-ul)/ue*65535)),planes(np.round(c8*255))]
        if haspm: raw.append(planes(np.round(np.clip(pm,0,1)*255)))
        raw.append(planes((I[:,None]&65535)) + (planes((I[:,None]>>16)) if n>65535 else b'')); J['meshes'][k]={'o':len(blob),'n':n,'i':len(I),'lo':[round(float(x),6) for x in lo],'ex':[round(float(x),6) for x in ex],'ul':[round(float(x),6) for x in ul],'ue':[round(float(x),6) for x in ue],'pm':int(haspm),'p':pr}; blob+=b''.join(raw)
    for a in L:
        E,N_,h=a.pos; e={'n':a.name,'m':a.k.get('mesh') or a.name,'p':[round(E-2.26,4),round(h,4),round(2.2425-N_,4)],'y':a.yaw,'w':a.mass,'c':[[c[0]]+[round(float(x),4) for x in c[1:]] for c in a.col]}
        for k,v in a.k.items():
            if k not in('mesh','ao','aor'): e[k]=v
        J['assets'].append(e)
    z=zlib.compressobj(9,zlib.DEFLATED,-15); d=z.compress(blob)+z.flush(); J['size']=len(blob); os.makedirs(OUTD,exist_ok=True); open(OUTD+'room.json','w').write(json.dumps(J,separators=(',',':'))); open(OUTD+'room.txt','w').write(base64.b64encode(d).decode()); T=sum(v[0][1].size for v in M.values())//3; print('meshes',len(M),'assets',len(L),'unique tris',T,'verts',q,'raw',len(blob),'packed',len(d),'t',round(time.time()-t0,1))
if __name__=='__main__': main()
