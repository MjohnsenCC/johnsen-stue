from gk import *
L=[]
def add(*a,**k): x=Asset(*a,**k); L.append(x); return x
def frame(w,h,prof,mat,col=None,rough=None,metal=0):   # picture frame, outer size w x h, back at z=0; prof (inwards, forwards)
    X,Y=w/2,h/2; p=sweep([(a,b) for a,b in prof],[(-X,-Y,0),(X,-Y,0),(X,Y,0),(-X,Y,0)],(0,0,1),True,ang=38).m(mat); 
    if col: p.col(col)
    if rough is not None: p.pbr(rough,metal)
    # grain follows each side
    f=p.v[p.f]; p.uv=p.uv[...,::1]; return p
def plane(w,h,z=0): return Part([[-w/2,-h/2,z],[w/2,-h/2,z],[w/2,h/2,z],[-w/2,h/2,z]],[[0,1,2,3]],[[[0,0],[1,0],[1,1],[0,1]]])
# ------------------------------------------------------------------ armchairs in floral tapestry
def chair():
    kb=[(.262,.34,.235),(.258,.34,.08),(.238,.34,-.10),(.165,.345,-.195),(0,.345,-.215)]; kt=[(.352,.548,.250),(.362,.566,.08),(.350,.592,-.115),(.262,.775,-.262),(0,.800,-.292)]
    mir=lambda k:k+[(-x,y,z) for x,y,z in k[-2::-1]]; n=7; cb,ct=bez(mir(kb),n),bez(mir(kt),n); 
    # keep the shoulder line angular like the real shell
    m=len(cb); O=np.array([(0,0,-.02)]); th=.026; nv=9; o=[]
    def side(s):
        V=[];U=[]; arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff((cb+ct)/2,axis=0),axis=1))]
        for j in range(nv+1):
            v=j/nv; c=cb*(1-v)+ct*v; T=np.gradient((cb+ct)/2,axis=0); nr=np.stack([T[:,2],0*T[:,0],-T[:,0]],-1); nr/=np.linalg.norm(nr,axis=1,keepdims=True); d=np.sign((nr*(c-A(0,0,.05))*A(1,0,1)).sum(1))[:,None]; nr=nr*d; bul=.014*sin(pi*v)*(1 if s<0 else 1.0); rnd=th*np.sqrt(np.clip(1-((v-.5)/.5)**10,0,1)); V.append(c+nr*(s*rnd+(-bul if s<0 else bul))); U.append(np.c_[arc,c[:,1]*1.06])
        id=np.arange((nv+1)*m).reshape(nv+1,m); f=np.stack([id[:-1,:-1],id[:-1,1:],id[1:,1:],id[1:,:-1]],-1).reshape(-1,4); uv=np.vstack(U); P=Part(np.vstack(V),f,uv[f],'tapestry',50); c=P.v[P.f].mean(1); w=(fnorm(P)*(c-A(0,.55,.12))*A(1,0,1)).sum(1).mean()
        if w*s<0: P.flip()
        return P,V
    P1,V1=side(1);P2,V2=side(-1); o+=[P1,P2]; g=object(); P1.grp=P2.grp=g
    for k in(0,m-1):   # close the front ends of the arms
        r=np.array([v[k] for v in V1]+[v[k] for v in V2][::-1]); c=r.mean(0)+A(0,0,.006); q=np.vstack([r,c]); nn=len(r); e=Part(q,[[i,(i+1)%nn,nn] for i in range(nn)],mat='tapestry',ang=70); 
        if fnorm(e).mean(0)[2]<0: e.flip()
        o.append(e.uvbox())
    # piping where back meets arms and along the front edges
    for sgn in(1,-1):
        i=2*n if sgn>0 else m-1-2*n; o.append(tube(np.array([v[i] for v in V2])-A(0,0,0)+A(-sgn*.003,0,.004),.0045,5).m('tapestry').tint(.7))
        o.append(tube(np.array([v[0 if sgn>0 else m-1] for v in V1])+A(0,0,.002),.0045,5).m('tapestry').tint(.75))
        cp=ct[:2*n+2] if sgn>0 else ct[::-1][:2*n+2]; c2=cp.copy(); c2[:,1]+=.010; c2[0,2]+=.012; rr=np.interp(np.arange(len(c2)),[0,1,3,len(c2)-3,len(c2)-1],[.012,.021,.0235,.019,.008]); t=tube(c2,rr,10,flat_=.5); 
        # tube frame: make it lie flat
        cc=np.repeat(c2,11,0)[:len(t.v)] if False else None
        Q=grid(lambda U,V:0*np.stack([U,U,U]),14,len(c2)-1); th2=np.linspace(0,2*pi,15); v=[]
        for q,r in zip(c2,rr): v.append(np.c_[q[0]+r*np.sign(cos(th2))*np.abs(cos(th2))**.8,q[1]+.0125*np.sign(sin(th2))*np.abs(sin(th2))**.7*(r/.0235)**.5,np.full(15,q[2])])
        Q.v=np.vstack(v); Q.ang=60; 
        if (fnorm(Q)*(Q.v[Q.f].mean(1)-np.repeat(c2[:-1],14,0)[:len(Q.f)])).sum()<0: Q.flip()
        Q.m('wood').col('5a3018').grain(2); o.append(Q)
        for e in(0,-1): r=v[e][:-1]; k=Part(np.vstack([r,r.mean(0)+A(0,0,.004 if e==0 else -.004)]),[[i,(i+1)%14,14] for i in range(14)],mat='wood',ang=60); k.col('5a3018'); (fnorm(k).mean(0)[2]*(1 if e==0 else -1)<0) and k.flip(); o.append(k.uvbox())
    F=rbox(.50,.115,.50,.045,3,(7,1,7)); 
    for q in F.values(): q.fn(lambda v:np.stack([v[:,0]*(1-.10*smooth(.05,-.25,v[:,2])),v[:,1]+.022*np.clip(1-(v[:,0]/.25)**2,0,1)*np.clip(1-(v[:,2]/.25)**2,0,1)*(v[:,1]>0),v[:,2]],-1)).t(0,.405,.025).m('tapestry'); o.append(q)
    o.append(box(.44,.05,.42,.01).t(0,.335,.0).m('tapestry').tint(.55))
    for sx in(-1,1):
        for sz in(-1,1):
            a,b=A(sx*.175,.335,.15 if sz>0 else -.14),A(sx*.208,0,.262 if sz>0 else -.262); t=np.linspace(0,1,6)[:,None]; o.append(tube(a+(b-a)*t,np.interp(t[:,0],[0,.15,1],[.0165,.0175,.0105]),12).m('wood').col('b07a48').grain(1))
    return o
