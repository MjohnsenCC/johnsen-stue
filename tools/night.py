"""Renders what is outside the two windows on a December night (a strip of an equirectangular panorama)."""
import bpy, math, os, random, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from mathutils import Vector
R=random.Random(4); sc=bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 48; cy.use_denoising=True; cy.max_bounces=3
def mat(n,c,rough=.9,em=None,noise=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    if em: b.inputs['Emission Color'].default_value=(*em[:3],1); b.inputs['Emission Strength'].default_value=em[3]
    if noise:
        x=t.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=noise[0]; x.inputs['Detail'].default_value=8; r=t.nodes.new('ShaderNodeMixRGB'); r.inputs[1].default_value=(*c,1); r.inputs[2].default_value=(*noise[1],1); t.links.new(x.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
def mesh(n,v,f,m): me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(m); return o
def bx(c,s,m,rz=0):
    x,y,z=[q/2 for q in s]; v=[Vector((a*x,b*y,d*z)) for a in(-1,1) for b in(-1,1) for d in(-1,1)]; C,S=math.cos(rz),math.sin(rz); return mesh('b',[(c[0]+p.x*C-p.y*S,c[1]+p.x*S+p.y*C,c[2]+p.z) for p in v],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
# x = east, y = north, camera stands in the room about 1.3 m above a floor that is .6 m above the lawn
G=-1.9
gr=mat('grass',(.040,.066,.018),1,None,(9.0,(.012,.020,.007))); wh=mat('white',(.62,.62,.60)); rf=mat('roof',(.035,.034,.036)); win=mat('win',(1,.7,.4),.5,(1,.62,.28,1.6)); win2=mat('win2',(1,.7,.4),.5,(1,.70,.40,.8)); dk=mat('dark',(.02,.02,.022)); bark=mat('bark',(.07,.06,.055)); wd=mat('fence',(.10,.085,.07)); road=mat('road',(.030,.030,.033)); hill=mat('hill',(.006,.008,.010))
import numpy as np
n=150; V=[];F=[]
for j in range(n+1):
    for i in range(n+1):
        x=-90+130*i/n; y=-50+140*j/n; d=math.hypot(x,y); z=G+max(0,(d-14))*.045+.25*math.sin(x*.21+1)*math.sin(y*.17)*min(1,d/14)+.95*math.exp(-((x+17.5)**2+(y-4.9)**2)/7.5)+.5*math.exp(-((x+3)**2+(y-22)**2)/14); V.append((x,y,z))
F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]; g=mesh('ground',V,F,gr); [setattr(p,'use_smooth',True) for p in g.data.polygons]
hz=lambda x,y:G+max(0,(math.hypot(x,y)-14))*.045
def house(x,y,w,d,h,rz,lit,rh=2.6,tree=False):
    z=hz(x,y)-.3; bx((x,y,z+h/2),(w,d,h),wh,rz); C,S=math.cos(rz),math.sin(rz); P=lambda a,b,c:(x+a*C-b*S,y+a*S+b*C,z+c); o=.45; v=[P(-w/2-o,-d/2-o,h-.15),P(w/2+o,-d/2-o,h-.15),P(w/2+o,d/2+o,h-.15),P(-w/2-o,d/2+o,h-.15),P(-w/2-o,0,h+rh),P(w/2+o,0,h+rh)]; mesh('roof',v,[(0,1,5,4),(3,4,5,2),(0,3,2,1)],rf); mesh('gable',[P(-w/2,-d/2,h),P(-w/2,d/2,h),P(-w/2,0,h+rh-.1),P(w/2,-d/2,h),P(w/2,d/2,h),P(w/2,0,h+rh-.1)],[(0,1,2),(3,5,4)],wh)
    for (a,c,ww,hh,face,on) in lit:
        q=P(a,-d/2-.03,c) if face==0 else P(w/2+.03,a,c) if face==1 else P(-w/2-.03,a,c); r=rz if face==0 else rz+math.pi/2; bx(q,(ww+.24,.05,hh+.24),wh,r); bx((q[0]+(S*.03 if face==0 else (C if face==1 else -C)*.03),q[1]-(C*.03 if face==0 else -(S if face==1 else -S)*.03),q[2]),(ww,.05,hh),[dk,win,win2][on],r)
house(-57,10.6,10,7.5,5.0,math.radians(68),[(-3,1.7,1.2,1.2,0,0),(-.6,1.7,1.0,1.2,0,2),(2.6,1.7,1.3,1.2,0,0),(-2.8,4.1,1.0,1.0,0,0),(1.0,4.1,1.0,1.0,0,2),(0,1.8,1.2,1.2,1,2),(0,4.4,1.0,1.0,1,0)])
house(-10,46,12,8,5.2,math.radians(-8),[(-4,1.7,1.4,1.2,0,1),(-1.2,1.7,1.2,1.2,0,0),(3.4,1.7,1.6,1.2,0,1),(-3,4.2,1.0,1.0,0,2),(2.4,4.2,1.0,1.0,0,0)])
house(16,52,9,8,4.4,math.radians(12),[(-2.6,1.6,1.2,1.1,0,2),(1.6,1.6,1.6,1.1,0,1)]); house(-58,-6,10,8,4.6,math.radians(95),[(-2,1.7,1.3,1.1,0,1),(2,1.7,1.3,1.1,0,2)]); house(-52,34,9,7,4.6,math.radians(50),[(-2,1.7,1.3,1.1,0,2),(2.2,1.7,1.0,1.1,0,1),(0,4.0,1,1,0,1)])
# lane with a blue white lamp, as in the photos
def lamp(x,y,h,p): z=hz(x,y); bx((x,y,z+h/2),(.11,.11,h),dk); bx((x,y,z+h),(.42,.20,.09),mat('l',(1,1,1),.5,(.72,.84,1,60)),.5); d=bpy.data.lights.new('l','POINT'); d.energy=p; d.color=(.70,.82,1); d.shadow_soft_size=.15; o=bpy.data.objects.new('l',d); o.location=(x,y,z+h-.25); sc.collection.objects.link(o)
lamp(-23.5,6.4,4.4,1100); lamp(3.5,31,5.0,1500); lamp(-41,-14,5,900); lamp(-30,48,5,900)
# fence rails close to the house
for a,b in(((-9,-12),(-9,12)),((-9,12),(9,13.5))):
    A,B=Vector((*a,0)),Vector((*b,0)); L=(B-A).length; rz=math.atan2(B.y-A.y,B.x-A.x); m=(A+B)/2
    for h in(.45,.85): bx((m.x,m.y,G+h),(L,.035,.11),wd,rz)
    k=int(L/1.8)
    for i in range(k+1): p=A+(B-A)*i/k; bx((p.x,p.y,G+.5),(.09,.09,1.0),wd,rz)
def tree(x,y,h,seed,thick=1):
    r=random.Random(seed); cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=0; cu.materials.append(bark)
    def br(p,d,l,rad,lv):
        s=cu.splines.new('POLY'); k=5; s.points.add(k-1); q=p.copy()
        for i in range(k):
            s.points[i].co=(*q,1); s.points[i].radius=rad*(1-.6*i/(k-1)); d=(d+Vector((r.uniform(-.16,.16),r.uniform(-.16,.16),r.uniform(-.02,.12)))).normalized()
            if lv<4 and i>0:
                for _ in range(2 if lv<3 else 1): a=(d+Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.1,.7)))*.85).normalized(); br(q.copy(),a,l*r.uniform(.45,.68),rad*.42,lv+1)
            q=q+d*l/(k-1)
    br(Vector((x,y,hz(x,y)-.1)),Vector((0,0,1)),h,.13*thick,0); o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o)
