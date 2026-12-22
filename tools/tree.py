from gk import *
import random
R=random.Random(11); rg=np.random.default_rng(11); L=[]
def add(*a,**k): x=Asset(*a,**k); L.append(x); return x
def prefab(name,parts,col,mass,**k): return add(name,parts,col,mass,(0,0,0),0,lib=1,**k)
def loop(y0=0,h=.022,r=.0009,c='c9b27a',w=.006): t=np.linspace(0,2*pi,11)[:-1]; return tube(np.stack([w*np.sin(t),y0+h/2-h/2*np.cos(t),0*t],-1),r,4,True).col(c).pbr(.5,.3)
BLK='131315'; TR=.4265; TH=1.470
# ------------------------------------------------------------------ stand, trunk and the railway around the tree
T=[tube([(0,.03,0),(0,.9,0),(0,1.95,0)],[.0165,.0150,.0045],10).col('241a10').pbr(.85),cyl(.028,.34,14,.004).t(0,.045,0).col(BLK).pbr(.4,.3)]
for i in range(3):
    a=np.radians(30+120*i); d=A(sin(a),0,cos(a)); T.append(tube(bez([d*.02+A(0,.21,0),d*.13+A(0,.145,0),d*.27+A(0,.030,0),d*.33+A(0,.008,0)],5),.0075,8,flat_=1.0).col(BLK).pbr(.38,.4)); T.append(cyl(.012,.010,10,.002).t(*(d*.33)).col(BLK).pbr(.8))
n=112
for r in(TR-.0190,TR+.0190): T.append(lathe([(r-.0021,0),(r+.0021,0),(r+.0021,.0065),(r-.0021,.0065),(r-.0021,0)],n,30).t(0,TH-.0065,0).col('26262a').pbr(.30,.35))
for i in range(84): a=i*2*pi/84; T.append(box(.0085,.0050,.062,.0008).t(0,TH-.0085,TR).ry(np.degrees(a)).col(BLK).pbr(.62))
for r in(TR-.030,TR+.030): T.append(lathe([(r-.0022,0),(r+.0022,0),(r+.0022,.007),(r-.0022,.007),(r-.0022,0)],72,30).t(0,TH-.0165,0).col(BLK).pbr(.6))
for i in range(4):   # lattice arms that carry the track
    a=np.radians(45+90*i); d=A(sin(a),0,cos(a)); s=A(cos(a),0,-sin(a))
    for k in(-1,1): T.append(tube([d*.020+s*k*.010+A(0,1.335,0),d*.17+s*k*.020+A(0,1.36,0),d*(TR-.02)+s*k*.024+A(0,TH-.018,0)],.0042,6).col(BLK).pbr(.55))
    for j in range(7): q=(j+.8)/8; b=lambda k:(d*.17*(q/.42)+s*k*(.010+.010*q/.42)+A(0,1.335+.025*q/.42,0)) if q<.42 else (d*(.17+(TR-.19)*(q-.42)/.58)+s*k*.022+A(0,1.36+(TH-.018-1.36)*(q-.42)/.58,0)); T.append(tube([b(-1),b(1)],.0026,5,cap=False).col(BLK).pbr(.55))
T.append(cyl(.030,.05,14,.004).t(0,1.315,0).col(BLK).pbr(.5))
# locomotive control box hanging under the track, as in the photo
T.append(box(.05,.030,.036,.005).t(TR*sin(2.3)*.97,TH-.034,TR*cos(2.3)*.97).col(BLK).pbr(.45))
cone=lambda y0,r0,y1,r1:Hu(np.vstack([np.c_[r*np.sin(np.arange(8)*pi/4),np.full(8,y),r*np.cos(np.arange(8)*pi/4)] for y,r in((y0,r0),(y1,r1))]),16)
add('tree',T,[Cy(0,1.0,0,.030,1.96),cone(.34,.47,.62,.44),cone(.62,.44,1.36,.20),cone(1.52,.20,1.95,.03),Cy(0,TH-.010,0,TR+.034,.016)]+[Cy(.33*sin(a),.006,.33*cos(a),.014,.012) for a in np.radians([30,150,270])],13,(.796,3.722,.003),0,snd='tree',fr=.75,heavy=1,com=[0,.35,0],use='tree')
# ------------------------------------------------------------------ seven pointed paper star
o=[]; k=7
for z in(1,-1):
    V=[(0,0,z*.020)]+[((.088 if i%2==0 else .033)*sin(i*pi/k),(.088 if i%2==0 else .033)*cos(i*pi/k),0) for i in range(2*k)]; F=[[0,1+(i+1)%(2*k),1+i] if z>0 else [0,1+i,1+(i+1)%(2*k)] for i in range(2*k)]; o.append(Part(V,F,ang=8).col('ffe2b0').pbr(.55,0,.35))