cch=[B(0,.40,.025,.49,.12,.48),B(0,.59,-.235,.50,.42,.07,-10),B(.305,.47,.06,.07,.25,.36),B(-.305,.47,.06,.07,.25,.36),B(0,.33,0,.40,.05,.40)]+[Cy(sx*.195,.17,sz*.21,.014,.33) for sx in(-1,1) for sz in(-1,1)]
ch=chair()
add('chairB',ch,cch,7,(.450,2.998,0),90,mesh='chair',snd='wood',fr=.6)
add('chairA',ch,cch,7,(1.995,3.905,0),-26,mesh='chair',snd='wood',fr=.6)
# ------------------------------------------------------------------ coffee table: cream top, pine carcass
W,Dp=1.243,.592; T=[]; t=box(W,.027,Dp,.005).t(0,.5245,0).m('paintw').col('e9dfcb'); T.append(t.grain(0)); bw,bd=.985,.50
def endp(x):
    pr=[(-bd/2,0),(-bd/2+.075,0),(-bd/2+.10,.022),(-bd/2+.14,.045),(bd/2-.14,.045),(bd/2-.10,.022),(bd/2-.075,0),(bd/2,0),(bd/2,.511),(-bd/2,.511)]; return extrude(pr,.021,.0025,30).ry(90).t(x,0,0).m('pine').grain(1,(.13*x+.3,.2+x*.4))
