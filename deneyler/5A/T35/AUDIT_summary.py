"""Root averages, not pooled pseudo-replicates. Import only frozen output files."""
from pathlib import Path
import numpy as np, json,hashlib
P=Path(__file__).resolve().parent
rows=[json.loads((P/f'AUDIT_root{8701+i}.json').read_text()) for i in range(8)]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert all(r['test_sha']==sha(P/'AUDIT_run.py') and r['engine_sha']==sha(P.parent/'t35.py') for r in rows)
arms=list(rows[0]['ABA'])
def series(section,arm,phase,var):
 return np.array([r[section][arm][phase][var] for r in rows])
def paired(section,den,phase,var):
 x=series(section,'T35',phase,var)-series(section,den,phase,var)
 return dict(mean=x.mean(),median=np.median(x),se=x.std(ddof=1)/np.sqrt(len(x)),positive=int((x>0).sum()),below_minus1pp=int((x<-.01).sum()),values=x.tolist())
res=dict(nroots=len(rows),engine_sha=rows[0]['engine_sha'],test_sha=rows[0]['test_sha'],means={},paired={},checks=[r['checks'] for r in rows],peak_rss_kib=max(r['maxrss_KiB_worker'] for r in rows))
for section in ('ABA','prior','nuisance'):
 res['means'][section]={};res['paired'][section]={}
 for arm in rows[0][section]:
  D=res['means'][section][arm]={};diff=res['paired'][section][arm]={}
  for phase in (('all','first','away','return','first128','last') if section=='ABA' else ('all',)):
   D[phase]={};diff[phase]={}
   for var in (('reward','brier','expected_gap','mean_p') if section!='prior' else ('reward','brier')):
    D[phase][var]=series(section,arm,phase,var).mean()
    diff[phase][var]=paired(section,arm,phase,var)
  D['cost']={}
  for var,val in rows[0][section][arm]['stats'].items():
   if isinstance(val,(int,float)):
    D['cost'][var]=series(section,arm,'stats',var).mean()
  D['bytes_json']=float(np.mean([r[section][arm]['bytes_json'] for r in rows]))
  D['births_total']=int(series(section,arm,'stats','births').sum())
for arm in arms:
 normal='ABA'
 print(arm,'ABA',*(f'{100*res["means"][normal][arm][k]["reward"]:.3f}' for k in ('first','away','return','first128','last')),'expected gap',*(f'{100*res["means"][normal][arm][k]["expected_gap"]:.3f}' for k in ('return','first128','last')),'prior',round(100*res['means']['prior'][arm]['all']['reward'],3),'nullbirth',res['means']['nuisance'][arm]['births_total'])
print('prior_t28_fresh',res['means']['prior']['T28_fresh']['all']['reward'])
matched=rows[0]['matched'];res['matched']=matched
L=[r['lifecycle'] for r in rows]
S=res['lifecycle']={}
for key in ('first_target','target_asleep_at_return','strict_success'):
 S[key]=sum(int(l['ABA'][key]) for l in L)
S.update(abb_wakes_after_hi=sum(l['ABB']['false_or_true_wake_after_hi'] for l in L),
         abb_wakes_target=sum(l['ABB']['wake_target_after_hi'] for l in L),
         strict_delay=[l['ABA']['delay'] for l in L],delays_if_recovered=[l['ABA']['delay'] for l in L if l['ABA']['delay'] is not None],
         sleep_restored=sum(l['checkpoint_exact'] is True for l in L),strict_restored=sum(l['restore_equivalence_witnessed'] for l in L),
         mutated_archive_score_equal=sum(l['same_asleep_action_probe'] is True for l in L),replay=sum(int(l['trace_and_state_exact']) for l in L),
         counterfactual_prefix=sum(int(r['checks']['counterfactual_prefix']) for r in rows))
for k in ('choice','update','choice_terms','update_terms','choice_exclusions','update_exclusions','ticks_any_asleep','ticks_target_asleep','archive_item_steps','probe_calls'):
 S[k]=sum(int(l[k]) for l in L)
S['gate_vs_T34']=bool(S['strict_success']>=4 and res['paired']['ABA']['T34']['return']['reward']['mean']>=-.01)
S['gate_vs_matched']=bool(S['strict_success']>=4 and res['paired']['ABA'][matched]['return']['reward']['mean']>=-.01)
S['root_rows']=[dict(root=r['root'],edges=r['ABA']['T35']['cuts'][1:3],birth=r['lifecycle']['ABA']['births'],sleep=r['lifecycle']['ABA']['sleeps'],wake=r['lifecycle']['ABA']['wakes'],delay=r['lifecycle']['ABA']['delay'],checkpoint=r['lifecycle']['restore_ticks']) for r in rows]
print('LIFECYCLE', {k:v for k,v in S.items() if k!='root_rows'})
for arm in set((matched,'T34','dense')):
 print('paired_return',arm,res['paired']['ABA'][arm]['return']['reward'])
(P/'AUDIT_summary.json').write_text(json.dumps(res,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
windows=[w for l in L for w in l['completed_windows'] if w['target'] and w['fully_in_B']]
if windows:
 diag={'n':len(windows),'est_below':sum(w['mean_harm']<.005 for w in windows),'bound_pass':sum(w['upper']<.005 for w in windows),'mass_pass':sum(w['mean_mass']<.15 and w['current_mass']<.20 for w in windows),'both':sum(w['upper']<.005 and w['mean_mass']<.15 and w['current_mass']<.20 for w in windows)}
 for k in ('mean_harm','upper','mean_mass','current_mass'):
  diag[k+'_median']=float(np.median([w[k] for w in windows]))
 res['diagnostic_windows']=diag;print('exploratory',diag)
res['action_disagreement']={arm:{phase:{stat:sum(r['ABA'][arm]['against_T35'][phase][stat] for r in rows) for stat in ('n','T35_better','tied','T35_worse')} for phase in ('first','away','return','first128')} for arm in arms if arm!='T35'}
print('actions',res['action_disagreement'][matched])
(P/'AUDIT_summary.json').write_text(json.dumps(res,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