o.append(lathe([(.012,-.075),(.006,-.03),(.003,-.01)],10).col('e8d9b8').pbr(.6)); prefab('star',o,[Cy(0,0,0,.07,.03,90)],.05,snd='tick')
# ------------------------------------------------------------------ rolling stock, +z forward, y=0 on the rail head
def wheels(zs,r=.0085,c='2a2a2c'):
    o=[]
    for z in zs:
        for s in(-1,1): o+=[cyl(r,.004,14,.0006).rz(90).t(s*.0205+.002,r,z).col(c).pbr(.35,.5),cyl(r*.55,.0046,10,.0003).rz(90).t(s*.0208+.0023,r,z).col('9a1d1d').pbr(.4)]
        o.append(tube([(-.02,r,z),(.02,r,z)],.0015,5,cap=False).col('333336').pbr(.4,.6))
    return o
def bogie(c='17171a'): return [box(.030,.005,.092,.0015).t(0,.0125,0).col(c).pbr(.5)]+wheels((-.032,.032))+[box(.004,.003,.016,.0005).t(0,.011,s*.052).col(c).pbr(.5) for s in(-1,1)]
W=2048.;Hh=1024.
def side(x0,y0,w,h,l,ht,x,y): 
    o=[]
    for s in(1,-1): z=[-l/2,l/2] if s<0 else [l/2,-l/2]; o.append(Part([[s*x,y,z[0]],[s*x,y,z[1]],[s*x,y+ht,z[1]],[s*x,y+ht,z[0]]],[[0,1,2,3]],[[[x0/W,1-(y0+h)/Hh],[(x0+w)/W,1-(y0+h)/Hh],[(x0+w)/W,1-y0/Hh],[x0/W,1-y0/Hh]]],'print'))
    return o
RED='b0161c'; GLD='d2a548'
en=wheels((-.034,-.012,.010),.0105)+wheels((.036,),.0070)+[box(.034,.006,.104,.001).t(0,.0150,0).col('1a1a1d').pbr(.4),lathe([(0,-.036),(.0148,-.036),(.0148,.036),(.0160,.037),(.0160,.041),(.0125,.0435),(0,.0440)],18,35).rx(90).t(0,.0335,.012).col('17171a').pbr(.28,.35),
 box(.038,.034,.032,.0015).t(0,.0355,-.036).col(RED).pbr(.3),box(.044,.0035,.040,.0015).t(0,.0545,-.036).col('151517').pbr(.4),lathe([(.0045,0),(.0040,.012),(.0068,.020),(.0068,.0225),(.0045,.0225)],12,35).t(0,.046,.040).col('17171a').pbr(.3,.4),lathe([(.0058,0),(.0058,.004),(.0035,.008),(0,.0092)],12,60).t(0,.0475,.016).col(GLD).pbr(.22,.95),lathe([(.0046,0),(.0046,.005),(.0024,.008),(0,.0088)],12,60).t(0,.0475,-.006).col(GLD).pbr(.22,.95),cyl(.0040,.005,12,.0006).rx(90).t(0,.0400,.0555).col('fff0c8').pbr(.3,0,.9),
 extrude([(-.018,0),(.018,0),(.010,.012),(-.010,.012)],.010,.0008).rx(-24).t(0,.0035,.0560).col(RED).pbr(.4)]
for s in(-1,1):
    en+=[box(.0006,.013,.013,0).t(s*.0192,.0415,-.036).col('0a0a0c').pbr(.15),tube([(s*.0265,.0105,-.034),(s*.0265,.0105,.010)],.0013,5).col('c9c9cc').pbr(.25,.95),box(.006,.007,.018,.001).t(s*.0215,.017,.034).col('1a1a1d').pbr(.35)]