T+=[endp(-bw/2+.0105),endp(bw/2-.0105),box(.018,.40,bd-.03,.002).t(-.02,.31,0).m('pine').grain(1)]
for x0,x1,y in((-bw/2+.02,-.03,.315),(-.01,bw/2-.02,.335),(-bw/2+.02,bw/2-.02,.105)): T.append(box(x1-x0,.018,bd-.012,.002).t((x0+x1)/2,y,0).m('pine').grain(0))
T.append(box(bw-.04,.035,.018,.002).t(0,.49,.20).m('pine').grain(0)); T.append(box(bw-.04,.035,.018,.002).t(0,.49,-.20).m('pine').grain(0))
add('ctable',T,[B(0,.5245,0,W,.027,Dp),B(-bw/2+.0105,.2555,0,.021,.511,bd),B(bw/2-.0105,.2555,0,.021,.511,bd),B(-.02,.31,0,.018,.40,bd-.03),B((-bw/2-.01)/2,.315,0,bw/2-.05,.018,bd-.012),B((bw/2-.03)/2,.335,0,bw/2-.01,.018,bd-.012),B(0,.105,0,bw-.04,.018,bd-.012)],24,(2.0735,1.615,0),0,snd='wood',fr=.55,heavy=1)
# ------------------------------------------------------------------ side table
def rrect(w,h,r,n=6):
    o=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): o+=[(cx+r*cos(np.radians(a0+90*i/n)),cy+r*sin(np.radians(a0+90*i/n))) for i in range(n+1)]
    return o
S=[extrude(rrect(.60,.67,.055),.028,.005,45).rx(-90).t(0,.586,0).m('wood').col('a5602f').grain(2),box(.50,.05,.57,.003).t(0,.548,0).m('wood').col('3a2417').grain(2),box(.47,.018,.54,.002).t(0,.20,0).m('wood').col('43291a').grain(2)]+[box(.045,.572,.045,.003).t(sx*.235,.286,sz*.265).m('wood').col('3a2417').grain(1) for sx in(-1,1) for sz in(-1,1)]
add('stable',S,[B(0,.586,0,.60,.028,.67),B(0,.20,0,.47,.018,.54)]+[B(sx*.235,.286,sz*.265,.045,.572,.045) for sx in(-1,1) for sz in(-1,1)],9,(.40,.365,0),0,snd='wood',fr=.6)
# ------------------------------------------------------------------ TV bench and its three drawers
CR='efe8da'; bw,bd=1.36,.40; T=[box(1.405,.024,.425,.005).t(0,.500,0).m('paintw').col(CR).grain(0)]
def leg(sx,sz):
    x0,x1=0,.056; pr=[(0,.488),(0,0),(.034,0),(.056,.10),(.056,.488)]; q=[(a*(1 if sx<0 else -1),b) for a,b in pr]; e=extrude(q,.05,.0025,30).t(sx*bw/2,0,sz*(bd/2-.025)).m('paintw').col(CR).grain(1); return e
for sx in(-1,1):
    for sz in(-1,1): T.append(leg(sx,sz))
    T.append(box(.014,.39,bd-.09,.001).t(sx*(bw/2-.018),.292,0).m('paintw').col(CR).tint(.97).grain(1))
    for i in range(3):   # carved grooves on the front legs
        x=sx*(bw/2-.018-.010*i); h=.062-.012*i if sx<0 else .038+.012*i; T.append(box(.0036,h,.002,0).t(x,.452-h/2,bd/2+.0002).m('paintw').col('8f897b'))
