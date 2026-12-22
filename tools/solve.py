import numpy as np, json
import os; from paths import WORK; os.makedirs(WORK+'tex',exist_ok=True); os.chdir(WORK)   # reads and writes in the work folder
from scipy.optimize import least_squares
CX,CY=756.,1008.
O=[]  # (photo,u,v,E,N,H,weight)
def o(p,u,v,E,N,H,w=1.): O.append((p,u,v,E,N,H,w))
# ---- W photo
o('w',190,84,0.,0.,'Ht',2); o('w',70,17,None,0.,'Ht'); o('w',700,86,0.,None,'Ht'); o('w',1500,88,0.,None,'Ht',1)
o('w',199,612,0.02,0.02,'hr',2); o('w',600,627,.03,None,'hr'); o('w',1016,640,.03,'nRail','hr'); o('w',2,622,None,.03,'hr')
o('w',692,227,'ACe','ac0','ach1'); o('w',1066,228,'ACe','ac1','ach1')
o('w',290,303,.03,'p0','ph1'); o('w',552,306,.03,'p1','ph1'); o('w',556,549,.03,'p1','ph0'); o('w',302,541,.03,'p0','ph0')
o('w',62,292,'c1',.02,'ch1'); o('w',143,308,'c0',.02,'ch1'); o('w',155,489,'c0',.02,'ch0'); o('w',82,485,'c1',.02,'ch0')
o('w',268,270,'che','chn','chh'); o('w',258,14,'che','chn','H')
o('w',1080,213,'rode','rodn0','rodh'); o('w',1440,215,'rode',None,'rodh')
o('w',545,1022,'te0','tn0','th'); o('w',858,1040,'te0','tn1','th'); o('w',782,1368,'te1','tn1','th'); o('w',287,1322,'te1','tn0','th')
o('w',742,1675,'tbe1','tbn1',0.); o('w',378,1632,'tbe1','tbn0',0.)
o('w',1130,1200,'s2e','s2n',0.); o('w',1207,1155,'cb1e','cb1n',0.); o('w',1376,1167,'cb2e','cb2n',0.)
o('w',606,248,.03,'bx1','bxh1')
# ---- NW photo
o('nw',775,371,0.,'D','Ht',2); o('nw',690,360,0.,None,'Ht'); o('nw',20,284,0.,None,'Ht'); o('nw',845,347,None,'D','Ht')
o('nw',1200,1390,None,'D',0.); o('nw',1300,1440,None,'D',0.); o('nw',1400,1482,None,'D',0.)
o('nw',500,448,'rode','rodn1','rodh'); o('nw',60,405,'rode',None,'rodh')
o('nw',235,1405,'s2e','s2n',0.); o('nw',302,1345,'cb1e','cb1n',0.); o('nw',462,1312,'cb2e','cb2n',0.)
o('nw',525,812,.03,None,'hr'); o('nw',5,848,.03,None,'hr'); o('nw',1470,1762,'ble','bln',0.)
o('nw',690,1310,'tre','trn',0.); o('nw',668,455,'tre','trn','star')
o('nw',958,1545,'ca1e','ca1n',0.); o('nw',918,1443,'ca2e','ca2n',0.); o('nw',1235,1512,'ca3e','ca3n',0.)
# ---- N photo
o('n',848,331,'W','D','Ht',2); o('n',20,146,None,'D','Ht'); o('n',260,202,None,'D','Ht'); o('n',1100,206,'W',None,'Ht')
o('n',100,828,None,'D-','hr2'); o('n',380,826,None,'D-','hr2'); o('n',1060,819,'W-',None,'hr2'); o('n',1160,808,'W-',None,'hr2')
o('n',20,1448,None,'D',0.); o('n',160,1424,None,'D',0.); o('n',1173,1412,'W','jn',0.); o('n',1147,300,'W','jn2','jh')
o('n',370,1487,'ble','bln',0.); o('n',1072,1472,'bre','brn',0.); o('n',955,1755,'te1','tn1','th')
# ---- S photo
o('s',1447,5,0.,0.,None,.3); o('s',2,640,None,.03,'hr'); o('s',700,640,None,.03,'hr')
o('s',1088,252,'c1',.02,'ch1'); o('s',1250,250,'c0',.02,'ch1'); o('s',1230,480,'c0',.02,'ch0'); o('s',1078,479,'c1',.02,'ch0')
o('s',1452,533,.03,'p0','ph0'); o('s',728,1225,'te0','tn0','th'); o('s',765,1492,'te0','tn1','th')
o('s',652,1905,'tbe0','tbn1',0.); o('s',1290,155,'che','chn','chh')
# ---- E photo
o('e',160,551,0.,None,'Ht'); o('e',1009,567,0.,'D','Ht',2); o('e',600,559,0.,None,'Ht')
o('e',356,636,'ACe','ac0','ach1'); o('e',570,636,'ACe','ac1','ach1'); o('e',259,672,.03,'p1','ph1'); o('e',296,637,.03,'bx1','bxh1')
o('e',569,627,'rode','rodn0','rodh'); o('e',836,632,'rode','rodn1','rodh'); o('e',400,854,.03,None,'hr'); o('e',560,853,.03,None,'hr')
o('e',345,1147,'te1','tn0','th'); o('e',555,1134,'te1','tn1','th'); o('e',523,1055,'te0','tn1','th')
o('e',373,1307,'tbe1','tbn0',0.); o('e',540,1291,'tbe1','tbn1',0.); o('e',664,1142,'s2e','s2n',0.)
o('e',703,1125,'cb1e','cb1n',0.); o('e',790,1116,'cb2e','cb2n',0.); o('e',1006,1204,'ca1e','ca1n',0.); o('e',1160,1205,'ca3e','ca3n',0.)
o('e',920,1112,'tre','trn',0.); o('e',918,637,'tre','trn','star'); o('e',1198,1448,'bre','brn',0.)
o('e',1377,1558,'W','jn',0.,.5)
names=sorted({a for r in O for a in r[3:6] if isinstance(a,str) and a not in('D-','W-')}|{'W','D'})
init=dict(W=5.0,D=4.4,H=2.4,Ht=2.34,hr=1.12,hr2=1.2,nRail=2.6,ACe=.22,ac0=1.7,ac1=2.6,ach1=2.05,p0=.3,p1=1.1,ph1=1.9,ph0=1.2,c0=.4,c1=.75,ch1=1.9,ch0=1.4,che=.7,chn=.7,chh=1.9,
 rode=.1,rodn0=2.6,rodn1=3.8,rodh=2.1,te0=1.4,te1=2.7,tn0=1.3,tn1=1.9,th=.5,tbe0=1.5,tbe1=2.6,tbn0=1.35,tbn1=1.85,s2e=1.,s2n=2.6,cb1e=1.1,cb1n=2.9,cb2e=1.,cb2n=3.4,bx1=1.3,bxh1=2.05,
 ble=3.4,bln=3.5,bre=4.7,brn=2.9,tre=1.,trn=3.5,star=2.1,ca1e=2.2,ca1n=3.,ca2e=2.,ca2n=3.3,ca3e=2.6,ca3n=3.4,jn=3.,jn2=3.,jh=2.1)
