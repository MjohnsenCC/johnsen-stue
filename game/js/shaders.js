// All GLSL lives here. The room is lit by one shadowed chandelier, the tree, a handful of small flames,
// and a volume of baked bounce light that is re-mixed whenever a light changes.

export const HEAD = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DArray;precision highp samplerCube;precision highp sampler2DShadow;
#define PI 3.14159265
float sat(float x){return clamp(x,0.,1.);}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float hash1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
`;

export const VERT = `${HEAD}
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;
in vec3 position;in vec4 normal;in vec2 uv;in vec4 color;in vec4 pm;
#ifdef INST
in mat4 instanceMatrix;
#endif
centroid out vec3 vP;centroid out vec3 vN;centroid out vec2 vUv;centroid out vec4 vC;centroid out vec4 vPm;flat out int vM;
#ifdef SWAY
uniform vec4 uSway;uniform float uTime;
#endif
#ifdef CLOTH
out float vSide;
#endif
void main(){vec3 p=position;
#ifdef SWAY
 float h=max(0.,p.y-uSway.w);float w=h*h*1.6;p.xz+=uSway.xz*w+vec2(sin(uTime*1.3+p.x*9.+p.y*5.),cos(uTime*1.1+p.z*8.+p.y*6.))*.0022*h;p.y-=dot(uSway.xz,uSway.xz)*w*.5;
#endif
 mat4 M=modelMatrix;
#ifdef INST
 M=modelMatrix*instanceMatrix;
#endif
 vec4 w4=M*vec4(p,1.);vP=w4.xyz;vN=mat3(M)*normal.xyz;vUv=uv;vC=color;vPm=pm;vM=int(normal.w*127.+.5);gl_Position=projectionMatrix*viewMatrix*w4;}`;

// Lighting shared by everything that is lit
export const LIGHT = `
uniform vec3 uCam;uniform float uTime;
uniform vec3 uLp;uniform vec3 uLc;uniform sampler2DShadow tSh;uniform mat4 uShM;uniform vec4 uShK;uniform sampler2D tGobo;uniform float uGoboR;
uniform vec4 uTL[3];uniform vec3 uTc;uniform sampler2DShadow tTs;uniform mat4 uTsM;uniform vec4 uTree;
uniform vec4 uSL[32];uniform sampler3D tCl;uniform vec3 uClO;uniform vec3 uClS;
uniform sampler3D tGr,tGg,tGb;uniform float uGiK;
uniform samplerCube tEnv;uniform vec3 uEnvP;uniform float uEnvL;uniform float uEnvK;
const vec3 RMIN=vec3(-2.26,0.,-2.2425),RMAX=vec3(2.26,2.59,2.2425);
vec3 giUV(vec3 p){float E=p.x+2.26,N=2.2425-p.z;float u=E<4.46?(E-.06)/4.4*17.:E<4.80?17.+(E-4.46)/.34:18.+(E-4.80)/3.15*11.;float v=E<4.63?(N-.06)/4.365*17.:(N+.28)/5.36*17.;return vec3((clamp(u,0.,29.)+.5)/30.,(clamp(v,0.,17.)+.5)/18.,(clamp((p.y-.05)/2.49*10.,0.,10.)+.5)/11.);}
vec3 gi(vec3 p,vec3 n,out float vis){vec3 q=giUV(p);vec4 r=texture(tGr,q),g=texture(tGg,q),b=texture(tGb,q);vec4 m=vec4(1.,n);vec3 e=vec3(dot(r,m),dot(g,m),dot(b,m));vec3 f=vec3(r.x,g.x,b.x);vis=lum(f);return max(e,f*.14)*uGiK;}
float shadow(vec3 p,vec3 n,vec3 l){vec4 q=uShM*vec4(p+n*uShK.y*(1.+2.*(1.-sat(dot(n,l)))),1.);if(q.w<=0.)return 1.;vec3 s=q.xyz/q.w;if(any(lessThan(s.xy,vec2(.002)))||any(greaterThan(s.xy,vec2(.998)))||s.z>1.)return 1.;s.z-=uShK.z;
 vec2 t=vec2(uShK.x);vec2 uvp=s.xy/t-.5,f=fract(uvp),b=(floor(uvp)+.5)*t;
#ifdef LOWQ
 return texture(tSh,s);
#else
 // 5x5 tent from nine bilinear taps
 vec2 w0=4.-3.*f,w1=vec2(7.),w2=1.+3.*f;vec2 o0=(3.-2.*f)/w0-2.,o1=(3.+f)/w1,o2=f/w2+2.;vec2 B=b;float r=0.;
 r+=w0.x*w0.y*texture(tSh,vec3(B+vec2(o0.x,o0.y)*t,s.z));r+=w1.x*w0.y*texture(tSh,vec3(B+vec2(o1.x,o0.y)*t,s.z));r+=w2.x*w0.y*texture(tSh,vec3(B+vec2(o2.x,o0.y)*t,s.z));
 r+=w0.x*w1.y*texture(tSh,vec3(B+vec2(o0.x,o1.y)*t,s.z));r+=w1.x*w1.y*texture(tSh,vec3(B+vec2(o1.x,o1.y)*t,s.z));r+=w2.x*w1.y*texture(tSh,vec3(B+vec2(o2.x,o1.y)*t,s.z));
 r+=w0.x*w2.y*texture(tSh,vec3(B+vec2(o0.x,o2.y)*t,s.z));r+=w1.x*w2.y*texture(tSh,vec3(B+vec2(o1.x,o2.y)*t,s.z));r+=w2.x*w2.y*texture(tSh,vec3(B+vec2(o2.x,o2.y)*t,s.z));
 return r/144.;
#endif
}
float treeShadow(vec3 p,vec3 n){
#ifdef LOWQ
 return 1.;
#else
 vec4 q=uTsM*vec4(p+n*.03,1.);if(q.w<=0.)return 1.;vec3 s=q.xyz/q.w;vec2 e=smoothstep(vec2(.5),vec2(.42),abs(s.xy-.5));if(e.x*e.y<=0.||s.z>1.)return 1.;s.z-=.0012;vec2 t=vec2(1.6/512.);float r=texture(tTs,vec3(s.xy+t*vec2(-.9,-.4),s.z))+texture(tTs,vec3(s.xy+t*vec2(.4,-.9),s.z))+texture(tTs,vec3(s.xy+t*vec2(.9,.4),s.z))+texture(tTs,vec3(s.xy+t*vec2(-.4,.9),s.z));return mix(1.,r*.25,e.x*e.y);
#endif
}
vec3 gobo(vec3 d){float az=atan(d.x,d.z)/(2.*PI)-uGoboR,el=asin(clamp(d.y,-1.,1.))/PI+.5;return textureGrad(tGobo,vec2(az,el),vec2(.004,0.),vec2(0.,.004)).rgb;}
struct Sf{vec3 P,N,G,V,alb,F0;float rough,a2,NoV,wrap,trans,sheen;};
void punctual(Sf s,vec3 L,vec3 c,inout vec3 D,inout vec3 S){float nl=dot(s.N,L);float w=s.wrap;float d=max(0.,(nl+w)/((1.+w)*(1.+w)));float bk=s.trans*max(0.,-nl*.8+.2);D+=c*(d+bk);
 if(nl>0.){vec3 H=normalize(L+s.V);float nh=sat(dot(s.N,H)),vh=sat(dot(s.V,H));float q=nh*nh*(s.a2-1.)+1.;float dd=s.a2/(q*q);float a=s.rough*s.rough;float vis=.5/max(1e-4,mix(2.*nl*s.NoV,nl+s.NoV,a));vec3 F=s.F0+(1.-s.F0)*pow(1.-vh,5.);S+=c*F*min(dd*vis,60.)*nl;}}
