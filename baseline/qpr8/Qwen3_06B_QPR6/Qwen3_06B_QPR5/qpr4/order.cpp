#include <bits/stdc++.h>
using namespace std;
extern "C" void plan(int n,int start,unsigned short* ids,float* v,int *order,unsigned char* levels){
 vector<vector<pair<int,float>>> adj(n);
 vector<float> score(n),degree(n);vector<int>parent(n,-1);
 for(int i=0;i<n;i++)for(int j=0;j<64;j++){
  int k=ids[64*i+j]-start;float w=v[64*i+j];
  if(k<0)score[i]=max(score[i],w);
  else if(w>.14f){adj[k].push_back({i,w});degree[i]+=w*w;}
 }
 vector<int> depth(n);
 for(int t=0;t<n;t++){
  int i=max_element(score.begin(),score.end())-score.begin();
  if(score[i]<.14f){
   for(int j=0;j<n;j++)if(score[j]>=0&&degree[j]>degree[i])i=j;
  }
  score[i]=-1;order[t]=i;
  depth[i]=parent[i]<0?0:depth[parent[i]]+1;
  levels[i]=min(3,depth[i]);
  for(auto [k,w]:adj[i])if(score[k]>=0&&w>score[k]){score[k]=w;parent[k]=i;}
 }
}
