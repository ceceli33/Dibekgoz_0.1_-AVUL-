"""AVUL arama, GitHub dizini üretimi ve tutarlılık denetimi. Yalnız standart Python."""
from pathlib import Path
import argparse, json, re, unicodedata
from collections import defaultdict
D = Path(__file__).resolve().parent
ROOT = D.parent
TOPICS = {
    'hafıza': 'Hafıza, uyku ve geri çağırma',
    'ağ': 'Sinir ağları ve yeni bağlantılar',
    'işlem': 'İşlem yükü ve CPU süresi',
    'duyu': 'Görüntü, ses ve hareket',
    'ihtiyaç': 'İhtiyaç, merak ve keşif',
    'güven': 'Güven ve yanıltıcı işaretler',
    'bağlam': 'Bağlam, eski beceri ve yeni kural',
    'denetim': 'Denetim ve tekrar'
}
DECISIONS = {
    'kabul': 'Kabul edilen sürümler',
    'ret': '5A’da önceki sürümün korunduğu turlar',
    'olumsuz': 'Hedefini karşılayamayan deneyler',
    'sınırlı': 'Sınırlı sonuçlar',
    'bulgu': 'Ölçülen bulgular',
    'aday': 'Seçilen adaylar',
    'denetim': 'Denetimler',
    'hazırlık': 'Hazırlık aşamaları'
}
def fold(s):
    s = unicodedata.normalize('NFKD', s.casefold().replace('ı','i'))
    return ''.join(ch for ch in s if not unicodedata.combining(ch))

def bounds(i, size):
    first = 1 + (i-1)//size*size
    return f'{first:04d}-{first+size-1:04d}'

def tid(n):
    return f'T{n:02d}'