vec3 envSpec(Sf s,vec3 giC,float gl){vec3 R=reflect(-s.V,s.N);R=mix(R,s.N,s.rough*s.rough*.5);vec3 dir=R;if(s.P.x<2.3){vec3 a=(mix(RMIN,RMAX,step(0.,R))-s.P)/(R+vec3(1e-5));float t=max(0.,min(min(a.x,a.y),a.z));dir=s.P+R*t-uEnvP;}
 vec3 e=textureLod(tEnv,dir,s.rough*6.).rgb*uEnvK;float k=clamp(gl/uEnvL,.05,1.35);e*=mix(1.,k,.75);e=mix(e,giC,smoothstep(.62,.30,s.P.y)*step(s.P.x,2.3)*.85);vec4 r=s.rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a4=min(r.x*r.x,exp2(-9.28*s.NoV))*r.x+r.y;vec2 ab=vec2(-1.04,1.04)*a4+r.zw;return e*(s.F0*ab.x+ab.y);}
// returns diffuse light (without albedo) and specular; amb is the part that screen space occlusion may darken
void shade(Sf s,float ao,out vec3 D,out vec3 S,out vec3 A){D=vec3(0.);S=vec3(0.);
 {vec3 l=uLp-s.P;float d2=dot(l,l);vec3 L=l*inversesqrt(d2);vec3 c=uLc/(d2+.75);float up=smoothstep(-.35,.45,-L.y);c*=gobo(-L)*mix(1.,.62,up);float sh=shadow(s.P,s.G,L);punctual(s,L,c*sh,D,S);}
 float ts=treeShadow(s.P,s.G);float rT=length(s.P.xz-uTree.xz);
 for(int i=0;i<3;i++){vec3 l=uTL[i].xyz-s.P;float d2=dot(l,l);vec3 L=l*inversesqrt(d2);Sf q=s;punctual(q,L,uTc*uTL[i].w*ts/(d2+.10),D,S);}
 vec4 cl=texture(tCl,(s.P-uClO)*uClS)*255.;for(int i=0;i<4;i++){int k=int(cl[i]+.5);if(k==0)break;k=(k-1)*2;vec4 a=uSL[k],b=uSL[k+1];vec3 l=a.xyz-s.P;float d2=dot(l,l);float w=sat(1.-d2*d2*a.w);if(w<=0.)continue;float r2=abs(b.w);if(b.w<0.)w*=smoothstep(.40,.07,l.y);punctual(s,l*inversesqrt(d2+1e-6),b.rgb*(w*w/(d2+r2)),D,S);}
 float gl;vec3 g=gi(s.P,s.N,gl);float near=uTree.w*(1.-smoothstep(.42,.72,rT))*smoothstep(.1,.35,s.P.y)*smoothstep(2.15,1.8,s.P.y);g+=uTc*near*.42;
 A=g*ao;vec3 e=envSpec(s,g,gl);S+=e*mix(ao,1.,.25)*sat(ao*1.3);}
