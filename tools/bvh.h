// Minimal triangle BVH (binned SAH) for the offline light and occlusion bakes.
#pragma once
#include <vector>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <thread>
#include <atomic>
#include <functional>
struct V3{float x,y,z;V3(float a=0):x(a),y(a),z(a){}V3(float a,float b,float c):x(a),y(b),z(c){}
 V3 operator+(V3 o)const{return{x+o.x,y+o.y,z+o.z};}V3 operator-(V3 o)const{return{x-o.x,y-o.y,z-o.z};}V3 operator*(float s)const{return{x*s,y*s,z*s};}V3 operator*(V3 o)const{return{x*o.x,y*o.y,z*o.z};}
 float operator[](int i)const{return i==0?x:i==1?y:z;}V3&operator+=(V3 o){x+=o.x;y+=o.y;z+=o.z;return*this;}};
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V3 a){return std::sqrt(dot(a,a));}
inline V3 norm(V3 a){float l=len(a);return l>0?a*(1/l):a;}
struct Rng{uint32_t s;Rng(uint32_t a){s=a*747796405u+2891336453u;for(int i=0;i<3;i++)u();}uint32_t n(){s^=s<<13;s^=s>>17;s^=s<<5;return s;}float u(){return(n()>>8)*(1.f/16777216.f);}};
struct Node{float lo[3],hi[3];int l,n;};
struct BVH{std::vector<V3>a,e1,e2;std::vector<int>id;std::vector<Node>nd;
 void build(const std::vector<V3>&v){int m=v.size()/3;a.resize(m);e1.resize(m);e2.resize(m);id.resize(m);std::vector<V3>c(m),lo(m),hi(m);
  for(int i=0;i<m;i++){V3 p=v[i*3],q=v[i*3+1],r=v[i*3+2];id[i]=i;lo[i]=V3(std::min({p.x,q.x,r.x}),std::min({p.y,q.y,r.y}),std::min({p.z,q.z,r.z}));hi[i]=V3(std::max({p.x,q.x,r.x}),std::max({p.y,q.y,r.y}),std::max({p.z,q.z,r.z}));c[i]=(lo[i]+hi[i])*.5f;}
  nd.reserve(m*2+2);nd.push_back({});std::function<void(int,int,int)>rec=[&](int k,int s,int n){Node N;for(int j=0;j<3;j++){N.lo[j]=1e30;N.hi[j]=-1e30;}float cl[3]={1e30f,1e30f,1e30f},ch[3]={-1e30f,-1e30f,-1e30f};
   for(int i=s;i<s+n;i++)for(int j=0;j<3;j++){int t=id[i];N.lo[j]=std::min(N.lo[j],lo[t][j]);N.hi[j]=std::max(N.hi[j],hi[t][j]);cl[j]=std::min(cl[j],c[t][j]);ch[j]=std::max(ch[j],c[t][j]);}
   if(n<=4){N.l=s;N.n=n;nd[k]=N;return;}
   const int B=16;float best=1e30;int bj=-1,bb=0;for(int j=0;j<3;j++){float w=ch[j]-cl[j];if(w<1e-9)continue;float bl[B][3],bh[B][3];int bn[B]={0};for(int b=0;b<B;b++)for(int q=0;q<3;q++){bl[b][q]=1e30;bh[b][q]=-1e30;}
    for(int i=s;i<s+n;i++){int t=id[i];int b=std::min(B-1,(int)((c[t][j]-cl[j])/w*B));bn[b]++;for(int q=0;q<3;q++){bl[b][q]=std::min(bl[b][q],lo[t][q]);bh[b][q]=std::max(bh[b][q],hi[t][q]);}}
    float R[B];float l[3]={1e30f,1e30f,1e30f},h[3]={-1e30f,-1e30f,-1e30f};int cn=0;auto ar=[&]{float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];return cn?x*y+y*z+z*x:0.f;};for(int b=B-1;b>0;b--){cn+=bn[b];for(int q=0;q<3;q++){l[q]=std::min(l[q],bl[b][q]);h[q]=std::max(h[q],bh[b][q]);}R[b]=ar()*cn;}
    for(int q=0;q<3;q++){l[q]=1e30;h[q]=-1e30;}cn=0;for(int b=0;b<B-1;b++){cn+=bn[b];for(int q=0;q<3;q++){l[q]=std::min(l[q],bl[b][q]);h[q]=std::max(h[q],bh[b][q]);}float C=ar()*cn+R[b+1];if(cn&&cn<n&&C<best){best=C;bj=j;bb=b;}}}
   int mid;if(bj<0)mid=s+n/2;else{float w=ch[bj]-cl[bj];mid=std::partition(id.begin()+s,id.begin()+s+n,[&](int t){return std::min(B-1,(int)((c[t][bj]-cl[bj])/w*B))<=bb;})-id.begin();if(mid==s||mid==s+n)mid=s+n/2;}
   int L=nd.size();nd.push_back({});nd.push_back({});N.l=L;N.n=0;nd[k]=N;rec(L,s,mid-s);rec(L+1,mid,s+n-mid);};
  rec(0,0,m);for(int i=0;i<m;i++){int t=id[i];a[i]=v[t*3];e1[i]=v[t*3+1]-v[t*3];e2[i]=v[t*3+2]-v[t*3];}}
 // nearest hit; returns triangle (original id) or -1. any=true stops at the first hit
 int hit(V3 o,V3 d,float&tm,bool any=false,V3*gn=nullptr)const{float iv[3]={1/d.x,1/d.y,1/d.z},oo[3]={o.x,o.y,o.z};int st[64],sp=0,res=-1,ri=-1;st[sp++]=0;auto bx=[&](const Node&n){float t0=0,t1=tm;for(int j=0;j<3;j++){float a=(n.lo[j]-oo[j])*iv[j],b=(n.hi[j]-oo[j])*iv[j];if(a>b)std::swap(a,b);t0=std::max(t0,a);t1=std::min(t1,b);}return t0<=t1?t0:1e30f;};
  while(sp){const Node&n=nd[st[--sp]];if(n.n){for(int i=n.l;i<n.l+n.n;i++){V3 p=cross(d,e2[i]);float D=dot(e1[i],p);if(std::fabs(D)<1e-14f)continue;float q=1/D;V3 s=o-a[i];float u=dot(s,p)*q;if(u<0||u>1)continue;V3 r=cross(s,e1[i]);float v=dot(d,r)*q;if(v<0||u+v>1)continue;float t=dot(e2[i],r)*q;if(t>1e-5f&&t<tm){tm=t;res=id[i];ri=i;if(any)return res;}}}
   else{float a=bx(nd[n.l]),b=bx(nd[n.l+1]);if(a<b){if(b<1e29f)st[sp++]=n.l+1;if(a<1e29f)st[sp++]=n.l;}else{if(a<1e29f)st[sp++]=n.l;if(b<1e29f)st[sp++]=n.l+1;}}}
  if(gn&&ri>=0)*gn=norm(cross(e1[ri],e2[ri]));return res;}};
inline void basis(V3 n,V3&t,V3&b){float s=n.z>=0?1.f:-1.f,a=-1/(s+n.z),c=n.x*n.y*a;t={1+s*n.x*n.x*a,s*c,-s*n.x};b={c,s+n.y*n.y*a,-n.y};}
inline V3 cosdir(V3 n,float u,float v){float r=std::sqrt(u),p=6.2831853f*v;V3 t,b;basis(n,t,b);return norm(t*(r*std::cos(p))+b*(r*std::sin(p))+n*std::sqrt(std::max(0.f,1-u)));}
template<class F>void par(int n,F f){int T=std::max(1u,std::thread::hardware_concurrency());std::atomic<int>k{0};std::vector<std::thread>w;for(int i=0;i<T;i++)w.emplace_back([&]{int j;while((j=k.fetch_add(64))<n)for(int q=j;q<std::min(n,j+64);q++)f(q);});for(auto&t:w)t.join();}
