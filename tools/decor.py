from gk import *
import random
R=random.Random(7); rg=np.random.default_rng(7); L=[]
def add(*a,**k): x=Asset(*a,**k); L.append(x); return x
def leaf(l,w,curl=.25,fold=.35,nu=2,nv=5,mat='leaf'):   # lies along +z, up = +y
    def g(U,V):
        t=V; prof=np.sin(pi*np.clip(t,0,1)**.86)**.66; x=(U*2-1); y=fold*np.abs(x)*w*.5*prof-curl*l*t**2; return np.stack([x*w/2*prof,y,l*t],-1)
    P=grid(g,nu*2,nv); P.m(mat).a(75); return P
def aim(p,pos,d,up=(0,1,0),roll=0):   # rotate +z to direction d
    d=A(*d); d=d/np.linalg.norm(d); u=A(*up); s=np.cross(u,d); 
    if np.linalg.norm(s)<1e-4: s=np.cross(A(1,0,0),d)
    s/=np.linalg.norm(s); v=np.cross(d,s); M=np.stack([s,v,d],1); 
    if roll: p.rz(roll)
    return p.R(M).t(*pos)
# ------------------------------------------------------------------ rubber plant in a woven pot
def plant():
    o=[]; pot=lathe([(.105,0),(.118,.02),(.128,.10),(.136,.20),(.140,.262),(.146,.272),(.140,.283),(.128,.276),(.126,.235)],36,50).m('wicker').col('7c5a46'); pot.uv=pot.uv*A(1,1); o.append(pot); o.append(lathe([(0,.004),(.105,0)],24).flip().m('wicker').col('4a3428')); o.append(lathe([(.13,.236),(.07,.243),(0,.247)],20,70).m('paint').col('2a1c14').pbr(.95))
    for i in range(5): a=i*1.26; o.append(tube([(0.13*cos(a),.262,.13*sin(a)),(.142*cos(a+.10),.300,.142*sin(a+.10)),(.13*cos(a+.2),.262,.13*sin(a+.2))],.004,5).m('wicker').col('7c5a46')) if i<2 else None
    S=[((.02,0),[(.03,.40,.02),(.06,.62,.04),(.08,.80,.01)]),((-.03,.02),[(-.05,.38,.06),(-.10,.54,.11),(-.14,.68,.13)]),((.0,-.03),[(.02,.42,-.07),(-.02,.62,-.10),(-.04,.88,-.07)]),((.04,.03),[(.11,.36,.09),(.19,.47,.14),(.26,.55,.19)]),((-.04,-.02),[(-.12,.38,-.05),(-.23,.52,-.05),(-.36,.60,-.02)]),((.03,.04),[(.08,.33,.15),(.16,.33,.25),(.23,.22,.31)]),((0,.05),[(-.02,.35,.13),(-.06,.43,.21),(-.08,.45,.29)]),((.05,0),[(.16,.40,-.03),(.27,.54,-.04),(.35,.66,-.02)]),((-.05,.0),[(-.15,.33,.05),(-.25,.37,.09),(-.32,.34,.12)]),((.01,.02),[(.05,.40,.06),(.02,.56,.10),(.04,.70,.13)]),((.02,-.02),[(.10,.42,-.06),(.17,.60,-.06),(.21,.76,-.05)]),((-.01,.04),[(.02,.33,.12),(.05,.36,.20),(.09,.33,.27)]),((-.02,-.03),[(-.08,.40,-.08),(-.13,.60,-.07),(-.20,.77,-.05)])]
    for (x,z),pts in S:
        P=bez([(x,.24,z)]+pts,6); n=len(P); r=np.linspace(.0072,.0040,n); s=tube(P,r,6).m('paint').col('6b4a35').pbr(.75); s.cfn(lambda v,c:c*(1+.25*np.sin(v[:,1]*260)[:,None])); o.append(s)
        d=P[-1]-P[-3]; d/=np.linalg.norm(d)
        for t,k,sz in((1.0,7,1.0),(.80,5,1.02),(.58,3,.9)):
            i=min(n-1,int(t*(n-1))); p=P[i]; b=R.random()*6.28; e=np.cross(d,A(.3,.9,.2)); e/=np.linalg.norm(e); f=np.cross(d,e)
            for j in range(k):
                a=b+j*2*pi/k+R.uniform(-.3,.3); q=(e*cos(a)+f*sin(a)); up_=.45 if t==1 else .12; w=q*(1-up_*.4)+d*up_*(.5 if j%2 else 1.0)+A(0,R.uniform(-.15,.22),0)
                if p[1]<.36: w=w+A(0,.4,0)
                w/=np.linalg.norm(w); l=R.uniform(.095,.132)*sz; pet=.016; o.append(tube([p,p+w*pet],.0022,4,cap=False).m('paint').col('7d8a4a').pbr(.6)); q2=aim(leaf(l,l*.60,R.uniform(.08,.34),R.uniform(.20,.45),1,6),p+w*pet*.9,w,(0,1,0)); q2.col([1,1,1]).tint(R.uniform(1.0,1.6)); q2.pm[:,3]=np.linspace(0,1,len(q2.v)); o.append(q2)
        o.append(tube([P[-1],P[-1]+d*.03],[.004,.001],5,cap=False).m('paint').col('a03a30').pbr(.4))
    return o