cams=['w','nw','n','s','e']
# cam: E,N,h,yaw(from N cw),pitch(down +),roll
ci=dict(w=[3.6,1.7,1.5,-90,9,3],nw=[3.3,1.2,1.5,-45,9,0],n=[2.0,1.2,1.4,35,8,0],s=[2.2,3.1,1.5,195,12,0],e=[6.8,2.3,1.6,-80,12,0])
frees=[(i,k) for i,r in enumerate(O) for k in range(3,6) if r[k] is None]
x0=[1430.]+[v for c in cams for v in (ci[c][0],ci[c][1],ci[c][2],np.radians(ci[c][3]),np.radians(ci[c][4]),np.radians(ci[c][5]))]
nc=len(x0); x0+= [init[n] for n in names]; nn=len(x0)
for i,k in frees:
    x0.append({3:2.0,4:2.0,5:1.5}[k])
x0=np.array(x0)
def basis(y,p,r):
    f=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),-np.sin(p)]); right=np.array([np.cos(y),-np.sin(y),0.]); up=np.cross(right,f)
    c,s=np.cos(r),np.sin(r); return f, c*right+s*up, -s*right+c*up
fidx={fk:nn+j for j,fk in enumerate(frees)}
def val(x,d,i,k,a):
    if a is None: return x[fidx[(i,k)]]
    if a=='D-': return d['D']-.03
    if a=='W-': return d['W']-.03
    if isinstance(a,str): return d[a]
    return a
def res(x,full=False):
    f=x[0]; d=dict(zip(names,x[nc:nn])); B={c:(x[1+6*j:4+6*j],basis(*x[4+6*j:7+6*j])) for j,c in enumerate(cams)}; R=[]
    for i,r in enumerate(O):
        P=np.array([val(x,d,i,k,r[k]) for k in (3,4,5)]); C,(fw,ri,up)=B[r[0]]; q=P-C; z=max(q@fw,.05)
        R+= [r[6]*(CX+f*(q@ri)/z-r[1]), r[6]*(CY-f*(q@up)/z-r[2])]
    if full: return np.array(R)
    pr=[(d['ac1']-d['ac0']-.89)*2000,(d['H']-d['Ht']-.055)*1500,(d['ACe']-.235)*800,(d['rode']-.1)*400,(d['jn2']-d['jn'])*300, (x[0]-1430)*.05]
    for j in range(5): pr.append((x[6+6*j])*8)
    for (i,k) in frees: pr.append(.01*(x[fidx[(i,k)]]-2))
    return np.concatenate([R,pr])