`;

export const FRAG = NM => `${HEAD}${LIGHT}
centroid in vec3 vP;centroid in vec3 vN;centroid in vec2 vUv;centroid in vec4 vC;centroid in vec4 vPm;flat in int vM;
uniform highp sampler2D tM;uniform sampler2DArray tC,tN,tNb;uniform float uEm[6];
#ifdef CUT
uniform float uCut;
#endif
layout(location=0) out vec4 o;
void main(){vec4 a=texelFetch(tM,ivec2(0,vM),0),b=texelFetch(tM,ivec2(1,vM),0),c=texelFetch(tM,ivec2(2,vM),0),d=texelFetch(tM,ivec2(3,vM),0);
 vec3 alb=vC.rgb*vC.rgb;vec3 G=normalize(vN);vec3 V=normalize(uCam-vP);
#ifdef TWOSIDE
 if(!gl_FrontFacing)G=-G;
#endif
 float al=1.;
 if(a.w>.5){vec3 q=vec3(vUv*a.yz,a.x);if(a.w>4.5)q.xy=vec2(q.x,q.y);else if(a.w>3.5)q.xy=vec2(q.x*.998+.001,q.y*.5+.501);else if(a.w>2.5)q.xy=vec2(q.x*.249+.0005,q.y*.499+.0005);else if(a.w>1.5){q.x*=2.;float h=step(1.,q.x);q.x-=h;q.z+=h;}
  vec4 tx=texture(tC,q);alb*=pow(tx.rgb,vec3(2.2));}
 vec3 N=G;float cav=.5;vec2 nu=vUv*b.yz;
 if(b.x>=0.){vec3 t;
#ifdef MACRO
  if(b.x>49.5){vec3 mt=texture(tNb,vec3(vUv,b.x-50.)).xyz;vec3 mi=texture(tN,vec3(vUv*6.4,1.)).xyz;t.xy=(mt.xy-.50196)*b.w+(mi.xy-.50196)*.42;cav=mt.z*.75+mi.z*.25;}else
#endif
  {t=texture(tN,vec3(nu,b.x)).xyz;t.xy=(t.xy-.50196)*b.w;cav=t.z;}
  vec3 px=dFdx(vP),py=dFdy(vP);vec2 ux=dFdx(vUv),uy=dFdy(vUv);vec3 r1=cross(py,G),r2=cross(G,px);float dt=dot(px,r1);
  // slopes are metres per metre; uv may be metres or tile units, so normalise with the actual scale of the mapping
  vec3 gu=(r1*ux.x+r2*uy.x),gv=(r1*ux.y+r2*uy.y);float lu=length(gu),lv=length(gv);vec3 g=(gu/max(lu,1e-12)*t.x+gv/max(lv,1e-12)*t.y)*sign(dt);N=normalize(G-g);}
 float cut=mix(c.z,1.,smoothstep(.0,.75,cav));alb*=cut*mix(1.,1./mix(c.z,1.,.6),.6);
 float rough=c.x+c.y*(cav-.5),metal=0.,em=d.z>0.?1.:0.;float op=1.;
 if(d.w>.5){rough=vPm.x;metal=vPm.y;em=vPm.z;op=vPm.w;}
 vec3 dn=fwidth(N);rough=sqrt(sat(rough*rough+min(.18,dot(dn,dn)*.35)));rough=clamp(rough,.045,1.);
 Sf s;s.P=vP;s.N=N;s.G=G;s.V=V;s.rough=rough;float ar=rough*rough;s.a2=ar*ar;s.NoV=max(.04,abs(dot(N,V)));s.alb=alb*(1.-metal);s.F0=mix(vec3(c.w),alb,metal);s.wrap=d.x*.35;s.trans=d.y;s.sheen=d.x;
 float ao=vC.a;vec3 D,S,A;shade(s,ao,D,S,A);
 float ks=pow(1.-s.NoV,3.5)*s.sheen;vec3 sh=(D+A)*ks*(alb*.6+.05);
 vec3 amb=s.alb*A,dir=s.alb*D*mix(1.,ao,.35)+S+sh;
 vec3 e=vec3(0.);if(d.z>.5)e=vC.rgb*vC.rgb*uEm[int(d.z+.5)];else if(d.w>.5)e=alb*em*uEm[0];
#ifdef BLEND
 float fr=pow(1.-s.NoV,4.);float cov=sat(op+(1.-op)*fr*.45);vec3 body=amb+dir-S;o=vec4(body*cov+S+e,cov);
#else
 vec3 col=amb+dir+e;o=vec4(min(col,vec3(400.)),lum(amb)/max(lum(col),1e-5));
#endif
}`;

export const DEPTH_V = `${HEAD}
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;in vec3 position;
#ifdef INST
in mat4 instanceMatrix;in vec2 uv;out vec2 vUv;
#endif
void main(){
#ifdef INST
 vUv=uv;gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.);
#else
 gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);
