from gk import *
import random
from decor import leaf,aim
import math
R=random.Random(9); rg=np.random.default_rng(9); L=[]
def add(*a,**k): x=Asset(*a,**k); L.append(x); return x
CH='7c2f1c'
def w_(p,ax=1,c=CH): return p.m('wood').col(c).grain(ax)
# ------------------------------------------------------------------ cherry display cabinet (front faces +z, turned towards the living room)
W,H_,D=.86,1.80,.40; o=[w_(box(.022,H_-.03,D-.02,.002).t(s*(W/2-.011),(H_-.03)/2,0)) for s in(-1,1)]+[w_(box(W+.03,.028,D+.02,.006).t(0,H_-.014,0),0),w_(box(W-.04,.02,D-.04,.001).t(0,.06,0),0),w_(box(W-.04,.02,D-.04,.001).t(0,.50,0),0),w_(box(W-.04,.055,.018,.001).t(0,.0275,D/2-.03),0),box(W-.04,H_-.06,.006,0).t(0,H_/2,-D/2+.014).m('wood').col('5b2113').grain(1)]
for k in(-1,1):
    x0=k*(W/4-.005); dw=W/2-.022; y0,y1=.50,H_-.036; z=D/2-.012
    o+=[w_(box(.048,y1-y0,.020,.003).t(x0+s*(dw/2-.024),(y0+y1)/2,z)) for s in(-1,1)]+[w_(box(dw-.096,.060,.020,.003).t(x0,y,z),0) for y in(y0+.03,y1-.03)]
    q=Part([[x0-dw/2+.046,y0+.05,z-.002],[x0+dw/2-.046,y0+.05,z-.002],[x0+dw/2-.046,y1-.05,z-.002],[x0-dw/2+.046,y1-.05,z-.002]],[[0,1,2,3]],[[[0,0],[1,0],[1,1],[0,1]]],'glass').col('8a9296').pbr(.04,0,0,.12); o.append(q); o.append(sphere(.011,12,8,(1,1,.8)).t(k*.030,1.06,z+.020).col('8f8c86').pbr(.25,.95))
    for j,(h,y) in enumerate(((.20,.375),(.20,.165))): o+=[w_(box(dw,h-.008,.020,.004).t(x0,y,z),0)] ; o.append(sphere(.011,12,8,(1,1,.8)).t(x0,y,z+.020).col('8f8c86').pbr(.25,.95))
for y in(.80,1.08,1.36): o.append(box(W-.05,.007,D-.07,.001).t(0,y,-.005).col('7f8f90').pbr(.08,0,0,0).tint(.45))
gc=lambda r,h,c,pm:lathe([(0,.001),(r*.8,0),(r*.86,h*.4),(r,h),(r*.93,h),(r*.78,h*.12),(0,h*.10)],12,50).col(c).pbr(*pm)
for y in(.512,.806,1.086,1.366):
    for i in range(11): x=-.36+.072*i+R.uniform(-.008,.008); c=R.choice(['c9ced2','dfe3e6','c9ced2','a3202a','e7e0d2','c9ced2','8a2a2a']); o.append(gc(R.uniform(.018,.028),R.uniform(.05,.11),c,(.12,.0,0,0)).tint(.8).t(x,y,R.uniform(-.05,.09)))
