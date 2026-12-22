import numpy as np, cv2, sys, time
import os; from paths import WORK; os.makedirs(WORK+'tex',exist_ok=True); os.chdir(WORK)   # reads and writes in the work folder
from PIL import Image, ImageDraw, ImageFont, ImageFilter
t0=time.time(); job=sys.argv[1]; rng=np.random.default_rng(sum(map(ord,job))+1); pi=np.pi
F=lambda n,s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%n,s)
def tn(W,H,sx,sy=None):
    sy=sx if sy is None else sy; n=rng.standard_normal((H,W)); fx=np.fft.fftfreq(W)[None];fy=np.fft.fftfreq(H)[:,None]
    n=np.fft.ifft2(np.fft.fft2(n)*np.exp(-2*pi**2*((fx*sx)**2+(fy*sy)**2))).real; return n/n.std()
def noisy(im,a,s=1.2):
    A=np.asarray(im.convert('RGB')).astype(float); H,W=A.shape[:2]; return Image.fromarray(np.clip(A*(1+a*tn(W,H,s))[...,None],0,255).astype(np.uint8))
if job=='prints':
    A=Image.new('RGB',(2048,1024),(255,255,255)); d=ImageDraw.Draw(A)
    def cell(x,y,w,h,bg,fn,k=2):
        c=Image.new('RGB',(w*k,h*k),bg); q=ImageDraw.Draw(c); fn(c,q,k); A.paste(c.resize((w,h),Image.LANCZOS),(x,y))
    def hv(c,q,k):
        W,H=c.size; q.rectangle([0,0,W,H*.10],fill=(24,24,22)); q.text((W*.5,H*.05),'PARTYSPILL',font=F('Bold',18*k),fill=(226,205,120),anchor='mm')
        for i,(t,s) in enumerate((("HVEM I",84),("ROMMET?",84))): q.text((W*.07,H*(.16+.17*i)),t,font=F('Black',s*k),fill=(26,25,22))
        for i,t in enumerate(('DU, JEG ELLER NOEN HELT ANDRE? SPILLET SOM','AVSLØRER HVA VI EGENTLIG TENKER OM HVERANDRE')): q.text((W*.075,H*(.56+.045*i)),t,font=F('Bold',15*k),fill=(60,54,34))
        for i in range(7):
            x=W*(.12+.125*i); s=W*(.040+.008*(i%3)); q.ellipse([x-s*.55,H*.74-s*1.1,x+s*.55,H*.74],fill=(26,25,22)); q.pieslice([x-s,H*.75,x+s,H*.75+s*2.4],180,360,fill=(26,25,22))
        q.rectangle([0,H*.9,W,H],fill=(24,24,22)); q.text((W*.07,H*.95),'3+ SPILLERE',font=F('Bold',20*k),fill=(226,205,120),anchor='lm'); q.text((W*.93,H*.95),'16 ÅR+',font=F('Bold',20*k),fill=(226,205,120),anchor='rm')
    cell(0,0,512,512,(214,190,104),hv)
    def hs(c,q,k):
        W,H=c.size; q.rectangle([0,0,W*.2,H],fill=(24,24,22))
        for i,t in enumerate(('PARTYSPILL','3+ SPILLERE','16 ÅR+')): q.text((W*.018,H*(.13+.27*i)),t,font=F('Bold',12*k),fill=(226,205,120))
        q.text((W*.24,H*.5),'HVEM I ROMMET?',font=F('Black',37*k),fill=(26,25,22),anchor='lm')
    cell(0,512,512,96,(222,200,116),hs)
    def ru(c,q,k):
        W,H=c.size; q.rectangle([W*.27,H*.14,W*.73,H*.92],fill=(240,232,220)); q.rectangle([W*.283,H*.18,W*.717,H*.88],outline=(120,24,30),width=k); q.text((W*.5,H*.40),'RUMMY',font=F('ExtraBold',44*k),fill=(40,24,24),anchor='mm'); q.text((W*.5,H*.62),'COLLECTION CLASSIQUE',font=F('Medium',11*k),fill=(120,30,34),anchor='mm')
        for i,ch in enumerate('♥♠♦♣'): 
            x=W*(.43+.047*i);y=H*.77;s=6*k; col=(150,24,30) if i%2==0 else (30,24,24); q.polygon([(x-s,y),(x,y-s*1.2),(x+s,y),(x,y+s*1.2)],fill=col)
    cell(0,608,512,160,(134,20,30),ru)
    for i,(bg,t,fg) in enumerate((((236,230,218),'NORSK HAGELIV  ·  NATURENS KALENDER',(90,30,30)),((205,196,180),'KAKER TIL JUL',(150,40,40)),((228,222,212),'FUGLER I NORDEN',(40,60,60)))):
        def sp(c,q,k): W,H=c.size; q.text((W*.06,H*.5),t,font=F('SemiBold',19*k),fill=fg,anchor='lm'); q.rectangle([W*.93,H*.2,W*.955,H*.8],fill=fg)
        cell(0,768+48*i,512,48,bg,sp)
    def dv(c,q,k):
        W,H=c.size; r=7
        for i in range(r):
            bg=[(18,22,34),(120,26,28),(20,20,20),(206,200,188),(24,54,70),(58,30,64),(30,30,30)][i]; y=H*i/r; q.rectangle([0,y,W,y+H/r],fill=bg); q.line([0,y,W,y],fill=(150,150,150),width=k); q.text((W*(.06+.03*(i%3)),y+H/r/2),['JUL I SVINGEN','GRØSSET','REISEN TIL JULESTJERNEN','TRE NØTTER','FLÅKLYPA','NATT PÅ MUSEET','DØDEN PÅ OSLO S'][i],font=F('Bold',10*k),fill=(235,232,225) if sum(bg)<400 else (40,40,40),anchor='lm'); q.rectangle([W*.9,y+H/r*.25,W*.96,y+H/r*.75],fill=(200,200,205))
    cell(0,912,512,112,(20,20,20),dv)
    def rem(c,q,k):
        W,H=c.size; b=lambda x,y,r,f=(46,47,50):q.ellipse([W*x-r*k,H*y-r*k,W*x+r*k,H*y+r*k],fill=f,outline=(70,70,74))
        q.ellipse([W*.5-7*k,H*.045-7*k,W*.5+7*k,H*.045+7*k],fill=(150,28,30))
        for r in range(4):
            for cc in range(3): x=.24+.26*cc;y=.115+.055*r; q.rounded_rectangle([W*x-15*k,H*y-9*k,W*x+15*k,H*y+9*k],6*k,fill=(44,45,48)); q.text((W*x,H*y),'123456789*0#'[r*3+cc],font=F('Medium',12*k),fill=(214,214,214),anchor='mm')
        q.ellipse([W*.5-50*k,H*.46-50*k,W*.5+50*k,H*.46+50*k],fill=(172,174,178)); q.ellipse([W*.5-43*k,H*.46-43*k,W*.5+43*k,H*.46+43*k],fill=(30,31,33)); q.ellipse([W*.5-20*k,H*.46-20*k,W*.5+20*k,H*.46+20*k],fill=(54,55,59)); q.text((W*.5,H*.46),'OK',font=F('Bold',13*k),fill=(230,230,230),anchor='mm')
        for r in range(3):
            for cc in range(3): b(.24+.26*cc,.62+.06*r,8,[(46,47,50),(46,47,50),(60,61,66)][(r+cc)%3])
        for i,f in enumerate(((160,30,30),(30,120,50),(200,170,40),(40,70,150))): q.rounded_rectangle([W*(.2+.2*i)-9*k,H*.81-4*k,W*(.2+.2*i)+9*k,H*.81+4*k],3*k,fill=f)
        q.rounded_rectangle([W*.2,H*.86,W*.48,H*.895],5*k,fill=(150,24,28)); q.rounded_rectangle([W*.52,H*.86,W*.8,H*.895],5*k,fill=(225,225,228))
    cell(512,0,144,512,(22,22,24),rem)
    def hp(c,q,k):
        W,H=c.size; q.rounded_rectangle([W*.14,H*.06,W*.86,H*.33],8*k,fill=(150,160,146)); q.text((W*.5,H*.195),'22°',font=F('Medium',46*k),fill=(44,52,46),anchor='mm'); q.rounded_rectangle([W*.3,H*.40,W*.7,H*.47],8*k,fill=(228,120,60))
        for r in range(4):
            for cc in range(2): q.rounded_rectangle([W*(.15+.38*cc),H*(.53+.1*r),W*(.47+.38*cc),H*(.595+.1*r)],7*k,fill=(208,210,212))
    cell(656,0,144,420,(236,236,234),hp)
    def col(c,q,k):   # painted stand-in portraits, no real faces
        W,H=c.size; B=[(.045,.035,.485,.49),(.515,.035,.955,.49),(.045,.51,.485,.965),(.515,.51,.955,.965)]
        P=[((236,204,140),'l',(38,58,120)),((96,70,48),'s',(38,42,56)),((150,112,70),'s',(34,38,50)),((158,96,52),'l',(44,84,150))]
        for (x0,y0,x1,y1),(hair,ln,cl) in zip(B,P):
            w,h=int((x1-x0)*W),int((y1-y0)*H); v=Image.new('RGB',(w,h)); g=ImageDraw.Draw(v)
            for y in range(h): t=y/h; g.line([0,y,w,y],fill=tuple(int(a+(b-a)*min(1,t/.42)) for a,b in zip((120,166,206),(214,226,232))) if t<.42 else tuple(int(a+(b-a)*((t-.42)/.58)) for a,b in zip((96,136,164),(58,92,116))))
            pts=[(0,h*.42)]+[(w*i/9,h*(.42-.10*abs(np.sin(i*1.7+hair[0])))) for i in range(10)]+[(w,h*.43)]; g.polygon(pts,fill=(98,120,140))
            cx=w*.5; sk=(232,190,160); 
            if ln=='l': g.ellipse([cx-w*.20,h*.10,cx+w*.20,h*.52],fill=hair); g.rectangle([cx-w*.20,h*.30,cx+w*.20,h*.64],fill=hair)
            g.polygon([(cx-w*.36,h),(cx-w*.30,h*.66),(cx-w*.10,h*.57),(cx+w*.10,h*.57),(cx+w*.30,h*.66),(cx+w*.36,h)],fill=cl); g.polygon([(cx-w*.09,h*.56),(cx,h*.80),(cx+w*.09,h*.56)],fill=(240,240,238)); g.rectangle([cx-w*.055,h*.44,cx+w*.055,h*.59],fill=(214,168,138)); g.ellipse([cx-w*.125,h*.17,cx+w*.125,h*.49],fill=sk)
            if ln=='l': g.pieslice([cx-w*.15,h*.12,cx+w*.15,h*.46],180,360,fill=hair); g.rectangle([cx-w*.17,h*.27,cx-w*.11,h*.6],fill=hair); g.rectangle([cx+w*.11,h*.27,cx+w*.17,h*.6],fill=hair); g.ellipse([cx-w*.03,h*.70,cx+w*.03,h*.745],fill=(226,226,230))
            else: g.pieslice([cx-w*.138,h*.125,cx+w*.138,h*.40],175,365,fill=hair); g.polygon([(cx-w*.02,h*.6),(cx+w*.02,h*.6),(cx+w*.035,h*.82),(cx,h*.86),(cx-w*.035,h*.82)],fill=(70,24,34))
            v=v.filter(ImageFilter.GaussianBlur(2.2*k)); a=np.asarray(v).astype(float); a=a*(1+.05*tn(w,h,1.5*k,4*k)+.05*tn(w,h,5*k,1.5*k))[...,None]; c.paste(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.ModeFilter(7)),(int(x0*W),int(y0*H)))
    cell(800,0,400,512,(236,234,226),col)
    def gb(c,q,k):
        W,H=c.size; q.rounded_rectangle([W*.1,H*.06,W*.9,H*.50],10*k,fill=(92,94,104)); q.rectangle([W*.24,H*.11,W*.76,H*.44],fill=(140,152,60)); 
        for i in range(5): q.rectangle([W*(.28+.09*i),H*(.36-.03*(i%3)),W*(.34+.09*i),H*.42],fill=(60,76,34))
        q.text((W*.1,H*.555),'GAME',font=F('BoldItalic',15*k),fill=(40,44,110),anchor='lm'); x,y,r=W*.27,H*.72,W*.055; q.rectangle([x-3*r,y-r,x+3*r,y+r],fill=(36,36,40)); q.rectangle([x-r,y-3*r,x+r,y+3*r],fill=(36,36,40))
        for x,y in((.63,.76),(.82,.69)): q.ellipse([W*x-13*k,H*y-13*k,W*x+13*k,H*y+13*k],fill=(140,30,76))
        for x in(.38,.55): q.rounded_rectangle([W*x-13*k,H*.91-4*k,W*x+13*k,H*.91+4*k],4*k,fill=(110,110,118))
    cell(1200,0,220,256,(204,200,190),gb)
    def fl(c,q,k): W,H=c.size; q.rectangle([W*.27,0,W*.55,H],fill=(245,245,245)); q.rectangle([0,H*.37,W,H*.63],fill=(245,245,245)); q.rectangle([W*.34,0,W*.48,H],fill=(12,34,92)); q.rectangle([0,H*.435,W,H*.565],fill=(12,34,92))
    cell(1200,256,128,96,(186,12,34),fl)
    def wg(bg,wn):
        def f(c,q,k):
            W,H=c.size; q.rectangle([0,H*.8,W,H],fill=(150,24,26)); q.line([0,H*.78,W,H*.78],fill=(222,180,90),width=2*k)
            for i in range(6): q.rectangle([W*(.055+.155*i),H*.22,W*(.165+.155*i),H*.60],fill=wn,outline=(70,50,30),width=k)
        return f
    cell(1200,352,256,64,(232,226,210),wg(0,(255,214,130))); cell(1200,416,256,64,(28,84,52),wg(0,(255,214,130)))
    def ac(c,q,k):
        W,H=c.size; x,y,s=W*.12,H*.5,8*k
        for a in(-90,30,150): r=np.radians(a); ux,uy=np.cos(r),np.sin(r); p=lambda l,o:(x+ux*l-uy*o,y+uy*l+ux*o); q.polygon([p(0,0),p(s,s*.55),p(2*s,0),p(s,-s*.55)],fill=(120,122,126))
        q.text((W*.24,H*.5),'MITSUBISHI ELECTRIC',font=F('Medium',15*k),fill=(130,132,136),anchor='lm')
    cell(512,512,288,64,(238,238,236),ac)
    def chk(c,q,k):
        W,H=c.size
        for i in range(8):
            for j in range(8): q.rectangle([W*i/8,H*j/8,W*(i+1)/8,H*(j+1)/8],fill=(26,44,66) if (i+j)%2 else (222,220,212))
    cell(1424,0,128,128,(255,255,255),chk)
    def nk(c,q,k):
        W,H=c.size; n=48; m=24; s=W/n
        def st(x,y): q.rectangle([(x%n)*s,y*H/m,(x%n)*s+s*.92,(y+.9)*H/m],fill=(232,226,214))
        for x in range(n):
            if x%2==0: st(x,2);st(x,21)
            st(x,4);st(x,19)
        for c0 in range(6,n,12):
            for a in range(-5,6):
                st(c0+a,12); 
                if abs(a)<=5: st(c0+a,12+a) ; st(c0+a,12-a)
            for a in(-2,-1,1,2): st(c0+a,8);st(c0+a,16)
    cell(1424,128,256,128,(150,20,30),nk)
    def g1(c,q,k):
        W,H=c.size
        for j in range(8):
            for i in range(7):
                x=W*(i+.5*(j%2)+.3)/7; y=H*(j+.55)/8; s=H*(.045+.012*rng.random()); lc=(70+int(rng.integers(30)),78,62)
                for a,t in((1.0,0),(.8,.5),(.55,1.0)): q.polygon([(x-s*a*.62,y+s*(.6-t)),(x,y+s*(-.55-t)),(x+s*a*.62,y+s*(.6-t))],fill=lc)
                q.rectangle([x-s*.07,y+s*.6,x+s*.07,y+s*.85],fill=(110,84,60))
        for _ in range(500): x,y=rng.random(2)*[W,H]; r=rng.random()*1.6*k; q.ellipse([x-r,y-r,x+r,y+r],fill=(214,200,170))
    cell(1024,512,512,512,(232,218,190),g1)
    def g2(c,q,k):
        W,H=c.size
        for j in range(9):
            for i in range(9):
                x=W*(i+.5*(j%2)+.25)/9; y=H*(j+.5)/9; r=H*.040
                for a in range(6): t=a*pi/3+.3*(i%3); q.line([x,y,x+r*np.cos(t),y+r*np.sin(t)],fill=(98,58,24),width=2*k); q.ellipse([x+r*np.cos(t)-2.4*k,y+r*np.sin(t)-2.4*k,x+r*np.cos(t)+2.4*k,y+r*np.sin(t)+2.4*k],fill=(98,58,24))
                q.ellipse([x-r*.32,y-r*.32,x+r*.32,y+r*.32],outline=(98,58,24),width=2*k)
    cell(1536,512,512,512,(184,134,78),g2)
    A=noisy(A,.022,1.0); ImageDraw.Draw(A).rectangle([2020,480,2047,511],fill=(255,255,255)); A.save('tex/prints.png')
