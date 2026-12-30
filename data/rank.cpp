#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
struct Coder {
 bool dec; unsigned char *data; int pos=0,follow=0; U low=0,high=~0u,x=0;
 static const U H=1u<<31,Q=H>>1;
 int read(){int i=pos++;return (data[i/8]>>(7-i%8))&1;}
 void write(int a){int i=pos++;data[i/8]|=a<<(7-i%8);}
 void emit(int a){write(a);while(follow>0){write(1-a);--follow;}}
 Coder(bool d,unsigned char *p):dec(d),data(p){if(dec)for(int i=0;i<32;i++)x=x*2+read();}
 int bit(int b,U p){
  U mid=low+((uint64_t(high)-low+1)*p>>16)-1;
  if(dec)b=x>mid;
  if(b)low=mid+1;else high=mid;
  for(;;){
   if(high<H){if(!dec)emit(0);}
   else if(low>=H){if(!dec)emit(1);low-=H;high-=H;x-=H;}
   else if(low>=Q&&high<3*Q){if(!dec)follow++;low-=Q;high-=Q;x-=Q;}
   else break;
   low<<=1;high=high*2+1;if(dec)x=x*2+read();
  }return b;
 }
 int finish(){if(!dec){follow++;emit(low>=Q);}return (pos+7)/8;}
};
struct Count {
 uint16_t a=0,b=0;
 void add(int v){if(v)b++;else a++;if(a+b>=32000){a=(a+1)/2;b=(b+1)/2;}}
 U prob(U prior,U w)const{return ((U(a)<<16)+w*prior)/(a+b+w);}
};
struct Model{
 vector<Count> m;
 Model():m(32768*2* (1+8+24+24*6)){}
 int code(Coder& c,int value,int size,int type,int col,int group,int role,int part){
  int idx=1,ctx=role*3+min(col,2);
  for(int j=size-1;j>=0;j--){
   auto p=&m[32768*type+idx];
   auto q=p+65536*(1+role);
   auto r=p+65536*(9+ctx);
   auto s=p+65536*(33+ctx*6+part);
   U pr=p->prob(32768,2);
   pr=q->prob(pr,8);pr=r->prob(pr,18);pr=s->prob(pr,48);
   int b=c.bit((value>>j)&1,clamp(pr,4u,65532u));
   p->add(b);q->add(b);r->add(b);s->add(b);idx=2*idx+b;
  }
  return idx-(1<<size);
 }
};
extern "C" int run(int dec,int mode,uint8_t*cnt,uint16_t*refs,uint8_t*data,int64_t*stats){
 Coder coder(dec,data);Model model;int row=0,ref=0;
 int lens[]={3072,3072,3072,1024,2048,1024,2048,8192};
 for(int pk=0;pk<215;pk++){
  int role=pk<196?pk%7:7,n=pk==214?4480:lens[role];
  vector<vector<int>> prev(n),edges(32768+n);
  vector<int> seen(32768,-1),list;int serial=0;
  for(int i=0;i<n;i++,row++){
   int part=min(5,i*6/n);
   for(int j=0;j<cnt[row];j++,ref++){
    int d=dec?0:refs[ref];list.clear();++serial;
    auto offer=[&](int a){if(a>0&&a<32768&&seen[a]!=serial&&list.size()<255){seen[a]=serial;list.push_back(a);}};
    for(int a:prev[i])seen[a]=serial;
    if(mode<8&&(mode&1)){
     for(int off=1;off<=min(i,8);off++){
      for(int a:prev[i-off])offer(a);
      for(int a:prev[i-off])offer(a+off);
     }
    }
    if(mode<8&&(mode&2)){
     for(int a:{3072,128,6144,1024,2048,1,2,3,4,8,16,32,64,256,512,9216})offer(a);
     for(int k=1;k<=32;k++)offer(128*k);
     for(int k=1;k<=32;k++)offer(k);
    }
    if(mode>=4)for(int a:prev[i]){
     auto &e=edges[32768+i-a];int limit=mode<8?24:1<<((mode-8)%8);
     for(auto it=e.rbegin();it!=e.rend()&&limit-->0;it++)offer(i-*it);
     if(mode<16)for(int k:{1,2,128,1024,3072}){offer(a+k);offer(a-k);}
    }
    int rank=0;
    if(mode&&(mode<8||!list.empty())){
     if(!dec&&seen[d]==serial)rank=1+int(find(list.begin(),list.end(),d)-list.begin());
     rank=model.code(coder,rank,8,1,j,pk,role,part);
    }
    if(rank){assert(rank<=(int)list.size());d=list[rank-1];}
    else d=model.code(coder,d-1,15,0,j,pk,role,part)+1;
    assert(d>0&&d<32768);refs[ref]=d;
    stats[role*256+rank]++;
    for(int a:prev[i]){
     edges[32768+i-a].push_back(i-d);
     edges[32768+i-d].push_back(i-a);
    }
    edges[32768+i-d].push_back(i);
    edges[32768+i].push_back(i-d);
    prev[i].push_back(d);
   }
  }
 }
 assert(row==582016&&ref==1498375);
 return coder.finish();
}
