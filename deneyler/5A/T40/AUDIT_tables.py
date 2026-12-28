"""Render Turkish tables from the complete eight-root aggregate with no simulation."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
D=json.loads((P/'AUDIT_summary.json').read_text())
assert D['n']==8
M=D['means'];A=D['paired'];C=D['costs'];G=D['events'];F=D['controls'];I=D['integrity']
L=['# T40 · Bağımsız denetim tabloları','']
names={'single':'Uzun tek','dual':'Uzun ikili','short_single':'Kısa tek','short_dual':'Kısa ikili'}
models=['T37','T38','T39']
ctrl=lambda m:'noSleep'+m[-2:]
fmt=lambda v,d=2:('—' if v is None else f'{v:.{d}f}'.replace('.',','))
pct=lambda v:fmt(v*100)
pp=lambda v:f'{100*v:+.3f}'.replace('.',',')
def table(title,cols,rows):
 L.extend(['## '+title,'','|'+cols+'|','|'+'|'.join(['---']+['---:']*cols.count('|'))+'|'])
 for row in rows:L.append('|'+'|'.join(str(v) for v in row)+'|')
 L.append('')
def section(note):L.extend([note,''])
section('Sekiz kök eşit ağırlıklı. Ödüller yüzde, farklar yüzde puan. Her model kendi uyutmasız sürümüyle eşlendi. Uzun tek ve ikili akışlar ön kayıt ölçütünü ayrı sınar. Kısa koşul yalnız tanı amaçlıdır. Kayıt devamı uzun akışta doğrulandı.')
rows=[]
for key,t in names.items():
 for m in models:
  e=G[key][m];delta=A[key][m][ctrl(m)]['return']['reward']
  gate=('Geçti' if D['gate'][key][m] else 'Kaldı') if key in I else '—'
  rows.append([t,m,e['R_quiet'],e['strict'],fmt(e['delay_median'],1),pct(M[key][m]['return']['reward']),pct(M[key][ctrl(m)]['return']['reward']),pp(delta['mean']),delta['win'],delta['loss'],gate])
table('R ilişkisi kaybolup geri geldiğinde','Koşul|Kol|Sessiz /8|Tam /8|Kalıcı gecikme|Dönüş %|Uyutmasız %|Fark|Üstün|Geride|Ölçüt',rows)
section('Sessiz, dönüş başladığında R arşivde ve geçici erişim de kapalı. Tam döngü ilk A içinde öğrenim, B içinde tüm yollardan çıkarma, sessiz başlangıç ve aynı kimlik, rota ve katsayıyla kalıcı dönüş gerektirir. Gecikme, yalnız tam döngülerdeki ortanca adım sayısıdır. Uyutmasız farklarda eşitlikler üstün ve geride sütunlarına yazılmaz.')
rows=[]
for key,t in names.items():
 for m in models:
  e=G[key][m];f=F[key][m]
  rows.append([t,m,e['first_R'],e['R_sleep_B'],e['R_wake_B'],e['B']['R_temp'],e['temporary_n'],fmt(e['temporary_median'],1),e['early']['R_temp'],e['early']['changed'],e['after']['R_temp'],e['after']['changed']])
table('Gerçek R dönüşünde erişim davranışı','Koşul|Kol|İlk R /8|B uyku /8|B kalıcı uyanış|B geçici adım|Geçici n|İlk erişim|İlk 128 erişim|İlk 128 değişen|Tüm erişim|Tüm değişen',rows)
section('İlk erişim, sessiz başlayıp geçici erişim yapan köklerdeki ortanca gecikmedir. Adım sayıları sekiz kökün toplamıdır. Değişen eylem, geçici erişimin o anki kopyada engellenmesiyle seçim farklılaştığında sayılır. Bu kopya ilerideki çevrimleri değiştirmez.')
rows=[]
for key in ('dual','short_dual'):
 for m in models:
  e=G[key][m];rows.append([names[key],m,e['both_first'],e['Q_all_B'],e['both_return'],e['R_restored_keep_Q'],e['false_births']])
table('İkinci gerçek ilişki Q','Koşul|Kol|İlk A birlikte /8|Q tüm B /8|Son A birlikte /8|Q korunup R tam döndü /8|Hatalı yeni grup',rows)
section('Q tüm B için B başlangıcında da etkin olmalıdır. Q yoksa bu sütun Q doğumundaki gecikmeden de etkilenir. İlk ve son A birlikteliği iki ilişkinin en az bir adım aynı anda etkin bulunmasını gerektirir.')
rows=[]
for key,t in names.items():
 for m in models:
  f=F[key][m];a=f['after'];b=f['early']
  rows.append([t,m,f['quiet_n'],a['exposed_roots'],b['R_temp'],b['changed'],a['R_temp'],a['short_evidence'],a['changed'],f['false_R_wakes']])
table('ABB kontrolünde R geri gelmediğinde','Koşul|Kol|Sessiz /8|Erişen /8|İlk 128 erişim|İlk 128 değişen|Tüm erişim|Yalnız erken kanıt|Değişen|Yanlış kalıcı',rows)
section('Aynı ABB bandı kısa ve uzun dönüş zamanlarından itibaren ayrı ölçülür. Pencereler örtüştüğü için toplama yapılmamalı. Hiç uyumayan bir kökte yanlış uyanış olmaması koruma başarısı göstermez. Yalnız erken kanıt, T38’in standart kanıt hazır olmadan kullandığı geçici yoldur.')
rows=[]
for key,t in names.items():
 for m in models:
  e=G[key][m];f=F[key][m];b=e['early'];a=e['after']
  rows.append([t,m,b['short_evidence'],b['short_changed'],a['short_evidence'],a['short_changed'],a['beneficial'],a['unfavourable'],fmt(a['gain']),fmt(f['after']['gain'])])
table('Geçici erişim kararları','Koşul|Kol|Erken kanıt 128|Değişen 128|Erken kanıt toplam|Değişen toplam|Faydalı tüm|Zararlı tüm|ABA toplam Δp|ABB toplam Δp',rows)
section('Δp aynı geçmişte geçici karar ile bu kararı kapatan kopyanın seçtikleri eylemlerin gerçek olasılık farkıdır. Yalnız değerlendirme sonrasında hesaplanır. Buradaki toplamın birimi yüzde puan değildir. İki uzun vadeli politikanın ödül farkıyla karıştırılmamalı.')
rows=[]
for key,t in names.items():
 for arm in models+[ctrl(x) for x in models]+['dense']:
  a=M[key][arm];h=a['return'];b=a['first128']
  rows.append([t,arm,pct(a['first']['reward']),pct(a['away']['reward']),pct(b['reward']),pct(a['last']['reward']),pct(h['reward']),pct(a['all']['reward']),fmt(h['brier'],5),pct(h['expected_gap'])])
table('Tüm kollar ve evreler','Koşul|Kol|İlk A %|B %|İlk 128 %|Kalan %|Dönüş %|Akış %|Dönüş Brier|Fırsat kaybı puan',rows)
section('Fırsat kaybı her adımda en yüksek gerçek olasılıktan seçilen eylemin olasılığı çıkarılarak elde edilir. Brier kaybı seçilen eylemin tahmin hatasının karesidir. İkisi için düşük değer iyidir. Kısa ara, sabit 4096 adımlık toplam nedeniyle daha uzun son dönem verir.')
rows=[]
for key,t in names.items():
 for m in models:
  a=A[key][m][ctrl(m)];b=A[key][m]['dense']['return']['reward']
  rows.append([t,m,pp(a['first128']['reward']['mean']),pp(a['last']['reward']['mean']),pp(a['return']['reward']['mean']),pct(a['return']['reward']['se']),pp(a['return']['reward']['median']),a['return']['reward']['below_minus1pp'],pp(b['mean'])])
table('Kök eşli farklar','Koşul|Kol|İlk 128|Kalan|Dönüş|Dönüş standart hata|Dönüş ortanca|−1 puandan kötü /8|Dönüş yoğun farkı',rows)
section('Son sütun yoğun modele göre, diğer farklar aynı modelin uyutmasız eşine göredir. Standart hata sekiz kök farkının örnek standart sapmasının √8’e bölümüdür. Tekrarlı pencereler ve kollar bağımsız sınamalar sayılmaz.')
rows=[]
for key in I:
 for m in models+[ctrl(x) for x in models]+['dense','T28_fresh']:
  a=M['prior_'+key][m]['all'];b=M['prior_'+key]['T28_fresh']['all']
  rows.append([names[key],m,pct(a['reward']),pp(a['reward']-b['reward']),fmt(a['brier'],5)])
table('Önceki beceriye aktarım','Geçmiş|Kol|Ödül %|Taze T28 farkı|Brier',rows)
section('Her uzun ABA sonundan ayrı 1024 adımlık akış başlar. Taze çevrim içi T28 aynı bant üzerinde bir kez çalışır. Aynı referans her iki geçmişte gösterildiğinden iki kat sayılmaz.')
rows=[]
for key in I:
 for m in models+[ctrl(x) for x in models]+['dense']:
  a=C[key][m];rows.append([names[key],m,fmt(a['cpu'],3),fmt(a['cpu_without_decision_probe'],3),fmt(a.get('observer_cpu_upper',0.),4),fmt(a['state_bytes'],0),fmt(a.get('raw_action_apps'),0),fmt(a.get('raw_selected_apps'),0),fmt(a.get('ablation_apps'),0),fmt(a.get('wake_probe_calls'),0)])
table('4096 adım başına ortalama maliyet','Koşul|Kol|CPU sn|Karar kopyası hariç sn|İzleme sn|JSON B|Ham seçim|Ham güncelleme|Çıkarma|Arşiv yoklama',rows)
section('Süreler süreç CPU ölçümüdür. Karar kopyası hariç süreye küçük gözlemci ve arşiv yoklama maliyetleri dahildir. İzleme, gözlemcinin ayrıca zaman tuttuğu bölüm olup sürelerden tekrar çıkarılmaz. Ham terimler yeni grup ve adayları ölçer. Yoğun kol için eşdeğer sayaç yok. JSON, izler dahil tüm durumu içerir.')
rows=[]
for key in I:
 for m in models:
  x=I[key][m];rows.append([names[key],m,x['full_replay_exact'],x['mutation_trial'],x['checkpoint_n'],G[key][m]['strict_cp'],x['slots_archived'],x['slots_quiet'],x['temp_wake_steps'],x['ablation_apps']])
table('Uzun akış denetim toplamları','Koşul|Kol|Tam tekrar|Arşiv mutasyonu|Yükleme|Tam döngüde yükleme|Arşiv adımı|Sessiz adım|Geçici adım|Çıkarma',rows)
section('Sayaçlar sekiz kök toplamı. Arşivde birden çok grup bulunursa her grup ayrı sayılır. Yükleme sayısı en az bir kez uykuda kaydı yeniden yüklenip aynı son duruma ulaşan akışları gösterir. Sessiz bir arşiv katsayısı kopyada değiştirilerek seçim hesabına sızma ayrıca sınandı.')
(P/'AUDIT_TABLOLAR.md').write_text('\n'.join(L)+'\n')
