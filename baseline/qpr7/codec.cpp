#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;using L=uint64_t;using B=uint16_t;
constexpr U T=1<<24,N=4096,K=2*N;
struct Table{U c[K+2];B lut[4096];};
static Table tab[7][16][129];
extern "C" void init(){
 for(int h0=0;h0<7;h0++)for(int i=0;i<16;i++)for(int j=0;j<=128;j++){
 auto &t=tab[h0][i][j]; double s=exp2(i/16.),mu=j/16.;
 // symmetric mixture with unit variance
 auto F=[&](double z){
  static const double widths[]={.96,1,.985,.94,.87,.74,.55};
  static const double tails[]={.06,0,.05,.22,.21,.36,.48};
  double w=widths[h0],p=tails[h0];
  if(!p)return .5*erfc(-z/sqrt(2.));
  return (1-p)*.5*erfc(-z/(sqrt(2.)*w))+p*.5*erfc(-z/sqrt(2*(1-(1-p)*w*w)/p));};
 for(int h=0;h<2;h++)for(int a=0;a<N;a++){
 double v=ldexp(128+(a%128)-(a%128?.5:.25),a/128-24-7)/s;
 double p=h?1-F(-v-mu):F(v-mu)-F(-mu);
 int id=h*N+a;t.c[id]=id+llround((T-K-2)*p);
 }
 t.c[0]=0;t.c[K]=T-2;t.c[K+1]=T;
 for(int a=0;a<=K;a++)assert(t.c[a+1]>t.c[a]);
 for(int a=0;a<4096;a++)t.lut[a]=upper_bound(t.c,t.c+K+2,a<<12)-t.c-1;
 }}
inline float val(B b){return bit_cast<float>(U(b)<<16);}
#pragma pack(push,1)
struct Ref{B dist;int8_t w;};
#pragma pack(pop)
extern "C" long run(int dec,B *data,int start,int n,int m,int8_t *col,short *scale,uint8_t *count,Ref *refs,U *buf,long size,uint8_t *choice,double *cost,float *adj,int kind){
 L state=1UL<<31;long ptr=0;
 if(dec==1){memcpy(&state,buf+size-2,8);ptr=size-2;}
 float inv[512];for(int i=0;i<512;i++)inv[i]=exp2f((256-i)/16.f);
 auto put=[&](U a,U f){
 if(state>=(L(f)<<39)){buf[ptr++]=U(state);state>>=32;}
 state=((state/f)<<24)+state%f+a;};
 auto get=[&](U a,U f){state=f*(state>>24)+(state&(T-1))-a;
 if(state<(1UL<<31)){assert(ptr>0);state=(state<<32)|buf[--ptr];}};
 int begin=kind>0?kind:0,end=kind<0?-kind:m;
 vector<U> A(m),F(m),escape(m);
 for(int r=0;r<n;r++){
 int i=dec?r:n-1-r;B *row=data+long(i+start)*m;
 // RLS in units of residual standard deviation. Only past rows supply features.
 int d=count[i];
 double W[16]={},P[16][16]={},z[16],v[16],norm[16];
 const B* src[16];
 for(int l=0;l<d;l++){
  auto ref=refs[i*16+l];src[l]=row-long(ref.dist)*m;
  double ss=0;
  for(int j=0;j<m;j++){
   double a=val(src[l][j])*inv[256+col[j]];ss+=a*a;
  }
  norm[l]=sqrt(m/(ss+1e-30));
  if(kind>=0){P[l][l]=l==0?.25:.07;}
  if(kind==1){
   W[l]=(ref.w<0?-1:1)*(l==0?.275:.193);
   P[l][l]=l==0?.0225:.0036;
  }
 }
 for(int j=0;j<end;j++){
  int q=scale[i]+col[j];assert(q>=-256&&q<256);
  double pred=adj?adj[i*m+j]:0.;
  for(int l=0;l<d;l++){
   z[l]=val(src[l][j])*inv[256+col[j]]*norm[l];pred+=W[l]*z[l];
  }
  double den=1.;
  for(int l=0;l<d;l++){
   double a=0;
   for(int h=0;h<d;h++)a+=P[l][h]*z[h];
   v[l]=a;den+=a*z[l];
  }
  if(j>=begin){
  int dq=den>1.02189?min(80,int(nearbyint(8*log2(den)))):0;
  q=min(255,q+dq);
  int shift=(127-24+(q>>4))*128;
  float mean=pred*inv[dq+256];
 int u=clamp(int(nearbyintf(mean*16)),-128,128);
 int ctx=(count[i]==0?0:count[i]<3?1:2)*4+(abs(u)==0?0:abs(u)<=5?1:abs(u)<=15?2:3);
 int flip=u<0?32768:0;
 auto &t=tab[choice[ctx]][q&15][abs(u)];
 if(!dec){
 int b=row[j]^flip,id=(b&32767)-shift;
 if(unsigned(id)>=N){escape[j]=b;id=K;}else if(b&32768)id+=N;
 A[j]=t.c[id];F[j]=t.c[id+1]-t.c[id];
 }else{
 U x=state&(T-1);int id=t.lut[x>>12];while(t.c[id+1]<=x)id++;
 get(t.c[id],t.c[id+1]-t.c[id]);
 if(id==K){row[j]=(state&(T-1))>>8;get(row[j]*256,256);}
 else row[j]=(id%N+shift)|(id>=N?32768:0);
 row[j]^=flip;
 }

 }
 double error=(val(row[j])*inv[scale[i]+col[j]+256]-pred)/den;
 for(int l=0;l<d;l++){
  W[l]+=v[l]*error;
  double gain=v[l]/den;
  for(int h=0;h<d;h++)P[l][h]-=gain*v[h];
 }
 }
 if(!dec)for(int j=end-1;j>=begin;j--){
  if(A[j]==T-2)put(escape[j]*256,256);
  put(A[j],F[j]);
 }
 }
 if(dec){assert(ptr==0&&state==(1UL<<31));return 0;}
 memcpy(buf+ptr,&state,8);return ptr+2;
}
