/* QHM100 streaming predictor. Read live paths without seeing any future lane.
   Only a completed block of 16 selected (word, result) pairs trains the cells. */
#include <assert.h>
#include <string.h>
#include <math.h>
#include "qhm100/extra/stream100.h"
enum { SLOTS=16 };
typedef struct {
    Qhm100 bank;Packet pack[SLOTS];Bits water;
    double b[SLOTS],w[SLOTS];int pos,updates,hits,restored;
} Live;
int bytes90(void){return (int)sizeof(Live);}
int start90(Live *m){
    memset(m,0,sizeof(*m)); B order[SLOTS];
    for(int i=0;i<SLOTS;i++)order[i]=i;
    return qhm_open(&m->bank,SLOTS,QHM_EVENT,order);
}
static Packet signals(int word,int slot){
    Packet p;
    for(int k=0;k<5;k++)p.x[k]=__builtin_parity(word&(k<4?(1<<k):(slot+1)));
    return p;
}
double read90(const Live *m,int word,double fallback){
    double score=0;int n=0;
    for(int j=0;j<SLOTS;j++){
        Skill a=m->bank.net.c[j].live;
        if(a.path==NONE)continue;
        Packet v=signals(word,endpoint(m->bank.link,j,a.path));
        double z=m->b[j]+m->w[j]*((neuron(&v,a.sign)&1)?1:-1);
        score+=1./(1.+exp(-z));n++;
    }
    return n?score/n:fallback;
}
int learn90(Live *m,int word,int bit){
    for(int j=0;j<SLOTS;j++){
        Packet p=signals(word,j);
        for(int k=0;k<5;k++)m->pack[j].x[k]|=p.x[k]<<m->pos;
    }
    m->water|=bit<<m->pos;
    if(++m->pos<16)return 0;
    const Bits *r=qhm_predict(&m->bank,m->pack);assert(r);
    Bits ys[SLOTS];Skill live[SLOTS],save[SLOTS][2];
    for(int j=0;j<SLOTS;j++){
        Cell *cell=&m->bank.net.c[j];live[j]=cell->live;
        save[j][0]=cell->old[0];save[j][1]=cell->old[1];
        int ready=live[j].path!=NONE;ys[j]=m->water;m->hits+=ready;
        double db=0,dw=0;
        for(int k=0;k<16;k++){
            double a=ready?2*((r[j]>>k)&1)-1:0;
            double e=((m->water>>k)&1)-1./(1.+exp(-m->b[j]-m->w[j]*a));
            db+=e;dw+=e*a;
        }
        m->b[j]+=.06*db;m->w[j]+=.06*dw;
    }
    assert(qhm_feedback(&m->bank,ys));
    for(int j=0;j<SLOTS;j++){
        Skill a=m->bank.net.c[j].live;
        if(a.path!=NONE&&!eq(live[j],a)&&(eq(a,save[j][0])||eq(a,save[j][1])))m->restored++;
    }
    m->pos=0;m->water=0;memset(m->pack,0,sizeof m->pack);
    m->updates++;return 1;
}
int stat90(Live *m,int i){return i==0?m->updates:i==1?m->hits:m->restored;}
