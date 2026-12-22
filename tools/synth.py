import numpy as np, cv2, sys, time
import os; from paths import WORK; os.makedirs(WORK+'tex',exist_ok=True); os.chdir(WORK)   # reads and writes in the work folder
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.spatial import cKDTree
t0=time.time(); job=sys.argv[1]; rng=np.random.default_rng(sum(map(ord,job))); sin,cos,pi=np.sin,np.cos,np.pi
F=lambda n,s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%n,s)
def out(n,a): np.save('tex/%s.npy'%n,a.astype(np.float32)); cv2.imwrite('tex/%s.png'%n,np.clip(a,0,255).astype(np.uint8))
def nrm(h,lo=1,hi=99):
    a,b=np.percentile(h,[lo,hi]); return np.clip((h-a)/(b-a),0,1)
def tn(W,H,sx,sy=None):   # tileable gaussian noise, unit std
    sy=sx if sy is None else sy; n=rng.standard_normal((H,W)); fx=np.fft.fftfreq(W)[None];fy=np.fft.fftfreq(H)[:,None]
    n=np.fft.ifft2(np.fft.fft2(n)*np.exp(-2*pi**2*((fx*sx)**2+(fy*sy)**2))).real; return n/n.std()
def worley(S,n,k=2,jit=1):
    g=int(round(n**.5)); a,b=np.meshgrid(np.arange(g),np.arange(g)); p=np.stack([a.ravel(),b.ravel()],-1)+.5+(rng.random((g*g,2))-.5)*jit; p=p/g*S
    q=np.concatenate([p+np.array([i,j])*S for i in(-1,0,1) for j in(-1,0,1)]); q=q[((q>-S*.2)&(q<S*1.2)).all(1)]; t=cKDTree(q); x,y=np.meshgrid(np.arange(S)+.5,np.arange(S)+.5); d,i=t.query(np.stack([x.ravel(),y.ravel()],-1),k=k); d=d.reshape(S*S,-1); return [d[:,j].reshape(S,S)/S*g for j in range(k)]
XY=lambda W,H=None:np.meshgrid(np.arange(W)+.5,np.arange(H or W)+.5)
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def poly(S,pts,n=60,closed=False):  # smooth polyline through points -> dense pts px
    P=np.array(pts,float)*S; 
    if closed: P=np.vstack([P[-1],P,P[:2]])
    else: P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    o=[]
    for i in range(1,len(P)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=P[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-2][None]])
def dist(S,lines):
    m=np.full((S,S),255,np.uint8)
    for l in lines: cv2.polylines(m,[np.round(l*8).astype(np.int32)],False,0,1,cv2.LINE_AA,3)
    return cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)
def seam(S,lines,mm):   # groove + twin stitched welts; mm = px per millimetre
    d=dist(S,lines)/mm; h=-1.7*np.exp(-(d/1.3)**2)+.55*np.exp(-((d-4.2)/1.7)**2); st=np.zeros((S,S),np.float32)
    for l in lines:
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; q=np.arange(0,s[-1],3.6*mm); x=np.interp(q,s,l[:,0]); y=np.interp(q,s,l[:,1]); tx=np.interp(q+1,s,l[:,0])-x; ty=np.interp(q+1,s,l[:,1])-y; k=np.hypot(tx,ty)+1e-6; tx/=k;ty/=k
        for sd in(-1,1):
            for a,b,u,v in zip(x-ty*sd*4*mm,y+tx*sd*4*mm,tx,ty): cv2.line(st,(int((a-u*1.0*mm)*8),int((b-v*1.0*mm)*8)),(int((a+u*1.0*mm)*8),int((b+v*1.0*mm)*8)),1,max(1,int(.8*mm)),cv2.LINE_AA,3)
    return h+.35*cv2.GaussianBlur(st,(0,0),.35*mm)-.25*cv2.GaussianBlur(st,(0,0),1.2*mm),d
if job=='h_leather':
    S=512; a=worley(S,62**2,3); b=worley(S,30**2,2); h=SM(0,.42,a[1]-a[0])*.75+.35*SM(0,.3,b[1]-b[0])+.06*tn(S,S,1)+.10*tn(S,S,18); d=worley(S,120**2,1)[0]; h-=.25*(d<.13)*(rng.random((S,S))>.0); out('h_leather',40+200*nrm(h))
