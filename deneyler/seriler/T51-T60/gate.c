/* The actual QHM 100 five-input vote. One lane per trial here. */
#include "engine.h"
int majority(int mask){
    Packet p;
    for(int j=0;j<5;j++)p.x[j]=(mask>>j)&1;
    return neuron(&p,0)&1;
}
