import sys
from PIL import Image
n=sys.argv[1]; im=[Image.open(x+'.png').convert('RGB') for x in sys.argv[2:]]; h=max(i.height for i in im); w=Image.new('RGB',(sum(i.width for i in im)+8*(len(im)-1),h)); x=0
for i in im: w.paste(i,(x,0)); x+=i.width+8
w.save(n+'.png'); print(w.size)