add('cabinet',o,[B(0,H_/2,0,W,H_,D)],70,(6.42,3.955,.002),-90,snd='wood',heavy=2,fr=.7)
# the globe on its stand
g=sphere(.142,36,22); g.m('globe'); g.uv=g.uv/A(2*pi*g.uv[...,0].max()/(2*pi) if False else g.uv[...,0].max(),g.uv[...,1].max()); gl=[g.t(0,.185,0),lathe([(0,0),(.075,0),(.078,.004),(.070,.012),(.020,.018),(.008,.030),(.007,.046),(0,.046)],24,45).col('1a1a1c').pbr(.35)]; an=np.radians(np.linspace(-90,90,21)); gl+=[tube(np.stack([.152*np.cos(an),.185+.152*np.sin(an),0*an],-1),.0035,6).rz(0).col('b89a50').pbr(.3,.95)]; add('globe',gl,[Sp(0,.185,0,.146),Cy(0,.010,0,.076,.020)],.9,(6.42,4.235,1.8045),-60,snd='plastic',fr=.5,com=[0,.10,0])
# brick piranha plant and cactus from the photo
def pot(c): return [box(.060,.045,.060,.006).t(0,.0225,0).col(c).pbr(.28),box(.070,.016,.070,.005).t(0,.050,0).col(c).pbr(.28)]
ph=[sphere(.040,16,10,(1,.9,1)).rx(-15).t(0,.150,0).col('b8131d').pbr(.25)]+[sphere(.0085,8,6,(1,.4,1)).t(.040*np.sin(a)*np.cos(b),.150+.036*np.sin(b),.040*np.cos(a)*np.cos(b)).col('f1ece4').pbr(.25) for a,b in((0,.6),(1,.3),(2,.7),(3.2,.4),(4.2,.6),(5.2,.2),(.5,-.3),(2.6,-.2))]+[lathe([(.041,-.004),(.046,0),(.041,.004)],20,60).rx(20).t(0,.152,0).col('f1ece4').pbr(.25),tube([(0,.05,0),(.006,.115,0)],.008,8).col('1f8a3a').pbr(.3)]+[aim(leaf(.06,.035,.1,.3,1,3,'paint').col('1f8a3a').pbr(.3),(0,.075,0),A(s,.5,.2)) for s in(-1,1)]
add('piranha',pot('1c6e34')+ph,[B(0,.029,0,.068,.058,.068),Sp(0,.150,0,.040)],.25,(6.40,4.005,1.8045),-80,snd='plastic',fr=.6)
fl=pot('2f8f46')
for i in range(9): a=i*.7; p=A(.045*sin(a),.13+.02*(i%3),.040*cos(a)); fl+=[tube([(0,.05,0),p],.0026,5,cap=False).col('2f8f46').pbr(.35)]+[sphere(.0105,8,6).t(*p).col(['c2222c','d9454a','a5121c'][i%3]).pbr(.3)]
add('redplant',fl,[B(0,.029,0,.068,.058,.068),B(0,.125,0,.08,.06,.08)],.2,(6.40,3.865,1.8045),-95,snd='plastic',fr=.6)
# ------------------------------------------------------------------ hanging basket of trailing vines with one red rose; origin at the hook
P=[tube(np.stack([.016*np.sin(np.linspace(0,1.6*pi,14)),-.016+.016*np.cos(np.linspace(0,1.6*pi,14)),0*np.linspace(0,1,14)],-1),.0022,6).col('1a1a1c').pbr(.4,.5)]
Y=-.62
for i in range(3): a=i*2*pi/3; P.append(tube([(0,-.03,0),(.118*sin(a),Y+.12,.118*cos(a))],.0013,5,cap=False).col('1a1a1c').pbr(.4,.5))
bk=lathe([(0,Y+.01),(.062,Y+.01),(.080,Y+.045),(.095,Y+.115),(.099,Y+.122),(.091,Y+.122),(.082,Y+.085),(0,Y+.085)],24,55).m('wicker').col('3a2a20'); P.append(bk)
vines=[]
for i in range(46):
    a=i*2.39996+R.uniform(-.2,.2); l=R.uniform(.18,.62)*(1 if i%4 else .55); r0=.085; out=R.uniform(.05,.20); q=[(r0*.5*sin(a),Y+.10,r0*.5*cos(a)),(r0*1.05*sin(a),Y+.150+R.uniform(0,.05),r0*1.05*cos(a)),((r0+out*.75)*sin(a),Y+.09,(r0+out*.75)*cos(a))]; n=max(2,int(l/.09)); 
    for j in range(1,n+1): t=j/n; q.append(((r0+out*(.95-.25*t)+R.uniform(-.018,.018))*sin(a+R.uniform(-.09,.09)),Y+.07-l*t,(r0+out*(.95-.25*t)+R.uniform(-.018,.018))*cos(a+R.uniform(-.09,.09))))
    c=bez(q,4); P.append(tube(c,.0016,4,cap=False).col('4b4a2a').pbr(.7)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; k=int(s[-1]/.034)
    for j in range(k):
        u=(j+.6)/k*s[-1]; p=A(*[np.interp(u,s,c[:,z]) for z in range(3)]); b=a+(1 if j%2 else -1)*R.uniform(.6,1.5); d=A(sin(b),R.uniform(-.75,.15),cos(b)); d/=np.linalg.norm(d); sz=R.uniform(.034,.050)*(1-.30*u/s[-1]); lf=leaf(sz,sz*.86,R.uniform(.05,.3),R.uniform(.1,.4),1,3).col([1,1,1]).tint(R.uniform(1.0,1.8)); P.append(aim(lf,p,d))
for i in range(74):   # leafy crown that hides the pot
    a=i*2.39996; r=.105*math.sqrt((i+.5)/74); h=R.uniform(.03,.16)*(1.25-r*5); p=A(r*sin(a),Y+.10,r*cos(a)); q=p+A(sin(a)*(.02+r*.5),h,cos(a)*(.02+r*.5)); P.append(tube([p,q],.0014,4,cap=False).col('4b4a2a').pbr(.7))
    for j in range(3): b=a+R.uniform(-1.6,1.6); d=A(sin(b),R.uniform(-.35,.5),cos(b)); sz=R.uniform(.036,.054); P.append(aim(leaf(sz,sz*.84,R.uniform(.05,.3),R.uniform(.1,.4),1,2).col([1,1,1]).tint(R.uniform(.8,1.4)),p+(q-p)*(1-.28*j),d/np.linalg.norm(d)))
st=bez([(.01,Y+.09,0),(.02,Y+.13,.01),(-.005,Y+.19,.02),(.0,Y+.245,.03)],6); P.append(tube(st,.0032,6).col('2d4a22').pbr(.6))
for j,(t,sg) in enumerate(((5,1),(8,-1),(11,1),(14,-1),(16,1))): p=st[t]; P+=[aim(leaf(.075,.048,.15,.3,1,4).col([1,1,1]).tint(.8),p+A(sg*.018,.004,0),A(sg,.25,R.uniform(-.6,.6))),tube([p,p+A(sg*.02,.005,0)],.0014,4,cap=False).col('2d4a22')]
rc=st[-1]
for i in range(19):   # rose petals
    t=i/18; a=i*2.39996; r=.006+.036*t; h=.020*(1-t)+.012; q=grid(lambda U,V:np.stack([(U-.5)*(.020+.040*t)*np.sin(np.clip(V*1.25+.15,0,1)*pi*.62+.35),V*(.040-.006*t),(.0025+.020*t)*V**1.6+ (2*U-1)**2*-.010*(1-.4*t)+.007*t*np.maximum(0,V-.75)*4],-1),4,4).a(70).col('8c0a14').tint(.75+.5*t).pbr(.7); q.t(0,0,r*.55).ry(np.degrees(a)).t(rc[0],rc[1]-.006+.004*(1-t),rc[2]); P+= [q,q.cp().flip().tint(.75)]
add('vines',P,[Cy(0,Y+.05,0,.12,.14),Cy(0,Y-.25,0,.19,.46)],2.2,(4.965,1.195,2.13),0,snd='wicker',ball=1,soft=1,com=[0,Y+.03,0],nocol=1)
add('hook',[tube(bez([(0,-.02,0),(0,0,0),(-.08,.012,0),(-.20,.004,0)],6),.0045,8).col('141416').pbr(.4,.4),box(.008,.10,.026,.002).t(-.200,-.02,0).col('141416').pbr(.4,.4),tube([(-.196,-.06,0),(-.05,.006,0)],.0035,6).col('141416').pbr(.4,.4)],[],0,(4.965,1.195,2.13),0,static=1)
# a tall folded table leaf leaning beside the far door
bd=[extrude([(-.21,0),(.21,0),(.21,1.02),(.05,1.22),(-.21,1.22)],.030,.004).m('wood').col('8a3a1c').grain(1)]; add('board',bd,[B(0,.55,0,.42,1.10,.030)],7,(5.10,5.03,.004),0,rx=-6,snd='wood',fr=.7,stand='board')
if __name__=='__main__': save('nbr',L)