add('plant',plant(),[Cy(0,.14,0,.138,.28),B(0,.55,0,.34,.42,.32)],3.2,(.375,.335,.6005),20,snd='wicker',fr=.7,com=[0,.13,0],soft=1)
# ------------------------------------------------------------------ wicker basket full of chargers
def basket():
    o=[]; k=28; pr=[(.085,.0),(.108,.012),(.118,.05),(.128,.12),(.138,.185),(.143,.198)]; w=lathe(pr,k,60).m('wicker').col('b5733f').s_(1.18,1,1); w.uv=w.uv*1.0; o.append(w); inn=lathe([(a-.006,b) for a,b in pr],k,60).flip().m('wicker').col('8a5630').s_(1.18,1,1); o.append(inn); o.append(lathe([(0,.012),(.10,.012)],20).flip().flip().m('wicker').col('7a4c2b').s_(1.18,1,1)); o.append(lathe([(.10,.0),(0,.0)],20).m('wicker').col('7a4c2b').s_(1.18,1,1).flip())
    for ph in(0,pi):   # braided rim
        t=np.linspace(0,2*pi,97)[:-1]; o.append(tube(np.stack([1.18*(.143+.005*cos(t*16+ph))*sin(t),.200+.0055*sin(t*16+ph),(.143+.005*cos(t*16+ph))*cos(t)],-1),.0052,5,True).m('wood').col('b06d3a'))
    t=np.linspace(-.08*pi,1.08*pi,36); hp=np.stack([.163*cos(t),.175+.27*np.maximum(-.25,sin(t)),0*t],-1); 
    for ph in(0,2.1,4.2): o.append(tube(hp+np.stack([.0055*cos(np.arange(36)*.9+ph)*cos(t),.0055*cos(np.arange(36)*.9+ph)*sin(t),.0055*sin(np.arange(36)*.9+ph)],-1),.0055,5).m('wood').col('b06d3a'))
    for i,(x,y,z,rx,ry,rz,s) in enumerate(((-.02,.175,.01,18,20,14,(.115,.045,.060)),(.06,.165,-.05,-8,70,-10,(.10,.032,.05)),(-.08,.150,-.03,10,-40,5,(.085,.035,.048)),(.05,.150,.06,0,12,0,(.09,.03,.05)))): o.append(box(*s,.006).rx(rx).ry(ry).rz(rz).t(x,y,z).col('121213').pbr(.42))
    for i in range(9):
        c=A(R.uniform(-.06,.06),R.uniform(.11,.165),R.uniform(-.04,.04)); r=R.uniform(.05,.088); m=30; t=np.linspace(0,R.uniform(1.6,3.2)*2*pi,m); T_=A(R.uniform(-.5,.5),1,R.uniform(-.5,.5)); q=np.stack([c[0]+r*1.15*cos(t)*(1+.1*sin(t*2.3+i)),c[1]+.014*sin(t*1.7+i)+.012*t/6,c[2]+r*sin(t)*(1+.1*cos(t*1.9))],-1); o.append(tube(q,.0024,5,cap=False).col('0e0e0f').pbr(.45))
    return o