for z in(-.018,.006,.030): en.append(tube(np.stack([.0153*np.cos(np.linspace(0,2*pi,17)[:-1]),.0335+.0153*np.sin(np.linspace(0,2*pi,17)[:-1]),np.full(16,z)],-1),.0008,4,True).col(GLD).pbr(.25,.95))
prefab('engine',en,[B(0,.028,0,.044,.054,.115)],.25,snd='metal',train=0)
td=wheels((-.024,.024))+[box(.036,.005,.080,.001).t(0,.0140,0).col('1a1a1d').pbr(.4),box(.040,.026,.074,.002).t(0,.0300,0).col(RED).pbr(.3),box(.041,.0022,.075,.0008).t(0,.0400,0).col(GLD).pbr(.3,.8)]+[sphere(.0045,6,4,(1,.8,1)).t(R.uniform(-.013,.013),.0435+R.uniform(-.001,.003),R.uniform(-.030,.030)).col('0c0c0d').pbr(.5) for _ in range(20)]
prefab('tender',td,[B(0,.026,0,.040,.040,.080)],.15,snd='metal',train=1)
ww=bogie()+[box(.043,.028,.092,.0015).t(0,.0295,0).col('e7e2d4').pbr(.4),box(.044,.003,.094,.001).t(0,.0165,0).col('8d1a1c').pbr(.4),extrude([(-.0245,0),(.0245,0),(.017,.0065),(0,.0095),(-.017,.0065)],.097,.0008,50).t(0,.0435,0).col('9a1b1f').pbr(.4)]+side(1200,352,256,64,.088,.0225,.02175,.0185); prefab('wagonw',ww,[B(0,.028,0,.045,.050,.096)],.15,snd='metal',train=2)
wg=bogie()+[box(.043,.030,.100,.0015).t(0,.0305,0).col('17402c').pbr(.35),box(.045,.003,.102,.001).t(0,.0165,0).col('161616').pbr(.4),extrude([(-.0245,0),(.0245,0),(.0235,.003),(.012,.0070),(.010,.0112),(-.010,.0112),(-.012,.0070),(-.0235,.003)],.104,.0008,40).t(0,.0455,0).col('d8d2c2').pbr(.45)]+side(1200,416,256,64,.096,.0245,.02175,.0180); prefab('wagong',wg,[B(0,.028,0,.045,.052,.104)],.15,snd='metal',train=3)
sl=bogie()+[box(.040,.004,.096,.001).t(0,.0170,0).col('5e3a22').pbr(.6),box(.030,.012,.040,.004).t(0,.0270,-.018).col('7e1a1c').pbr(.4)]+[tube(bez([(s*.013,.021,-.036),(s*.013,.0205,.012),(s*.013,.024,.032),(s*.013,.033,.036),(s*.013,.036,.028)],4),.0013,5).col(GLD).pbr(.25,.95) for s in(-1,1)]; prefab('wagons',sl,[B(0,.020,0,.042,.036,.098)],.12,snd='metal',train=4)
# ------------------------------------------------------------------ ornaments; origin at the hanging point
def orn(name,parts,col,mass,snd='tick',**k): prefab('o_'+name,parts+[loop(-.004,.030)],col,mass,snd=snd,orn=1,**k)
cap=lambda y,r=.006:lathe([(r,0),(r,.007),(r*.6,.009),(0,.0092)],10,40).t(0,y,0).col('c9a24a').pbr(.25,.95)
def ballp(r,c,pm,n=22,m=14,mat='paint'): return sphere(r,n,m).t(0,-r-.012,0).m(mat).col(c).pbr(*pm)
cc=[lathe([(0,0),(.016,.0),(.0225,.026),(.0215,.0265)],22,30).col('c23a45').pbr(.35),lathe([(.0245,.026),(.026,.031),(.0225,.038),(.0165,.041),(.0170,.046),(.0125,.052),(.0065,.0555),(0,.057)],20,50).col('e06a78').pbr(.55)]
cc[0].cfn(lambda v,c:c*(.72+.4*(np.sin(np.arctan2(v[:,0],v[:,2])*11)>0))[:,None]); cc+=[box(.0022,.0022,.0022,0).ry(R.random()*90).t(.018*sin(a)*q,.0445+.012*(1-q),.018*cos(a)*q).col(c).pbr(.2,.3) for a,q,c in [(R.random()*6.28,R.uniform(.3,.98),R.choice(['fff0f0','f7d26a','ffffff','ff9aa8'])) for _ in range(16)]]
orn('cupcake',[p.t(0,-.066,0) for p in cc],[Cy(0,-.038,0,.024,.056)],.03,'tick')
tr=[(0,.0),(.010,-.018),(.017,-.030),(.010,-.032),(.022,-.052),(.030,-.064),(.018,-.066),(.030,-.086),(.042,-.103),(.012,-.104),(.012,-.122),(-.012,-.122),(-.012,-.104),(-.042,-.103),(-.030,-.086),(-.018,-.066),(-.030,-.064),(-.022,-.052),(-.010,-.032),(-.017,-.030),(-.010,-.018)]
def felt(poly,t,c,st,ang=60,res=.0021,tris=620,w=.013):
    p=np.array(poly[::-1] if area2(np.array(poly))<0 else poly,float); a=[]
    for i in range(len(p)): q0,q1,q2,q3=p[i-1],p[i],p[(i+1)%len(p)],p[(i+2)%len(p)]; a+=[q1,.5*(q1+q2)+.0625*(q1+q2-q0-q3)]
    p=np.array(a); n=len(p); e=np.roll(p,-1,0)-p
    def f(X):
        q=X[...,None,:2]-p; k=np.clip((q*e).sum(-1)/(e*e).sum(-1),0,1); d=np.linalg.norm(q-e*k[...,None],axis=-1).min(-1); y=X[...,1:2]; c1=(p[:,1]<=y)!=(np.roll(p,-1,0)[:,1]<=y); xi=p[:,0]+(y-p[:,1])*e[:,0]/np.where(e[:,1]==0,1e-12,e[:,1]); ins=(c1&(X[...,0:1]<xi)).sum(-1)%2==1; s=np.where(ins,-d,d); u=np.clip(-s/w,0,1); return np.where(s>0,np.maximum(s,np.abs(X[...,2])-.0004),np.maximum(s,np.abs(X[...,2])-(.0004+t/2*np.sqrt(np.maximum(0,1-(1-u)**2))))),None
    lo=p.min(0)-.004; hi=p.max(0)+.004; P=sdf(f,(*lo,-t/2-.004),(*hi,t/2+.004),res,tris); P.m('knit').col(c); s=offset(p,-.0036); zz=t/2*np.sqrt(1-(1-.0036/w)**2)+.0002
    return [P]+[tube([A(*s[i],z*zz),A(*(s[i]*.45+s[(i+1)%n]*.55),z*zz)],.0006,4,cap=False).col(st).pbr(.8) for i in range(0,n,2) for z in(1,-1)]
