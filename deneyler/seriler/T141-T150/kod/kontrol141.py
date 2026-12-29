from pathlib import Path
from collections import Counter
import json,sys,subprocess
P=Path(__file__).resolve().parent
ONCEKI=P.parents[1]/'T131-T140'
sys.path.insert(0,str(ONCEKI/'kod'))
from akis import egit,akim,tek,sunum,ac,S
def calis():
    if not __debug__:raise ValueError('denetimler kapalı')
    subprocess.run([sys.executable,'-B','dogrula.py'],cwd=ONCEKI,check=True)
    saved=json.loads((ONCEKI/'sonuclar/T140.json').read_bytes())
    toplam=Counter()
    for seed in range(14000,14016):
        a,gt,ok=egit(seed,8)
        g=sunum(a.h)
        data=[[ac(g[x][i])[1] for x in S] for i in range(5)]
        ev=akim(seed,'ortak',[gt[x] for x in S])
        z,_,_,_=tek(seed,'ortak','ana',a.h,data,ev)
        toplam.update(z)
    assert dict(toplam)==saved['toplam']['ortak']['ana']
    assert toplam['benzersiz_kayip']==69 and toplam['son_saglam']==80
    return dict(stage=141,ana='T90',onceki='T140',tekrar=toplam,baslangic=16)
if __name__=='__main__':
    result=calis()
    (P/'sonuc/t141.json').write_text(json.dumps(result,indent=1)+'\n')
    print(result)