add('basket',basket(),[B(0,.008,0,.22,.016,.19)]+[B(.150*cos(a),.10,.128*sin(a),.022 if abs(cos(a))>.9 else .11,.19,.022 if abs(sin(a))>.9 else .10,0,np.degrees(-a)*0) for a in(0,pi)]+[B(0,.10,.128*s,.24,.19,.022) for s in(-1,1)]+[B(0,.09,0,.20,.10,.17)],2.4,(2.835,4.135,0),6,snd='wicker',fr=.7,com=[0,.06,0])
# ------------------------------------------------------------------ celadon vase with brick flowers
v=lathe([(0,.003),(.045,0),(.052,.006),(.060,.05),(.074,.12),(.079,.165),(.073,.21),(.052,.245),(.040,.262),(.039,.280),(.052,.300),(.054,.306),(.048,.306),(.034,.282),(.033,.24)],32,60).col('8fa07a').pbr(.22); v.cfn(lambda p,c:c*(1-.35*np.exp(-((np.sin(np.arctan2(p[:,0],p[:,2])*3+p[:,1]*22))/.25)**2)*smooth(.03,.08,p[:,1])*smooth(.23,.17,p[:,1]))[:,None]); vs=[v]
for i in range(6):   # raised bamboo leaves
    a=i*pi/3; t=np.linspace(0,1,8); y=.045+.15*t; rr=np.interp(y,[0,.05,.12,.165,.21],[.052,.060,.074,.079,.073])+.001; an=a+.25*sin(t*3); vs.append(tube(np.stack([rr*sin(an),y,rr*cos(an)],-1),.0050*sin(np.clip(t,.04,.96)*pi)**.7,5).col('a3b48c').pbr(.25))
vs.append(tube(bez([(.040,.275,0),(.075,.290,0),(.092,.262,0),(.086,.215,0),(.070,.196,0)],6),[.0075]*25,8,flat_=1.4).col('8fa07a').pbr(.22))
def brickflower(kind,p0,p1,col):
    o=[tube(bez([p0,(A(*p0)+A(*p1))/2+A(R.uniform(-.02,.02),0,R.uniform(-.02,.02)),p1],5),.0038,6).col('2f7a3a').pbr(.3)]; d=A(*p1)-A(*p0); d/=np.linalg.norm(d)
    if kind=='y':
        for i in range(5): a=i*2*pi/5; q=leaf(.036,.034,-.35,.5,1,3,'paint').col(col).pbr(.28); o.append(aim(q,p1,A(cos(a),.75,sin(a))+d*.4))
        o.append(sphere(.010,8,6).t(*p1).t(0,.008,0).col('5a3a1e').pbr(.4))
    elif kind=='b':
        for i in range(9): a=i*2.4; h=i*.006; r=.016*np.sqrt(1-i/11); q=box(.013,.011,.013,.002).ry(R.uniform(0,90)).t(p1[0]+r*cos(a),p1[1]-.02+h,p1[2]+r*sin(a)).col(col[i%len(col)]).pbr(.28); o.append(q)
    else:
        for i in range(6): t=i/5; q=leaf(.03*(1-.4*t),.012,.2,.3,1,2,'paint').col(col).pbr(.28); c=A(*p0)*(1-(.5+.5*t))+A(*p1)*(.5+.5*t); a=i*2.2; o.append(aim(q,c,A(cos(a),.9,sin(a))))
    return o
vs+=flat([brickflower('y',(.01,.27,.0),(-.025,.372,.025),'d9a53a'),brickflower('y',(-.01,.27,.01),(-.055,.335,.03),'e0b347'),brickflower('b',(.0,.27,-.01),(.02,.440,.0),['8a1f3a','b3344e','5b2a7a','c9465a']),brickflower('b',(.012,.27,-.005),(.055,.405,-.02),['5b3a8a','8a1f3a','7f4aa0']),brickflower('l',(.01,.27,.01),(.105,.455,.02),'2aa08a'),brickflower('l',(0,.27,-.01),(-.02,.42,-.05),'1f8f5a'),brickflower('l',(.01,.27,0),(.07,.35,.05),'1b2a22'),brickflower('b',(-.005,.27,.0),(-.005,.425,.04),['c23a3a','1f3f8a','e0b347'])])
add('vase',vs,[Cy(0,.13,0,.074,.26),Cy(0,.285,0,.045,.05),B(.02,.37,0,.10,.13,.08)],1.6,(4.36,3.375,0),-60,snd='ceramic',fr=.6,com=[0,.10,0])
# ------------------------------------------------------------------ things on the coffee table
def jar(r,h,neck,c1,c2,n=28,bands=None):
    t=.0035; out=[(0,.001),(r*.86,0),(r,.010)]+([(r,h*.70),(r*.97,h*.78),(r*.80,h*.84),(r*.80,h*.865),(r*.84,h*.872),(r*.84,h*.905),(r*.80,h*.915),(r*.84,h*.93),(r*.84,h*.985),(r*.81,h)] if neck else [(r*1.04,h*.99),(r*1.03,h)]); inn=[(max(0,a-t),b if i>1 else .006) for i,(a,b) in enumerate(out)][::-1]; P=lathe(out+inn[1:-1]+[(0,.006)],n,55).m('jar'); 
    def g(v,c):
        y=v[:,1]/h; a=np.arctan2(v[:,0],v[:,2]); w=.5+.5*np.sin(a*5+3*np.sin(y*7+a*2)); w=smooth(.35,.65,w); q=lin(c1)[None]*w[:,None]+lin(c2)[None]*(1-w[:,None]); m=smooth(.78,.86,y)[:,None] if neck else 0; return q*(1-m)+m*.86
    P.cfn(g).pbr(.12,0,0,.62); 
    if neck: P.pm[:,3]=.62-.5*smooth(.78,.86,P.v[:,1]/h)
    return P
