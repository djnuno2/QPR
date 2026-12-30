#include <cmath>
#include <algorithm>
using namespace std;
float dot(const float*a,const float*b){
 float s=0;for(int i=0;i<1024;i++)s+=a[i]*b[i];return s;
}
extern "C" void selectrows(int n,float*x,unsigned short*ids,unsigned short*out){
 for(int i=0;i<n;i++,x+=1024,ids+=32,out+=16){
 float c[32],d[32],u[16][32],energy=1;
 for(int j=0;j<32;j++){c[j]=ids[j]?dot(x,x-1024*ids[j]):0;d[j]=1;}
 for(int l=0;l<16;l++){
 int best=-1;float gain=.026f*energy;
 for(int j=0;j<32;j++)if(ids[j]&&d[j]>.001f&&c[j]*c[j]>gain*d[j]){
 best=j;gain=c[j]*c[j]/d[j];}
 if(best<0)break;
 out[l]=ids[best];energy=max(.00001f,energy-gain);
 float norm=sqrtf(d[best]);float beta=c[best]/norm;
 for(int j=0;j<32;j++){
 float v=dot(x-1024*ids[j],x-1024*ids[best]);
 for(int t=0;t<l;t++)v-=u[t][best]*u[t][j];
 u[l][j]=v/norm;c[j]-=beta*u[l][j];d[j]-=u[l][j]*u[l][j];
 }
 }
 }
}