s=least_squares(res,x0,loss='soft_l1',f_scale=6,max_nfev=400,x_scale='jac'); x=s.x
d=dict(zip(names,x[nc:nn])); print('cost',round(s.cost,1),'f',round(x[0],1),'nfev',s.nfev)
print({k:round(v,3) for k,v in d.items()})
for j,c in enumerate(cams): v=x[1+6*j:7+6*j]; print(c,np.round(v[:3],3),np.round(np.degrees(v[3:]),2))
r=res(x,True).reshape(-1,2)
bad=sorted([(round(float(np.hypot(*q)),1),O[i][0],O[i][1:6]) for i,q in enumerate(r)],reverse=True)[:16]
for b in bad: print(b)
json.dump(dict(f=x[0],cams={c:list(x[1+6*j:7+6*j]) for j,c in enumerate(cams)},dims=d),open('layout.json','w'),indent=1)
# --- helpers: back-project pixels onto planes
def cam(c): j=cams.index(c); return x[1+6*j:4+6*j], basis(*x[4+6*j:7+6*j])
def ray(c,u,v):
    C,(fw,ri,up)=cam(c); dd=fw+ri*(u-CX)/x[0]+up*(CY-v)/x[0]; return C,dd
def on(c,u,v,axis,value):
    C,dd=ray(c,u,v); t=(value-C[axis])/dd[axis]; return C+t*dd
print('--- residual vectors for corners')
for i,r0 in enumerate(O):
    if r0[3:5]==(0.,0.) or r0[3:5]==(0.02,0.02): print(r0[0],r0[1:3],np.round(r[i],1))
L={}
def q(name,c,u,v,ax,val): p=on(c,u,v,ax,val); L[name]=[round(float(t),3) for t in p]; print(name.ljust(26),L[name])
Wd,Dd=d['W'],d['D']
print('--- S wall (n=0)'); 
for nm,u,v in (('dog TL',290,66),('dog TR',596,73),('dog BR',606,512),('dog BL',321,511),('sconce',78,425)): q(nm,'s',u,v,1,.03)
print('--- W wall'); 
for nm,c,u,v in (('ptg TL','w',290,303),('ptg BR','w',556,549),('box TL','w',550,247),('box BR','w',606,312),('AC BR','w',1062,385),('winB top blind L','nw',185,462),('winB blind R','nw',368,497),('winB L','nw',200,560),('winB glass bottom','nw',300,998),('goldframe TL','nw',553,543),('goldframe BL','nw',560,715),('curB-L outer','nw',30,385),('curB-L inner','nw',172,395),('curB-R inner','nw',365,425),('curB-R outer','nw',490,425),('curB-L bottom','nw',245,1262),('curB-R bottom','nw',530,1235)): q(nm,c,u,v,0,.05)
print('--- N wall');
for nm,c,u,v in (('curA-L outer','nw',846,338),('curA-L inner','nw',1000,302),('curA-R inner','nw',1318,148),('curA-R bottom','nw',1440,1395),('sill L','nw',935,1005),('sill R','nw',1240,1058),('glass L top','nw',1000,380),('transom','nw',1100,570),('mullion','nw',1100,700),('mull2','nw',1265,700),('frm1 TL','n',140,513),('frm1 BR','n',325,658),('frm2 TL','n',333,515),('frm2 BR','n',452,665),('frm3 TL','n',465,554),('frm3 BR','n',595,678),('frm4 TL','n',600,566),('frm4 BR','n',735,690),('ledge L','n',122,645),('ledge R','n',740,690),('rodA end','n',5,158)): q(nm,c,u,v,1,Dd-.04)
print('--- E wall');
for nm,u,v in (('E1 TL',902,424),('E1 BR',988,511),('E2 TL',1003,457),('E2 BR',1110,549),('E3 TL',880,580),('E3 BR',977,675),('remote',1125,630),('casing in top',1188,330),('casing out top',1147,300)): q(nm,'n',u,v,0,Wd-.02)
print('--- floor')
for nm,c,u,v in (('basket','n',255,1470),('vase','n',1112,1418),('pillar1','n',1290,1385),('pillar2','n',1312,1418),('nisse','n',1350,1440),('skirtL','nw',513,1288),('skirtBot','nw',700,1362),('skirtR','nw',850,1330),('gift1','nw',790,1345),('bag','nw',900,1400),('sofa3 frontR','s',1010,1395),('pil E1','e',1350,1610),('pil E2','e',1465,1630),('nisse E','e',1257,1580),('blanket TL','e',880,1440),('blanket R','e',1480,1900),('blanket BL','e',985,1935),('blanket top R','e',1160,1480),('round table','e',352,1712),('left pillar','e',207,1735),('strip L','e',450,1700),('strip R','e',895,1628),('dogbed','e',340,1960)): q(nm,c,u,v,2,0.)
print('--- heights'); q('sidetbl FL','s',1052,937,2,.62); q('sidetbl FR','s',1460,1005,2,.62); q('sidetbl BL','s',1140,1030,2,.62)
json.dump(L,open('meas.json','w'),indent=0)
