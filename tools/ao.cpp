// ao in.bin out.bin : per vertex ambient occlusion. in: int nmesh; per mesh: int ntri,nq,rays; float maxd; tri verts; q pos; q nrm
#include "bvh.h"
int main(int c,char**v){FILE*f=fopen(v[1],"rb"),*g=fopen(v[2],"wb");int nm;if(fread(&nm,4,1,f)!=1)return 1;while(nm--){int h[3];float md;if(fread(h,4,3,f)!=3||fread(&md,4,1,f)!=1)return 1;std::vector<V3>t(h[0]*3),p(h[1]),n(h[1]);if(fread(t.data(),12,t.size(),f)!=t.size()||fread(p.data(),12,h[1],f)!=(size_t)h[1]||fread(n.data(),12,h[1],f)!=(size_t)h[1])return 1;BVH b;b.build(t);std::vector<float>o(h[1]);int R=h[2];
 par(h[1],[&](int i){Rng r(i*7919+13);float s=0;float j0=r.u(),j1=r.u();V3 q=p[i]+n[i]*(md*.004f);for(int k=0;k<R;k++){float u=std::fmod((k+j0)/R,1.f),w=std::fmod(k*.61803399f+j1,1.f);float tm=md;V3 d=cosdir(n[i],u,w);if(b.hit(q,d,tm)>=0){float x=tm/md;s+=1-x*x;}}o[i]=1-s/R;});
 fwrite(o.data(),4,o.size(),g);}fclose(g);return 0;}
