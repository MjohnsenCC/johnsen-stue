from gk import *
import random
from tree import colored,RED,GLD
R=random.Random(5); rg=np.random.default_rng(5); L=[]
def add(*a,**k): x=Asset(*a,**k); L.append(x); return x
nrm=lambda X,c,s,r:(np.linalg.norm((X-A(*c))/A(*s),axis=-1)-r)*min(s)
def cap_(X,a,b,r): a,b=A(*a),A(*b); d=b-a; t=np.clip(((X-a)*d).sum(-1)/(d@d),0,1); return np.linalg.norm(X-a-d*t[...,None],axis=-1)-r
# ------------------------------------------------------------------ nisser: the seven who fell off the train (origin at the feet)
def nisse(v):
    bend=[(.0,.0),(.020,.010),(-.022,.004)][v]; tall=[.118,.112,.126][v]
    def f(X):
        y=X[...,1]; Xh=X.copy(); t=np.clip((y-.052)/(tall-.052),0,1); Xh[...,0]-=bend[0]*t**2.2; Xh[...,2]-=bend[1]*t**2.2-.0012; rh=np.hypot(Xh[...,0],Xh[...,2]); hat=np.maximum((rh-(.0235*(1-t)**.85+.0022))*.75,np.maximum(.0495-y,y-tall)); brim=np.hypot(rh-.0215,(y-.0515))-.0052
        body=smin(nrm(X,(0,.024,0),(1,1.02,.92),.0235),nrm(X,(0,.040,0),(1,.9,.9),.0185),.008); arm=np.minimum(cap_(X,(.0185,.036,.002),(.0225,.020,.010),.0062),cap_(X,(-.0185,.036,.002),(-.0225,.020,.010),.0062)); body=smin(body,arm,.003)
        w=.0030*np.sin(X[...,0]*330)*np.sin(y*90+1); beard=smin(nrm(X,(0,.038,.0115),(1.18,1.0,.70),.0150),nrm(X,(0,.024,.0155),(.80,1.25,.62),.0128),.006)+w*.35; must=np.minimum(cap_(X,(.0015,.0415,.0235),(.0110,.0385,.0195),.0036),cap_(X,(-.0015,.0415,.0235),(-.0110,.0385,.0195),.0036)); nose=nrm(X,(0,.0455,.0245),(1.05,.95,.95),.0058); boot=np.minimum(nrm(X,(.0095,.0055,.006),(.9,.72,1.35),.0082),nrm(X,(-.0095,.0055,.006),(.9,.72,1.35),.0082)); hand=np.minimum(nrm(X,(.0230,.0180,.0115),(1,1,1),.0058),nrm(X,(-.0230,.0180,.0115),(1,1,1),.0058)); boot=np.maximum(boot,-y)
        D=np.stack([body,hat,brim,beard,must,nose,boot,hand]); D[0]=np.maximum(D[0],.003-y); return D.min(0),D.argmin(0)
    def ex(p,ix):
        y=p.v[:,1]; q=(ix==0)&(np.abs(y-.0215)<.0022); p.c[q,:3]=lin('20140e'); q=ix==3; p.c[q,:3]*=(.86+.18*np.sin(p.v[q,0]*900+p.v[q,1]*200))[:,None]; p.pm[ix==5,0]=.45
    return colored(f,(-.034,-.002,-.028),(.036,.130,.036),.0021,2600,['7a7f86','b3121b','d2202a','efeae0','ffffff','e8a184','3a2315','c9b08c'],ex)
