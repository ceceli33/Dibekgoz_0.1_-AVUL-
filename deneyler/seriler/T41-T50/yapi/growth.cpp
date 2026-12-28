// g++ -std=c++17 -O3 -Wall -Wextra -Werror growth.cpp -o growth
// Chosen-feedback structural-learning probe. No world, label, time, or other outcome
// reaches the learner. Immutable records are allocated monotonically for this short run.
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <ctime>
#include <cstdint>
#include <algorithm>
#include <random>
using namespace std;
constexpr int N=64, CAP=8, MAXC=35, D=6, H=512;
enum Mode {NET, NO_PARENT, NO_WAKE, COLLAPSED, MATH_ALL, MODES};
const char* names[]={"net","no_parent","no_wake","collapsed","math_all"};
int prod(int x,int mask){return 1-2*__builtin_parity(unsigned(x&mask));}
struct Cell {int mask=0,parent=-1; double w=0;}; // parent = immutable slot address
bool same(Cell a,Cell b){return a.mask==b.mask && a.parent==b.parent && a.w==b.w;}
struct Candidate {int mask=0,parent=-1;double cov=0,fit=0;};
struct Brain {
 Mode mode;
 int active=-1,n=0,fill=0;
 array<Cell,CAP> bank{};
 Candidate pending{};
 array<uint8_t,N> xs{};
 array<int8_t,N> ys{};
 explicit Brain(Mode m):mode(m){}
 bool neural()const{return mode!=COLLAPSED && mode!=MATH_ALL;}
 double output(int i,int x,bool mute=false)const {
   if(i<0)return 0;
   const auto &c=bank[i];
   if(!neural()) return c.w*prod(x,c.mask);
   if(c.parent<0)return tanh(c.w*prod(x,c.mask));
   // Group 2 receives the actual output of group 1. No branch predicts a
   // stand-alone sleeping score. The parent participates only as a hidden input.
   const auto &p=bank[c.parent];assert(c.parent<i && p.parent<0);
   const double h=mute?0:tanh(p.w*prod(x,p.mask));
   return tanh(c.w*h*prod(x,c.mask^p.mask));
 }
 int choose(int x0,int x1,bool forced,int coin)const{
   if(forced||active<0)return coin;
   double a=output(active,x0),b=output(active,x1);
   return a==b?coin:int(b>a);
 }
 int find(int mask)const{for(int j=0;j<n;j++)if(bank[j].mask==mask)return j;return -1;}
 // Search ranks signed features by centered covariance. For signed inputs the
 // old group's output is normalized by its nonzero value on the all-zero code.
 // The exact amplitude participates in fitting and evaluating the child.
 Candidate score(int m,int parent)const{
   int sx=0,sy=0,sxy=0;
   for(int i=0;i<N;i++){
     int u=prod(xs[i],m);
     if(neural() && parent>=0){
       const double h=output(parent,xs[i]);
       const int rem=m^bank[parent].mask;
       u=int(h/output(parent,0))*prod(xs[i],rem);
     }
     sx+=u;sy+=ys[i];sxy+=u*ys[i];
   }
   double cov=(N*sxy-sx*sy)/double(N*N);
   double fit=clamp(cov/max(.01,1.-double(sx*sx)/(N*N)),-.96,.96);
   return {m,parent,cov,fit};
 }
 int observe(int x,int reward) {
   xs[fill]=uint8_t(x);ys[fill++]=int8_t(2*reward-1);
   if(fill<N)return 0;
   fill=0;
   array<Candidate,MAXC> test{};int k=0;
   auto add=[&](int m,int parent){
     if(k==MAXC)return;
     for(int j=0;j<k;j++)if(test[j].mask==m)return;
     test[k++]=score(m,parent);
   };
   for(int m=1;m<(1<<D);m++)if(__builtin_popcount(unsigned(m))==2)add(m,-1);
   if(mode==MATH_ALL){
     for(int m=1;m<(1<<D);m++)if(__builtin_popcount(unsigned(m))==3)add(m,-1);
   }else if(mode!=NO_PARENT){
     // A learned pair creates candidate edges to any disjoint raw input.
     for(int j=0;j<n;j++)if(bank[j].parent<0)
       for(int b=1;b<(1<<D);b*=2)if(!(bank[j].mask&b))add(bank[j].mask|b,j);
   }
   int current=active,wake=-1;
   double ws=.30;Candidate proposal{};
   bool keep=false;
   for(int j=0;j<k;j++){
     const auto& t=test[j];int h=find(t.mask);
     if(h>=0){
       double s=t.cov*copysign(1.,output(h,0));
       if(h==current){if(s>=.15)keep=true;}
       else if(mode!=NO_WAKE && s>=ws){ws=s;wake=h;}
     }else if(abs(t.cov)>abs(proposal.cov))proposal=t;
   }
   if(keep){pending={};return k;}
   active=-1;
   if(wake>=0){active=wake;pending={};return k;}
   if(pending.mask && proposal.mask==pending.mask && abs(proposal.cov)>=.30 &&
      proposal.cov*pending.cov>0 && n<CAP){
     double f=.5*(proposal.fit+pending.fit);
     double h=proposal.parent<0?1.:output(proposal.parent,0);
     assert(abs(h)>0);
     double w=neural()?atanh(f)/h:f;
     bank[n]={proposal.mask,proposal.parent,w};
     active=n++;pending={};
     assert(abs(output(active,0)-f)<1e-12);
   }else pending=abs(proposal.cov)>=.36?proposal:Candidate{};
   return k;
 }
};
struct Row {int a,b,y0,y1,coin;};
struct World {
 array<int,8> target{};
 array<array<Row,H>,8> tape{};
 explicit World(unsigned seed){
  mt19937 r(seed);
  array<int,6> b{1,2,4,8,16,32};
  for(int i=5;i>0;i--)swap(b[i],b[r()%(i+1)]);
  int A=b[0]|b[1],B=b[2]|b[3],C=A|b[4],U=b[0]|b[2]|b[5];
  target={A,B,A,C,B,C,U,0};
  int sign[8];
  sign[0]=sign[2]=r()%2?1:-1;sign[1]=sign[4]=r()%2?1:-1;
  sign[3]=sign[5]=r()%2?1:-1;sign[6]=r()%2?1:-1;sign[7]=1;
  for(int j=0;j<8;j++)for(Row& t:tape[j]){
   auto y=[&](int x){return int(r()%10<(sign[j]*prod(x,target[j])>0?8u:2u));};
   t.a=int(r()%64);t.b=int(r()%64);t.y0=y(t.a);t.y1=y(t.b);t.coin=int(r()%2);
  }
 }
};
void run(unsigned seed,const World& world,Mode m){
 Brain a(m);Cell first,child;int first_id=-1,child_id=-1;
 for(int j=0;j<8;j++){
   int early=0,hits=0,cost=0,off=0,live=0,mutes=0,restored=0;
   auto start=clock();
   for(int t=0;t<H;t++){
     auto r=world.tape[j][t];int choice=a.choose(r.a,r.b,t%16==0,r.coin);
     int y=choice?r.y1:r.y0,x=choice?r.b:r.a;
     hits+=y;if(t<128)early+=y;
     if(a.active>=0)live++;
     cost+=a.observe(x,y);
   }
   double cpu=double(clock()-start)/CLOCKS_PER_SEC;
   int id=a.find(world.target[j]);
   if(j==0 && id>=0){first=a.bank[id];first_id=id;}
   if(j==1)off=first_id>=0&&a.active!=first_id&&(a.active<0||a.bank[a.active].parent!=first_id)&&same(first,a.bank[first_id]);
   if(j==2)restored=first_id>=0&&first_id==a.active&&same(first,a.bank[first_id]);
   if(j==3 && id>=0){
      child=a.bank[id];child_id=id;
      if(first_id>=0 && child.parent==first_id && same(first,a.bank[first_id])){
         for(int x=0;x<64;x++)mutes+=a.output(id,x)!=0 && a.output(id,x,true)==0;
      }
   }
   if(j==5)restored=child_id>=0 && child_id==a.active&&same(child,a.bank[child_id]);
   printf("%u,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.7f\n",
     seed,names[m],j,world.target[j],early,hits,id,off,restored,mutes,live,a.n,
     cost*N,int(sizeof(Brain)),int(sizeof(array<Candidate,MAXC>)),cpu);
 }
}
// Paired audit outside timed runs, no outcome other than the chosen one is passed.
long long scores=0,exact=0,steps=0;double worst=0;
void audit(const World& world){
 Brain net(NET),simple(COLLAPSED);
 for(int j=0;j<8;j++)for(int t=0;t<H;t++){
   Row r=world.tape[j][t];
   for(int x:{r.a,r.b}){
      double a=net.output(net.active,x), b=simple.output(simple.active,x);
      scores++;exact+=(a==b);worst=max(worst,abs(a-b));
   }
   int q=net.choose(r.a,r.b,t%16==0,r.coin);
   int z=simple.choose(r.a,r.b,t%16==0,r.coin);
   assert(q==z);steps++;
   int x=q?r.b:r.a,y=q?r.y1:r.y0;
   int c=net.observe(x,y),d=simple.observe(x,y);
   assert(c==d&&net.active==simple.active&&net.n==simple.n);
 }
}
int main(){
 puts("seed,arm,phase,target,first128,hits,id,off,restored,mutes,live,slots,checks,state_B,scan_B,cpu_s");
 for(unsigned start:{731001u,743001u})for(unsigned seed=start;seed<start+64;seed++){
   const World world(seed);
   audit(world);
   for(int j=0;j<MODES;j++)run(seed,world,Mode((j+seed)%MODES));
 }
 fprintf(stderr,"paired_chosen_action_and_outcome=%lld scores_exact=%lld scores_total=%lld max_abs_score_diff=%.17g\n",steps,exact,scores,worst);
}