def tealight(y): return [cyl(.0185,.012,16,.0012).t(0,y,0).col('c9c9cc').pbr(.35,.9),lathe([(.0170,.0125),(.006,.0118),(0,.0122)],16).t(0,y,0).col('f3e3c4').pbr(.4,0,.35),tube([(0,y+.012,0),(.0006,y+.0175,0)],.0007,4).col('221a14').pbr(.9)]
def candle(name,r,h,neck,c1,c2,pos,yaw,**k): add(name,[jar(r,h,neck,c1,c2)]+tealight(.0065),[Cy(0,h/2,0,r,h)],.32 if neck else .22,pos,yaw,snd='glass',fr=.5,flame=[0,.0225,0],**k)
TB=.5381; RN=TB+.0032
candle('jar1',.0405,.142,1,'e48aa8','b59ad8',(1.910,1.605,RN),20,li=[.95,.55,.50]); candle('jar2',.0320,.092,0,'e2512c','f0a23c',(1.970,1.540,RN),0,li=[1,.42,.16]); candle('jar4',.0305,.088,0,'d8b9c9','d2566e',(2.063,1.527,RN),40,li=[1,.55,.42])
P=jar(.0445,.112,1,'d5e4ea','c3d9e4'); P.cfn(lambda v,c:np.where((np.abs(np.arctan2(v[:,0],v[:,2]))<.34*(1-smooth(.02,.062,v[:,1])*.92))[:,None]&((v[:,1]>.012)&(v[:,1]<.064))[:,None],lin('2196a8')[None],np.where((v[:,1]<.015)[:,None],lin('2a9db0')[None],c))); P.pm[:,3]=np.where(P.v[:,1]<.088,.86,.12); P.pm[:,0]=np.where(P.v[:,1]<.088,.55,.12); add('jar3',[P]+tealight(.0065),[Cy(0,.056,0,.0445,.112)],.34,(2.093,1.693,RN),-60,snd='glass',fr=.5,flame=[0,.0225,0],li=[.72,.86,.95])
pl=lathe([(0,.0035),(.050,.0030),(.054,0),(.058,0),(.060,.004),(.083,.0075),(.122,.0165),(.1245,.0180),(.1235,.0195),(.082,.0112),(.062,.0078),(.030,.0068),(0,.0066)],40,45).col('e9e6df').pbr(.16); add('plate',[pl],[Cy(0,.005,0,.075,.010),Cy(0,.0135,0,.122,.009)],.55,(1.740,1.426,TB+.0002),0,snd='ceramic',fr=.45)
ck=sdf(lambda X:(smin(np.linalg.norm((X-A(0,.010,0))/A(1.25,.72,.95),axis=-1)-.0165,np.linalg.norm(X-A(.012,.016,.004),axis=-1)-.0095,.008)+.0017*np.sin(X[...,0]*420)*np.sin(X[...,1]*390+1)*np.sin(X[...,2]*440),None),(-.032,-.012,-.028),(.032,.034,.028),.0032,700); ck.t(0,.001,0).cfn(lambda v,c:c*0+lin('e3b98c')*(1-.35*smooth(.004,-.003,v[:,1])[:,None])+.12*(rg.random((len(v),1))-.5)).pbr(.85); add('cookie',[ck],[Cy(0,.0125,0,.0185,.0205)],.03,(1.748,1.436,TB+.0092),30,snd='soft',fr=.8,use='eat')
rm=[box(.044,.017,.205,.006).col('17171a').pbr(.38),Part([[-.019,.00865,.098],[.019,.00865,.098],[.019,.00865,-.098],[-.019,.00865,-.098]],[[0,1,2,3]],[[[512/2048,1-512/1024],[656/2048,1-512/1024],[656/2048,1],[512/2048,1]]],'print')]; add('remote',rm,[B(0,0,0,.044,.017,.205)],.14,(2.349,1.617,RN+.0088),118,snd='plastic',fr=.5,use='tv')
bx=[box(.262,.052,.262,.0025).col('d9c277').pbr(.5),Part([[-.129,.0263,.129],[.129,.0263,.129],[.129,.0263,-.129],[-.129,.0263,-.129]],[[0,1,2,3]],[[[0,.5],[.25,.5],[.25,1],[0,1]]],'print')]
for r in(0,180): q=plane_=Part([[-.129,-.024,.1313],[.129,-.024,.1313],[.129,.024,.1313],[-.129,.024,.1313]],[[0,1,2,3]],[[[0,1-608/1024],[.25,1-608/1024],[.25,1-512/1024],[0,1-512/1024]]],'print'); bx.append(q.ry(r))
add('hvem',bx,[B(0,0,0,.262,.052,.262)],.85,(2.27,1.60,.326+.0265),172,snd='box',fr=.55)
def bookbox(w,h,d,col,y0,yh): 
    o=[box(w,h,d,.002).col(col).pbr(.5)]
    for r in(0,180): o.append(Part([[-w/2+.002,-h/2+.002,d/2+.0004],[w/2-.002,-h/2+.002,d/2+.0004],[w/2-.002,h/2-.002,d/2+.0004],[-w/2+.002,h/2-.002,d/2+.0004]],[[0,1,2,3]],[[[0,1-(y0+yh)/1024],[.25,1-(y0+yh)/1024],[.25,1-y0/1024],[0,1-y0/1024]]],'print').ry(r))
    return o