for v in range(3): add('nisse%d'%v,[nisse(v)],[Cy(0,.028,0,.024,.056),B(0,.075,0,.026,.05,.026)],.18,(0,0,0),0,lib=1,snd='soft',aor=160)
# ------------------------------------------------------------------ stone nisse by the doorway
def statue(X):
    y=X[...,1]; r=np.hypot(X[...,0],X[...,2]); th=np.arctan2(X[...,0],X[...,2]); base=np.maximum(r-(.062+.004*np.sin(th*9)),np.maximum(-y,y-.024))
    legs=np.minimum(cap_(X,(.020,.03,.004),(.022,.072,0),.0175),cap_(X,(-.020,.03,.004),(-.022,.072,0),.0175)); boot=np.minimum(nrm(X,(.021,.034,.014),(1,.75,1.5),.018),nrm(X,(-.021,.034,.014),(1,.75,1.5),.018)); coat=smin(nrm(X,(0,.128,-.002),(1,1.08,.88),.056),nrm(X,(0,.095,0),(1.02,.62,.92),.056),.02); arms=np.minimum(cap_(X,(.052,.158,0),(.034,.122,.050),.0170),cap_(X,(-.052,.158,0),(-.034,.122,.050),.0170)); coat=smin(coat,arms,.006); wreath=np.hypot(np.hypot(X[...,0],X[...,1]-.120)-.026,X[...,2]-.064)-.0095+.0025*np.sin(np.arctan2(X[...,0],X[...,1]-.12)*13)
    head=nrm(X,(0,.206,.004),(1,1.05,.95),.034); curls=.0035*np.sin(X[...,0]*230)*np.sin(y*230)*np.sin(X[...,2]*230); beard=smin(nrm(X,(0,.186,.020),(1.25,1.0,.75),.034),nrm(X,(0,.166,.030),(.9,1,.6),.028),.01)+curls; hair=nrm(X,(0,.206,-.006),(1.12,1.0,.95),.036)+curls; trim=np.hypot(np.hypot(X[...,0],X[...,2]+.002)-.034,y-.228)-.0105+curls*.6; t=np.clip((y-.225)/.075,0,1); hat=np.maximum(np.hypot(X[...,0]-.012*t*t,X[...,2]+.008*t*t)-(.036*(1-t*.62)),np.maximum(.225-y,0*y-9)); hat=np.maximum(hat,nrm(X,(.004,.240,-.004),(1,1.35,1),.044)); pom=nrm(X,(.020,.292,-.012),(1,1,1),.0105)+curls*.5; nose=nrm(X,(0,.206,.040),(1,1,1),.0078); mitt=np.minimum(nrm(X,(.030,.120,.056),(1,1,1),.0135),nrm(X,(-.030,.120,.056),(1,1,1),.0135)); hem=np.hypot(np.hypot(X[...,0],X[...,2]*1.1)-.056,y-.080)-.0085+curls*.6
    D=np.stack([base,legs,boot,coat,wreath,head,beard,hair,trim,hat,pom,nose,mitt,hem]); return D.min(0),D.argmin(0)
def sg(p,ix): p.pbr(.55); p.c[:,:3]*=(.82+.3*rg.random((len(p.v),1))); 
st=colored(statue,(-.076,-.002,-.072),(.076,.306,.080),.0040,5200,['dfe3ea','3a2a22','4a2a18','23302a','1f5a34','d99f80','eeeae2','eeeae2','eeeae2','9c1218','eeeae2','cf7f66','7c1218','eeeae2'],sg); eyes=[sphere(.0034,8,6).t(s*.0125,.2125,.0365).col('0d0b0a').pbr(.12) for s in(-1,1)]
add('statue',[st]+eyes,[Cy(0,.012,0,.060,.024),Cy(0,.105,0,.056,.16),Cy(0,.235,0,.036,.11)],2.6,(4.650,3.045,.002),-62,snd='ceramic',fr=.6,com=[0,.08,0])
# ------------------------------------------------------------------ fluted candle pillars with wax LED candles
def pillar(h):
    def shaft(U,V): a=U*2*pi; r=.0185*(1-.05*V)-.0017*np.abs(np.cos(a*8))**.6; return np.stack([r*np.sin(a),.052+(h-.086)*V,r*np.cos(a)],-1)
    s=grid(shaft,64,3,cu=True); s.a(24).col('ece9e2').pbr(.35); b=lathe([(0,0),(.066,0),(.070,.004),(.070,.011),(.063,.015),(.060,.022),(.046,.031),(.034,.037),(.027,.043),(.0255,.050),(.019,.054)],36,38).col('ece9e2').pbr(.35); t=lathe([(.018,h-.036),(.0215,h-.033),(.0215,h-.028),(.019,h-.026),(.022,h-.016),(.034,h-.010),(.043,h-.008),(.044,h-.003),(.042,h),(0,h)],36,38).col('ece9e2').pbr(.35); return [b,s,t]