iw=bw-.112
T+=[box(iw+.02,.032,.018,.002).t(0,.472,bd/2-.014).m('paintw').col(CR).grain(0),box(iw+.03,.030,bd-.03,.002).t(0,.290,-.003).m('paintw').col(CR).grain(0),box(iw+.02,.016,bd-.03,.001).t(0,.092,-.003).m('paintw').col(CR).tint(.9),box(iw+.06,.20,.006,0).t(0,.19,-bd/2+.012).m('paintw').col(CR).tint(.8),box(iw+.06,.15,.006,0).t(0,.38,-bd/2+.012).m('paintw').col(CR).tint(.85),box(.02,.07,.02,.002).t(.0,.055,-.05).m('paintw').col(CR)]
dw=iw/3
for i in(-1,1): T.append(box(.010,.176,bd-.05,.001).t(i*dw/2,.188,-.012).m('paintw').col(CR).tint(.93))
bpos=(3.52-(-.5)*0,3.5575); 
# centre from the two measured front feet, pushed back half the depth
ctr=(A(2.955,3.884)+A(4.084,3.232))/2+A(.5,.865)*bd/2; yaw=-30
add('bench',T,[B(0,.500,0,1.405,.024,.425),B(0,.290,-.003,iw+.03,.030,bd-.03),B(0,.09,-.003,iw,.014,bd-.03),B(0,.29,-bd/2+.012,iw+.06,.36,.012),B(-bw/2+.028,.244,0,.056,.488,bd),B(bw/2-.028,.244,0,.056,.488,bd),B(-dw/2,.188,-.012,.010,.176,bd-.05),B(dw/2,.188,-.012,.010,.176,bd-.05)],32,(ctr[0],ctr[1],0),yaw,snd='wood',fr=.6,heavy=1)
def place(lx,lz,c=ctr,y=yaw): a=np.radians(y); return c[0]+lx*cos(a)+lz*sin(a),c[1]-(-lx*sin(a)+lz*cos(a))
fh=.160; D=[box(dw-.006,fh,.018,.003).t(0,0,0).m('paintw').col(CR).grain(0)]; bx,bh,bz=dw-.030,.105,.33
D+=[box(bx,.006,bz,0).t(0,-.055,-bz/2-.009).m('pine').tint(1.1).grain(2),box(.010,bh,bz,.001).t(-bx/2+.005,-.005,-bz/2-.009).m('pine').tint(1.15).grain(2),box(.010,bh,bz,.001).t(bx/2-.005,-.005,-bz/2-.009).m('pine').tint(1.15).grain(2),box(bx,bh,.010,.001).t(0,-.005,-bz-.004).m('pine').tint(1.15).grain(0)]
kn=lathe([(0,0),(.007,0),(.0075,.010),(.012,.014),(.0175,.018),(.0182,.021),(.0165,.0238),(.012,.0252),(.0112,.0246),(.0065,.0268),(.003,.0282),(0,.0285)],20,45).rx(90); kn.cfn(lambda v,c:c*0+lin('8d9a92')*(.55+.6*smooth(.012,.022,v[:,2])[:,None])*(1+.25*np.cos(np.arctan2(v[:,1],v[:,0])*10)*(np.hypot(v[:,0],v[:,1])>.010))[:,None]).pbr(.42,.65); D.append(kn.t(0,0,.009))
for i in range(-1,2):
    e,n=place(i*dw,bd/2-.012); add('drawer%d'%(i+2),D,[B(0,0,0,dw-.010,fh-.004,.018),B(0,-.055,-bz/2-.009,bx,.008,bz),B(-bx/2+.005,-.005,-bz/2-.009,.010,bh,bz),B(bx/2-.005,-.005,-bz/2-.009,.010,bh,bz),B(0,-.005,-bz-.004,bx,bh,.010)],1.6,(e,n,.187),yaw,mesh='drawer',snd='wood',fr=.4,slide=.27)
