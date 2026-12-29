/* A351699 T(n,k): sets of M points on an n x k grid, all pairwise distances different, touching all four sides,
   counted up to the symmetries of the rectangle. Written from the OEIS definition, 28 Dec 2026.
   Labeled count = sum over symmetry orbits O (in a fixed order) of |O|/c over solutions that contain O's representative
   and nothing from earlier orbits, c = points of O in the solution. Classes = labeled / group order: a set with 3+
   points, not all on a mirror line, that a symmetry maps to itself repeats a distance. Sets on one line are the only exception;
   k=1 uses group order 2, and the program checks divisibility.
   usage: count n k M [part parts]   (parts split the second point) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct{uint64_t w[4];}B;
static int n,k,M,N,X[256],Y[256],D[256][256],orb[256],osz[256],par=0,parts=1; static long pc=0;
static B circ[256][512],bis[256][256],later[256],side[4],obits; static unsigned long long byc[9],nodes;
static inline int cnt(const B*a){return __builtin_popcountll(a->w[0])+__builtin_popcountll(a->w[1])+__builtin_popcountll(a->w[2])+__builtin_popcountll(a->w[3]);}
static inline void set(B*a,int i){a->w[i>>6]|=1ull<<(i&63);} static inline int has(const B*a,int i){return a->w[i>>6]>>(i&63)&1;}
static inline void sub(B*a,const B*b){for(int i=0;i<4;i++)a->w[i]&=~b->w[i];}
static inline int meet(const B*a,const B*b){return ((a->w[0]&b->w[0])|(a->w[1]&b->w[1])|(a->w[2]&b->w[2])|(a->w[3]&b->w[3]))!=0;}
static int S[32],used[512],nu;
static void rec(int m,B cand,int need,int c){ /* cand: legal points after the last one */
  nodes++;
  if(m==M){ if(!need) byc[c]++; return; }
  if(m+cnt(&cand)<M) return;
  for(int s=0;s<4;s++) if(need>>s&1 && !meet(&cand,&side[s])) return;
  if(m==M-1){ B r=cand; for(int s=0;s<4;s++) if(need>>s&1) for(int i=0;i<4;i++) r.w[i]&=side[s].w[i];
    B o=r; for(int i=0;i<4;i++) o.w[i]&=obits.w[i]; int a=cnt(&o); byc[c+1]+=a; byc[c]+=cnt(&r)-a; return; }
  int left=cnt(&cand);
  for(int wi=0;wi<4;wi++){ uint64_t x=cand.w[wi];
    while(x){ int p=wi*64+__builtin_ctzll(x); x&=x-1; if(m+left<M) return; left--;
      if(m==1 && (pc++%parts)!=par) continue;
      B c2=cand; for(int i=0;i<4;i++) c2.w[i]&=later[p].w[i];
      int nu0=nu; for(int j=0;j<m;j++) used[nu++]=D[p][S[j]];
      S[m]=p;
      for(int j=0;j<m;j++){ sub(&c2,&bis[p][S[j]]); for(int d=nu0;d<nu;d++) sub(&c2,&circ[S[j]][used[d]]); }
      for(int d=0;d<nu;d++) sub(&c2,&circ[p][used[d]]);
      int nd=need; for(int s=0;s<4;s++) if(has(&side[s],p)) nd&=~(1<<s);
      rec(m+1,c2,nd,c+has(&obits,p)); nu=nu0; } }
}
int main(int ac,char**av){ n=atoi(av[1]);k=atoi(av[2]);M=atoi(av[3]); if(ac>5){par=atoi(av[4]);parts=atoi(av[5]);}
  N=n*k; int G=k==1?2:(n==k?8:4); int *key=malloc(N*sizeof(int)),*id=malloc(N*sizeof(int));
  /* orbit key: folded coordinates; order orbits from the centre out */
  int cx[256],cy[256],m=0; for(int x=0;x<n;x++)for(int y=0;y<k;y++){int a=abs(2*x-n+1),b=abs(2*y-k+1); if(n==k&&a<b){int t=a;a=b;b=t;} cx[m]=x;cy[m]=y;key[m]=(a*a+b*b)*4096+a*64+b;id[m]=m;m++;}
  for(int i=1;i<N;i++){int t=id[i],j=i;while(j&&key[id[j-1]]>key[t]){id[j]=id[j-1];j--;}id[j]=t;}
  int no=-1; for(int i=0;i<N;i++){X[i]=cx[id[i]];Y[i]=cy[id[i]]; if(!i||key[id[i]]!=key[id[i-1]])no++; orb[i]=no;osz[no]++;}
  for(int a=0;a<N;a++){ for(int b=0;b<N;b++){D[a][b]=(X[a]-X[b])*(X[a]-X[b])+(Y[a]-Y[b])*(Y[a]-Y[b]); if(D[a][b]>=512)return 9; set(&circ[a][D[a][b]],b); if(b>a)set(&later[a],b);}
    if(X[a]==0)set(&side[0],a); if(X[a]==n-1)set(&side[1],a); if(Y[a]==0)set(&side[2],a); if(Y[a]==k-1)set(&side[3],a);}
  for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b)for(int q=0;q<N;q++)if(D[a][q]==D[b][q])set(&bis[a][b],q);
  /* 840 = lcm(1..8): exact weights |O|*840/c */
  unsigned __int128 tot=0; int i=0;
  while(i<N){ int o=orb[i]; memset(byc,0,sizeof byc); memset(&obits,0,sizeof obits); for(int j=i;j<N&&orb[j]==o;j++)set(&obits,j);
    int need=0; for(int s=0;s<4;s++) if(!has(&side[s],i)) need|=1<<s;
    S[0]=i;nu=0; B c=later[i]; rec(1,c,need,1);
    for(int j=1;j<9;j++) tot+=(unsigned __int128)byc[j]*(840/j)*osz[o];
    i+=osz[o]; }
  /* parts: sum the raw numbers, then divide by 840*G */
  printf("%d %d %d part %d/%d raw %llu div %d count %llu rem %llu nodes %llu\n",n,k,M,par,parts,(unsigned long long)tot,840*G,(unsigned long long)(tot/(840*G)),(unsigned long long)(tot%(840*G)),nodes); }