orn('tree',felt(tr,.016,'0f4f33','d9c9a2'),[B(0,-.075,0,.055,.09,.014),B(0,-.02,0,.02,.04,.014)],.02,'soft')
ht=[(0,-.012),(.010,-.002),(.024,.0),(.035,-.010),(.035,-.025),(.022,-.044),(0,-.066),(-.022,-.044),(-.035,-.025),(-.035,-.010),(-.024,.0),(-.010,-.002)]
orn('heart',[p.t(0,-.006,0) for p in felt(ht,.020,'a90f18','f0d9c0')]+[cyl(.0035,.002,8,.0005).rx(90).t(0,-.032,.011).col('f2e6cf').pbr(.5)],[B(0,-.030,0,.062,.036,.018),B(0,-.052,0,.030,.026,.016)],.02,'soft')
hb=[p.s_(1.75,1.75,1.5).t(0,-.022,0) for p in felt(ht,.020,'8e0e16','f0d9c0')]; bow=[tube(bez([(0,-.030,.008),(s*.022,-.012,.012),(s*.034,.010,.006),(s*.014,.006,.010),(0,-.026,.012)],5),.004,6,flat_=.35).col('c4161f').pbr(.6) for s in(-1,1)]; orn('heartbig',hb+bow,[B(0,-.065,0,.11,.06,.03),B(0,-.10,0,.055,.045,.026)],.05,'soft')
orn('gold',[ballp(.030,'c98f3a',(.20,1,0,0)),cap(-.014)],[Sp(0,-.042,0,.030)],.03); orn('red',[ballp(.028,'8e0d15',(.12,.55,0,0)),cap(-.014)],[Sp(0,-.040,0,.028)],.03); orn('silver',[ballp(.026,'d9d6d0',(.16,1,0,0)),cap(-.014)],[Sp(0,-.038,0,.026)],.03)
def printball(r,x0,y0,w,h,rep,hood=None):
    p=ballp(r,[1,1,1],(.8,0,0,0),24,14,'print'); q=p.uv.copy(); g=sphere(1,24,14); u=g.uv; ua=u[...,0]/(2*pi); va=u[...,1]/pi; f=(ua*rep); f0=np.floor(f.min(1,keepdims=True)+1e-4); f=np.clip(f-f0,0,1); p.uv=np.stack([(x0+1+f*(w-2))/W,1-(y0+1+(1-np.clip(va,0,1))*(h-2))/Hh],-1); return p