# ------------------------------------------------------------------ TV, soundbar, DVDs
Tw,Th=1.24,.712; T=[box(Tw,Th,.030,.006).t(0,0,0).col('0b0b0c').pbr(.38),box(Tw*.72,Th*.62,.034,.012).t(0,-.09,-.026).col('121213').pbr(.6),box(Tw-.012,.020,.004,.001).t(0,-Th/2+.012,.0150).col('17181a').pbr(.3)]
sc=plane(Tw-.016,Th-.030,.0156).t(0,.008,0).m('screen'); T.append(sc)
for sx in(-1,1): T+=[box(.03,.075,.022,.004).t(sx*.44,-Th/2-.030,-.012).col('101011').pbr(.35),box(.035,.010,.235,.004).t(sx*.44,-Th/2-.066,-.012).col('101011').pbr(.35)]
T.append(box(.010,.003,.002,0).t(-.02,-Th/2+.012,.0175).col('7ab4ff').pbr(.5,0,.35)); hh=.512+.071+Th/2+.0005
e,n=place(.015,-.005); add('tv',T,[B(0,0,-.004,Tw,Th,.036),B(-.44,-Th/2-.066,-.012,.05,.010,.235),B(.44,-Th/2-.066,-.012,.05,.010,.235)],11,(e,n,hh),yaw,snd='tv',fr=.7,use='tv')
e,n=place(.245,.055); add('soundbar',[box(.60,.062,.092,.010).col('0f0f10').pbr(.75),box(.585,.050,.003,.001).t(0,0,.0455).col('1a1a1b').pbr(.95)],[B(0,0,0,.60,.062,.092)],2.2,(e,n,.3365),yaw,snd='box',fr=.6)
dv=[box(.190,.0142,.136,.0012).t(.004*((i*7)%3-1),.0142*i,.005*((i*5)%3-1)).col(['23262e','6a1a1c','1c1c1c','bdb6a6','1d3a48','3c2042','222222'][i%7]).pbr(.35) for i in range(7)]; dv.append(plane(.186,.098,.0735).t(0,.0425,0).m('print').rect(0,912,512,112).t(0,0,0)); e,n=place(-.51,.055); add('dvds',dv,[B(0,.0426,0,.195,.0994,.145)],.9,(e,n,.3125),yaw+6,snd='box',fr=.6)
# ------------------------------------------------------------------ heat pump on the west wall
T=[]; pr=[(0,.0),(.0,.30),(.012,.318),(.215,.318),(.233,.305),(.235,.292),(.235,.115),(.231,.100),(.205,.058),(.165,.030),(.02,.0)]; aw=.89
body=extrude([(a,b) for a,b in pr],aw,.004,38).ry(-90).m('paint').col('eceae4').pbr(.38); T.append(body)
T+=[box(aw+.001,.0035,.004,0).t(0,.158,.2345).col('6f6d68').pbr(.6),box(.70,.030,.05,.004).rx(28).t(-.02,.046,.180).col('161616').pbr(.6),box(.70,.007,.062,.002).rx(20).t(-.02,.032,.178).col('d9d6cf').pbr(.4),box(.70,.006,.050,.002).rx(16).t(-.02,.052,.196).col('1c1c1c').pbr(.5),box(.055,.040,.010,.003).t(aw/2-.045,.070,.216).rx(0).col('dcdad4').pbr(.4),box(.012,.008,.004,.001).t(aw/2-.095,.070,.2185).col('3f7bff').pbr(.4,0,1)]
lg=plane(.15,.0333,.2356).t(-aw/2+.085,.133,0).m('print').rect(512,512,288,64); T.append(lg); 
add('ac',T,[B(0,.16,.118,aw,.31,.225)],10,(0.0,1.826,1.862),90,snd='plastic',fr=.5,wall=1,use='ac')
# ------------------------------------------------------------------ pictures
def pic(name,w,h,prof,mat,rect,fm,fc,pos,yaw,mass,snd='frame',rough=None,metal=0,ins=None,extra=None,z=None,**k):
    d=max(b for a,b in prof); iw=max(a for a,b in prof); z=z if z is not None else .5*d; q=plane(w-2*iw+.004,h-2*iw+.004,z).m(mat); 
    if rect: q.rect(*rect)
    P=[frame(w,h,prof,fm,fc,rough,metal),q,box(w-.01,h-.01,.004,0).t(0,0,.002).col('3a3029').pbr(.9)]+(extra or []); add(name,P,[B(0,0,d/2,w,h,d)],mass,pos,yaw,snd=snd,fr=.5,wall=1,**k)
