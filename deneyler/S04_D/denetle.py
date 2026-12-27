"""Yayındaki toplu dosyalardan özet çıkarır, eğitim başlatmaz."""
from pathlib import Path
import json,hashlib

def check(value):
    if not value:raise ValueError("Kaynak veya sonuç uyuşmazlığı")

def read(name):
    return json.loads(Path(__file__).with_name(name+'.json').read_text('utf8'))

def sha(f):
    return hashlib.sha256(Path(__file__).with_name(f).read_bytes()).hexdigest()

def col(rows,name):
    return [r for r in rows if r['kol']==name]

def main():
    a,b,c,d,e=map(read,['sonuc','tekrar','yabanci','aktarim','ek_sonuc'])
    check(all(sha(k)==v for k,v in a['kaynak'].items()))
    check(sha('dogrula.py')==b['kaynak'] and b['esli'])
    check(len(a['olcum'])==96 and len(b['olcum'])==40 and len(c)==len(d)==8 and len(e)==24)
    for part in [a,b]:
        for name in dict.fromkeys(r['kol'] for r in part['olcum']):
            r=col(part['olcum'],name)
            check(len({v['tohum'] for v in r})==len(r)==8)
            check(all(0<=v['ana']['tam']*6<=v['ana']['ilk']<=3072 for v in r))
            print(name,sum(v['ana']['tam'] for v in r),'/ 4096')
        print()
    main_rows=col(a['olcum'],'mixed')
    check(sum(v['ana']['tam'] for v in main_rows)==2600)
    check(sum(v['ana']['tam']>409.6 for v in main_rows)==5)
    check(all(v['ana']['tam']==512 for v in col(a['olcum'],'linear')))
    check(all(v['ana']['tam']==512 and v['ana']['ters_tam']==0 for v in col(b['olcum'],'mixed')))
    check(all(v['ana']['tam']==0 and v['ana']['ters_tam']==512 for v in col(b['olcum'],'reverse')))
    check(len(set(a['baslangiclar'])&{v['tohum'] for v in b['olcum']})==0)
    for v in d:
        check(v['bag1']['es_hedefe_gecis']==[1024]*2 and v['bag2']['asil_hedef_korundu']==[1024]*2)
        check(all(v[k]['ilgisiz_korundu']==[512]*2 for k in ('bag1','bag2')))
    check(sum(v['tum_adlar_yeni'][1] for v in c)==3584 and all(v['degisen']==0 for v in c))
    check(sum(v['birlesen'][1]for v in c)==2075)
    check(all(v['esit_siklik']for v in c))
    extra=read('cesitlilik')
    check(all(sha(k)==v for k,v in extra['kod'].items()))
    check(len(extra['olcum'])==32 and extra['esli'])
    for n,exp in [('8',(2123,3623,166,1396,1376,1221,175,3043,3042)),
                  ('12',(1759,3602,71,1163,1208,1065,98,3256,3252))]:
        def numbers(arm,kind='serbest',key='normal'):
            rows=col(extra['olcum'],arm)
            check(len({r['tohum'] for r in rows})==8)
            vals=[r[n][kind][key] for r in rows]
            return [v[1] if isinstance(v,list) else v for v in vals]
        u=numbers('birebir')
        v=numbers('serbest')
        check(all(t>s for t,s in zip(v,u)))
        actual=(sum(u),sum(v),sum(numbers('rastgele')),
            *(sum(numbers('serbest','eksik',j)) for j in ('normal','kapsam_n','kapsam','eksik_yol')),
            sum(numbers('serbest',key='ayri_normal')),sum(numbers('ters',key='ayri_ters')))
        check(actual==exp and not sum(numbers('serbest',key='ayri_ters')) and
            not sum(numbers('ters',key='ayri_normal')))
        print(n,'nesne · tam gruplar',sum(u),'→',sum(v),' / 4096')
    print("S04-D • Kaynak sürümleri, toplamlar ve karşılaştırmalar tutarlı.")

if __name__=='__main__':main()