if job=='skirt':   # woven tapestry skirt redrawn from the photo: sage ground, crimson and salmon poinsettias, dark scalloped edge
    S=2048; C=S/2; DK=(30,15,10); SG=(56,58,34); CR=(128,20,24); SA=(120,58,40); A=Image.new('RGB',(S,S),(11,8,7)); d=ImageDraw.Draw(A); sr=np.random.default_rng(8)
    Re=lambda a,o=0:C*(.925+.055*np.abs(np.sin(6.5*a+.4))**.75-o); ring=lambda o,m=720:[(C+Re(a,o)*np.cos(a),C+Re(a,o)*np.sin(a)) for a in np.linspace(0,2*pi,m,endpoint=False)]
    d.polygon(ring(.0),fill=(17,15,11)); d.polygon(ring(.030),fill=SG); 
    def band(o,w,c): p=ring(o); d.line(p+p[:2],fill=DK,width=w+8,joint='curve'); d.line(p+p[:2],fill=c,width=w,joint='curve')
    band(.052,20,SA); band(.076,8,CR); band(.205,16,SA); band(.222,6,CR)
    def petal(cx,cy,a,L,w,f,o,lw=5,v=None,wob=0.):
        t=np.linspace(0,1,18); s=w*np.sin(pi*t**.72)*(1-.10*t)*(1+wob*np.sin(t*19+a*7)); b=.10*L*np.sin(a*5+cx); q=lambda u,vv:(cx+np.cos(a)*L*u-np.sin(a)*(vv+b*u*u),cy+np.sin(a)*L*u+np.cos(a)*(vv+b*u*u)); p=[q(u,k) for u,k in zip(t,s)]+[q(u,-k) for u,k in zip(t[::-1],s[::-1])]; d.polygon(p,fill=f); d.line(p+[p[0]],fill=o,width=lw,joint='curve')
        if v: d.line([q(.10,0),q(.86,0)],fill=v,width=max(2,lw-1)); [d.line([q(u,0),q(u+.14,sg*w*.55*np.sin(pi*u**.72))],fill=v,width=max(2,lw-2)) for u in(.25,.42,.58) for sg in(-1,1)]
    def berry(x,y,r,c=CR): d.ellipse([x-r,y-r,x+r,y+r],fill=c,outline=DK,width=4); d.ellipse([x-r*.5,y-r*.55,x-r*.05,y-r*.1],fill=(176,92,66))
    def flower(cx,cy,R,rot,kind):
        for i in range(6): petal(cx,cy,rot+i*pi/3+.24,R*1.20,R*.20,(40,46,26) if i%2 else (66,66,38),DK,5,(92,84,50),.10)
        if kind: [petal(cx,cy,rot+i*2*pi/9+.08*np.sin(i*3),R*(1.02+.10*np.sin(i*2.3)),R*.25,CR if i%3 else (140,30,30),(84,8,14),5,(158,50,46),.07) for i in range(9)]; [petal(cx,cy,rot+.3+i*2*pi/6,R*.60,R*.19,(146,34,34),(88,8,14),4,(168,64,54)) for i in range(6)]
        else: [petal(cx,cy,rot+i*2*pi/9+.08*np.sin(i*3),R*(1.0+.10*np.sin(i*2.9)),R*.21,SA if i%2 else (132,70,46),DK,6,(128,26,26),.09) for i in range(9)]; [petal(cx,cy,rot+.3+i*2*pi/6,R*.56,R*.15,(142,82,54),DK,5,(128,26,26)) for i in range(6)]
        for i in range(8): a=i*2.4+rot; r=R*.085*np.sqrt(i); berry(cx+r*np.cos(a),cy+r*np.sin(a),R*.052,(150,96,50) if kind else CR)
    n=26   # border: holly sprigs and ribbon knots between the two bands
    for i in range(n):
        a=(i+.5)*2*pi/n; r=Re(a,.140); x,y=C+r*np.cos(a),C+r*np.sin(a)
        if i%3==0: [petal(x,y,a+pi/2+s*.0+(0 if s>0 else pi),C*.105,C*.026,SA,DK,4,CR) for s in(-1,1)]; berry(x,y,C*.017)
        else: [petal(x,y,a+pi/2+q,C*.080,C*.021,c,DK,4,(150,96,60)) for q,c in((.45,SA),(-.5,(66,66,38)),(pi+.4,(66,66,38)),(pi-.5,SA))]; [berry(x+C*.020*np.cos(a+q),y+C*.020*np.sin(a+q),C*.0125) for q in(0,2.1,4.2)]
    for i in range(6): a=i*pi/3+.35; flower(C+C*.475*np.cos(a),C+C*.475*np.sin(a),C*(.235 if i%2 else .215),a*2.3,i%2)
    for i in range(6): a=i*pi/3+.35+pi/6; x,y=C+C*.60*np.cos(a),C+C*.60*np.sin(a); [petal(x,y,a+q,C*.095,C*.026,(40,46,26),DK,4,(92,84,50),.12) for q in(-.8,.8,2.6)]; [berry(x+C*.026*np.cos(q),y+C*.026*np.sin(q),C*.0165) for q in(a,a+2.1,a+4.2)]
    for i in range(3): a=i*2*pi/3+1.2; flower(C+C*.17*np.cos(a),C+C*.17*np.sin(a),C*.125,a,i%2)
    d.ellipse([C*.955,C*.955,C*1.045,C*1.045],fill=(10,8,7)); d.line([(C,C),(C-C*.62,C+C*.70)],fill=(24,20,13),width=7)
    A=A.resize((1024,1024),Image.LANCZOS); a=np.asarray(A).astype(float); S=1024; y,x=np.mgrid[:S,:S]; st=.10*np.sin(y*pi/1.35)+.05*np.sin(x*pi/1.1)+.09*tn(S,S,.8,.8)+.06*tn(S,S,9)+.05*tn(S,S,60); Image.fromarray(np.clip(a*(1+st)[...,None],0,255).astype(np.uint8)).save('tex/skirt.png')