if job=='h_back':
    S=1024; mm=S/640; c=lambda *p:poly(S,p); L=[]
    oL=c((.052,-.02),(.06,.12),(.072,.24),(.105,.40),(.152,.53),(.185,.67),(.2,.84),(.2,1.02)); oR=c((.952,-.02),(.957,.12),(.935,.27),(.89,.47),(.855,.62),(.848,.8),(.845,1.02))
    iT=c((.225,.20),(.232,.135),(.27,.095),(.40,.088),(.60,.088),(.73,.095),(.79,.135),(.80,.20)); iL=c((.225,.20),(.236,.31),(.262,.42),(.30,.52),(.345,.607)); iR=c((.80,.20),(.785,.32),(.755,.45),(.725,.54),(.70,.607)); lu=c((.345,.607),(.40,.622),(.52,.612),(.64,.618),(.70,.607)); dL=c((.345,.607),(.358,.71),(.35,.85),(.345,1.02)); dR=c((.70,.607),(.70,.74),(.698,.88),(.695,1.02))
    s1,d1=seam(S,[oL,oR,iT,iL,iR,dL,dR],mm); d2=dist(S,[lu])/mm; x,y=XY(S); x/=S;y/=S; h=s1; h+=5.0*(1-np.exp(-np.minimum(d1,d2)/22)); h-=6*np.exp(-(d2/4.5)**2); up=(y<.612); h+=4.5*np.exp(-(d2/16)**1.5)*up*SM(.33,.38,x)*SM(.72,.67,x)
    # soft vertical folds in both inner panels, fan wrinkles from the lumbar ends
    w=.012*tn(S,S,40,90); cx=.5225; u=(x-cx)/(.30-.12*SM(.1,.62,y))+w*9; f=np.zeros((S,S))
    for q,a,ph in((3.1,1.,.3),(5.3,.8,1.7),(8.7,.55,.9),(13.1,.3,2.2)): f+=a*np.abs(sin(u*q+ph+.5*sin(y*7+q)))**.7
    inU=SM(.21,.26,x)*SM(.81,.76,x)*SM(.085,.15,y)*SM(.62,.50,y); h+=3.3*(f-f.mean())*inU*(.55+.45*SM(.5,.15,y)); inD=SM(.33,.38,x)*SM(.71,.66,x)*SM(.62,.66,y); f2=sum(a*np.abs(sin(((x-cx)/(.16+.12*(y-.6)))*q+ph)) for q,a,ph in((4.2,1,.5),(7.7,.7,1.1),(12.3,.4,.2))); h+=1.9*(f2-f2.mean())*inD*SM(1.05,.7,y)
    for ex,sd in((.345,-1),(.70,1)):
        dx=(x-ex)*sd; dy=y-.607; r=np.hypot(dx,dy); an=np.arctan2(dy,np.maximum(dx,1e-4)); fan=(np.abs(sin(an*7.5+1.0+1.5*sin(r*16)+w*14))**.6-.6); h+=5.2*fan*np.exp(-r/.13)*SM(.0,.03,dx)*SM(-.75,-.2,an)
    h+=.55*tn(S,S,16,34)+.9*tn(S,S,60)+.14*tn(S,S,3,5); k=worley(S,46**2,2); h-=.30*np.exp(-((k[1]-k[0])/.07)**2)*SM(-.2,1.2,tn(S,S,90)); print('range mm',h.min(),h.max()); out('h_back',128+h*9.5)
