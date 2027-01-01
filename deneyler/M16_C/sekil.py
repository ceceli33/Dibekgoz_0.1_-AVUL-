"""Şekli kayıtlardan üretir. python -B sekil.py > sekil.svg"""
from sayim import paired

labels = [('m15','M15-C'), ('m14','M14-C'), ('g4','G4'),
          ('once16','Tek kurulum'), ('always16','Her tur'), ('transform','Transformer')]
def number(v, signed=False):
    return format(v,'+.2f' if signed else '.2f').replace('.',',').replace('-','−')
def label(x,y,t,size=18,col='#16324a',weight=400,where='start'):
    print(f'<text x="{x}" y="{y}" text-anchor="{where}" font-size="{size}" fill="{col}" font-weight="{weight}">{t}</text>')
def line(x,y,z,v,col,width):
    print(f'<line x1="{x}" y1="{y}" x2="{z}" y2="{v}" stroke="{col}" stroke-width="{width}" />')

def pos(x):
    return round(480 + 42*x, 2)
print('''<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="485" viewBox="0 0 1020 485" role="img" aria-labelledby="title desc">
<title id="title">M16-C, B ailesindeki doğruluk farkları</title>
<desc id="desc">Sıfırın sağında M16-C, solunda karşılaştırıcı daha yüksek doğruluğa sahip. Çizgiler eşli yüzde 95 aralıklarını gösterir.</desc>
<rect width="1020" height="485" rx="16" fill="#f6f8fc" />
<g font-family="DejaVu Sans,Arial,sans-serif">''')
label(28,42,'Doğrusal B ailesinde M16-C ne kadar ilerledi?',26,weight=700)
label(28,75,'M16-C eksi karşılaştırıcı  ·  Yüzde puan  ·  4.000 adım  ·  Temiz gözlemler',18)
for i in range(-6,11,2):
    x=pos(i)
    line(x,107,x,384,'#aab8ca' if i else '#203a51',1 if i else 2)
    label(x,409,str(i).replace('-','−'),16,where='middle')
for i,(n,title) in enumerate(labels):
    y=129+i*46
    m,l,h=paired(n,f='B')
    color='#00695f' if m>0 else '#ad4219'
    label(28,y+6,title,19,weight=600)
    line(pos(l),y,pos(h),y,color,4)
    for q in [l,h]:
        line(pos(q),y-7,pos(q),y+7,color,2)
    print(f'<circle cx="{pos(m)}" cy="{y}" r="7" fill="{color}" />')
    label(986,y+6,number(m,True),19,color,700,'end')
label(28,456,'Noktalar ortalama farkı, çizgiler 20.000 eşli örneklemeden elde edilen %95 aralığı gösterir.',17)
print('</g></svg>')
