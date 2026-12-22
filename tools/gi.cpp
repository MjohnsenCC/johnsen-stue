// Bounced light for the empty room, stored as linear spherical harmonics on a probe grid, one set per light group.
// gi in.bin out.bin rays : ints ntri nprobe ngroup nlight; tris 9f; albedo 3f per tri; probes 3f; lights: group,kind + 12 floats
#include "bvh.h"
struct Light{int g,k;V3 p,d,u,v;}; // kind 0 point, 1 two sided-less panel (p centre, d normal, u/v half axes), 2 segment p..p+u ; intensity in power units normalised per light
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int h[4];if(fread(h,4,4,f)!=4)return 1;int nt=h[0],np=h[1],ng=h[2],nl=h[3],R=atoi(v[3]);std::vector<V3>t(nt*3),al(nt),pr(np);auto rd=[&](void*p,size_t s,size_t n){return fread(p,s,n,f)==n;};if(!rd(t.data(),12,nt*3)||!rd(al.data(),12,nt)||!rd(pr.data(),12,np))return 1;std::vector<Light>L(nl);std::vector<float>W(nl);std::vector<int>dg(ng);if(!rd(dg.data(),4,ng))return 1;for(int i=0;i<nl;i++){if(!rd(&L[i].g,4,2)||!rd(&L[i].p,12,4)||!rd(&W[i],4,1))return 1;}
 BVH b;b.build(t);std::vector<float>o(np*ng*12);
 auto direct=[&](int i,V3 p,Rng&r,V3&dir,float&dist)->float{Light&l=L[i];V3 q=l.p;if(l.k==1)q=l.p+l.u*(2*r.u()-1)+l.v*(2*r.u()-1);if(l.k==2)q=l.p+l.u*r.u();V3 e=q-p;float d2=dot(e,e);dist=std::sqrt(d2);dir=e*(1/dist);float I=W[i]/(d2+.0025f);if(l.k==1)I*=std::max(0.f,-dot(dir,l.d));return I;};
 par(np,[&](int i){Rng r(i*9781+17);std::vector<double>S(ng*12,0.0);float j0=r.u(),j1=r.u();
  auto add=[&](int g,V3 rad,V3 d){double*s=&S[g*12];float q[4]={1,d.x,d.y,d.z};for(int k=0;k<4;k++){s[k*3]+=rad.x*q[k];s[k*3+1]+=rad.y*q[k];s[k*3+2]+=rad.z*q[k];}};
  for(int k=0;k<R;k++){float z=1-2*std::fmod((k+j0)/R,1.f),ph=6.2831853f*std::fmod(k*.61803399f+j1,1.f),s=std::sqrt(std::max(0.f,1-z*z));V3 d0(s*std::cos(ph),z,s*std::sin(ph)),d=d0,p=pr[i],T(1.f);
   for(int bn=0;bn<5;bn++){float tm=1e9;V3 n;int id=b.hit(p,d,tm,false,&n);if(id<0){if(bn>0||1){V3 sky=d.y>-.05f?V3(1.f)*(.6f+.4f*d.y):V3(.25f);add(ng-1,T*sky,d0);}break;}
    if(dot(n,d)>0)n=n*-1.f;p=p+d*tm+n*.002f;V3 a=al[id];T=T*a;
    for(int q=0;q<nl;q++){V3 ld;float ds;float I=direct(q,p,r,ld,ds);float cs=dot(n,ld);if(cs<=0||I<=0)continue;float tt=ds-.03f;if(tt>0&&b.hit(p,ld,tt,true)>=0)continue;add(L[q].g,T*(I*cs/3.14159265f),d0);}
    float mx=std::max({T.x,T.y,T.z});if(mx<.02f)break;d=cosdir(n,r.u(),r.u());}}
  for(auto&x:S)x*=4*3.14159265/R; // integral over the sphere of L * {1,x,y,z}
  for(int q=0;q<nl;q++)if(dg[L[q].g]){const int M=48;for(int m=0;m<M;m++){V3 ld;float ds;float I=direct(q,pr[i],r,ld,ds);if(I<=0)continue;float tt=ds-.03f;if(tt>0&&b.hit(pr[i],ld,tt,true)>=0)continue;add(L[q].g,V3(I/M),ld);}}
  for(int q=0;q<ng*12;q++)o[i*ng*12+q]=S[q];});
 FILE*g=fopen(v[2],"wb");fwrite(o.data(),4,o.size(),g);fclose(g);return 0;}
