#include <math.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include "engine.h"
static unsigned calls;
static Bits counted(const Packet *p,unsigned sign){calls++;return neuron(p,sign);}
#define neuron counted
#include "extra/stream100.h"
#undef neuron
enum {N=16};
static Qhm100 full,ev;
/* Actual block prediction calls in qhm_emit, excluding repair and probes. */
static unsigned total,used;
static Bits cut_pred(const Packet *x,int d,int k){
    Skill live=ev.net.c[d].live;
    if(live.path==NONE)return 0;
    int source=endpoint(ev.link,d,live.path);
    Packet altered=x[source];
    unsigned mask=65535u<<k;
    for(int z=0;z<5;z++)altered.x[z]^=(Bits)mask;
    return neuron(&altered,live.sign);
}
static Bits teacher(Packet p,int sign){
    unsigned value=0;
    for(int k=0;k<16;k++){
        unsigned n=0;
        for(int j=0;j<5;j++)n+=((p.x[j]>>k)^(sign>>j))&1u;
        value|=(n>=3)<<k;
    }
    return value;
}
static double sigmoid(double z){return 1/(1+exp(-z));}
int main(int argc,char **argv){
    assert(argc==3);
    int synthetic=argv[1][0]=='1', sparse=argv[2][0]=='1';
    B order[N];
    for(int j=0;j<N;j++)order[j]=j;
    assert(qhm_open(&full,N,QHM_FULL,order)&&qhm_open(&ev,N,QHM_EVENT,order));
    int n=0,feat[16],water[16],slot=0,live=0,fresh=0,changed=0,updates=0,steps=0;
    double b[N]={0},w[N]={0},diff=0,err_full=0,err_cut=0;
    Packet x[N]={0};
    Bits y[N]={0};
    while(scanf("%d%d",feat,water)==2){
        for(int k=1;k<16;k++)assert(scanf("%d%d",feat+k,water+k)==2);
        for(int j=0;j<N;j++)if(!sparse||slot==j){
            for(int a=0;a<5;a++){
                unsigned p=0;
                for(int k=0;k<16;k++){
                    unsigned word=feat[k];
                    unsigned mask=1u<<a;
                    if(a==4)mask=j+1;
                    p|=(__builtin_parity(word&mask)<<k);
                }
                x[j].x[a]=(Bits)p;
            }
        }
        calls=0;
        const Bits *left=qhm_predict(&full,x);
        total+=calls;
        calls=0;
        const Bits *right=qhm_predict(&ev,x);
        used+=calls;
        assert(left&&right&&memcmp(left,right,N*sizeof(Bits))==0);
        for(int d=0;d<N;d++){
            int source=(d+3)%N;
            if(sparse&&slot!=source)continue;
            /* For each prefix, toggling all suffix lanes must leave prefix unchanged. */
            for(int k=1;k<16;k++)
                assert(((cut_pred(x,d,k)^right[d])&((1u<<k)-1))==0);
            int ready=ev.net.c[d].live.path!=NONE;
            double z[16],pred[16],cut=sigmoid(b[d]);
            for(int k=0;k<16;k++){
                z[k]=ready?2*((right[d]>>k)&1)-1:0;
                pred[k]=sigmoid(b[d]+w[d]*z[k]);
            }
            /* All predictions for this group are now locked. */
            y[d]=0;
            if(synthetic)y[d]=teacher(x[source],(d*7)&31);
            else for(int k=0;k<16;k++)y[d]|=(Bits)(water[k]<<k);
            double db=0,dw=0;
            for(int k=0;k<16;k++){
                double target=(y[d]>>k)&1,err=target-pred[k];
                db+=err;dw+=err*z[k];changed+=((pred[k]>.5)!=(cut>.5));
                diff+=fabs(pred[k]-cut);err_full+=err*err;
                err_cut+=(target-cut)*(target-cut);
            }
            fresh+=16;live+=16*ready;
            b[d]+=.06*db;w[d]+=.06*dw;updates+=fabs(dw)>1e-10;
        }
        assert(qhm_feedback(&full,y)&&qhm_feedback(&ev,y));
        assert(!memcmp(full.net.c,ev.net.c,sizeof(full.net.c)));
        assert(!memcmp(full.net.sub,ev.net.sub,sizeof(full.net.sub)));
        assert(!memcmp(full.net.out,ev.net.out,sizeof(full.net.out)));
        assert(full.net.later.size==ev.net.later.size);
        assert(!memcmp(full.net.later.in,ev.net.later.in,MAX));
        n++;
        slot=feat[15]&15;steps+=16;
    }
    assert(n>0&&used<=total);
    printf("%d %d %u %u %d %d %d %d %.12g %.12g %.12g\n",steps,n,total,used,fresh,live,changed,updates,diff,err_full,err_cut);
}
