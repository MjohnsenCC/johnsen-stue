from gk import *
Wd=lambda E,N,h:A(E-2.26,h,2.2425-N)
RW,RD,H,WT=4.52,4.485,2.59,2.542; RAIL=1.236; TH=4.75   # room width (E), depth (N), ceiling, wallpaper top, rail height, far face of the opening wall
S=[]; SAGE='b3b6a2'; CREAM='e9dfcd'; TRIM='ece6d8'
def put(p,mat,col=None,**k): p.m(mat); (col is not None) and p.col(col); S.append(p); return p
def spaced(a,b,step,edges=(.012,.04,.10,.20)):
    L=b-a; s={0.,L}; [s.update((e,L-e)) for e in edges if e<L*.45]; n=max(1,int(L/step)); s.update(np.linspace(0,L,n+1)); s=sorted(s); o=[s[0]]
    for x in s[1:]: (x-o[-1]>.009) and o.append(x)
    o[-1]=L; return [a+x for x in o]
def surf(org,du,dv,us,vs,uvf,holes=(),depth=None):   # grid on a plane; normal = du x dv ; holes (u0,u1,v0,v1)
    cl=lambda x,q:min(max(x,min(q)),max(q)); holes=[(cl(h[0],us),cl(h[1],us),cl(h[2],vs),cl(h[3],vs)) for h in holes]; holes=[h for h in holes if h[1]-h[0]>1e-6 and h[3]-h[2]>1e-6]
    for h in holes: us=sorted(set(us)|{h[0],h[1]}); vs=sorted(set(vs)|{h[2],h[3]})
    U,V=np.meshgrid(us,vs); d=np.zeros_like(U) if depth is None else depth(U); n=np.cross(du,dv); P=org+U[...,None]*du+V[...,None]*dv+d[...,None]*n; id=np.arange(U.size).reshape(U.shape); f=np.stack([id[:-1,:-1],id[:-1,1:],id[1:,1:],id[1:,:-1]],-1).reshape(-1,4); uc=(U[:-1,:-1]+U[1:,1:]).ravel()/2; vc=(V[:-1,:-1]+V[1:,1:]).ravel()/2; k=np.ones(len(f),bool)
    for h in holes: k&=~((uc>h[0]-1e-6)&(uc<h[1]+1e-6)&(vc>h[2]-1e-6)&(vc<h[3]+1e-6))
    f=f[k]; uv=np.stack(uvf(U,V),-1).reshape(-1,2); return Part(P.reshape(-1,3),f,uv[f],ang=30)
def beads(a,b,pitch=.1135,phase=.02):   # u positions and groove depth for tongue and groove boards
    u=[];d=[]; x=a+phase-pitch
    while x<b+pitch:
        for dx,dd in((0,0),(.003,-.0055),(.008,-.0055),(.011,0),(.0225,0),(.0245,-.0022),(.0265,0),(.060,.0)): u.append(x+dx);d.append(dd)
        x+=pitch
    u=np.array(u);d=np.array(d); k=(u>a+.004)&(u<b-.004); u=np.r_[a,u[k],b]; d=np.r_[0,d[k],0]; return list(u),(lambda q:np.interp(q,u,d))
def panel(org,du,a,b,h0,h1,holes=(),col=SAGE,phase=.02,uvo=0):
    us,dp=beads(a,b,phase=phase); vs=spaced(h0,h1,.35,(.02,.07,.16)); return put(surf(org,du,A(0,1,0),us,vs,lambda U,V:(U+uvo,V),holes,lambda U:dp(U)),'paintw',col)
