import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import WORK as S
from PIL import Image
cs=sys.argv[2].split(','); W=int(sys.argv[3]) if len(sys.argv)>3 else 620; H=W*4//3
o=Image.new('RGB',(W*2*len(cs),H))
for i,c in enumerate(cs):
    o.paste(Image.open(S+'ph/%s.png'%c).convert('RGB').resize((W,H),3),(W*2*i,0)); o.paste(Image.open(S+'r_%s.png'%c).convert('RGB').resize((W,H),3),(W*2*i+W,0))
o.save(sys.argv[1],quality=92)