def wax(y,h,r):
    n=28
    def g(U,V): a=U*2*pi; top=h+.0045*np.sin(a*2+1)+.0035*np.sin(a*5+2); rr=r*(1+.012*np.sin(a*3+V*4)); return np.stack([rr*np.sin(a),y+top*V,rr*np.cos(a)],-1)
    w=grid(g,n,6,cu=True).col('f1dfb6').pbr(.45,0,.2).a(60); k=grid(lambda U,V:np.stack([r*(1-V*.985)*np.sin(U*2*pi),y+(h+.0045*np.sin(U*4*pi+1)+.0035*np.sin(U*10*pi+2))*(1-V)+(h-.012)*V-.004*np.sin(V*pi),r*(1-V*.985)*np.cos(U*2*pi)],-1),n,5,cu=True).col('f7e3b4').pbr(.4,0,.5).a(60); w.pm[:,2]=.05+.55*smooth(h*.25,h,w.v[:,1]-y); return [w,k]
for i,(e,n,h,ch) in enumerate(((4.735,3.150,.470,.118),(4.865,3.315,.470,.112))): add('pillar%d'%(i+1),pillar(h)+wax(h,ch,.0365),[Cy(0,.007,0,.069,.014),Cy(0,.025,0,.045,.024),Cy(0,h/2,0,.018,h),Cy(0,h-.006,0,.043,.012),Cy(0,h+ch/2,0,.0365,ch)],1.5,(e,n,.002),i*40,snd='ceramic',fr=.55,flame=[0,h+ch-.004,0],li=[1,.70,.36],led=1,com=[0,.17,0])
# ------------------------------------------------------------------ white sack of presents
def sack():
    def g(U,V):
        a=U*2*pi; c,s=np.cos(a),np.sin(a); q=(np.abs(c)**4+np.abs(s)**4)**-.25; t=V; w=.165*(1+.10*np.sin(t*pi))*(1-.62*smooth(.66,.93,t)); d=.125*(1+.16*np.sin(t*pi))*(1-.62*smooth(.66,.93,t)); fl=smooth(.93,1,t); w=w+.040*fl; d=d+.035*fl; q=q*(1-smooth(.5,.9,t))+smooth(.5,.9,t); cr=.010*np.sin(a*5+t*9)+.007*np.sin(a*9-t*15+1)+.006*np.sin(a*14+t*21+2)*(.4+t); cr=cr*(.35+t*1.1); pl=.013*np.sin(a*13)*smooth(.62,.9,t); return np.stack([(w*q+cr+pl)*c+.05*t**2,.004+.40*t**.92+.012*np.sin(a*3+1)*t,(d*q+cr+pl)*s+.02*t*t],-1)
    p=grid(g,72,26,cu=True); p.a(38).col('e9e3da').pbr(.32,0,0,0); 
    if (fnorm(p)*(p.v[p.f].mean(1)*A(1,0,1))).sum()<0: p.flip()
    q=p.cp().flip(); hi=q.v[q.f].mean(1)[:,1]>.335; q.f=q.f[hi]; q.uv=q.uv[hi]; q.v=q.v-A(0,.002,0); q.v[:,[0,2]]=(q.v[:,[0,2]]-A(.04,.012))*.965+A(.04,.012); q.tint(.72); b=box(.31,.006,.23,.002).t(0,.004,0).col('d8d2c8').pbr(.5); hs=[]
    for s in(-1,1): hs.append(tube(bez([(.02,.385,s*.03),(-.03,.46,s*.055),(.05,.515,s*.06),(.115,.455,s*.055),(.085,.385,s*.03)],7),.0062,7,flat_=.35).col('e9e3da').pbr(.35))
    for o in [p,q,b]+hs: o.v=o.v*A(1.32,1.0,1.28)
    return [p,q,b]+hs