orn('check',[printball(.030,1424,0,128,128,6),cap(-.014)],[Sp(0,-.042,0,.030)],.03,'soft'); orn('knitblue',[printball(.034,1424,128,256,128,3),cap(-.014,.004)],[Sp(0,-.046,0,.034)],.03,'soft')
kr=printball(.031,1424,128,256,128,3); kr.cfn(lambda v,c:c*0+lin('e8463c')*1.0); orn('knitred',[kr,lathe([(.0315,-.036),(.031,-.026),(.024,-.017),(.012,-.010),(.006,-.002),(.010,.006)],18,60).m('knit').col('b8161c')],[Sp(0,-.043,0,.032)],.03,'soft')
gl=ballp(.032,'f0e2c2',(.04,0,0,.18),22,14,'glass'); fl=[box(.0040,.0004,.0030,0).rx(R.uniform(0,180)).ry(R.uniform(0,180)).t(*(A(*d)*R.uniform(.35,.85)*.030/np.linalg.norm(d)+A(0,-.044,0))).col('e2b75c').pbr(.25,.9) for d in rg.normal(size=(26,3))]; orn('glass',fl+[gl,cap(-.014)],[Sp(0,-.044,0,.032)],.03,'glass')
dr=lathe([(0,-.080),(.004,-.076),(.014,-.062),(.0225,-.045),(.0235,-.036),(.018,-.024),(.007,-.014),(.004,-.010)],20,60).col('cfc2a8').pbr(.14,.92); dr.cfn(lambda v,c:c*(.55+.6*(rg.random((len(v),1))>.35))); orn('drop',[dr,cap(-.013,.005)],[Sp(0,-.042,0,.023)],.03,'glass')
sc=[]
for i in range(58):
    t=i/57; y=-.010-.058*t; r=.0175*np.sin(pi*min(1,.18+.80*t))**.7; a=i*2.39996; q=box(.0085,.0018,.0105,.0008).rx(-38+20*t).t(0,0,r*.75).ry(np.degrees(a)).t(0,y,0).col('6b4527').tint(.8+.5*R.random()).pbr(.75); sc.append(q)
orn('cone',sc+[lathe([(0,-.066),(.007,-.058),(.010,-.035),(.006,-.012),(0,-.010)],8,70).col('3d2615').pbr(.8)],[Cy(0,-.040,0,.017,.056)],.02,'tick')
def santa(X):
    y=X[...,1]; h=np.linalg.norm((X-A(0,-.046,.0)),axis=-1)-.0165; bd=np.linalg.norm((X-A(0,-.078,0))/A(1,1.1,.85),axis=-1)-.0215; r=np.hypot(X[...,0],X[...,2]); hat=np.maximum(r-(.0175*np.clip((-.006-y)/.036,0,1)**.8+.001),np.maximum(-.042-y,y+.006)); trim=np.hypot(r-.0150,y+.040)-.0048; bear=np.linalg.norm((X-A(0,-.061,.008))/A(.95,1.15,.75),axis=-1)-.0145; arm=np.minimum(np.linalg.norm((X-A(.020,-.074,.006))/A(1,1.5,1),axis=-1)-.0070,np.linalg.norm((X-A(-.020,-.074,.006))/A(1,1.5,1),axis=-1)-.0070); leg=np.minimum(np.linalg.norm((X-A(.009,-.104,.004))/A(1,1.6,1),axis=-1)-.0075,np.linalg.norm((X-A(-.009,-.104,.004))/A(1,1.6,1),axis=-1)-.0075); D=np.stack([smin(smin(bd,arm,.004),leg,.003),h,smin(hat,hat,.001),trim,bear],0); return D.min(0),D.argmin(0)