def url(n):
    return f'{bounds(n,100)}/{bounds(n,10)}.md#{tid(n).lower()}'

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def read():
    items = []
    blocks = {}
    for f in sorted((D/'veri').glob('*.json')):
        b = json.loads(f.read_text(encoding='utf-8'))
        rr = b['records']
        require(rr and len(rr)<=100 and len(b['sections'])==(len(rr)+9)//10, f.name)
        blocks[f.stem]=b
        for x in rr:
            n=x['n']
            require(n==len(items)+1 and f.stem==bounds(n,100),f'{f.name} sıra hatası {n}')
            require(x['status'] in DECISIONS and x['topics'] and set(x['topics'])<=TOPICS.keys(),tid(n))
            require(len(x['topics'])==len(set(x['topics'])),tid(n)+' tekrarlı konu')
            for k in ('question','title','result'):
                require(x[k].strip() and '|' not in x[k] and '\n' not in x[k],tid(n)+k)
            for k in ('data','code','detail','plan'):
                link=x[k].split('#')[0]
                p=(ROOT/link).resolve()
                require(p.is_relative_to(ROOT) and p.is_file(),tid(n)+' eksik yol '+link)
            if n<=40:
                old=(ROOT/'deneyler/5A/TURLAR.md').read_text(encoding='utf-8')
                require(f'### {tid(n)}\n\n**{x["status"].capitalize()}' in old,tid(n))
            else:
                data=json.loads((ROOT/x['data']).read_bytes())
                require(data['stage']==(n-40 if n<=50 else n),'Aşama uyuşmuyor '+tid(n))
            if 41<=n<=50:
                require(x.get('alias')==f'S{n-40:02d}',tid(n))
            items.append(x)
    require(bool(items),'Eksik veri')
    return items,blocks

def range_name(a,b):
    return tid(a)+'–'+tid(b) if a!=b else tid(a)

def make(items,blocks):
    pages={}
    def save(name,lines):
        pages[name]='\n'.join(lines).strip()+'\n'
    def ref(x,prefix=''):
        return f'[{tid(x["n"])}]({prefix}{url(x["n"])})'
    start=['# AVUL deney arşivi','',
           '[Ana sayfa](../README.md) · [Konular](konular.md) · [Kararlar](kararlar.md) · [Arama ve yeni kayıt](KILAVUZ.md)','',
           f'**{len(items)} kayıt** · Son kayıt {ref(items[-1])} · Son kabul {ref(next(x for x in items[::-1] if x["status"]=="kabul"))} · [T00 kurulum](../deneyler/5A/TURLAR.md#t00)','',
           'Numarayı biliyorsanız önce yüzlük bölümü, ardından onlu aralığı açın. Her kayıt, deney sorusuna, ölçüme ve koduna götürür. T41–T50 özgün S01–S10 pilotunun arama karşılıklarıdır.','']
    for block,b in blocks.items():
        records=b['records'];a=records[0]['n'];z=records[-1]['n']
        start += [f'## {range_name(a,z)} · {b["title"]}','','| Aralık | Araştırma konusu |','|---|---|']
        for idx,label in enumerate(b['sections']):
            rows=records[idx*10:idx*10+10]
            lo=rows[0]['n'];hi=rows[-1]['n']
            path=block+'/'+bounds(lo,10)+'.md'
            start.append(f'| [{range_name(lo,hi)}]({path}) | {label} |')
            lines=[f'# {range_name(lo,hi)} · {label}','','[Ana sayfa](../../README.md) · [Tüm deneyler](../README.md) · [Konular](../konular.md) · [Kararlar](../kararlar.md)','']
            if lo==41:
                lines+=['> S01–S10, T40 ile T51 arasında yürütülen pilotun özgün adlarıdır. T41–T50 dizin karşılığıdır. S10 sonunda yeni bir sürüm kabul edilmedi.','']
            lines+=['| Kayıt | Ne araştırıldı? | Sonuç türü |','|---|---|---|']
            for x in rows:
                nr=tid(x['n']);alias=(' / '+x['alias']) if 'alias' in x else ''
                lines.append(f'| [{nr}](#{nr.lower()}){alias} | {x["title"]} | {x["status"]} |')
            for x in rows:
                n=x['n']
                links=' · '.join(f'[{title}](../../{x[k]})' for k,title in [('detail','Ayrıntı'),('data','Ölçüm'),('plan','Plan'),('code','Kod')])
                topics=' · '.join(f'[{t}](../konular.md#{fold(t)})' for t in x['topics'])
                alias=' · '+x['alias'] if 'alias' in x else ''
                lines+=['','## '+tid(n),'',f'**{x["title"]}**{alias} · [{x["status"]}](../kararlar.md#{fold(x["status"])})','',x['question'],'',x['result'],'',links,'',topics]
            footer=[]
            if lo>1:footer+=['[Önceki aralık](../'+url(lo-1).split('#')[0]+')']
            footer+=['[Dizine dön](../README.md)']
            if hi<len(items):footer+=['[Sonraki aralık](../'+url(hi+1).split('#')[0]+')']
            lines+=['','---','',' · '.join(footer)]
            save(path,lines)
        start+=['']
    save('README.md',start)
    for is_topic,sections,name,title in [(True,TOPICS,'konular.md','Araştırma konuları'),(False,DECISIONS,'kararlar.md','Kararlar ve bulgular')]:
        res=[f'# {title}','','[Ana sayfa](../README.md) · [Numara dizini](README.md) · [Konular](konular.md) · [Kararlar](kararlar.md)','']
        if not is_topic:
            res+=['“Kabul” bir sürüm kararını gösterir. Olumlu bir bulgu tek başına sürüm kabulü sağlamaz. “Ret” ilk 40 turun özgün sınıflandırmasıdır. Sonraki kayıtlardaki “olumsuz” etiketi bir araştırma hedefinin kaçtığını belirtir.','']
        for key,desc in sections.items():
            res.append(f'- [{desc}](#{fold(key)})')
        for key,desc in sections.items():
            res+=['',f'<a name="{fold(key)}"></a>','',f'## {desc}','']
            groups=defaultdict(list)
            for x in items:
                if key in (x['topics'] if is_topic else [x['status']]):
                    groups[(x['n']-1)//10].append(x)
            for k,rr in sorted(groups.items(),reverse=True):
                label=blocks[bounds(rr[0]['n'],100)]['sections'][k%10]
                res+=['- **'+label+'** · '+' · '.join(ref(x) for x in rr)]
            if not groups:res+=['Henüz kayıt yok.']
        save(name,res)
    return pages

def match(x,query):
    q=fold(query)
    m=re.fullmatch(r'([ts]?)0*(\d+)',q)
    if m:
        return (x.get('alias')==f'S{int(m[2]):02}' if m[1]=='s' else x['n']==int(m[2]))
    text=fold(' '.join([x['title'],x['result'],x['question'],x['status'],*x['topics'],*x.get('keywords',[])]))
    return q in text

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('sorgu',nargs='*')
    ap.add_argument('--aralik',nargs=2,type=int,metavar=('ILK','SON'))
    ap.add_argument('--konu')
    ap.add_argument('--durum')
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--yaz',action='store_true')
    group.add_argument('--kontrol',action='store_true')
    a=ap.parse_args()
    items,blocks=read()
    if a.yaz or a.kontrol:
        pages=make(items,blocks)
        for name,body in pages.items():
            dest=D/name
            if a.yaz:
                dest.parent.mkdir(exist_ok=True)
                dest.write_text(body,encoding='utf-8')
            else:
                require(dest.read_text(encoding='utf-8')==body,'Dizin eski '+name)
        print(len(items),'kayıt ve',len(pages),'dizin sayfası doğrulandı.')
        return
    for x in items:
        if a.aralik and not a.aralik[0]<=x['n']<=a.aralik[1]:continue
        if a.konu and fold(a.konu) not in map(fold,x['topics']):continue
        if a.durum and fold(a.durum)!=fold(x['status']):continue
        if not all(match(x,q) for q in a.sorgu):continue
        print(tid(x['n']),x.get('alias',''),x['title'],'·',x['status'],'·','arsiv/'+url(x['n']))
        if a.sorgu:print(' ',x['result'])
if __name__=='__main__':main()