add('sack',sack(),[B(-.02,.13,0,.33,.25,.25),B(.0,.29,.0,.18,.07,.13)],1.3,(1.655,4.10,.002),-24,snd='gift',fr=.7,rattle=1,com=[0,.10,0])
# ------------------------------------------------------------------ black puppy pen panel, folded, leaning by the doorway
def pen():
    o=[]; w,h=.95,.66
    for z,dx in((0,0),(.030,.02)):
        o+=[tube([(-w/2+dx,.0,z),(-w/2+dx,h,z)],.0075,8),tube([(w/2+dx,.0,z),(w/2+dx,h,z)],.0075,8),tube([(-w/2+dx,h-.004,z),(w/2+dx,h-.004,z)],.0075,8),tube([(-w/2+dx,.040,z),(w/2+dx,.040,z)],.006,8)]+[tube([(-w/2+dx+w*(i+1)/15,.040,z),(-w/2+dx+w*(i+1)/15,h-.004,z)],.0034,6,cap=False) for i in range(14)]
    for q in o: q.col('0f0f11').pbr(.42,.3)
    return o
add('pen',pen(),[B(.01,.33,.015,.97,.66,.046),B(-.44,.006,.015,.04,.012,.34),B(.46,.006,.015,.04,.012,.34)],2.6,(3.725,1.13,.002),0,rx=0,snd='metal',fr=.55,loud=1.5,stand='pen')
# ------------------------------------------------------------------ round bistro table with a headset on it
tp=[lathe([(0,-.022),(.194,-.022),(.200,-.018),(.200,-.004),(.196,0)],48,40).t(0,.47,0).col('17120e').pbr(.45),lathe([(.196,0),(0,.0003)],48).t(0,.47,0).m('wood').col('c79a63'),lathe([(0,0),(.150,0),(.152,.003),(.152,.016),(.149,.019)],44,40).col('17120e').pbr(.5),lathe([(.149,.019),(0,.0193)],44).m('wood').col('b98d59')]
for q in(tp[1],tp[3]): r=q.v[np.maximum(q.f,0)]; q.uv=np.stack([r[...,0],r[...,2]],-1)
for i in range(6): a=i*60; tp.append(box(.052,.430,.010,.003).t(0,.234,.050).ry(a).m('wood').col('33190f').grain(1))
tp.append(cyl(.047,.430,18,.002).t(0,.019,0).col('0f0a07').pbr(.6)); add('bistro',tp,[Cy(0,.459,0,.200,.022),Cy(0,.234,0,.055,.430),Cy(0,.0095,0,.152,.019)],7,(4.66,1.325,.002),20,snd='wood',fr=.6)
def hs(X):
    y=X[...,1]; q=np.abs((X-A(0,.045,.02))/A(1,1,1))-A(.070,.030,.022); v=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-.020; q2=np.abs(X-A(0,.045,-.018))-A(.060,.026,.010); f=np.linalg.norm(np.maximum(q2,0),axis=-1)+np.minimum(q2.max(-1),0)-.014; D=np.stack([v,f]); return D.min(0),D.argmin(0)