def colored(fn,lo,hi,res,tris,pal,extra=None):
    p=sdf(fn,lo,hi,res,tris); ix=fn(p.v)[1]; c=np.stack([lin(q) for q in pal])[ix]; p.c[:,:3]=c; p.pbr(.85); (extra and extra(p,ix)); return p
def sx(p,ix):
    y=p.v[:,1]; q=(ix==0)&(y<-.100); p.c[q,:3]=np.where((np.floor(y[q]*260)%2==0)[:,None],lin('b8161c'),lin('eee6da')); q=(ix==0)&(np.abs(y+.086)<.0035); p.c[q,:3]=lin('1a1412')
s1=colored(santa,(-.032,-.120,-.026),(.032,.0,.028),.0024,1500,['b8161c','e7b598','b8161c','f1ebe0','f1ebe0'],sx); orn('santa',[s1,sphere(.0030,8,6).t(0,-.0495,.0172).col('d98a70').pbr(.6)]+[sphere(.0014,6,4).t(q*.006,-.0445,.0155).col('120c0a').pbr(.2) for q in(-1,1)],[B(0,-.062,0,.040,.105,.034)],.03,'soft')
def snowm(X):
    r=np.hypot(X[...,0],X[...,2]); y=X[...,1]; D=np.stack([smin(np.linalg.norm(X-A(0,-.070,0),axis=-1)-.0205,np.linalg.norm(X-A(0,-.040,0),axis=-1)-.0150,.003),np.maximum(np.minimum(np.maximum(r-.0095,np.maximum(-.030-y,y+.010)),np.maximum(r-.0165,np.maximum(-.030-y,y+.0275))),-9),np.hypot(r-.0125,y+.0525)-.0038]); return D.min(0),D.argmin(0)
