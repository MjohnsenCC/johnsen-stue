from gk import *
WOOD='553020'; CW=.62; D=.86
def interp(P,y): P=np.array(P,float); from scipy.interpolate import PchipInterpolator as Q; return Q(P[:,0],P[:,1])(y)
def post(side):   # carved scroll front of an arm, centred on x=0, spans y .13-.655
    ys=np.r_[np.linspace(.13,.50,22),np.linspace(.515,.655,14)]; zf=interp([(.13,-.004),(.20,-.016),(.27,-.008),(.35,-.026),(.43,-.052),(.49,-.050),(.54,-.018),(.585,.004),(.615,-.006),(.64,-.034),(.655,-.075)],ys); wx=interp([(.13,.090),(.19,.077),(.27,.067),(.36,.060),(.44,.058),(.50,.066),(.55,.081),(.595,.087),(.632,.079),(.655,.050)],ys); zb=np.full_like(ys,-.125)
    n=26; th=np.linspace(0,pi,n+1); sg=lambda a,p:np.sign(a)*np.abs(a)**p; X=wx[:,None]*sg(cos(th),.42)[None]; Z=zb[:,None]+(zf-zb)[:,None]*np.abs(sin(th))[None]**.36; Y=np.repeat(ys[:,None],n+1,1)
    # long shallow flutes on the lower front
    fr=np.abs(sin(th))**2; leaf=np.exp(-((ys-.27)/.075)**4)[:,None]*np.maximum(0,1-(X/.042)**2); Z=Z+fr*(.0045*leaf*np.cos(X*2*pi/.017)+.002*leaf)
    id=np.arange(len(ys)*(n+1)).reshape(-1,n+1); f=np.stack([id[:-1,:-1],id[1:,:-1],id[1:,1:],id[:-1,1:]],-1).reshape(-1,4); uv=np.stack([X+Z,Y],-1).reshape(-1,2); P=Part(np.stack([X,Y,Z],-1).reshape(-1,3),f,uv[f],'wood',55)
    if (fnorm(P)[n//2+5*n]@A(0,0,1))<0: P.flip()
    cp=np.vstack([P.v[id[-1]],[0,.660,-.10]]); k=n+1; cap=Part(cp,[[i+1,i,k,-1] for i in range(n)],mat='wood',ang=70); 
    if fnorm(cap)[n//2][1]<0: cap.flip()
    o=[P,cap]
    for s in(-1,1):   # volute on both cheeks of the scroll
        t=np.linspace(0,1,40); a=-.6+t*4.6*pi/1.35; r=.047*(1-t)**.85+.004; yy=.585+r*sin(a)*.95; zz=-.052+r*cos(a); xx=s*(np.interp(yy,ys,wx)*(np.clip(1-np.clip((zz-(-.125))/(np.interp(yy,ys,zf)+.125),0,1)**9,0,1))**.18+.0005); o.append(tube(np.stack([xx,yy,zz],-1),.0052*(1-.45*t),5).m('wood'))
        # leaf stem running down the edge
        t=np.linspace(0,1,12); yy=.53-.17*t; zz=-.075+.02*sin(t*3); o.append(tube(np.stack([s*(np.interp(yy,ys,wx)-.001),yy,zz],-1),.006*(1-.7*t),5).m('wood'))
    for i in range(-2,3):   # carved leaf ribs
        t=np.linspace(0,1,9); yy=.20+.135*t*(1-.10*abs(i)); x=i*(.006+.017*sin(t*pi*.75)); o.append(tube(np.stack([x,yy,np.interp(yy,ys,zf)+.0015],-1),.0048*np.sin(np.clip(t*.9+.1,0,1)*pi)**.6+.0008,5).m('wood'))
    return each(o,lambda p:p.col(WOOD))
def arm(side):   # leather roll, local x=0 arm centre, runs z .06 -> D-.07
    S=np.array([(-.072,.13),(-.073,.25),(-.074,.38),(-.080,.47),(-.090,.54),(-.090,.595),(-.070,.637),(-.030,.660),(.018,.660),(.058,.640),(.082,.600),(.086,.545),(.078,.48),(.072,.42),(.070,.34),(.070,.28)]); C=bez(S,2); zs=np.r_[.05,.075,.11,np.linspace(.17,D-.20,6),D-.15,D-.11,D-.075]
    sc=np.interp(zs,[.05,.075,.11,D-.15,D-.11,D-.075],[.80,.93,1,1,.99,.90]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; V=[];U=[]
    for z,k in zip(zs,sc):
        c=C.copy(); m=A(0,.40); w=smooth(.36,.48,c[:,1]); c=c*(1-w[:,None])+(m+(c-m)*k)*w[:,None]; g=.0035*np.sin(L*95+3*z)*smooth(D-.30,D-.09,z)*w; V.append(np.c_[c[:,0]*(1+g*8),c[:,1]+g,np.full(len(c),z)]); U.append(np.c_[L,np.full(len(c),z)])
    k=len(C); V=np.vstack(V);U=np.vstack(U); id=np.arange(len(V)).reshape(-1,k); f=np.stack([id[:-1,:-1],id[1:,:-1],id[1:,1:],id[:-1,1:]],-1).reshape(-1,4); P=Part(V,f,U[f],'leather',70); q=fnorm(P); 
    if q[(np.abs(P.v[f].mean(1)[:,1]-.65)).argmin()][1]<0: P.flip()
    caps=[]
    for r in(0,-1):
        ring=V[id[r]]; c=np.vstack([ring,ring.mean(0)]); F=[[i,i+1,k,-1] for i in range(k-1)]; Q=Part(c,F,mat='leather',ang=60); 
        if fnorm(Q).mean(0)[2]*(1 if r else -1)<0: Q.flip()
        caps.append(Q.uvbox())
    o=[P]+caps
    if side<0: pass
    else: each(o,lambda p:p.s_(-1,1,1))
    return o
def backcush():
    F=rbox(CW-.006,.575,.185,.072,3,(9,9,1)); w,h=CW-.006,.575
    for k,p in F.items():
        def g(v,p=p):
            x,y,z=v.T; u,t=x/(w/2),y/(h/2); d=np.clip(1-np.abs(u)**2.2,0,1)*np.clip(1-np.abs(t)**2.4,0,1); fr=smooth(-.02,.07,z); z=z+fr*(.032*d-.022*np.exp(-((y+.055)/.055)**2)*np.exp(-(x/.17)**4)+.016*np.exp(-((y+.19)/.09)**2)*np.exp(-(x/.22)**4)); z=z-.030*smooth(.10,.29,y)*smooth(-.1,.1,z); y=y+.010*np.cos(u*1.3)*smooth(.2,.28,y); return np.stack([x,y,z],-1)
        p.fn(g); p.m('leather').a(75)
    f=F['Z']; ex=f.ext; f.uv=(f.arc/ (2*A(*ex))+.5)[f.f]; f.m('leatherback'); L=list(F.values()); L.append(None); L.pop(); del F
    # welt around the front panel
    return L
def seatcush():
    w,d,t=CW-.008,.60,.165; F=rbox(w,t,d,.070,3,(9,1,9))
    for k,p in F.items():
        def g(v):
            x,y,z=v.T; u,s=x/(w/2),z/(d/2); b=np.clip(1-np.abs(u)**2.4,0,1)*np.clip(1-np.abs(s)**2.6,0,1); up=smooth(-.03,.05,y); y=y+up*(.026*b-.013*np.exp(-(z/.05)**2)*np.exp(-(x/.17)**4)); y=y-.020*smooth(.17,.31,z)*up; z=z+.018*np.cos(u*1.35)*smooth(.15,.29,z); return np.stack([x,y,z],-1)
        p.fn(g); p.m('leather').a(75)
    f=F['Y']; ex=f.ext; f.uv=(f.arc*A(1,-1)/(2*A(*ex))+.5)[f.f]; 
    # v must grow towards the backrest (-z)
    v=f.v[f.f]; g=np.corrcoef(v[:,:,2].ravel(),f.uv[:,:,1].ravel())[0,1]
    if g>0: f.uv[...,1]=1-f.uv[...,1]
    g=np.corrcoef(v[:,:,0].ravel(),f.uv[:,:,0].ravel())[0,1]
    if g<0: f.uv[...,0]=1-f.uv[...,0]
    f.m('leatherseat'); return list(F.values())
def sofa(name,n,pos,yaw):
    W=n*CW+2*.155; o=[]; 
    # fluted plinth
    ys=np.linspace(0,.15,31); out=.022*(1-ys/.15)+.0085*np.abs(np.sin(ys/.15*pi*4.5))**.7+.004; prof=[(-a,y) for a,y in zip(out,ys)]+[(.05,.15),(.05,0)]; X=W/2; pa=[(-X+.012,0,.04),(-X+.012,0,D-.012),(-X+.185,0,D-.012),(-X+.215,0,D-.045),(X-.215,0,D-.045),(X-.185,0,D-.012),(X-.012,0,D-.012),(X-.012,0,.04)]; p=sweep(prof,pa,(0,1,0),ang=32); p.uv=p.uv; o.append(p.m('wood').col(WOOD).tint(.92))
    o+=each(post(-1),lambda q:q.t(-X+.088,0,D-.012)); o+=each(post(1),lambda q:q.t(X-.088,0,D-.012))
    o+=each(arm(-1),lambda q:q.t(-X+.086)); o+=each(arm(1),lambda q:q.t(X-.086))
    fr=rbox(n*CW+.02,.17,.10,.03,2,(n*3,1,1),'zZyYxX'); o+=each(list(fr.values()),lambda q:q.t(0,.215,D-.10).m('leather'))
    o+=each(list(rbox(W-.05,.76,.12,.045,2,(n*2,2,1)).values()),lambda q:q.rx(-7).t(0,.475,.075).m('leather'))
    deck=box(n*CW+.02,.03,.62,.004).t(0,.268,.47).m('paint').col('1c1512').pbr(.95); o.append(deck); o.append(box(W-.06,.02,.72,0).t(0,.03,.45).m('paint').col('0c0a09').pbr(1))
    for i in range(n): x=(i-(n-1)/2)*CW; o+=each(backcush(),lambda q:q.rx(-11).t(x,.675,.225))
    col=[B(0,.1425,.44,W-.02,.285,D-.06),B(0,.55,.108,W-.04,.78,.10,-7),B(0,.725,.196,n*CW-.02,.46,.115,-11),B(-X+.086,.40,.45,.15,.50,D-.09),B(X-.086,.40,.45,.15,.50,D-.09)]
    A_=[Asset(name,o,col,55 if n==3 else 42,pos,yaw,snd='sofa',fr=.75,heavy=1)]
    for i in range(n):
        x=(i-(n-1)/2)*CW; c=seatcush(); a=np.radians(yaw); lx,lz=x,.545; wx=pos[0]+lx*cos(a)+lz*sin(a); wz=pos[1]-(-lx*sin(a)+lz*cos(a)); A_.append(Asset('seat',c,[B(0,-.002,0,CW-.05,.155,.565)],2.6,(wx,wz,pos[2]+.283+.0835),yaw,snd='cushion',fr=.9,mesh='seat'))
    return A_
# positions: origin at the wall side centre, on the floor
L=sofa('sofa3',3,(1.91,.035,0),180)+sofa('sofa2',2,(.03,1.785,0),90)
if __name__=='__main__': save('sofa',L)