if job=='h_seat':
    S=1024; mm=S/640; c=lambda *p:poly(S,p); aL=c((.20,-.02),(.215,.14),(.25,.30),(.30,.44),(.33,.49),(.29,.56),(.235,.66),(.195,.80),(.18,1.02)); aR=c((.80,-.02),(.79,.14),(.755,.30),(.70,.44),(.67,.49),(.71,.56),(.765,.66),(.805,.80),(.82,1.02)); lu=c((.33,.49),(.42,.505),(.58,.503),(.67,.49)); eL=c((.33,.49),(.24,.485),(.12,.47)); eR=c((.67,.49),(.76,.485),(.88,.47))
    s1,d1=seam(S,[aL,aR],mm); d2=dist(S,[lu])/mm; d3=dist(S,[eL,eR])/mm; x,y=XY(S); x/=S;y/=S; h=s1+4.5*(1-np.exp(-np.minimum(d1,d2)/24))-4.5*np.exp(-(d2/4)**2)-2.0*np.exp(-(d3/3)**2)*np.exp(-np.abs(np.abs(x-.5)-.17)/.09); w=.012*tn(S,S,40,40)
    for ex,sd in((.33,-1),(.67,1)):
        dx=(x-ex)*sd; dy=y-.49; r=np.hypot(dx,dy); an=np.arctan2(dy,np.maximum(dx,1e-4)); h+=4.2*(np.abs(sin(an*6.5+.6+1.5*sin(r*18)+w*16))**.6-.6)*np.exp(-r/.11)*SM(0,.03,dx)
    f=sum(a*np.abs(sin((x-.5)*q+ph+w*q*3)) for q,a,ph in((14,1,.4),(23,.7,1.3),(37,.4,.1))); h+=1.5*(f-f.mean())*SM(.24,.34,x)*SM(.76,.66,x)*np.exp(-np.abs(y-.5)/.14)
    k=worley(S,38**2,2); k2=worley(S,84**2,2); cr=SM(-.4,1.1,tn(S,S,80)); h-=.55*np.exp(-((k[1]-k[0])/.06)**2)*cr+.3*np.exp(-((k2[1]-k2[0])/.09)**2)*cr; h+=.5*tn(S,S,18)+.9*tn(S,S,70)+.12*tn(S,S,3); print('range mm',h.min(),h.max()); out('h_seat',128+h*11)
def wood(W,H,freq,warp,kn=(),fib=1.0,seed=0):   # value field, grain along y
    x,y=XY(W,H); u=x/W; v=y/H; g=u*freq+warp*tn(W,H,W*.16,H*.33)+warp*.25*tn(W,H,W*.05,H*.14)
    for kx,ky,a,sx,sy in kn:
        for ox in(-1,0,1):
            for oy in(-1,0,1): g+=a*np.exp(-(((u-kx-ox)/sx)**2+((v-ky-oy)/sy)**2))
    f=g%1; ring=np.where(f<.82,(f/.82)**1.7,1-(f-.82)/.18); fb=.5*tn(W,H,.7,38)+.5*tn(W,H,1.6,90); return ring,fb,g
if job=='pine':
    W,H=512,1024; K=[(.27,.22,5.5,.045,.035),(.72,.63,6.5,.055,.04),(.18,.80,3.5,.03,.025)]; r,f,g=wood(W,H,7,1.1,K); x,y=XY(W,H); u,v=x/W,y/H; base=np.array([.72,.40,.17]); late=np.array([.50,.215,.07]); t=np.clip(.75*r+.07*f,0,1)[...,None]; c=base*(1-t)+late*t; c=c*(1+.05*tn(W,H,60,200))[...,None]
    for kx,ky,a,sx,sy in K:
        d=np.hypot((u-kx)/sx,(v-ky)/sy)+.12*tn(W,H,6); m=(1-SM(.42,.62,d))[...,None]; ring=(.5+.5*sin(d*26))[...,None]; c=c*(1-m)+m*(np.array([.17,.055,.02])*(1+.9*ring)); e=np.exp(-((d-.6)/.10)**2)[...,None]; c*=1-.6*e
    s=np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055); out('pine',s[...,::-1]*255)
if job=='h_wood':
    W,H=512,1024; r,f,g=wood(W,H,24,1.6); p=np.clip(tn(W,H,.55,16)-1.35,0,3); h=.62-.30*r+.10*f-.22*p; out('h_wood',255*nrm(h,.3,99.7))
if job=='h_old':
    W,H=512,1024; K=[(.33,.35,3.2,.04,.05),(.75,.78,2.6,.035,.045)]; r,f,g=wood(W,H,13,1.7,K); cr=np.clip(tn(W,H,1.1,55)-1.25,0,2); h=.66-.42*r+.17*f-.5*cr+.05*tn(W,H,1.2); x,y=XY(W,H)
    for kx,ky,a,sx,sy in K: d=np.hypot((x/W-kx)/sx,(y/H-ky)/sy); h=h*(1-np.exp(-(d/.55)**4))
    out('h_old',255*nrm(h,.3,99.7))