bp=lambda w,d:[(0,0),(0,d*.8),(w*.16,d),(w*.86,d),(w,d*.86),(w,0)]
pic('dogs',.546,.755,[(0,0),(0,.026),(.003,.028),(.020,.028),(.023,.024),(.023,0)],'dogs',None,'paint','17130f',(1.877,.002,1.8475),180,2.4,rough=.55,z=.018)
sp=[(0,0),(0,.020),(.007,.027),(.026,.027),(.034,.020),(.046,.017),(.052,.012),(.052,0)]; pic('painting',.71,.59,sp,'painting',None,'wood','4a2b1f',(.002,.635,1.725),90,3.2,z=.010)
pic('collage',.319,.415,[(0,0),(0,.018),(.002,.020),(.008,.020),(.010,.017),(.010,0)],'print',(800,0,400,512),'paint','c9c7c0',(.5175,.002,1.7425),180,1.1,rough=.35,metal=.55,z=.013)
OF='6e4a36'; R=[(0,0,336,240),(0,250,250,330),(344,0,336,250),(688,0,336,240),(260,260,250,212),(520,260,240,212),(770,260,250,202)]
SH=[(.360,.260,2.920,1.730),(.257,.297,3.2565,1.7545),(.316,.253,3.581,1.7265),(.368,.267,3.943,1.7275)]; pf=[(0,0),(0,.016),(.002,.018),(.027,.018),(.029,.016),(.029,0)]
for i,(w,h,e,y) in enumerate(SH): r=R[i]; pic('ship%d'%(i+1),w,h,pf,'ships',(*r,1024,768),'old',OF,(e,4.483,1.6165+h/2+.0005),0,.7,z=.009,lean=1)
for i,(w,h,n,y) in enumerate(((.317,.280,4.0815,2.102),(.332,.270,3.704,1.935),(.371,.287,4.1495,1.7365))): r=R[4+i]; pic('ship%d'%(i+5),w,h,pf,'ships',(*r,1024,768),'old',OF,(4.518,n,y),-90,.7,z=.009)
pic('goldframe',.37,.47,[(0,0),(0,.02),(.010,.028),(.022,.022),(.034,.024),(.044,.012),(.044,0)],'painting',None,'paint','b98d4b',(.002,3.912,1.765),90,1.4,rough=.38,metal=.7,z=.010)
lp=box(1.446,.034,.062,.004); n0=np.sin(lp.v[:,0]*31)*.002; lp.v[:,1]+=n0; add('ledge',[lp.m('old').col('5e3a24').grain(0),box(1.40,.05,.012,.002).t(0,.012,-.026).m('old').col('4c2f1e').grain(0)],[B(0,0,0,1.446,.034,.062)],2.2,(3.418,4.452,1.5995),0,snd='wood',fr=.7,wall=1)
add('whitebox',[box(.15,.16,.022,.004).t(0,0,.011).col('dedcd4').pbr(.5),box(.095,.10,.020,.006).t(-.006,.004,.028).col('e9e7e0').pbr(.45)],[B(0,0,.018,.15,.16,.036)],.35,(.002,1.055,2.09),90,snd='plastic',wall=1)
T=[box(.052,.215,.024,.006).t(0,0,.012).col('e6e5e0').pbr(.4),plane(.044,.128,.0245).m('print').rect(656,0,144,420).t(0,.028,0),box(.062,.085,.030,.005).t(0,-.075,.015).col('dcdad4').pbr(.45)]; add('acremote',T,[B(0,0,.015,.060,.215,.030)],.15,(4.518,3.495,1.612),-90,snd='plastic',wall=1,use='ac')
if __name__=='__main__': save('furn',L)