#endif
}`;
export const DEPTH_F = `${HEAD}
#ifdef INST
in vec2 vUv;uniform sampler2D tNeedle;
#endif
out vec4 o;void main(){
#ifdef INST
 if(texture(tNeedle,vUv).a<.35)discard;
#endif
 o=vec4(1.);}`;

// Cut glass: facets pick up the room twice (reflected and refracted) and the bulbs behind them
export const CRYSTAL_F = `${HEAD}
centroid in vec3 vP;centroid in vec3 vN;centroid in vec2 vUv;centroid in vec4 vC;centroid in vec4 vPm;flat in int vM;uniform vec3 uCam;uniform samplerCube tEnv;uniform vec4 uLampE;uniform vec3 uGlow;uniform float uTime;out vec4 o;
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);if(dot(N,V)<0.)N=-N;float f=.04+.96*pow(1.-sat(dot(N,V)),5.);vec3 R=reflect(-V,N),T=refract(-V,N,.66);vec3 e=textureLod(tEnv,R,1.).rgb*(f+.12)+textureLod(tEnv,T,2.).rgb*.55;
 vec3 l=uLampE.xyz-vP;float d=length(l);float thr=pow(sat(dot(T,l/d)),6.);vec2 h=floor(R.xy*17.+R.z*9.);float g=hash(h+floor(N.xz*31.));float tw=smoothstep(.80,1.,g);
 float body=.55+.9*sat(1.-d*2.2)+3.*thr;vec3 c=uGlow*uLampE.w*(body*(.35+vPm.z)*3.4+tw*16.*sat(1.2-d*2.))*vC.rgb;c+=mix(vec3(1.),vec3(.7+.6*g,.9,1.3-.6*g),tw)*tw*e*5.;o=vec4(e+c,0.);}`;

// Fairy lit spruce twigs: instanced crossed cards with light baked per twig from every bulb
export const TWIG_V = `${HEAD}${LIGHT}
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform vec4 uSway;uniform float uFairy;in vec3 position;in vec3 normal;in vec2 uv;in mat4 instanceMatrix;in vec4 aL;in vec4 aT;out vec2 vUv;out vec3 vD;out vec4 vA;out vec3 vS;
void main(){vec4 p=instanceMatrix*vec4(position,1.);float h=p.y;float w=h*h*.42+dot(p.xz,p.xz)*.4;float ph=aT.w*40.;p.xz+=uSway.xz*w;p.xyz+=vec3(sin(uTime*1.1+ph),sin(uTime*1.7+ph*1.7)*1.4,cos(uTime*1.3+ph))*(.0009+uSway.w*.02)*(.3+length(p.xz));
 vec4 q=modelMatrix*p;gl_Position=projectionMatrix*viewMatrix*q;vUv=uv;vec3 P=q.xyz;vec3 V=normalize(uCam-P);vec3 N=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*normal);if(dot(N,V)<0.)N=-N;
 // shaded like a bushy cone with sprigs on it: that is what gives the tree a lit and a dark side
 vec3 C=mat3(modelMatrix)*normalize(vec3(p.x,.16+.1*p.y,p.z)+vec3(1e-4));N=normalize(N*.62+C*.75);
 vec3 l=uLp-P;float d2=dot(l,l);vec3 L=l*inversesqrt(d2);vec3 c=uLc/(d2+.75)*shadow(P,C,L)*mix(1.,.50,smoothstep(1.25,1.7,p.y));float t=uv.x,top=mix(1.,.62,smoothstep(1.40,1.62,p.y));
 float oc=mix(aL.z,aL.w,t),e=mix(aL.x,aL.y,t);vec3 F=e*e*uTc*uFairy*top;float gl;vec3 A=gi(P,N,gl)*oc*top;vec3 H=normalize(L+V);
 vD=aT.rgb*(c*(max(0.,dot(N,L))*.66+.08)*(.25+.75*oc)+F*vec3(1.55,1.36,1.05)*(.75+.5*t));vA=vec4(aT.rgb*A,lum(aT.rgb*A));vS=c*pow(sat(dot(N,H)),14.)*.10+F*.016;}`;
export const TWIG_F = `${HEAD}
in vec2 vUv;in vec3 vD;in vec4 vA;in vec3 vS;uniform sampler2D tNeedle;out vec4 o;
void main(){vec4 t=texture(tNeedle,vUv,-.6);float a=t.a;
#ifdef A2C
 a=sat((a-.40)/max(fwidth(a)*1.4,.0001)+.5);if(a<.04)discard;
#else
 if(a<.40)discard;
#endif
 vec3 b=t.rgb*t.rgb,am=b*vA.rgb,col=b*vD+vS+am;o=vec4(col,lum(am)/max(lum(col),1e-5));
#ifdef A2C
 o.a=a;
#endif
}`;

// Soft additive sprites: fairy bulbs, flames, dust, sparkles
export const GLOW_V = `${HEAD}
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform float uTime;uniform vec4 uSway;uniform float uSizeK,uPxK;in vec3 position;in vec2 uv;in vec4 aP;in vec4 aC;out vec2 vUv;out vec3 vCol;out float vK;
void main(){vec3 p=aP.xyz;float w=p.y*p.y*.42+dot(p.xz,p.xz)*.4;p.xz+=uSway.xz*w;vec4 v=viewMatrix*modelMatrix*vec4(p,1.);float s=aP.w*uSizeK;float dist=-v.z;float k=max(1.,.95*uPxK*dist/(.13*s));s*=k;v.xy+=position.xy*s;v.z+=.012;
 float tw=.86+.14*sin(uTime*(1.2+aC.w*2.)+aC.w*80.);vCol=aC.rgb*tw*pow(k,-1.35);vUv=uv*2.-1.;vK=aC.w;gl_Position=projectionMatrix*v;}`;
export const GLOW_F = `${HEAD}
in vec2 vUv;in vec3 vCol;in float vK;uniform float uGlowK;out vec4 o;void main(){float r=length(vUv);if(r>1.)discard;float core=smoothstep(.17,.09,r);float halo=pow(1.-r,3.)*.045;o=vec4(vCol*(core*1.0+halo)*uGlowK,0.);}`;

export const FLAME_V = `${HEAD}
uniform mat4 viewMatrix,projectionMatrix;in vec3 position;in vec2 uv;in vec4 aP;in vec4 aC;out vec2 vUv;out vec4 vC;void main(){vec4 c=viewMatrix*vec4(aP.xyz,1.);vec3 up=(viewMatrix*vec4(0.,1.,0.,0.)).xyz;vec2 u2=normalize(up.xy+vec2(1e-4,0.));vec2 r2=vec2(u2.y,-u2.x);float s=aP.w;c.xy+=r2*position.x*s*.62+u2*(position.y+.42)*s;c.z+=.004;vUv=uv;vC=aC;gl_Position=projectionMatrix*c;}`;
export const FLAME_F = `${HEAD}
in vec2 vUv;in vec4 vC;uniform float uTime;out vec4 o;void main(){vec2 p=vec2(vUv.x*2.-1.,vUv.y);float t=uTime*3.+vC.w*37.;float sway=(noise(vec2(t*.7,p.y*1.4))-.5)*.55*p.y;p.x+=sway;float h=.86+.12*sin(t*1.7)+.05*sin(t*5.3);float y=p.y/h;float w=.40*pow(max(0.,y+.02),.42)*pow(max(0.,1.-y),.72);float d=abs(p.x)/max(w,.001);float f=smoothstep(1.,.35,d)*step(0.,1.-y);float core=smoothstep(.8,.0,d)*smoothstep(1.,.25,y);vec3 c=mix(vec3(1.,.42,.10),vec3(1.,.86,.55),core);c=mix(vec3(.18,.30,1.)*.35,c,smoothstep(.03,.22,y));float halo=exp(-dot(vec2(p.x,(p.y-.45)*.9),vec2(p.x,(p.y-.45)*.9))*5.5)*.05*smoothstep(1.,.6,length(vUv*2.-1.));o=vec4((c*f*(1.2+2.4*core)+vec3(1.,.55,.22)*halo)*vC.rgb,0.);}`;

// Windows: the night outside plus what the room throws back at the pane
export const WINDOW_F = `${HEAD}
centroid in vec3 vP;centroid in vec3 vN;centroid in vec2 vUv;centroid in vec4 vC;centroid in vec4 vPm;flat in int vM;uniform vec3 uCam;uniform sampler2D tNight;uniform sampler2D tMir;uniform mat4 uMirM;uniform float uMirOn;uniform float uNight;uniform float uSnow;uniform float uTime;uniform vec2 uRain;out vec4 o;
float flakes(vec2 p,float s,float t){p*=s;p.y+=t;p.x+=sin(p.y*.7+t*.2)*.35;vec2 i=floor(p);vec2 f=fract(p)-.5;vec2 r=vec2(hash(i),hash(i+7.3))-.5;float q=length(f-r*.7);return smoothstep(.14,.02,q)*step(.45,hash(i+3.1));}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);vec3 d=-V;float az=atan(d.x,-d.z);float el=asin(clamp(d.y,-1.,1.));/* az 0 = north, -90 = west */
 float u=(degrees(az)+45.+100.)/200.;float v=(degrees(el)+40.)/75.;vec3 n=texture(tNight,vec2(u,v)).rgb;n=n*n*8.*uNight;n*=smoothstep(1.02,.98,u)*smoothstep(-.02,.02,u);
 if(uSnow>0.){vec2 q=vec2(az,el);float s=flakes(q,16.,uTime*1.1)*.9+flakes(q+3.,28.,uTime*1.5)*.6+flakes(q+9.,46.,uTime*1.9)*.4;n+=vec3(.55,.62,.8)*s*.35*uSnow;}
 float c=sat(abs(dot(N,V)));float f=.045+.955*pow(1.-c,5.);f=f+f*(1.-f)*(1.-f);vec3 m=vec3(0.);if(uMirOn>0.){vec4 q=uMirM*vec4(vP,1.);vec2 k=q.xy/q.w;m=texture(tMir,k).rgb*.62+texture(tMir,k+vec2(.0045,.0015)).rgb*.38;}
 float sm=noise(vP.xy*3.+vP.z*3.)*.5+.5;o=vec4(n*(1.-f)+m*f*1.0+vec3(.0012,.0014,.0018)*sm,0.);}`;

// Television: a dark mirror, or a crackling fire
export const TV_F = `${HEAD}
centroid in vec3 vP;centroid in vec3 vN;centroid in vec2 vUv;centroid in vec4 vC;centroid in vec4 vPm;flat in int vM;uniform vec3 uCam;uniform sampler2D tMir;uniform mat4 uMirM;uniform float uMirOn;uniform float uOn;uniform float uTime;out vec4 o;
float fbm(vec2 p){float a=0.,b=.5;for(int i=0;i<4;i++){a+=b*noise(p);p=p*2.03+vec2(1.7,9.2);b*=.5;}return a;}
// tongues of flame: every column has its own height, pulled sideways and torn by rising noise
float tongue(vec2 p,float t,float k){float y=p.y;float a=noise(vec2(p.x*2.1+k,y*1.7-t*1.25)),b=noise(vec2(p.x*5.2-k,y*3.6-t*2.5)),c=noise(vec2(p.x*11.+b*2.4,y*7.5-t*4.3));float x=p.x+(a-.5)*.62*y+(b-.5)*.16*smoothstep(0.,.3,y);float col=noise(vec2(x*5.3+k*3.,t*.85))*.62+noise(vec2(x*11.+k,t*1.7+4.))*.38;float H=(.16+.74*col)*smoothstep(.66,.02,abs(x))+.02;float f=1.-max(y,0.)/H+(b-.5)*.50+(c-.5)*.62*smoothstep(0.,.22,y)-.16*smoothstep(.0,.6,y);return f*smoothstep(-.035,.03,y)*smoothstep(.60,.36,abs(p.x));}
vec3 fire(vec2 u){float t=uTime;vec2 p=vec2((u.x-.5)*1.78,u.y);float gl=.72+.16*noise(vec2(t*2.3,1.))+.12*noise(vec2(t*6.1,7.));
 // the brick back of the hearth, lit from below
 float bx=floor(u.y*9.),sx=u.x*8.+mod(bx,2.)*.5,by=fract(u.y*9.),fx=fract(sx);float br=smoothstep(.0,.10,by)*smoothstep(1.,.90,by)*smoothstep(.0,.045,fx)*smoothstep(1.,.955,fx);vec3 bg=vec3(.040,.017,.009)*(.40+.75*br*(.55+.8*hash(vec2(bx,floor(sx))))+.25*fbm(u*vec2(40.,22.)));vec2 g=p-vec2(0.,.24);bg*=.25+8.5*gl*exp(-dot(g,g)*4.6);
 // two sheets of flame, the far one behind the logs
 float f1=tongue(p*vec2(1.,1.)-vec2(.05,.20),t*.92+11.,3.7),f2=tongue(vec2(p.x+.03,p.y-.13)*vec2(1.12,1.18),t,0.);
 vec3 c=bg*(1.-.75*smoothstep(.05,.7,f1));c+=vec3(1.45,.27,.022)*smoothstep(.03,.38,f1)*.8+vec3(1.5,.95,.24)*smoothstep(.36,.95,f1);
 // birch logs over a bed of embers
 float em=fbm(vec2(p.x*9.,p.y*16.-t*.12));c=mix(c,vec3(1.9,.42,.05)*(.25+1.5*pow(em,2.))*gl+vec3(.03,.012,.008),smoothstep(.125,.10,p.y+.03*em)*smoothstep(.62,.50,abs(p.x)));
 for(int i=0;i<3;i++){float k=float(i);vec2 a=p-vec2((k-1.)*.15,.155+.062*mod(k,2.));float an=(k-1.)*-.24+.03;a=mat2(cos(an),-sin(an),sin(an),cos(an))*a;float R=.047+.006*k;float l=smoothstep(R,R-.006,abs(a.y))*smoothstep(.45,.435,abs(a.x));float rnd=sqrt(max(0.,1.-a.y*a.y/(R*R)));float bk=noise(vec2(a.x*14.+k*5.,a.y*95.));float ch=smoothstep(.10,.34,abs(a.x+.05*k));vec3 w=mix(vec3(.022,.012,.008),mix(vec3(.30,.20,.12),vec3(.05,.03,.02),step(.62,bk)),ch)*(.35+.65*rnd);w+=vec3(2.1,.46,.05)*smoothstep(.50,.80,fbm(vec2(a.x*30.,a.y*52.)+k+t*.06))*(1.-ch)*(.7+.3*sin(t*2.+k*2.));w+=vec3(.85,.26,.05)*smoothstep(.2,1.,a.y/R)*.55*gl;c=mix(c,w,l);}
 // the near sheet licks over the logs
 float ro=smoothstep(-.01,.20,p.y-.13+.10*(noise(vec2(p.x*7.,t*1.9))-.5));float n=smoothstep(.10,.62,f2)*(.30+.70*ro);c=c*(1.-.45*n)+vec3(1.5,.30,.025)*n*.75+vec3(1.9,1.35,.45)*smoothstep(.42,.98,f2)*(.16+.84*ro)*.85;c+=vec3(.05,.10,.42)*smoothstep(.10,.0,abs(p.y-.17))*smoothstep(.5,.2,abs(p.x))*.22*noise(vec2(p.x*9.,t*3.));
 // sparks
 for(int i=0;i<2;i++){float k=float(i);vec2 q=vec2(p.x*(9.+5.*k)+sin(t*.9+p.y*7.+k*2.)*.7,p.y*(7.+3.*k)-t*(2.2+.9*k));vec2 si=floor(q);float hs=hash(si+k*17.);vec2 o2=vec2(hash(si+3.),hash(si+5.))-.5;float s=smoothstep(.085,.0,length((fract(q)-.5-o2*.6)*vec2(1.,.55)));c+=vec3(3.2,1.15,.22)*s*step(.90,hs)*smoothstep(1.05,.35,u.y)*smoothstep(.55,.25,abs(p.x))*step(.2,u.y);}
 return c;}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);float c=sat(dot(N,V));float f=.045+.955*pow(1.-c,5.);vec3 m=vec3(0.);if(uMirOn>0.){vec4 q=uMirM*vec4(vP,1.);vec2 k=q.xy/q.w;m=texture(tMir,k).rgb*.4;for(int i=0;i<4;i++){float a=float(i)*1.5708+.6;m+=texture(tMir,k+vec2(cos(a),sin(a))*.006).rgb*.15;}}
 vec3 e=vec3(.0015);if(uOn>0.){float z=smoothstep(0.,.35,uOn);vec2 u=vUv;float sq=smoothstep(.5*z+.004,.5*z,abs(u.y-.5));vec2 px=u*vec2(480.,270.);e=fire(u)*sq*1.35*uOn+vec3(2.)*(1.-z)*sq;}o=vec4(e+m*f*1.3,0.);}`;

export const HILITE_F = `${HEAD}
centroid in vec3 vP;centroid in vec3 vN;centroid in vec2 vUv;centroid in vec4 vC;centroid in vec4 vPm;flat in int vM;uniform vec3 uCam;uniform vec4 uHi;out vec4 o;void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);float f=pow(1.-sat(abs(dot(N,V))),2.4);o=vec4(uHi.rgb*(f*1.0+.05)*uHi.w,0.);}`;

export const QUAD_V = `${HEAD}
in vec3 position;out vec2 vUv;void main(){vUv=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;

export const AO_F = `${HEAD}
in vec2 vUv;uniform sampler2D tD;uniform vec4 uP;uniform vec2 uNF;uniform vec2 uPx;out vec4 o;
float z(vec2 u){float d=texture(tD,u).x;return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x));}
vec3 pos(vec2 u,float d){return vec3((u*2.-1.)*uP.xy*d,-d);}
void main(){float d=z(vUv);if(d>9.){o=vec4(1.,d,0.,1.);return;}vec3 P=pos(vUv,d);vec2 e=uPx;float dl=z(vUv-vec2(e.x,0.)),dr=z(vUv+vec2(e.x,0.)),db=z(vUv-vec2(0.,e.y)),dt=z(vUv+vec2(0.,e.y));vec3 X=abs(dl-d)<abs(dr-d)?P-pos(vUv-vec2(e.x,0.),dl):pos(vUv+vec2(e.x,0.),dr)-P;vec3 Y=abs(db-d)<abs(dt-d)?P-pos(vUv-vec2(0.,e.y),db):pos(vUv+vec2(0.,e.y),dt)-P;vec3 N=normalize(cross(X,Y));
 ivec2 q=ivec2(gl_FragCoord.xy)&3;float a0=float((q.x*4+q.y*7+q.x*q.y*3)&15)/16.*6.2831853;float R=.34;float sr=min(R/(uP.y*2.*d),.22);float s=0.,wt=0.;
 for(int i=0;i<9;i++){float r=(float(i)+.5)/9.;r=r*r*.92+.05;float a=a0+float(i)*2.39996;vec2 u=vUv+vec2(cos(a)*uP.y/uP.x,sin(a))*r*sr;float zz=z(u);vec3 v=pos(u,zz)-P;float l2=dot(v,v);float vn=dot(v,N)-.012*d*.5;float f=max(0.,1.-l2/(R*R));s+=f*max(0.,vn)*inversesqrt(l2+1e-5);}
 o=vec4(pow(sat(1.-s*2.6/9.),1.5),d,0.,1.);}`;
export const AOB_F = `${HEAD}
in vec2 vUv;uniform sampler2D tA;uniform vec2 uDir;out vec4 o;void main(){vec4 c=texture(tA,vUv);float s=c.x,w=1.;for(int i=-3;i<=3;i++){if(i==0)continue;vec4 q=texture(tA,vUv+uDir*float(i));float k=exp(-float(i*i)*.14)*sat(1.-abs(q.y-c.y)/(.02*c.y+.01));s+=q.x*k;w+=k;}o=vec4(s/w,c.y,0.,1.);}`;

export const DOWN_F = `${HEAD}
in vec2 vUv;uniform sampler2D tA;uniform vec2 uPx;uniform float uFirst;out vec4 o;vec3 S(vec2 d){vec3 c=texture(tA,vUv+d*uPx).rgb;if(uFirst>.5){c=min(c,vec3(60.));float l=max(c.r,max(c.g,c.b));c*=max(0.,l-.55)/(l+1e-4);c/=1.+l*.035;}return c;}
void main(){vec3 c=S(vec2(0.))*4.+S(vec2(-1.,-1.))+S(vec2(1.,-1.))+S(vec2(-1.,1.))+S(vec2(1.,1.));o=vec4(c/8.,1.);}`;
export const UP_F = `${HEAD}
in vec2 vUv;uniform sampler2D tA,tB;uniform vec2 uPx;uniform float uK;out vec4 o;void main(){vec3 c=texture(tA,vUv+vec2(-2.,0.)*uPx).rgb+texture(tA,vUv+vec2(2.,0.)*uPx).rgb+texture(tA,vUv+vec2(0.,2.)*uPx).rgb+texture(tA,vUv+vec2(0.,-2.)*uPx).rgb+2.*(texture(tA,vUv+vec2(-1.,1.)*uPx).rgb+texture(tA,vUv+vec2(1.,1.)*uPx).rgb+texture(tA,vUv+vec2(-1.,-1.)*uPx).rgb+texture(tA,vUv+vec2(1.,-1.)*uPx).rgb);o=vec4(c/12.*uK+texture(tB,vUv).rgb,1.);}`;

// Exposure like a phone camera: a slowly adapting overall level plus a soft local lift of the dark parts
export const LUM_F = `${HEAD}
in vec2 vUv;uniform sampler2D tA;uniform vec2 uPx;uniform float uFirst;out vec4 o;float S(vec2 d){vec4 c=texture(tA,vUv+d*uPx);return uFirst>.5?log2(clamp(lum(c.rgb),.0015,24.)):c.r;}
void main(){float c=S(vec2(-1.,-1.))+S(vec2(1.,-1.))+S(vec2(-1.,1.))+S(vec2(1.,1.));o=vec4(c*.25,0.,0.,1.);}`;
export const LUP_F = `${HEAD}
in vec2 vUv;uniform sampler2D tA,tB;uniform vec2 uPx;uniform float uK;out vec4 o;void main(){float c=(texture(tA,vUv+vec2(-2.,0.)*uPx).r+texture(tA,vUv+vec2(2.,0.)*uPx).r+texture(tA,vUv+vec2(0.,2.)*uPx).r+texture(tA,vUv+vec2(0.,-2.)*uPx).r+2.*(texture(tA,vUv+vec2(-1.,1.)*uPx).r+texture(tA,vUv+vec2(1.,1.)*uPx).r+texture(tA,vUv+vec2(-1.,-1.)*uPx).r+texture(tA,vUv+vec2(1.,-1.)*uPx).r))/12.;o=vec4(mix(texture(tB,vUv).r,c,uK),0.,0.,1.);}`;
export const ADAPT_F = `${HEAD}
uniform sampler2D tA,tB;uniform float uK;out vec4 o;void main(){float s=0.,w=0.;for(int y=0;y<7;y++)for(int x=0;x<7;x++){vec2 u=(vec2(float(x),float(y))+.5)/7.;vec2 q=u-.5;float k=exp(-dot(q,q)*3.);float l=texture(tA,u).r;s+=max(l,-7.5)*k;w+=k;}float n=s/w,p=texture(tB,vec2(.5)).r;o=vec4(uK>.99?n:mix(p,n,uK),0.,0.,1.);}`;

export const FINAL_F = `${HEAD}
in vec2 vUv;uniform sampler2D tA,tB,tO,tL,tAd,tD;uniform vec2 uNF;uniform vec2 uPx;uniform float uTime,uExp,uAoK,uVig,uFade,uBloom,uSharp,uAuto;uniform vec2 uLocal;uniform vec3 uTint;uniform vec4 uAlarm;out vec4 o;
vec3 aces(vec3 x){const mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777);const mat3 b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;vec3 p=x*(x+.0245786)-.000090537,q=x*(.983729*x+.4329510)+.238081;return clamp(b*(p/q),0.,1.);}
float aoUp(){float d=texture(tD,vUv).x,z=uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x));ivec2 sz=textureSize(tO,0);vec2 p=vUv*vec2(sz)-.5,f=fract(p);ivec2 b=ivec2(floor(p));float s=0.,w=1e-5;for(int j=0;j<2;j++)for(int i=0;i<2;i++){vec2 t=texelFetch(tO,clamp(b+ivec2(i,j),ivec2(0),sz-1),0).xy;float k=((i==1?f.x:1.-f.x)*(j==1?f.y:1.-f.y)+.01)/(.004+abs(t.y-z)/z);s+=t.x*k;w+=k;}return s/w;}
void main(){vec4 s=texture(tA,vUv);vec3 c=s.rgb;if(uSharp>0.){vec3 n=texture(tA,vUv+vec2(uPx.x,0.)).rgb+texture(tA,vUv-vec2(uPx.x,0.)).rgb+texture(tA,vUv+vec2(0.,uPx.y)).rgb+texture(tA,vUv-vec2(0.,uPx.y)).rgb;vec3 d=c-n*.25;float l=lum(c)+.02;c+=clamp(d,-l*.25,l*.25)*uSharp;c=max(c,0.);}
 float ao=uAoK>0.?aoUp():1.;c*=mix(1.,ao,s.a*uAoK);c*=mix(1.,ao,.18*uAoK);c+=texture(tB,vUv).rgb*uBloom;
 float av=texture(tAd,vec2(.5)).r,lc=texture(tL,vUv).r;float ev=clamp(-3.15-av,-.8,2.9)*uAuto-clamp(lc-av,-3.4,0.)*uLocal.x-clamp(lc-av,0.,5.)*uLocal.y;
 vec2 q=vUv-.5;float v=1.-dot(q,q)*uVig;c*=v*uExp*exp2(ev)*uTint;
 float l=lum(c);c=mix(vec3(l),c,1.02-.16*smoothstep(.6,3.,l));c=aces(c*1.25);c=pow(c,vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.18);
 c=mix(c,uAlarm.rgb,uAlarm.a*smoothstep(.25,.95,length(q*vec2(1.25,1.1))));
 float g=hash(gl_FragCoord.xy+fract(uTime*7.13)*vec2(311.,173.))-.5;c+=g*(.016+.010*(1.-lum(c)));o=vec4(c*uFade,1.);}`;

export const PACKN_F = `${HEAD}
in vec2 vUv;uniform sampler2D tA;uniform float uMode;out vec4 o;void main(){vec2 u=vec2(vUv.x,1.-vUv.y); // bitmaps arrive top row first
 if(uMode<.5){o=vec4(textureLod(tA,u,0.).rgb,1.);return;}if(uMode<1.5){vec2 k=vec2(u.x,clamp(u.y,.002,.998)/3.);o=vec4(textureLod(tA,k,0.).g,textureLod(tA,k+vec2(0.,1./3.),0.).g,textureLod(tA,k+vec2(0.,2./3.),0.).g,1.);return;}
 if(uMode<3.5){o=vec4(textureLod(tA,vec2(u.x*.5+(uMode-2.)*.5,u.y),0.).rgb,1.);return;}
 vec4 t=textureLod(tA,u,0.);o=t;}`;

export const DUST_V = `${HEAD}
uniform mat4 viewMatrix,projectionMatrix;uniform float uTime,uH;uniform vec3 uCam,uLp;in vec4 aP;out float vA;void main(){vec3 b=vec3(4.4,2.4,4.4);vec3 p=aP.xyz*b;p+=vec3(sin(uTime*.11+aP.w*40.)*.3,uTime*.012*(aP.w-.4),cos(uTime*.09+aP.w*70.)*.3);p=mod(p,b)+vec3(-2.2,.1,-2.2);vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float d=-v.z;vec3 l=uLp-p;float g=pow(max(0.,dot(normalize(p-uCam),normalize(l))),3.);vA=smoothstep(.35,.9,d)*smoothstep(4.5,1.5,d)*(.05+.55*g)/(dot(l,l)+.5)*(.5+.5*sin(uTime*.7+aP.w*90.));gl_PointSize=max(1.,uH*.0016*(1.+aP.w)/d);}`;
export const DUST_F = `${HEAD}
in float vA;uniform vec3 uLc;out vec4 o;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;o=vec4(uLc*vA*(1.-r)*.16,0.);}`;

export const SPARK_V = `${HEAD}
uniform mat4 viewMatrix,projectionMatrix;uniform float uH;in vec4 aP;in vec4 aC;out vec4 vC;void main(){vec4 v=viewMatrix*vec4(aP.xyz,1.);gl_Position=projectionMatrix*v;gl_PointSize=aC.w<=0.?0.:max(1.,uH*aP.w/max(.05,-v.z));if(aC.w<=0.)gl_Position=vec4(2.,2.,2.,1.);vC=aC;}`;
export const SPARK_F = `${HEAD}
in vec4 vC;out vec4 o;void main(){vec2 q=gl_PointCoord*2.-1.;float r=length(q);if(r>1.)discard;float core=smoothstep(.42,.12,r),h=pow(1.-r,2.5)*.35,st=max(0.,1.-abs(q.x)*9.)*(1.-abs(q.y))+max(0.,1.-abs(q.y)*9.)*(1.-abs(q.x));o=vec4(vC.rgb*vC.w*(core+h+st*.5*(1.-r)),0.);}`;