def quad(p,mat,col=None,uv=None): return put(Part(p,[[0,1,2,3]],[uv or [[0,0],[1,0],[1,1],[0,1]]]),mat,col)
def wbox(E0,E1,N0,N1,h0,h1,b=.003): c=Wd((E0+E1)/2,(N0+N1)/2,(h0+h1)/2); return box(abs(E1-E0),abs(h1-h0),abs(N1-N0),b).t(*c)
# ---- wallpaper phases taken from the rectified photos
PW,PH=.5375,.6525
uvS=lambda E,h:((1.555-E)/PW,1-(1.9658-h)/PH); uvW=lambda N,h:((N-.097)/.5408,1-(1.7925-h)/PH)
xN=A(1,0,0); # +E
# south wall (faces north): u runs west so that the pattern reads like the photo; normal = du x dv must be -z(north)
hol=(RW-4.12,RW-3.32,0,2.03); us=spaced(0,RW,.24); vs=spaced(RAIL,WT,.24); put(surf(Wd(RW,0,0),A(-1,0,0),A(0,1,0),us,vs,lambda U,V:uvS(RW-U,V),[hol]),'wallpaper')
panel(Wd(RW,0,0),A(-1,0,0),0,RW,0,RAIL,[hol],phase=.045)
# west wall (faces east)
WB=(2.56,3.42,.48,2.15); put(surf(Wd(0,0,0),A(0,0,-1),A(0,1,0),spaced(0,RD,.24),vs,lambda U,V:uvW(U,V),[WB]),'wallpaper'); panel(Wd(0,0,0),A(0,0,-1),0,RD,0,RAIL,[(WB[0],WB[1],WB[2],RAIL)],phase=.03)
# north wall (faces south): horizontal boards, each its own row of the pattern
WA=(1.0,2.46,.80,2.30); BR={'grain':(26,165),'grey':(165,323),'spot':(323,525),'pink':(525,680),'pale':(680,872),'dark':(872,1050)}
bands=[(WT,2.418,'spot'),(2.418,2.340,'grey'),(2.340,2.247,'dark'),(2.247,2.170,'grain'),(2.170,2.088,'grey'),(2.088,1.975,'spot'),(1.975,1.893,'pink'),(1.893,1.795,'pale'),(1.795,1.712,'grey'),(1.712,1.602,'spot'),(1.602,1.515,'pink'),(1.515,1.415,'pale'),(1.415,1.340,'grain'),(1.340,RAIL,'dark')]
def boards(org,du,a,b,rows,holes=()):
    for i,(t,q,nm) in enumerate(rows):
        u0,u1=BR[nm]; f=lambda U,V,t=t,q=q,u0=u0,u1=u1,i=i:((u0+(t-V)/(t-q)*(u1-u0))/1024,(U+[0,.12][i>7])/PH); hs=[(h[0],h[1],max(q,h[2]),min(t,h[3])) for h in holes if h[2]<t-1e-6 and h[3]>q+1e-6]; put(surf(org,du,A(0,1,0),spaced(a,b,.24),[q,(q+t)/2,t],f,hs),'wallpaper')
boards(Wd(0,RD,0),A(1,0,0),0,RW,bands,[WA]); panel(Wd(0,RD,0),A(1,0,0),0,RW,0,RAIL,[(WA[0],WA[1],WA[2],RAIL)],phase=.06)
# east wall: stub, lintel, stub around the wide opening
OP=(1.10,3.39,0,2.20); GB='8d7a68'; e0=Wd(RW,RD,0); du=A(0,0,1); n2u=lambda n:RD-n
boards(e0,du,0,n2u(OP[1]),bands[-2:]); vsE=spaced(1.415,WT,.24); put(surf(e0,du,A(0,1,0),spaced(0,RD,.24),vsE,lambda U,V:(U,V),[(n2u(OP[1]),n2u(OP[0]),1.415,OP[3]),]),'paintw',GB)
panel(e0,du,0,n2u(OP[1]),0,RAIL,phase=.05); panel(e0,du,n2u(OP[0]),RD,0,RAIL,phase=.05); boards(e0,du,n2u(OP[0]),RD,bands[-2:])
# jambs and underside of the opening, relief wallpaper
HP='d6d0c4'; w=TH-RW
put(surf(Wd(RW,OP[1],0),A(1,0,0),A(0,1,0),[0,.02,w/2,w-.02,w],spaced(0,OP[3],.2),lambda U,V:(U,V)),'herring',HP); put(surf(Wd(TH,OP[0],0),A(-1,0,0),A(0,1,0),[0,.02,w/2,w-.02,w],spaced(0,OP[3],.2),lambda U,V:(U,V)),'herring',HP); put(surf(Wd(RW,OP[1],OP[3]),A(0,0,1),A(1,0,0),spaced(0,OP[1]-OP[0],.2),[0,.02,w/2,w-.02,w],lambda U,V:(V,U)),'herring',HP)
# floor, ceiling
def carpet(E0,E1,N0,N1): put(surf(Wd(E0,N0,0),A(1,0,0),A(0,0,-1),spaced(E0-E0,E1-E0,.22),spaced(0,N1-N0,.22),lambda U,V:(U+E0,V+N0)),'carpet')
carpet(0,TH,0,RD); put(surf(Wd(0,RD,H),A(1,0,0),A(0,0,1),spaced(0,TH-.0,.3),spaced(0,RD,.3),lambda U,V:(U,V)),'paintw','e8dcc6')
S[-1].v[S[-1].v[:,0]>RW-2.26+1e-6,1]-=0
def seam(E0,N0,E1,N1,w=.0065):
    a,b=Wd(E0,N0,H-.0006),Wd(E1,N1,H-.0006); d=(b-a)/np.linalg.norm(b-a); s=np.cross(d,A(0,1,0))*w/2; q=Part([a-s,b-s,b+s,a+s],[[0,1,2,3]]); (fnorm(q)[0][1]>0) and q.flip(); put(q.uvbox(),'paintw','a59479')