vr=colored(hs,(-.096,-.010,-.048),(.096,.100,.066),.0052,1500,['e4e3e0','141416']); vr.pm[:,0]=np.where(vr.c[:,0]>.3,.38,.85); an=np.radians(np.linspace(-158,-22,15)); sp=[tube(np.stack([.088*np.cos(an),.048+0*an,-.020+.150*np.sin(an)],-1),.013,8,flat_=.22).rz(0).col('d6d4cf').pbr(.6),tube(bez([(0,.082,.0),(0,.105,-.06),(0,.090,-.13),(0,.060,-.166)],6),.010,8,flat_=.22).col('b9b7b2').pbr(.6)]+[cyl(.0085,.004,14,.001).rx(90).t(x,y,.0605).col('0a0a0c').pbr(.1) for x,y in((-.055,.068),(.055,.068),(-.055,.022),(.055,.022))]
add('headset',[vr]+sp,[B(0,.045,0,.176,.092,.080),B(0,.050,-.110,.10,.035,.12)],.45,(4.665,1.315,.4745),160,snd='plastic',fr=.6)
# ------------------------------------------------------------------ dog toys in a bowl
bw=lathe([(0,.0),(.085,0),(.095,.004),(.150,.055),(.185,.120),(.190,.128),(.186,.130),(.178,.122),(.143,.062),(.090,.013),(0,.011)],44,40).col('8f8a86').pbr(.45); add('bowl',[bw],[Cy(0,.006,0,.095,.012)]+[B(.150*sin(a),.066,.150*cos(a),.115,.125,.018,-42*0,np.degrees(a),0) for a in np.arange(8)*pi/4],1.1,(5.10,1.325,.002),0,snd='metal',fr=.5,bowl=1)
def plush(X):
    head=nrm(X,(0,.118,.0),(1.05,1,.9),.045); hat=np.maximum(nrm(X,(-.006,.140,-.006),(1,1.0,.95),.047),(.142+.25*X[...,2])-X[...,1]); hatb=cap_(X,(-.020,.172,-.01),(-.062,.150,-.012),.018); body=nrm(X,(0,.040,0),(1.0,1.02,.80),.052); arms=np.minimum(cap_(X,(.045,.066,0),(.100,.050,.012),.0185),cap_(X,(-.045,.066,0),(-.098,.034,.010),.0185)); legs=np.minimum(cap_(X,(.022,-.010,0),(.040,-.085,.010),.0165),cap_(X,(-.022,-.010,0),(-.038,-.088,.010),.0165)); belt=np.hypot(np.hypot(X[...,0],X[...,2]*1.22)-.0510,(X[...,1]-.036)*.8)-.0075; scarf=np.hypot(np.hypot(X[...,0],X[...,2]*1.1)-.034,(X[...,1]-.080)*.85)-.0125; tail=cap_(X,(.014,.078,.040),(.034,.036,.046),.0105); mz=nrm(X,(0,.106,.034),(1.2,.8,.8),.020); w=.0014*np.sin(X[...,0]*300)*np.sin(X[...,1]*280)*np.sin(X[...,2]*290); fur=smin(smin(head,mz,.01),smin(body,arms,.008),.004)+w; pom=nrm(X,(-.072,.146,-.012),(1,1,1),.015)+w; brim=np.hypot(np.hypot(X[...,0]+.003,X[...,2]*1.05)-.043,X[...,1]-.143-.25*X[...,2])-.0085+w
    D=np.stack([fur,np.minimum(hat,hatb),legs+9,belt,np.minimum(scarf,tail),pom,brim]); return D.min(0),D.argmin(0)
def px(p,ix): q=ix==2; y=p.v[q,1]; p.c[q,:3]=np.where((np.floor(y*70)%2==0)[:,None],lin('b5161e'),lin('ece7df'))
pq=colored(plush,(-.126,-.110,-.062),(.126,.200,.070),.0050,4200,['ded8d2','b0141c','c0161e','17110f','b8161e','eee9e2','eee9e2'],px); lg=[]
for sg in(-1,1):
    a_,b_=A(sg*.022,-.004,0),A(sg*(.040 if sg>0 else .038),-.092,.012); n_=9
    for i in range(n_): t0,t1=i/n_,(i+1)/n_; lg.append(tube([a_+(b_-a_)*t0,a_+(b_-a_)*(t0+t1)/2,a_+(b_-a_)*t1],[.0165,.0172,.0165] if i<n_-1 else [.0165,.0155,.0085],14,cap=i in(0,n_-1)).col('b5161e' if i%2 else 'ece7df').pbr(.9))
