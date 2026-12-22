import os
import cv2, numpy as np
from paths import WORK,GAME
import bpy; I=bpy.data.images.load(WORK+'night/n.exr'); a=np.empty(I.size[0]*I.size[1]*I.channels,np.float32); I.pixels.foreach_get(a); im=a.reshape(I.size[1],I.size[0],-1)[::-1,:,:3][...,::-1].copy(); print(im.shape,im.min(),im.max(),np.percentile(im,[5,50,90,99,99.9]))
# glow around the street lamps and windows, as a lens would see them
b=sum(cv2.GaussianBlur(np.minimum(im,30),(0,0),s)*w for s,w in((3,.10),(12,.035),(40,.018))); im=im+b
e=np.sqrt(np.clip(im/8,0,1)); e=e+(np.random.default_rng(1).random(e.shape)-.5)/255; cv2.imwrite(GAME+'tex/night.webp',(np.clip(e,0,1)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); print(os.path.getsize(GAME+'tex/night.webp')//1024,'KB'); cv2.imwrite(WORK+'night/n.jpg',cv2.resize((np.clip(im*10,0,1)**(1/2.2)*255).astype(np.uint8),(1536,576)))