rows=[0,.60,1.20,1.80,2.40,3.00,3.60,4.20]
for i,E in enumerate(rows[1:]): seam(E,0,E,RD) if E<RW else None
for i,E in enumerate(rows):
    e1=min(RW,E+.60)
    for k in range(5): n=(k*1.22+[.35,.95][i%2]); seam(E,n,e1,n) if n<RD-.05 and E<RW else None
# ---- trims
def trim(prof,pts,mat,col,closed=False,up=(0,1,0)): p=sweep(prof,[Wd(*q) for q in pts],up,closed,ang=40); return put(p,mat,col)
# side vector of sweep = up x dir ; walking the room clockwise seen from above (N->E->S->W) puts +a towards the room
cr=[(0,-.050),(.010,-.050),(.013,-.040),(.020,-.028),(.032,-.016),(.040,-.012),(.044,0),(0,0)]
loop=[(0,0,H),(0,RD,H),(RW,RD,H),(RW,0,H)]
def ccw(prof): return prof if area2(np.array(prof))>0 else prof[::-1]
def inward(pts):   # returns True when up x dir points into the room
    a,b=Wd(*pts[0]),Wd(*pts[1]); s=np.cross(A(0,1,0),(b-a)); return s@(A(0,0,0)-a)>0
if not inward(loop): loop=loop[::-1]
trim(ccw(cr),loop,'paintw',CREAM,True)
rl=ccw([(0,-.014),(.010,-.014),(.016,-.008),(.016,.004),(.021,.008),(.021,.015),(.014,.019),(.010,.026),(0,.028)])
sk=ccw([(0,0),(.013,0),(.013,.044),(.009,.054),(0,.058)])
def run(prof,pts,h,mat,col):
    q=[(a,b,h) for a,b in pts]; q=q if inward(q) else q[::-1]; return trim(prof,q,mat,col)
run(rl,[(0,2.234),(0,0),(3.24,0)],RAIL,'paintw',SAGE); run(rl,[(0,RD-.0),(0,3.50)],RAIL,'paintw',SAGE); run(rl,[(0,RD),(.90,RD)],RAIL,'paintw',SAGE); run(rl,[(2.56,RD),(RW,RD),(RW,3.49)],RAIL,'paintw',SAGE); run(rl,[(RW,1.0),(RW,0),(4.20,0)],RAIL,'paintw',SAGE)
BRN='6a452c'; run(sk,[(3.24,0),(0,0),(0,RD),(RW,RD),(RW,3.39),(TH,3.39)],0,'wood',BRN).grain(0); run(sk,[(TH,1.10),(RW,1.10),(RW,0),(4.20,0)],0,'wood',BRN).grain(0)
# casing of the opening, living room side: stepped white profile
cs=ccw([(0,0),(0,.020),(.012,.020),(.020,.014),(.052,.014),(.060,.022),(.074,.024),(.082,.034),(.100,.034),(.104,.028),(.104,0)])
def casing(pts,n,mat='paintw',col=TRIM,prof=cs):   # pts walk around a hole; profile grows away from it, out of the wall along n
    P=[Wd(*q) for q in pts]; c=sum(P)/len(P); s=np.cross(A(*n),P[1]-P[0]); q=[(a,b) for a,b in prof]; 
    if s@(c-P[0])>0: q=[(-a,b) for a,b in q]; 
    p=sweep(ccw(q),P,A(*n),False,ang=35); return put(p,mat,col)