pb=lg+[box(.022,.018,.004,.002).t(0,.036,.0485).col(GLD).pbr(.25,.95),sphere(.0060,8,6,(1.2,.8,.8)).t(0,.113,.0515).col('17100e').pbr(.4)]+[tube([(s*.022,.127,.041),(s*.017,.1245,.044),(s*.011,.126,.0445)],.0014,5).col('17100e').pbr(.6) for s in(-1,1)]
add('plush',[pq]+pb,[Sp(0,.120,0,.048),Sp(0,.040,0,.046),B(0,-.050,.005,.10,.09,.034),B(0,.052,.005,.21,.036,.036)],.22,(5.13,1.34,.170),40,rx=-68,snd='soft',fr=.9,use='squeak')
sb=sphere(.032,18,12).col('d9481c').pbr(.42); sk=[]
for i in range(46):
    z=1-(2*i+1)/46; d=A(np.sqrt(1-z*z)*cos(i*2.39996),z,np.sqrt(1-z*z)*sin(i*2.39996)); u=np.cross(d,A(0,0,1) if abs(d[2])<.9 else A(1,0,0)); u/=np.linalg.norm(u); w=np.cross(u,d); sk.append(lathe([(.0034,0),(.0024,.0050),(0,.0062)],7,60).t(0,.0312,0).R(np.stack([u,d,w],1)).col('e35722').pbr(.42))
add('spikyball',[sb]+sk,[Sp(0,0,0,.035)],.10,(5.02,1.27,.075),0,snd='rubber',fr=.8,use='squeak')
tb=sphere(.032,22,14).m('knit').col('b9c93a'); seam=[tube(np.stack([.0325*np.cos(t)*np.cos(.42*np.sin(2*t)+k),.0325*np.sin(.42*np.sin(2*t)+0*k)+0*t,.0325*np.sin(t)*np.cos(.42*np.sin(2*t))],-1),.0012,5,True).col('eceadf').pbr(.7) for k in(0,) for t in [np.linspace(0,2*pi,41)[:-1]]]; add('tennisball',[tb]+seam,[Sp(0,0,0,.033)],.058,(5.17,1.215,.080),0,snd='rubber',fr=.8,bounce=.7)
dk=[lathe([(0,-.007),(.052,-.007),(.056,-.003),(.056,.003),(.052,.007),(0,.007)],32,40).col('d9a73a').pbr(.5)]; add('chewdisc',dk,[Cy(0,0,0,.056,.014)],.08,(4.955,1.42,.105),0,rx=62,ry=-40,snd='rubber',fr=.7)
rp=[]
for ph in(0,2.1,4.2): t=np.linspace(0,1,40); rp.append(tube(np.stack([.0075*np.cos(t*34+ph),.15*(t-.5),.0075*np.sin(t*34+ph)],-1),.0078,6).col(['e9e2d2','2c5f9e','e9e2d2'][int(ph/2)]).pbr(.9))
for s in(-1,1): rp+=[sphere(.0185,12,8).t(0,s*.078,0).col('e9e2d2').pbr(.9)]+[tube([(0,s*.088,0),(.012*sin(a),s*.118,.012*cos(a))],[.0035,.0015],5).col('e9e2d2').pbr(.95) for a in np.arange(7)*.9]
add('rope',rp,[Cy(0,0,0,.016,.20)],.09,(5.09,1.40,.060),0,rz=84,ry=35,snd='soft',fr=.9)
# ------------------------------------------------------------------ black cat; the head turns, the tail sways
def cbody(X):
    q=lambda *a:nrm(X,*a); b=smin(q((0,.085,-.030),(1,1.05,1.12),.074),q((0,.155,.012),(.88,1.25,.86),.056),.045); b=smin(b,q((0,.205,.026),(.8,1,.8),.043),.03); 
    for s in(-1,1): b=smin(b,cap_(X,(s*.030,.150,.045),(s*.026,.022,.070),.0165),.014); b=smin(b,q((s*.027,.014,.078),(1,.75,1.5),.017),.008); b=smin(b,q((s*.060,.050,-.030),(.62,1.0,1.25),.052),.018); b=smin(b,q((s*.062,.014,.020),(.9,.7,1.9),.018),.012)
    return np.maximum(b,-X[...,1]),np.zeros(X.shape[:-1],int)