tree(-16.6,4.1,4.4,3,.8); tree(-21,8.6,4.6,31,.9); tree(-26,2.2,5.6,44,1.1); tree(-15,-6.5,4.8,8,1.2); tree(-3.5,19,4.6,5); tree(8.5,21,5.2,12,1.2); tree(-24,24,5.5,21,1.3)
for i in range(46): a=math.radians(R.uniform(50,215)); d=R.uniform(62,84); x,y=d*math.cos(a),d*math.sin(a); s=R.uniform(3,6.5); mesh('fir',[(x-s*.32,y,hz(x,y)-1),(x+s*.32,y,hz(x,y)-1),(x,y-s*.32,hz(x,y)-1),(x,y+s*.32,hz(x,y)-1),(x,y,hz(x,y)+s*1.5)],[(0,1,4),(2,3,4)],hill)
# string lights on the near house gutter
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); cr=t.nodes.new('ShaderNodeValToRGB'); t.links.new(tc.outputs['Generated'],sp.inputs[0]); t.links.new(sp.outputs['Z'],cr.inputs[0]); e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.0060,.0062,.0105,1); e[1].position=.75; e[1].color=(.0014,.0020,.0055,1); t.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; c.type='PANO'; o.location=(0,0,.25); o.rotation_euler=(math.pi/2,0,math.radians(45))   # looks north west
T=c if hasattr(c,'panorama_type') else c.cycles; T.panorama_type='EQUIRECTANGULAR'; T.longitude_min=math.radians(-100); T.longitude_max=math.radians(100); T.latitude_min=math.radians(-40); T.latitude_max=math.radians(35)
sc.render.resolution_x=3072; sc.render.resolution_y=1152; sc.render.threads_mode='FIXED'; sc.render.threads=3; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.filepath=WORK+'night/n.exr'; bpy.ops.render.render(write_still=True)