if job=='h_weave':
    S=512; n=64; x,y=XY(S); p=S/n; wx=.10*tn(S,S,6,50); wy=.10*tn(S,S,50,6); X=x/p+wx; Y=y/p+wy; s=np.sign(sin(pi*X)*sin(pi*Y)); warp=np.abs(sin(pi*X))**.6*(.62+.38*cos(pi*(Y%1-.5))); weft=np.abs(sin(pi*Y))**.6*(.62+.38*cos(pi*(X%1-.5))); h=np.where(s>0,warp,weft)*(1+.14*tn(S,S,1.2,40)+.14*tn(S,S,40,1.2)); out('h_weave',30+210*nrm(h,.5,99.5))
if job=='h_boucle':
    S=512; a=worley(S,34**2,2); b=worley(S,70**2,2); h=np.clip(1-a[0]*1.25,0,1)**.8+.5*np.clip(1-b[0]*1.2,0,1)+.13*tn(S,S,1.0)+.1*tn(S,S,24); out('h_boucle',20+225*nrm(h))
if job=='h_wicker':
    S=256; x,y=XY(S); r=4; st=2; Y=y/S*r; X=x/S*st; row=np.floor(Y); ph=np.where(row%2==0,0,pi); prof=np.sqrt(np.clip(1-((Y%1-.5)/.5)**2,0,1)); wv=.5+.5*cos(X*2*pi+ph); h=prof*(.45+.55*wv)+.03*tn(S,S,8,.8); stake=np.sqrt(np.clip(1-(((X+.5)%1-.5)/.10)**2,0,1))*.55; h=np.maximum(h,stake*(prof<.55)); out('h_wicker',15+235*nrm(h,.2,99.8))
if job=='h_herring':
    S=512; x,y=XY(S); n=6; c=x/S*n; col=np.floor(c); fx=c%1; sd=np.where(col%2==0,1,-1); t=(y/S*30+sd*fx*5+.12*tn(S,S,2,10))%1; ridge=np.abs(sin(pi*t))**.8; edge=SM(0,.05,fx)*SM(1,.95,fx); h=ridge*edge*(1+.18*tn(S,S,3))+.12*tn(S,S,1.2); out('h_herring',20+215*nrm(h,.5,99.5))
if job=='h_knit':
    S=256; x,y=XY(S); n=8; c=x/S*n; fx=(c%1-.5)*2; k=y/S*16; v=np.abs(sin(pi*(k+np.abs(fx)*.9)))**.7*np.sqrt(np.clip(1-fx**2,0,1)); rib=.55+.45*np.cos(np.floor(c)*pi); out('h_knit',20+220*nrm(v*(.45+.55*rib)+.06*tn(S,S,1)))
if job=='h_noise':   # generic: R fine plaster / brushed paint
    S=256; h=.55*tn(S,S,1.4)+.8*tn(S,S,5)+.8*tn(S,S,16); out('h_noise',128+h*26)
if job=='runner':
    S=512; n=8; rb=40; x,y=XY(S); Y=y/S*rb; rib=np.abs(sin(pi*Y))**.75; tw=.5+.5*sin((x/S*96+np.floor(Y)*.5)*2*pi+.6*tn(S,S,3)); h=rib*(.75+.25*tw); base=np.array([.42,.018,.028]); c=base*(.28+.85*h)[...,None]*(1+.10*tn(S,S,1.5,.6)+.07*tn(S,S,60,3))[...,None]; q=S/n; mask=np.zeros((S,S))
    a=np.abs((x+q/2)%q-q/2); b=np.abs((y+q/2)%q-q/2); dash1=(np.sin(x/S*2*pi*32)>-.15); dash2=(sin(y/S*2*pi*20)>-.05); mask=np.maximum((b<2.2)*dash1,(a<1.9)*dash2).astype(np.float32); mask=cv2.GaussianBlur(mask,(0,0),.7); mask*=np.clip(.75+.35*tn(S,S,12),.2,1); gold=np.array([.86,.60,.34]); c=c*(1-mask[...,None])+gold*mask[...,None]
    s=np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055); out('runner',s[...,::-1]*255); out('h_runner',30+190*(h*.8+.35*mask))
print(job,round(time.time()-t0,1))