if job=='needles':
    K=3; W,H=512*K,512*K; col=Image.new('RGB',(W,H),(24,46,20)); al=Image.new('L',(W,H),0); dc,da=ImageDraw.Draw(col),ImageDraw.Draw(al)
    for v in range(2):
        cy=H*(.25+.5*v); L=W*.94; x0=W*.01; layers=[]
        for ly,(n,b) in enumerate(((130,.50),(125,.76),(80,1.05))):
            for i in range(n):
                t=(i+rng.random())/n; s=1 if (i+ly)%2 else -1; px=x0+L*.86*t; py=cy+np.sin(t*5+v)*H*.006; ang=s*np.radians(rng.normal(46-14*t,9))*(1 if ly<2 else .55); ln=H*rng.uniform(.145,.19)*(1-.30*t**2)*(.86 if ly==2 else 1); ex,ey=px+np.cos(ang)*ln,py+np.sin(ang)*ln*.98; w=rng.uniform(3.3,4.8)*K*.9
                g=b*rng.uniform(.8,1.2); tint=rng.random(); c0=np.array([26,62,30])*(1-tint)+np.array([48,78,26])*tint; nx,ny=-np.sin(ang)*w/2,np.cos(ang)*w/2; p=[(px+nx,py+ny),(ex+nx*.55,ey+ny*.55),(ex,ey),(ex-nx*.55,ey-ny*.55),(px-nx,py-ny)]
                dc.polygon(p,fill=tuple(int(min(255,q*g)) for q in c0)); da.polygon(p,fill=255); dc.line([(px,py),(ex,ey)],fill=tuple(int(min(255,q*g*1.35+6)) for q in c0),width=max(1,K//2))
        dc.line([(x0,cy),(x0+L*.86,cy+np.sin(5+v)*H*.006)],fill=(74,52,30),width=4*K); da.line([(x0,cy),(x0+L*.86,cy+np.sin(5+v)*H*.006)],fill=255,width=4*K)
    a=np.asarray(al.resize((512,512),Image.LANCZOS)); c=np.asarray(col).astype(np.float32); m=(np.asarray(al)>0).astype(np.float32); bl=cv2.GaussianBlur(c*m[...,None],(0,0),14); bw=cv2.GaussianBlur(m,(0,0),14); fill=bl/np.maximum(bw,1e-3)[...,None]; c=np.where(m[...,None]>0,c,np.where(bw[...,None]>1e-3,fill,(26,48,22))); c=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA)
    Image.fromarray(np.dstack([np.clip(c,0,255).astype(np.uint8),a])).save('tex/needles.png')
if job=='leaf':
    W,H=256,512; y,x=np.mgrid[:H,:W]; u=(x+.5)/W*2-1; v=(y+.5)/H; au=np.abs(u); base=np.array([20,46,24.]); lt=np.array([52,86,40.]); vein=np.exp(-((((v*26+au*7)%1)-.5)/.10)**2)*.16*(au>.06); mid=np.exp(-(u/.045)**2); t=.35+.25*tn(W,H,22)*.4+vein+.18*(1-au); c=base*(1-t)[...,None]+lt*t[...,None]; c=c*(1-mid[...,None]*.8)+np.array([120,140,78.])*mid[...,None]*.8; ed=np.clip((au-.90)/.1,0,1)[...,None]; c=c*(1-ed*.5)+np.array([70,48,30.])*ed*.5; Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save('tex/leaf.png')
if job=='globe':
    W,H=1024,512; A=Image.new('RGB',(W,H),(38,112,150)); d=ImageDraw.Draw(A); P=lambda q:[((lo+180)/360*W,(90-la)/180*H) for lo,la in q]
    for y in range(0,H,2): d.line([0,y,W,y],fill=tuple(int(v) for v in np.array([30,96,140])+np.array([20,40,30])*np.sin(y/H*pi)))
    L={'na':[(-168,66),(-140,70),(-95,72),(-80,68),(-62,58),(-56,50),(-70,43),(-81,30),(-80,25),(-90,29),(-97,26),(-94,17),(-83,9),(-78,8),(-90,14),(-106,22),(-117,32),(-125,42),(-130,54),(-150,59),(-165,60)],'sa':[(-79,8),(-60,10),(-50,1),(-35,-7),(-40,-22),(-55,-34),(-65,-42),(-70,-54),(-74,-48),(-71,-30),(-70,-17),(-81,-5)],'eu':[(-10,37),(-9,43),(0,47),(-4,49),(5,53),(9,57),(5,59),(6,63),(15,69),(28,71),(42,67),(60,69),(72,72),(105,78),(140,73),(178,69),(178,64),(160,60),(156,52),(142,59),(136,54),(140,48),(129,42),(122,39),(121,30),(108,21),(107,11),(103,2),(99,9),(94,17),(88,22),(80,13),(77,8),(72,20),(62,25),(57,24),(52,15),(43,13),(36,28),(36,36),(27,37),(23,37),(16,39),(12,44),(4,43),(0,39)],'af':[(-6,35),(10,37),(20,32),(33,31),(43,11),(51,11),(40,-4),(40,-16),(33,-27),(26,-34),(18,-34),(12,-18),(9,-1),(8,4),(-8,4),(-17,14),(-16,24)],'au':[(114,-22),(130,-12),(137,-13),(142,-11),(153,-27),(148,-38),(138,-35),(118,-35)],'gr':[(-55,60),(-22,70),(-20,81),(-60,82),(-72,77)],'an':[(-180,-72),(-60,-66),(0,-70),(90,-66),(180,-72),(180,-90),(-180,-90)],'uk':[(-5,50),(1,52),(-3,58),(-6,56)],'jp':[(131,32),(140,36),(142,44),(138,38)],'nz':[(168,-46),(178,-38),(174,-36)],'md':[(44,-25),(50,-15),(47,-25)],'id':[(96,5),(106,-6),(118,-8),(116,4),(104,0)]}
    cs=[(190,170,90),(120,150,70),(200,150,90),(150,160,90),(200,130,80)]
    for i,(k,q) in enumerate(L.items()): d.polygon(P(q),fill=(232,236,236) if k in('an','gr') else cs[i%5],outline=(90,70,40))
    for lo in range(-180,180,30): d.line(P([(lo,89),(lo,-89)]),fill=(70,130,160))
    A=A.filter(ImageFilter.GaussianBlur(.8)).resize((512,256),Image.LANCZOS); A.save('tex/globe.png')
print(job,round(time.time()-t0,1))