casing([(RW,OP[0],0),(RW,OP[0],OP[3]),(RW,OP[1],OP[3]),(RW,OP[1],0)],(-1,0,0))
put(wbox(4.595,4.632,OP[0]+.01,OP[1]-.01,0,.006,.002),'paint','a08a68').pbr(.35,.6)
# ---- window A (north): deep sill, stepped header, white sash with mullions
wh='f0ece2'; n=(0,0,1); NO=RD+.075
casing([(WA[0],RD,WA[2]),(WA[0],RD,WA[3]),(WA[1],RD,WA[3]),(WA[1],RD,WA[2])],n,prof=[(a*.86,b) for a,b in cs])
hd=[(0,0),(.055,0),(.058,.012),(.040,.020),(.040,.036),(.030,.044),(.030,.060),(0,.062)]; hx=lambda e0,e1,h:sweep(ccw([(a,b) for a,b in hd]),[Wd(*q) for q in ([(e1,RD,h),(e0,RD,h)] if inward([(e1,RD,h),(e0,RD,h)]) else [(e0,RD,h),(e1,RD,h)])],(0,1,0),ang=35)
put(hx(.89,2.57,WA[3]+.088),'paintw',wh); put(wbox(.87,2.59,RD-.175,NO+.0,WA[2]-.030,WA[2],.006),'paintw',wh); ap=[(0,0),(.060,0),(.055,-.016),(.040,-.022),(.036,-.040),(.018,-.052),(.014,-.075),(0,-.078)]; q=[(2.57,RD,WA[2]-.030),(.89,RD,WA[2]-.030)]; q=q if inward(q) else q[::-1]; put(sweep(ccw(ap),[Wd(*r) for r in q],(0,1,0),ang=35),'paintw',wh)
for r in((WA[0],WA[0]+.045,WA[2],WA[3]),(WA[1]-.045,WA[1],WA[2],WA[3]),(WA[0],WA[1],WA[2],WA[2]+.050),(WA[0],WA[1],WA[3]-.05,WA[3]),(1.470,1.512,WA[2],WA[3]),(1.955,1.995,WA[2],WA[3]),(WA[0],WA[1],1.806,1.854)): put(wbox(r[0],r[1],NO-.045,NO+.01,r[2],r[3],.006),'paintw',wh)
for a,b in(((WA[0],RD),(WA[0],NO)),((WA[1],NO),(WA[1],RD))): put(surf(Wd(a[0],a[1],WA[2]),(Wd(*b,0)-Wd(*a,0))/.075,A(0,1,0),[0,.075],[0,.7,1.5],lambda U,V:(U,V)),'paintw',wh)
S[-1].ang=30; put(surf(Wd(WA[0],RD,WA[3]),A(1,0,0),A(0,0,-1),[0,WA[1]-WA[0]],[0,.075],lambda U,V:(U,V)),'paintw',wh)
[p.flip() for p in S[-3:-1] if False]
put(wbox(WA[0]+.03,WA[1]-.03,RD-.012,RD+.030,2.205,2.262,.018),'paint','1a1817').pbr(.7); quad([Wd(WA[0]+.04,RD+.022,2.10),Wd(WA[1]-.04,RD+.022,2.10),Wd(WA[1]-.04,RD+.022,2.21),Wd(WA[0]+.04,RD+.022,2.21)],'curtain','15120f'); put(wbox(WA[0]+.035,WA[1]-.035,RD+.014,RD+.030,2.090,2.104,.004),'paint','1c1a18').pbr(.6)
G=[]; G.append(Part([Wd(WA[0],NO-.012,WA[2]),Wd(WA[1],NO-.012,WA[2]),Wd(WA[1],NO-.012,WA[3]),Wd(WA[0],NO-.012,WA[3])],[[0,1,2,3]],[[[0,0],[1,0],[1,1],[0,1]]],'glassN'))
# ---- window B (west)
WO=-.075; casing([(0,WB[0],WB[2]),(0,WB[0],WB[3]),(0,WB[1],WB[3]),(0,WB[1],WB[2])],(1,0,0),prof=[(a*.80,b) for a,b in cs]); put(wbox(WO,.105,WB[0]-.10,WB[1]+.10,WB[2]-.026,WB[2],.006),'paintw',wh); q=[(0,WB[0]-.06,WB[3]+.082),(0,WB[1]+.06,WB[3]+.082)]; q=q if inward(q) else q[::-1]; put(sweep(ccw([(a*.8,b*.8) for a,b in hd]),[Wd(*r) for r in q],(0,1,0),ang=35),'paintw',wh)
for r in((WB[0],WB[0]+.05,WB[2],WB[3]),(WB[1]-.05,WB[1],WB[2],WB[3]),(WB[0],WB[1],WB[2],WB[2]+.055),(WB[0],WB[1],WB[3]-.05,WB[3])): put(wbox(WO-.01,WO+.045,r[0],r[1],r[2],r[3],.006),'paintw',wh)
for a,d in((WB[0],1),(WB[1],-1)): p=surf(Wd(0 if d<0 else WO,a,WB[2]),A(-1 if d<0 else 1,0,0),A(0,1,0),[0,.075],[0,.8,1.67],lambda U,V:(U,V)); put(p,'paintw',wh)
put(surf(Wd(WO,WB[0],WB[3]),A(1,0,0),A(0,0,-1),[0,.075],[0,WB[1]-WB[0]],lambda U,V:(U,V)).flip(),'paintw',wh)
quad([Wd(WO+.052,WB[0]+.02,1.92),Wd(WO+.052,WB[1]-.02,1.92),Wd(WO+.052,WB[1]-.02,2.15),Wd(WO+.052,WB[0]+.02,2.15)],'curtain','8f8d88'); put(wbox(WO+.046,WO+.060,WB[0]+.02,WB[1]-.02,1.908,1.922,.004),'paint','a09e98').pbr(.5)
G.append(Part([Wd(WO+.012,WB[0],WB[2]),Wd(WO+.012,WB[1],WB[2]),Wd(WO+.012,WB[1],WB[3]),Wd(WO+.012,WB[0],WB[3])],[[0,1,2,3]],[[[0,0],[1,0],[1,1],[0,1]]],'glassW'))
put(wbox(-.002,.014,WB[0]-.10,WB[1]+.10,.06,WB[2]-.026,.004),'paintw',wh)
# curtain rods
def rod(a,b,wall): 
    P,Q=Wd(*a),Wd(*b); put(tube([P,Q],.0095,12),'paint','b9b6b0').pbr(.22,.95); [put(sphere(.021,14,10).t(*c),'paint','b9b6b0').pbr(.2,.95) for c in(P,Q)]
    for t in(.04,.96): c=P+(Q-P)*t; w_=c.copy(); w_[wall[0]]=wall[1]; put(tube([c,w_],.006,8,cap=False),'paint','a9a6a0').pbr(.3,.9); put(cyl(.02,.006,14).rx(90 if wall[0]==2 else 0).rz(-90 if wall[0]==0 else 0).t(*w_),'paint','a9a6a0').pbr(.3,.9)
