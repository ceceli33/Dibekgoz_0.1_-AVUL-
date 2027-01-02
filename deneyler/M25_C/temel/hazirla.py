"""Özgün eğitim işlevleri ile önceki iki aşamayı yerel olarak üretir."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys
import EGIT as e

def train(seed):
    if e.root.name=='m22':
        state=e.init(seed)
        for t in range(1,101):
            state=e.train_one('V'+str(seed),state,t)[0]
        name,weights='V',state[0]
    elif e.root.name=='m24':
        state={a:e.init(seed) for a in 'CK'}
        for t in range(1,101):
            state=e.fit_seed(seed,state,t)[0]
        name,weights='C',dict(**e.body(seed),**state['C'][0])
    else:
        raise ValueError(e.root.name)
    if (e.root/(name+str(seed)+'.npz')).exists():raise FileExistsError(seed)
    e.np.savez(e.root/(name+str(seed)+'.npz'),**weights)
    return name+str(seed)

if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        for name in pool.map(train,e.seeds):
            print(e.root.name,name,'hazır',flush=True)
