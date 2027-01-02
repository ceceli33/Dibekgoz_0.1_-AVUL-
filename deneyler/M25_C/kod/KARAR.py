"""Kilit + bağımsız iki sayım. Birbirine uymayan veya eksik kayıt geçemez."""
from PUAN import *
from EGIT import check,seeds,digest
from runpy import run_path
import subprocess
def independent(out):
    a=run_path(str(root/'uzman/22.py'))['say']
    b=run_path(str(root/'uzman/23.py'))['say']
    result={}
    with np.load(out/'dunyalar.npz',allow_pickle=False) as world:
        for s in map(str,seeds):
            path=out/f'ham{s}.npz'
            with np.load(path,allow_pickle=False) as raw:result[s]=dict(a(path),**b(world,raw))
    return result
def karar(out):
    for f in ['KILIT.sha256','BASLANGIC.sha256','DONDU.sha256','SORU.sha256']:check(f)
    assert (root/'motor/agirlik.npz').read_bytes()==(root/'egitim/C111.npz').read_bytes()
    subprocess.run([sys.executable,'-B',str(root/'bellek.py')],check=True)
    chain=run_path(str(root/'uzman/12.py'))['denetle']()
    assert chain['ok']
    tab=evaluate(out)
    assert tab==json.loads((out/'olcum.json').read_text())
    other=independent(out)
    for s,d in tab.items():
        counts={k:round(d[k]*n/100) for k,n in [('d_gerekli',2048),('d_gereksiz',2048),('d_tam',512),('d_son',4096),('e_tam',512)]}
        counts.update(n_gerekli=round(d['n']['gerekli']*2.56),n_gereksiz=round(d['n']['gereksiz']*2.56),n_son=round(d['n']['son']*5.12),U=round(d['u_tam']*5.12))
        for k in ['G2','G4']:
            counts[k]=round(d[k]['birlikte']*5.12);counts[k+'_ikinci']=round(d[k]['ikinci']*5.12)
        for k in ['T','T3']:counts[k]=round(d[k]['cift']*5.12)
        assert counts==other[s],(counts,other[s])
        assert counts==dict(rd('uzman/22.json')[s],**rd('uzman/23.json')[s])
    status=np.array([v['kosul'] for v in tab.values()]).all(0)
    return dict(karar='KABUL' if status.all() else 'VETO',gecen=int(status.sum()),veto=(np.flatnonzero(~status)+1).tolist(),sayimlar=other)
if __name__=='__main__':
    r=karar(root/'sonuc')
    (root/'KARAR.json').write_text(json.dumps(r,indent=2))
    print(r)