rod((.10,2.306,2.243),(.10,3.564,2.243),(0,-2.26)); rod((.41,RD-.12,2.490),(2.62,RD-.12,2.490),(2,2.2425-RD))
# sockets, switches, cable ducts, white patches seen in the photos
def plate(c,w,h,ax,rock=True):
    o=[box(w,h,.010,.003).col('eeeae0').pbr(.4)]+([box(w*.55,h*.6,.006,.002).t(0,0,.006).col('e4e0d4').pbr(.35)] if rock else [cyl(.017,.004,16,.001).rx(90).t(dx,0,.0065).col('d9d5c9').pbr(.4) for dx in((-.024,.024) if w>.12 else (0,))]); [q.ry(ax).t(*Wd(*c)) for q in o]; S.extend(o)
plate((.006,2.335,1.54),.045,.085,90); plate((.006,2.33,2.06),.05,.09,90); plate((RW-.006,3.545,1.29),.055,.095,-90); plate((2.67,RD-.006,.19),.15,.085,0,False); plate((3.18,.006,1.10),.08,.08,180)
dc=bez([(.010,2.22,2.54),(.012,2.30,2.535),(.012,2.345,2.50),(.012,2.350,2.40),(.012,2.350,2.05)],6); put(tube([Wd(*q) for q in dc],.009,8),'paint','e9e4d8').pbr(.45); put(tube([Wd(.010,2.27,1.90),Wd(.012,2.33,1.905),Wd(.012,2.42,1.90)],.008,8),'paint','e9e4d8').pbr(.45)
# ---- hallway behind the south door
HX=(3.05,4.40); HD=-1.35; hc='cfc4ae'
put(surf(Wd(HX[0],HD,0),A(1,0,0),A(0,1,0),spaced(0,HX[1]-HX[0],.3),spaced(0,2.4,.3),lambda U,V:(U,V)).flip(),'paintw',hc); put(surf(Wd(HX[0],HD,0),A(0,0,-1),A(0,1,0),spaced(0,-HD-.12,.3),spaced(0,2.4,.3),lambda U,V:(U,V)),'paintw',hc); put(surf(Wd(HX[1],-.12,0),A(0,0,1),A(0,1,0),spaced(0,-HD-.12,.3),spaced(0,2.4,.3),lambda U,V:(U,V)),'paintw',hc)
put(surf(Wd(HX[0],-.12,2.4),A(1,0,0),A(0,0,1),spaced(0,HX[1]-HX[0],.3),spaced(0,-HD-.12,.3),lambda U,V:(U,V)),'paintw','e0d8c8'); put(surf(Wd(HX[0],HD,0),A(1,0,0),A(0,0,-1),spaced(0,HX[1]-HX[0],.22),spaced(0,-HD,.22),lambda U,V:(U,V)),'carpet')
put(surf(Wd(HX[0],-.12,0),A(1,0,0),A(0,1,0),spaced(0,HX[1]-HX[0],.3),spaced(0,2.4,.3),lambda U,V:(U,V),[(3.32-HX[0],4.12-HX[0],0,2.03)]).flip(),'paintw',hc)
[p.flip() for p in [S[-6]] if fnorm(p)[0]@A(0,0,-1)<0]
for a in(3.32,4.12): p=surf(Wd(a,0 if a<4 else -.12,0),A(0,0,1 if a<4 else -1),A(0,1,0),[0,.12],[0,1,2.03],lambda U,V:(U,V)); put(p,'paintw',wh)
put(surf(Wd(3.32,-.12,2.03),A(1,0,0),A(0,0,-1),[0,.8],[0,.12],lambda U,V:(U,V)).flip(),'paintw',wh)
for sgn,y in((1,0.0),):
    casing([(3.32,y,0),(3.32,y,2.03),(4.12,y,2.03),(4.12,y,0)],(0,0,-1),prof=[(a*.8,b*.9) for a,b in cs])