SH=.344+.0003
add('book1',bookbox(.235,.018,.170,'d8d0c2',816,48),[B(0,0,0,.235,.018,.170)],.5,(1.80,1.655,SH+.0092),181,snd='box',fr=.6); add('book2',bookbox(.225,.016,.160,'e4ded2',768,48),[B(0,0,0,.225,.016,.160)],.45,(1.803,1.655,SH+.0265),178,snd='box',fr=.6); add('book3',bookbox(.230,.014,.165,'e0dace',864,48),[B(0,0,0,.230,.014,.165)],.4,(1.799,1.652,SH+.0418),183,snd='box',fr=.6)
add('rummy',bookbox(.250,.050,.180,'7e1520',608,160),[B(0,0,0,.250,.050,.180)],.6,(1.83,1.655,SH+.0742),180,snd='box',fr=.55)
def wire(V,E,r,col,rough=.35,metal=.85,n=5): return [tube([V[a],V[b]],r,n,cap=False).col(col).pbr(rough,metal) for a,b in E]
def geo(r0,r1,h,n): V=[(0,0,0)]+[(r0*cos(i*2*pi/n),.35*h,r0*sin(i*2*pi/n)) for i in range(n)]+[(r1*cos((i+.5)*2*pi/n),h,r1*sin((i+.5)*2*pi/n)) for i in range(n)]; E=[(0,1+i) for i in range(n)]+[(1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i) for i in range(n)]+[(1+(i+1)%n,1+n+i) for i in range(n)]+[(1+n+i,1+n+(i+1)%n) for i in range(n)]; return V,E
V,E=geo(.075,.118,.085,6); add('wirebowl',wire(V,E,.0021,'c39a55'),[Cy(0,.020,0,.05,.04),Cy(0,.06,0,.105,.05)],.25,(1.815,1.62,.1146),12,snd='metal',fr=.4)
# ------------------------------------------------------------------ side table things
def bead(p,r,c='dfe6ee',pm=(.06,0,0,.55)): q=lathe([(0,-r),(r*.8,-r*.5),(r,0),(r*.8,r*.5),(0,r)],6,20).t(*p).m('crystal').col(c); q.pbr(*pm); return q
z=.6002
cb=[cyl(.030,.006,18,.001).col('b9a06a').pbr(.35,.8)]
for j,(rr,y,n) in enumerate(((.036,.010,16),(.042,.019,18),(.044,.029,19),(.043,.039,19),(.039,.049,17))): cb+=[bead((rr*cos(i*2*pi/n+j*.17),y,rr*sin(i*2*pi/n+j*.17)),.0056) for i in range(n)]
add('beadlight',cb+[q.t(0,.006,0) for q in tealight(0)],[Cy(0,.028,0,.046,.056)],.35,(.545,.515,z),0,snd='glass',fr=.5,flame=[0,.023,0],li=[1,.72,.42])
P=jar(.043,.118,1,'dfe9ea','e8eeee'); P.pm[:,3]=.10; sand=lathe([(.0385,.004),(.0385,.020),(.02,.026),(0,.024)],18,60).col('cdbb9a').pbr(.95); add('glassjar',[P,sand],[Cy(0,.059,0,.043,.118)],.4,(.60,.36,z),0,snd='glass',fr=.5)
ag=sdf(lambda X:(np.maximum(np.maximum(np.linalg.norm((X-A(0,.068,0))/A(1,1.18,1),axis=-1)-.040+.004*np.sin(np.arctan2(X[...,1]-.068,X[...,0])*7),np.abs(X[...,2])-.0075),-1e3),None),(-.052,.012,-.016),(.052,.125,.016),.0042,1100); ag.cfn(lambda v,c:lin('c8b6c4')[None]*(.45+.65*(.5+.5*np.sin(np.hypot(v[:,0],(v[:,1]-.068)/1.18)*620))[:,None])+lin('8a5a86')[None]*.25*smooth(.02,.0,np.hypot(v[:,0],v[:,1]-.068))[:,None]).m('crystal').pbr(.12,0,0,.25); st=sdf(lambda X:(np.linalg.norm((X-A(0,.012,0))/A(1.5,.62,.85),axis=-1)-.020+.004*np.sin(X[...,0]*210)*np.sin(X[...,2]*260),None),(-.04,-.004,-.025),(.04,.030,.025),.0042,500); st.cfn(lambda v,c:np.where((v[:,1]>.016)[:,None],lin('2f8f8a')[None],lin('2b3a5a')[None])*(.6+.8*rg.random((len(v),1)))).pbr(.35); add('agate',[ag,st],[B(0,.066,0,.078,.09,.016),B(0,.011,0,.055,.022,.034)],.35,(.455,.545,z),205,snd='glass',fr=.6)
V,E=geo(.052,.060,.075,6); V2=[(x*1.0,y+.012,q) for x,y,q in V[1:]]+[(0.032*cos(i*pi/3+.2),.125,.032*sin(i*pi/3+.2)) for i in range(6)]+[(.034*cos(i*pi/3),.004,.034*sin(i*pi/3)) for i in range(6)]; n=6; E2=[(i,(i+1)%n) for i in range(n)]+[(i,n+i) for i in range(n)]+[((i+1)%n,n+i) for i in range(n)]+[(n+i,n+(i+1)%n) for i in range(n)]+[(n+i,2*n+i) for i in range(n)]+[(n+i,2*n+(i+1)%n) for i in range(n)]+[(2*n+i,2*n+(i+1)%n) for i in range(n)]+[(i,3*n+i) for i in range(n)]+[(3*n+i,3*n+(i+1)%n) for i in range(n)]
add('wirelight',wire(V2,E2,.0020,'101010',.5,.4)+[cyl(.033,.005,18,.001).col('111111').pbr(.5,.3),cyl(.021,.020,16,.001).t(0,.005,0).col('151515').pbr(.5,.3)]+[q.t(0,.016,0) for q in tealight(0)],[Cy(0,.06,0,.060,.122)],.3,(.215,.575,z),0,snd='metal',fr=.5,flame=[0,.034,0],li=[1,.72,.42])
# ------------------------------------------------------------------ cushions
def roundpleat():   # velvet, gathered into a button on both sides
    def g(U,V):
        a=U*2*pi; e=np.clip(np.where(V<.5,V*2,2-V*2),0,1); s=np.where(V<.5,1,-1); rr=.196*np.sin(e*pi/2)**.88*(1+.012*np.sin(a*3+.7)); h=.061*np.sqrt(np.clip(1-e**3.4,0,1))*(1+.05*np.sin(a*2+1.1)); dim=.050*np.exp(-(e/.21)**1.5)
        ph=a*12+.55*np.sin(a*3+.4+s*.6)+.40*np.sin(a*5+2.1*s); cre=(1-np.abs(np.sin(ph)))**2.0; am=.0125*np.exp(-((e-.30)/.24)**2)+.0050*np.exp(-((e-.66)/.22)**2); var=.70+.30*np.sin(a*7+1.3)*np.sin(a*2+.6)
        return np.stack([rr*np.sin(a),s*(h-dim-cre*am*var),rr*np.cos(a)],-1)
    P=grid(g,196,28,cu=True); P.uv=P.uv*A(1.3,.8); P.flip(); P.m('velvet').col('cf9f92').a(80); b1=sphere(.0165,14,9,(1,.55,1)).t(0,.0165,0).m('velvet').col('cf9f92'); return [P,b1,b1.cp().s_(1,-1,1)]