s2=colored(snowm,(-.026,-.094,-.026),(.026,-.006,.026),.0022,1100,['f1efe9','15151a','b8161c']); nose=lathe([(.0020,0),(.0011,.006),(0,.010)],7,60).rx(90).t(0,-.041,.0145).col('e0752a').pbr(.6); orn('snowman',[s2,nose]+[sphere(.0015,6,4).t(*q).col('0f0d0d').pbr(.2) for q in((.005,-.036,.0140),(-.005,-.036,.0140),(0,-.064,.0200),(0,-.073,.0205))],[Cy(0,-.052,0,.019,.082)],.03,'soft')
gb=[box(.040,.052,.012,.003).t(0,-.036,0).col('c9c3b4').pbr(.45),Part([[-.0185,-.0605,.0062],[.0185,-.0605,.0062],[.0185,-.0115,.0062],[-.0185,-.0115,.0062]],[[0,1,2,3]],[[[1200/W,1-256/Hh],[1420/W,1-256/Hh],[1420/W,1],[1200/W,1]]],'print')]; orn('gameboy',gb,[B(0,-.036,0,.040,.052,.012)],.03,'plastic')
F=[]
for s in(1,-1): q=grid(lambda U,V:np.stack([(U-.5)*.034*s,-.008-.0245*(1-V),.0006*s+.0028*np.sin(U*s*5+1)*(1-V*.4)],-1),6,2); q.uv=np.stack([(1201+q.uv[...,0]*126)/W if s>0 else (1201+q.uv[...,0]*126)/W,1-(256+1+(1-q.uv[...,1])*94)/Hh],-1); F.append(q.m('print'))
prefab('o_flag',F,[B(0,-.020,0,.034,.026,.003)],.004,snd='tick',orn=1)
bell=lathe([(.0205,-.052),(.0195,-.050),(.0165,-.040),(.0140,-.024),(.0100,-.013),(.004,-.0085),(0,-.008)],20,60).col('c9953c').pbr(.18,1); bi=lathe([(.019,-.0515),(.0150,-.038),(.012,-.022),(0,-.014)],16,60).flip().col('6b4a18').pbr(.4,.9); orn('bell',[bell,bi,sphere(.0050,8,6).t(0,-.051,0).col('a87428').pbr(.3,.9)],[Cy(0,-.030,0,.017,.046)],.04,'bell')
clog=colored(lambda X:(np.maximum(smin(np.linalg.norm((X-A(0,-.048,.010))/A(.85,.72,1.5),axis=-1)-.0145,np.linalg.norm((X-A(0,-.046,-.012))/A(.85,.9,1.1),axis=-1)-.0140,.008),-(np.linalg.norm((X-A(0,-.036,-.011))/A(.75,1,1),axis=-1)-.0118)),np.zeros(X.shape[:-1],int)),(-.018,-.066,-.032),(.018,-.026,.038),.0024,900,['a9161d']); orn('clog',[clog],[B(0,-.049,.002,.024,.022,.050)],.02,'wood')
prefab('bead',[sphere(1,8,6).col('d8a94e').pbr(.22,.95)],[],0)
# ------------------------------------------------------------------ chandelier: origin at the ceiling
C=[]; cup=lathe([(.004,-.075),(.016,-.070),(.022,-.058),(.026,-.040),(.050,-.022),(.056,-.004),(.056,0)],30,50).col('a7a39b').pbr(.22,.95); cup.cfn(lambda v,c:c*(1-.45*(np.cos(np.arctan2(v[:,0],v[:,2])*15)>.2)*((v[:,1]<-.006)&(v[:,1]>-.05)))[:,None]); C.append(cup)
Y=-.262; RB=.150   # band height and radius
C.append(tube([(0,-.07,0),(0,-.155,0)],.0032,8).col('8c887f').pbr(.25,.95))
def link(y,h,w,a,r=.0014): t=np.linspace(0,2*pi,13)[:-1]; return tube(np.stack([w*np.sin(t),y+h*np.cos(t),0*t],-1),r,5,True).ry(a).col('9c988f').pbr(.22,.95)
C+=[link(-.166,.013,.0075,0,.0018)]+[link(-.186-.0125*i,.0085,.0045,90*(i%2)+90) for i in range(5)]
for i in range(18): a=i*2*pi/18; p=bez([(.006*sin(a),-.236,.006*cos(a)),(.055*sin(a),-.249,.055*cos(a)),(RB*.98*sin(a),Y+.010,RB*.98*cos(a))],4); C.append(tube(p,.0011,4,cap=False).col('b9b4a8').pbr(.25,.9))
for r,y0,h in((RB,Y,.020),(.112,Y-.058,.008),(.074,Y-.112,.007)):
    b=lathe([(r-.002,0),(r+.0018,0),(r+.0030,h*.18),(r+.0014,h*.30),(r+.0014,h*.70),(r+.0030,h*.82),(r+.0018,h),(r-.002,h),(r-.002,0)],60,35).t(0,y0,0).col('8a7d68').pbr(.3,.9); b.cfn(lambda v,c:c*(1-.5*(np.cos(np.arctan2(v[:,0],v[:,2])*30)>.35)*(np.abs(v[:,1]-y0-h/2)<h*.22))[:,None]); C.append(b)
def drop(p,r,h,a): return lathe([(0,-h),(r,-h*.36),(r*.62,-h*.08),(0,0)],5,12).ry(a).t(*p).m('crystal').col('fff3df').pbr(.03,0,.55,.5)
def rbead(p,r,a=0): return lathe([(0,-r),(r*.88,-r*.45),(r*.88,r*.45),(0,r)],6,12).ry(a).t(*p).m('crystal').col('fff3df').pbr(.03,0,.55,.5)
for r,y,n,rows,h in((RB,Y,40,2,.050),(.112,Y-.056,30,1,.056),(.074,Y-.110,20,1,.058)):
    for i in range(n):
        a=i*2*pi/n
        for j in range(rows): C.append(rbead((r*sin(a+j*pi/n),y-.008-.0135*j,r*cos(a+j*pi/n)),.0066,np.degrees(a)))
        C.append(drop((r*sin(a),y-.0135*rows-.002,r*cos(a)),.0068,h,np.degrees(a)))