put(sphere(.11,18,10,(1,.55,1)).t(*Wd(3.72,-.75,2.36)),'hall','fff2dc')
# ---- the neighbouring room
XE,XN0,XN1=8.05,-.35,5.15; VC='d3cbd3'; hw=1.20
def hwall(org,du,L,holes=()): put(surf(org,du,A(0,1,0),spaced(0,L,.3),spaced(hw,2.46,.3),lambda U,V:(U,V),[h for h in holes]),'herring',VC); us,dp=beads(0,L,.10); put(surf(org,du,A(0,1,0),us,spaced(0,hw,.35),lambda U,V:(U,V),[(h[0],h[1],h[2],min(h[3],hw)) for h in holes if h[2]<hw],lambda U:dp(U)),'paintw','d9d4cc')
hwall(Wd(TH,XN0,0),A(0,0,-1),XN1-XN0,[(OP[0]-XN0,OP[1]-XN0,0,OP[3])]); hwall(Wd(TH,XN1,0),A(1,0,0),XE-TH); hwall(Wd(XE,XN1,0),A(0,0,1),XN1-XN0,[(XN1-3.05,XN1-2.20,0,2.05)]); hwall(Wd(XE,XN0,0),A(-1,0,0),XE-TH)
carpet(TH,XE,XN0,XN1); put(surf(Wd(TH,XN1,H),A(1,0,0),A(0,0,1),spaced(0,XE-TH,.3),spaced(0,XN1-XN0,.3),lambda U,V:(U,V)),'paintw','ddd8dc')
def ntrim(prof,pts,h,mat,col):
    P=[(a,b,h) for a,b in pts]; a,b=Wd(*P[0]),Wd(*P[1]); s=np.cross(A(0,1,0),(b-a)); c=Wd((TH+XE)/2,2.4,h); P=P if s@(c-a)>0 else P[::-1]; return trim(prof,P,mat,col)