pp=roundpleat(); add('cushround',pp,[Cy(0,0,0,.178,.110)],.55,(1.405,.640,.556),0,rx=20,ry=112,snd='cushion',fr=.9)
def cush(name,w,h,t,mat,col,pos,rx,ry,back=None,**k):
    f=pillow(w,h,t,16); f[0].m(mat); f[1].m(back or mat); [q.col(col) for q in f]; add(name,f,[B(0,0,0,w*.80,h*.80,t*.46),B(0,0,0,w*.95,h*.95,t*.16)],.5,pos,0,rx=rx,ry=ry,snd='cushion',fr=.9,**k)
cush('cushlinen',.46,.46,.155,'linen','d6d0c0',(1.150,.345,.672),-26,170,rz=24); f=L[-1].parts; 
for q in f: q.uv=q.uv*.46
cush('cushblue',.44,.44,.15,'cushblue',[1,1,1],(.36,2.06,.645),-22,78,back='linen',rz=-12); L[-1].parts[1].col('4a525c'); L[-1].parts[1].uv*=.44
cush('cushwhite',.42,.42,.15,'boucle','e2d2ba',(.40,2.285,.635),-24,62,rz=-16)
for q in L[-1].parts: q.uv*=.42
kn=grid(lambda U,V:np.stack([(U-.5)*.30,.004*np.sin(U*9)*np.sin(V*7)+.003,(V-.5)*.26],-1),10,8); kn.flip() if fnorm(kn).mean(0)[1]<0 else None; kn.uv=kn.uv*A(.30,.26); kn.m('knit').col('d8cbb8'); k2=kn.cp().t(0,-.006,0).flip().tint(.7); add('knitcloth',[kn,k2],[B(0,0,0,.29,.010,.25)],.12,(2.02,3.86,.487),-10,snd='soft',fr=.95)
# ------------------------------------------------------------------ window sill
jg=sdf(lambda X:(lambda a:(np.maximum(a,-(np.linalg.norm((X-A(.018,.185,0))/A(.9,1.4,.7),axis=-1)-.024)),None))(smin(smin(np.linalg.norm((X-A(-.005,.052,0))/A(1.05,1.0,.86),axis=-1)-.056,np.linalg.norm((X-A(.004,.125,0))/A(.78,1.25,.70),axis=-1)-.040,.045),smin(np.linalg.norm(X-A(.020,.168,0),axis=-1)-.026,np.linalg.norm((X-A(.052,.150,0))/A(1,.6,1),axis=-1)-.010,.02),.03)),(-.08,-.004,-.065),(.08,.205,.065),.0052,2200); jg.v[:,1]=np.maximum(jg.v[:,1],0); jg.cfn(lambda v,c:c*0+lin('cda978')*(.80+.28*np.abs(np.sin(v[:,1]*330+np.cos(np.arctan2(v[:,2],v[:,0])*9)*1.2))[:,None])).pbr(.30); tl=tube(bez([(-.030,.150,0),(-.062,.158,0),(-.080,.118,0),(-.070,.070,0),(-.050,.052,0)],6),np.interp(np.linspace(0,1,25),[0,.3,1],[.008,.0085,.0075]),8).col('c49f6e').pbr(.3)
add('jug',[jg,tl]+[sphere(.0055,8,6).t(.034,.160,s*.018).col('201812').pbr(.2) for s in(-1,1)],[Cy(0,.06,0,.056,.12),Cy(.005,.150,0,.034,.075)],.9,(1.285,4.405,.8005),20,snd='ceramic',fr=.5,use='jug')
def ledglass(h,r,ch): 
    g=lathe([(0,.001),(r*.95,0),(r,.006),(r,h),(r-.0028,h),(r-.0028,.007),(0,.006)],28,40).m('glass').col('9c9a92').pbr(.05,0,0,.22); c=lathe([(0,.007),(r*.80,.007),(r*.80,ch-.004),(r*.74,ch),(r*.3,ch-.006),(0,ch-.006)],24,45).col('ecd6a4').pbr(.55,0,.22); c.pm[:,2]=.10+.35*smooth(ch*.35,ch,c.v[:,1]); w=tube([(0,ch-.006,0),(0,ch+.012,0)],.001,5).col('3a2a1a'); return [g,c,w]
