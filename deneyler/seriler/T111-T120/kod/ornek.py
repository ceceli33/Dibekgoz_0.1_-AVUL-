"""Aygıt ve ağ açmadan, yerelde üretilmiş T119 örneğinde tek karar."""
import argparse
from pathlib import Path
from kanal import Toplayici
from duyu import SES,GOR,KAM,WEB,MET,metin,piksel,png,paket,ac
from hat import Hat

HOME=Path(__file__).resolve().parent
SOZ='sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split()

def parcala(b,mod,w=None,h=None):
    l=Toplayici()
    l.basla(mod,1,1,**({'n':len(b)} if mod in ('WAV','PCM') else {'w':w,'h':h}))
    for j in range(0,len(b),113):
        q=l.ekle(mod,1,1,j,b[j:j+113])
        if j+113<len(b) and q is not None:raise RuntimeError('erken sonuç')
    l.bitir()
    return q

def oku(p):
    with Path(p).open('rb') as f:b=f.read(1048577)
    if len(b)>1048576:raise ValueError('1 MiB girdi sınırı')
    return b

def ana():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baglam',choices=['sabah','akşam'],default='sabah')
    g=p.add_mutually_exclusive_group()
    for k in ['metin','wav','web','resim','ham']:g.add_argument('--'+k)
    p.add_argument('--bicim',choices=['GRAY','RGB','YUYV','PCM'],default='RGB')
    p.add_argument('--en',type=int)
    p.add_argument('--boy',type=int)
    args=p.parse_args()
    h=Hat.restore((HOME/'ilk.bgt').read_bytes())
    if args.wav:q=parcala(oku(args.wav),'WAV')
    elif args.ham:q=parcala(oku(args.ham),args.bicim,args.en,args.boy)
    elif args.web or args.resim:
        q=paket(WEB if args.web else GOR,piksel(png(oku(args.web or args.resim))),1,1)
    else:q=paket(MET,metin(args.metin if args.metin is not None else 'üç'),1,1)
    y=h.oku(q)
    t={metin(k):k for k in SOZ}
    print('Kayıt',len(q),'bayt   İz',len(ac(q)[1]),'bayt')
    print('Anı',t.get(y,'çekimser'),'  Bağlam',args.baglam)
    z=h.karar(q,metin(args.baglam))
    print('İlk eylem',z if z is not None else 'çekimser')

if __name__=='__main__':ana()