cv=ccw([(0,-.13),(.012,-.13),(.016,-.115),(.030,-.075),(.055,-.035),(.075,-.020),(.080,0),(0,0)]); ntrim(cv,[(TH,XN0),(TH,XN1),(XE,XN1),(XE,XN0),(TH,XN0)],H,'paintw','9a8d8a')
ntrim(rl,[(TH,3.39),(TH,XN1),(XE,XN1)],hw,'paintw','d9d4cc'); ntrim(rl,[(XE,XN0),(TH,XN0),(TH,1.10)],hw,'paintw','d9d4cc'); ntrim(sk,[(TH,3.39),(TH,XN1),(XE,XN1)],0,'wood',BRN); ntrim(sk,[(XE,XN0),(TH,XN0),(TH,1.10)],0,'wood',BRN)
for i in range(1,6): seam(TH+i*.6,XN0,TH+i*.6,XN1)
# the far door with a frosted pane; it glows when somebody wakes up
put(wbox(XE-.03,XE+.02,2.20,3.05,0,2.05,.004),'paintw',wh)
for h0,h1 in((.14,.86),(1.02,1.90)): put(Part([Wd(XE-.031,2.92,h0),Wd(XE-.031,2.33,h0),Wd(XE-.031,2.33,h1),Wd(XE-.031,2.92,h1)],[[3,2,1,0]],[[[0,1],[1,1],[1,0],[0,0]]]),'hall' if h0>1 else 'paintw','fff0d8' if h0>1 else 'd8d2c6')
if fnorm(S[-1])[0]@A(-1,0,0)<0: S[-1].flip()
if fnorm(S[-2])[0]@A(-1,0,0)<0: S[-2].flip()
casing([(XE,2.20,0),(XE,2.20,2.05),(XE,3.05,2.05),(XE,3.05,0)],(-1,0,0),prof=[(a*.8,b*.9) for a,b in cs])
# violet light strip above the crown on the north and east side
for a,b in(((TH+.10,XN1-.055),(XE-.06,XN1-.055)),((XE-.055,XN1-.06),(XE-.055,XN0+.1))): put(tube([Wd(*a,2.452),Wd(*b,2.452)],.006,6),'violet','8a5cff')
SH=[Asset('shell',S,[],0,(2.26,2.2425,0),0,static=1,ao=.55,aor=128),Asset('glass',G,[],0,(2.26,2.2425,0),0,static=1)]
# panel door (hinged on its east side)
dw,dh=.785,2.015; D=[box(dw,dh,.036,.003).t(-dw/2,dh/2,0).m('paintw').col(wh)]
for (x0,x1,y0,y1) in((.10,.355,.14,.78),(.43,.685,.14,.78),(.10,.355,.93,1.86),(.43,.685,.93,1.86)):
    for z in(1,-1):
        fr=sweep(ccw([(0,0),(.004,.007),(.014,.008),(.022,.002),(.026,-.004),(.026,-.006),(0,-.006)]),[(-x1,y0,0),(-x0,y0,0),(-x0,y1,0),(-x1,y1,0)],(0,0,1),True,ang=30).m('paintw').col(wh); q=box(x1-x0-.046,y1-y0-.046,.004,.0015).t(-(x0+x1)/2,(y0+y1)/2,-.0005).m('paintw').col(wh)
        for p in(fr,q): (p.ry(180).t(-dw,0,0) if z<0 else p); p.t(0,0,z*.018); D.append(p)
for z in(1,-1): D+=[box(.036,.16,.006,.003).t(-dw+.045,1.02,z*.021).col('b08a48').pbr(.28,.95),tube(bez([(-dw+.045,1.055,z*.020),(-dw+.045,1.055,z*.058),(-dw+.060,1.055,z*.066),(-dw+.155,1.050,z*.064)],5),[.009]*6+[.0085]*10,8).col('b08a48').pbr(.25,.95),cyl(.006,.004,10,.001).rx(90).t(-dw+.045,.985,z*.024).col('2a1f10')]
SH.append(Asset('door',D,[B(-dw/2,dh/2,0,dw,dh,.036)],16,(4.1125,-.02,.008),180,snd='wood',hinge='y',lim=[-100,0],fr=.3)); e=SH[-1]; e.yaw=180; e.pos=(3.3275,-.02,.008)
if __name__=='__main__': save('shell',SH)