for i,(h,ch,e) in enumerate(((.150,.080,1.545),(.115,.062,1.655),(.125,.070,1.765))): add('led%d'%(i+1),ledglass(h,.044,ch),[Cy(0,h/2,0,.044,h)],.45,(e,4.405,.8005),0,snd='glass',fr=.5,flame=[0,ch+.012,0],li=[1,.70,.36],led=1)
# ------------------------------------------------------------------ bench top bits: cables, bricks, phone stand
P=[]
for i in range(4):
    m=34; t=np.linspace(0,(1.3+.4*i)*2*pi,m); r=.055+.018*i; P.append(tube(np.stack([r*1.7*cos(t)+.03*i,.004+.004*np.abs(np.sin(t*1.3+i))+.0015*i,r*.55*sin(t+.4*i)],-1),.0026,5).col('0e0e10').pbr(.45))
P+=[box(.045,.012,.018,.003).t(-.10,.007,.02).ry(20).col('141416').pbr(.4),box(.035,.010,.014,.003).t(.13,.006,-.01).ry(-30).col('141416').pbr(.4),box(.012,.007,.03,.001).t(.02,.012,.035).ry(40).col('b03a28').pbr(.4)]
import furn
e,n=furn.place(-.43,.115); add('cables',P,[B(0,.008,0,.26,.014,.10)],.35,(e,n,.5125),-24,snd='plastic',fr=.7)
def brick(nx,nz,c): return [box(nx*.008,.0096,nz*.008,.0006).t(0,.0048,0).col(c).pbr(.25)]+[cyl(.0024,.0018,8,.0003).t((i-(nx-1)/2)*.008,.0096,(j-(nz-1)/2)*.008).col(c).pbr(.25) for i in range(nx) for j in range(nz)]
for i,(nx,nz,c,x,zz,yy) in enumerate(((4,2,'2b62b8',.42,.11,20),(2,2,'d8c23a',.46,.135,50),(3,2,'2f9a4a',.385,.14,-30),(2,2,'d9d6cc',.44,.155,10),(4,1,'c23a30',.40,.09,70),(2,2,'1a1a1a',.475,.10,0))): e,n=furn.place(x,zz); add('brick%d'%(i+1),brick(nx,nz,c),[B(0,.0055,0,nx*.008,.0110,nz*.008)],.012,(e,n,.5123),yy,snd='tick',fr=.6)
e,n=furn.place(.57,.10); add('phonestand',[cyl(.038,.008,24,.002).col('4a4b4e').pbr(.4),box(.062,.085,.010,.006).rx(-14).t(0,.050,-.006).col('55565a').pbr(.45)],[Cy(0,.004,0,.038,.008),B(0,.05,-.006,.062,.085,.010,-14)],.2,(e,n,.5123),-30,snd='plastic',fr=.6)
# ------------------------------------------------------------------ presents
def gift(w,h,d,u0): 
    b=box(w,h,d,.004).t(0,h/2,0).m('print').uvbox(1); 
    k=1/.42; b.uv=np.clip((b.uv-b.uv.min((0,1)))*k,0,.97)*A(.25,.5)+A(u0,0.0); return b
