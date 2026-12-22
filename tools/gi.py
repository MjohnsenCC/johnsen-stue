"""Bakes the bounced light volume (game/data/gi.txt) from the empty room."""
from gk import *
import struct, subprocess, sys, json, base64, zlib, cv2
WK=WORK; Wd=lambda E,N,h:A(E-2.26,h,2.2425-N)
S=pickle.load(open(OUT+'shell.pkl','rb'))[0]
avg=lambda n:(lambda i:lin(0)*0+np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4).reshape(-1,3).mean(0)[::-1])(cv2.imread(WK+'tex/'+n+'.png' if os.path.exists(WK+'tex/'+n+'.png') else GAME+'tex/'+n+'.webp')[...,:3]/255.)
base={'wallpaper':avg('wall'),'carpet':A(.020,.018,.017),'wood':A(.5,.5,.5),'herring':A(.9,.9,.9),'curtain':A(1,1,1)}; T=[];C=[]
for p in S.parts:
    if p.mat in('violet','hall'): continue
    q=p.f[:,3]>=0; v=p.v; f=np.vstack([p.f[:,:3],p.f[q][:,[0,2,3]]]); T.append(v[f].reshape(-1,9)); c=p.c[f,:3].mean(1); C.append(np.clip(c*base.get(p.mat,A(1,1,1)),0,.9))
T=np.vstack(T);C=np.vstack(C)
# the south door stands ajar at the start; close it for the bake
d0,d1=Wd(3.32,-.03,0),Wd(4.12,-.03,2.03); T=np.vstack([T,[[*d0,d1[0],d0[1],d0[2],*d1],[*d0,*d1,d0[0],d1[1],d0[2]]]]);C=np.vstack([C,[[.8,.77,.7]]*2])
E=np.r_[np.linspace(.06,4.46,18),np.linspace(4.80,7.95,12)]; H=np.linspace(.05,2.54,11); NL=np.linspace(.06,4.425,18); NN=np.linspace(-.28,5.08,18)
P=np.array([Wd(e,(NL if i<18 else NN)[k],h) for h in H for k in range(18) for i,e in enumerate(E)])   # x fastest, then north, then height
G=['lamp','tree','table','sill','pillar','tv','violet','hall','sconce','sky']; Li=[]
def L(g,k,p,d=(0,0,0),u=(0,0,0),v=(0,0,0),w=1.): Li.append(struct.pack('ii12ff',G.index(g),k,*p,*d,*u,*v,w))
L('lamp',0,Wd(.448,.402,2.20)); [L('tree',0,Wd(.796,3.722,h),w=w) for h,w in((.55,.45),(1.05,.33),(1.68,.22))]
L('table',0,Wd(2.0,1.58,.66)); L('sill',2,Wd(1.545,4.36,.93),u=A(.22,0,0)); L('pillar',0,Wd(4.80,3.23,.62))
a=np.radians(-30); n=A(np.sin(a),0,np.cos(a)); r=A(np.cos(a),0,-np.sin(a)); c=A(*Wd((3.11+4.184)/2,(4.025+3.405)/2,.93))+n*.03; L('tv',1,c,n,r*.6,A(0,.33,0))
L('violet',2,Wd(4.9,5.05,2.44),u=Wd(7.95,5.05,2.44)-Wd(4.9,5.05,2.44),w=.45); L('violet',2,Wd(7.95,5.05,2.44),u=Wd(7.95,-.2,2.44)-Wd(7.95,5.05,2.44),w=.55)
L('hall',0,Wd(3.72,-.75,2.22),w=.45); L('hall',1,Wd(8.0,2.625,1.46),(-1,0,0),A(0,0,.29),A(0,.44,0),w=1.2); L('sconce',0,Wd(2.586,.06,1.63))
# the shell flips its own faces towards the room, so the hall panel sits a touch inside
if __name__=='__main__':
    rays=int(sys.argv[1]) if len(sys.argv)>1 else 1024
    with open(WK+'gi.in','wb') as f: f.write(struct.pack('4i',len(T),len(P),len(G),len(Li))); f.write(T.astype('f4').tobytes()+C.astype('f4').tobytes()+P.astype('f4').tobytes()+np.array([1 if g in('violet','hall') else 0 for g in G],'i4').tobytes()+b''.join(Li))
    subprocess.run([WK+'gi',WK+'gi.in',WK+'gi.out',str(rays)],check=True); o=np.fromfile(WK+'gi.out','f4').reshape(len(P),len(G),4,3)
    # irradiance form: E(n)/pi = L0/4pi*... keep  a0 = c0/4 , a1 = c1/2  (per steradian integrals), reflected radiance = albedo * (a0 + a1.n)/pi
    a0=o[:,:,0]/4; a1=o[:,:,1:]/2; mx=[]; J={'E':E.tolist(),'NL':[.06,4.425,18],'NN':[-.28,5.08,18],'H':[.05,2.54,11],'groups':G,'s':[]}; raw=[]
    for g in range(len(G)):
        s=float(np.quantile(a0[:,g],.9995)); J['s'].append(round(s,6)); q=np.clip(np.sqrt(np.clip(a0[:,g]/s,0,1))*255,0,255).round().astype(np.uint8); r=a1[:,g]/np.maximum(a0[:,g][:,None],1e-7); r8=np.clip(r/3*127+128,0,255).round().astype(np.uint8); raw+=[q.T.tobytes(),r8.transpose(1,2,0).tobytes()]
        print(G[g],'max',round(s,4),'mean',a0[:,g].mean(0).round(4),'|r| p99',round(float(np.quantile(np.linalg.norm(r,axis=1),.99)),2))
    b=b''.join(raw); z=zlib.compressobj(9,zlib.DEFLATED,-15); d=z.compress(b)+z.flush(); J['size']=len(b); D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../game/data/'); open(D+'gi.json','w').write(json.dumps(J,separators=(',',':'))); open(D+'gi.txt','w').write(base64.b64encode(d).decode()); print('raw',len(b),'packed',len(d))