def chead(X):
    q=lambda *a:nrm(X,*a); h=smin(q((0,.030,.006),(1.06,.95,.98),.046),q((0,.018,.038),(1.1,.8,.85),.0215),.018)
    for s in(-1,1):
        a,b=A(s*.030,.052,.0),A(s*.039,.094,-.004); d=b-a; t=np.clip(((X-a)@d)/(d@d),0,1); p=X-a-d*t[...,None]; e=np.sqrt((p[...,0]/1.0)**2+(p[...,1]/1.)**2+(p[...,2]/.42)**2)-(.0205*(1-t)+.0015); h=smin(h,e*.55,.006); inn=np.linalg.norm((X-A(s*.034,.068,.0095))/A(.6,1.25,.45),axis=-1)-.013; h=np.maximum(h,-inn*.45)
    return h,np.zeros(X.shape[:-1],int)
cb=colored(cbody,(-.10,-.002,-.125),(.10,.262,.110),.0062,3000,['17161a']); cb.pbr(.62); hd=colored(chead,(-.062,-.024,-.052),(.062,.104,.066),.0040,2600,['17161a']); hd.pbr(.6)
CS=1.24   # as tall as the real one: its eyes just clear the back of the chair
hd.cfn(lambda v,c:c+lin('6a4a48')[None]*np.maximum(smooth(.010,.004,np.linalg.norm((v-A(.034,.070,.004))/A(.6,1.2,.6),axis=1)),smooth(.010,.004,np.linalg.norm((v-A(-.034,.070,.004))/A(.6,1.2,.6),axis=1)))[:,None]*.5)
ne=[sphere(.0052,8,6,(1.25,.8,.7)).t(0,.0265,.0565).col('3a2526').pbr(.35)]+[tube(bez([(s*.014,.0165+.003*k,.050),(s*.040,.0175+.006*k,.050),(s*.066,.0140+.011*k,.040)],4),[.0005]*8+[.0002],4,cap=False).col('8d8d90').pbr(.4) for s in(-1,1) for k in(-1,0,1)]
add('cat',[cb.s_(CS)],[Cy(0,.070,-.01,.066,.140),Cy(0,.215,.012,.050,.190),Sp(0,.341,.036,.055)],3.6,(.030,2.815,.4815),74,snd='cat',fr=.8,use='cat',com=[0,.05,0],aor=160)
add('cathead',[q.s_(CS) for q in [hd]+ne],[],0,(0,0,0),0,lib=1,aor=160); ey=[sphere(.0098,14,10,(1,1,.55)).col('8fbf2e').pbr(.08,0,.10),sphere(.0060,10,8,(.42,1.12,.5)).t(0,0,.0024).col('050505').pbr(.05)]; add('cateye',[q.s_(CS) for q in ey],[],0,(0,0,0),0,lib=1)
tl=tube(np.stack([0*np.linspace(0,1,17),0*np.linspace(0,1,17),-.27*np.linspace(0,1,17)],-1),np.interp(np.linspace(0,1,17),[0,.1,.9,1],[.016,.0145,.0115,.006]),10).col('17161a').pbr(.62); add('cattail',[tl.s_(CS)],[],0,(0,0,0),0,lib=1)
if __name__=='__main__': save('small',L)