def ribbon(w,h,d,c):
    o=[box(w+.003,h+.003,.012,0).t(0,h/2,.0).col(c).pbr(.35),box(.012,h+.003,d+.003,0).t(-.03,h/2,0).col(c).pbr(.35)]
    for i in range(7): a=i*2*pi/7+.2; q=np.linspace(0,1,12); o.append(tube(np.stack([-.03+cos(a)*.052*sin(q*pi)*(.6+.4*q),h+.002+.030*sin(q*pi)*(.5+.5*(i%2)),sin(a)*.052*sin(q*pi)*(.6+.4*q)],-1),.0065,6,flat_=.16).col(c).pbr(.35))
    for s in(-1,1): q=np.linspace(0,1,24); o.append(tube(np.stack([-.03+s*.10*q,h+.010+.012*np.sin(q*22)*q,.05*q+.012*np.cos(q*22)*q],-1),.0045,5,flat_=.2).col(c).pbr(.35))
    return o
add('gift1',[gift(.33,.135,.235,.5)]+ribbon(.33,.135,.235,'b3202a'),[B(0,.0675,0,.33,.135,.235)],1.1,(1.165,3.70,.004),16,snd='gift',fr=.6,rattle=1)
add('gift2',[gift(.30,.125,.22,.75)],[B(0,.0625,0,.30,.125,.22)],.9,(1.455,3.80,0),24,snd='gift',fr=.6,rattle=1)
if __name__=='__main__': save('decor',L)