for i in range(9): a=i*2*pi/9; q=.036 if i<6 else .0; C.append(drop((.034*sin(a*1.5) if i<6 else .012*sin(a),Y-.165,.034*cos(a*1.5) if i<6 else .012*cos(a)),.0068,.056,0))
for i in range(3): a=i*2*pi/3+.5; C+=[lathe([(0,-.050),(.009,-.045),(.0135,-.032),(.011,-.016),(.006,-.004)],14,70).t(.048*sin(a),Y-.028,.048*cos(a)).m('bulb').col('fff0d2').pbr(.3,0,1),cyl(.007,.030,12,.001).t(.048*sin(a),Y-.034,.048*cos(a)).col('d8d2c4').pbr(.4)]
C.append(tube([(.048*sin(i*2*pi/3+.5),Y+.002,.048*cos(i*2*pi/3+.5)) for i in range(3)],.0022,5,True).col('8a857a').pbr(.3,.9))
add('lamp',C,[Cy(0,Y-.045,0,.150,.110),Cy(0,Y-.150,0,.085,.120),Cy(0,-.165,0,.008,.14)],2.6,(.448,.402,2.5895),0,snd='chandelier',ball=1,light=1,use='lamp',com=[0,Y-.07,0]); add('lampcord',[tube([Wd_ for Wd_ in [(.045,-.012,-.030),(.02,-.006,-.18),(-.02,-.010,-.392),(-.03,-.06,-.397),(-.035,-.09,-.395)]],.0028,6).col('d9d0be').pbr(.5)],[],0,(.448,.402,2.5895),180,static=1)
# ------------------------------------------------------------------ crystal wall sconce with its cord and switch
S=[extrude([(-.02,-.03),(.02,-.03),(.02,.04),(-.02,.04)],.006,.002).t(0,0,.003).col('a99c80').pbr(.3,.9)]; t=np.radians(np.linspace(-88,88,25)); rs=.075; hb=sweep([(-.001,-.0065),(.0015,-.0065),(.0015,.0065),(-.001,.0065)],np.stack([rs*np.sin(t),0*t,.004+rs*.85*np.cos(t)],-1),(0,1,0),ang=60).col('b9a67c').pbr(.28,.95); hb.cfn(lambda v,c:c*(1-.55*(np.cos(v[:,0]*420+v[:,2]*200)>.3)*(np.abs(v[:,1])<.005))[:,None]); S.append(hb)
disc=lambda p,r=.0055:lathe([(0,-.0022),(r*.7,-.0018),(r,0),(r*.7,.0018),(0,.0022)],8,12).rx(90).t(*p).m('crystal').col('e9edf2').pbr(.04,0,.10,.6)
for i in range(13):
    a=np.radians(-84+14*i); x,z=rs*sin(a),.004+rs*.85*cos(a); n=int(3+3.4*cos(a)); S+=[disc((x,-.012-.0118*j,z+.001)) for j in range(n)]
for i in range(6):
    a=np.radians(-75+30*i); x,z=rs*sin(a),.004+rs*.85*cos(a); S.append(tube(bez([(x*.35,.006,.012),(x*.6,.055,z*.55),(x*1.02,.066,z*.95),(x*1.12,.048,z*1.05)],5),.0013,5).col('b9a67c').pbr(.25,.95)); S+=[disc((x*1.12,.040-.0118*j,z*1.05)) for j in range(4)]
S+=[lathe([(0,-.030),(.010,-.025),(.013,-.012),(.008,.004)],12,70).t(0,.004,.036).m('bulb').col('fff0d2').pbr(.3,0,1),cyl(.008,.018,10,.001).t(0,.004,.036).col('e8e2d2').pbr(.4)]
cd=bez([(0,-.03,.010),(.006,-.20,.007),(.012,-.36,.008),(.016,-.40,.026),(.018,-.47,.012),(.020,-.60,.012)],6); S+=[tube(cd,.0022,6).col('e9e4d6').pbr(.45),box(.018,.050,.013,.004).t(.0205,-.618,.013).col('f0ece0').pbr(.35),box(.007,.016,.004,.0015).t(.0205,-.612,.0195).col('dcd8cc').pbr(.3),tube([(.020,-.64,.012),(.022,-.95,.010)],.0022,6).col('e9e4d6').pbr(.45)]
add('sconce',S,[B(0,0,.035,.15,.13,.07)],.4,(2.586,.003,1.62),180,snd='chandelier',wall=1,use='sconce')
if __name__=='__main__': save('tree',L)
