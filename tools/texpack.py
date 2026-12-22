"""Turns the authored maps into what the game downloads: colour layers and slope/cavity strips, all webp."""
import numpy as np, cv2, json, os, sys
from paths import WORK
T=WORK+'tex/'; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../game/tex/'); os.makedirs(O,exist_ok=True); J={'col':{},'nrm':{}}
rd=lambda n:cv2.imread(T+n+'.png',-1)[...,:3]; tot=0
def save(n,im,q):
    global tot; cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]); s=os.path.getsize(O+n+'.webp'); tot+=s; print(n,im.shape,s//1024,'KB')
fit=lambda im,w=1024,h=1024:cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if im.shape[0]>h or im.shape[1]>w else cv2.INTER_CUBIC)
save('wall',fit(rd('wall')),80); pr=rd('prints'); save('prints',pr,86); save('dogs',rd('dogs'),84); save('painting',rd('painting'),82); save('ships',rd('ships'),82); save('cushblue',np.clip((np.clip(rd('cushblue')/255.,0,1)**2.2*np.array([1.02,.66,.44]))**(1/2.2)*255,0,255).astype(np.uint8),80); save('tapestry',rd('tapestry'),80); save('pine',rd('pine'),80); save('runner',rd('runner'),80); save('skirt',rd('skirt'),78)
at=np.zeros((1024,1024,3),np.uint8); g=rd('globe'); l=rd('leaf'); at[0:512,0:1024]=fit(g,1024,512); at[512:1024,0:256]=l; at[512:1024,256:288]=l[:,-1:]; save('atlas',at,84)
nd=cv2.imread(T+'needles.png',-1); save('needles',nd,82)
# name: tile metres (u,v), amplitude in mm for the 1..99 percentile span (or levels per mm)
N={'carpet':(.55,.55,3.2),'leather':(.10,.10,.30),'wood':(.35,.35,.16),'old':(.35,.35,.8),'weave':(.12,.12,.42),'boucle':(.12,.12,2.4),'wicker':(.05,.05,3.4),'herring':(.16,.16,.45),'knit':(.08,.08,1.3),'runner':(.16,.16,1.1),'noise':(.30,.30,.10),'fleece':(.16,.16,.85)}
def slopes(h,du,dv):  # metres in, slopes out (wrap)
    return (np.roll(h,-1,1)-np.roll(h,1,1))/(2*du),(np.roll(h,1,0)-np.roll(h,-1,0))/(2*dv)
for n,(tu,tv,mm) in N.items():
    h=np.load(T+'h_'+n+'.npy') if os.path.exists(T+'h_'+n+'.npy') else cv2.imread(T+'h_'+n+'.png',0).astype(np.float32); S=512; h=cv2.resize(h,(S,S),interpolation=cv2.INTER_AREA); a,b=np.percentile(h,[1,99]); hm=(h-a)/(b-a)*mm*1e-3; sx,sy=slopes(hm,tu/S,tv/S); m=float(np.percentile(np.abs(np.r_[sx.ravel(),sy.ravel()]),99.3)); st=np.vstack([sx/m*127+128,sy/m*127+128,np.clip((h-a)/(b-a),0,1)*255]); save('n_'+n,np.clip(st,0,255).astype(np.uint8),74 if n not in('leather','wood') else 80); J['nrm'][n]={'t':[tu,tv],'s':round(m,4)}
for n,k in(('back',9.5),('seat',11.)):
    h=(np.load(T+'h_'+n+'.npy')-128)/k*1e-3; S=1024; q=.64/S; sx=np.gradient(h,q,axis=1); sy=-np.gradient(h,q,axis=0); m=float(np.percentile(np.abs(np.r_[sx.ravel(),sy.ravel()]),99.6)); cv=h-cv2.GaussianBlur(h,(0,0),14); cv=np.clip(.62+cv/(.004),0,1); st=np.vstack([sx/m*127+128,sy/m*127+128,cv*255]); save('n_'+n,np.clip(st,0,255).astype(np.uint8),86); J['nrm'][n]={'t':[1,1],'s':round(m,4)}
json.dump(J,open(O+'../data/tex.json','w'),separators=(',',':')); print('total',tot//1024,'KB'); print(json.dumps(J))
