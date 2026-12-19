import sys,csv,gzip,itertools,collections,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import run_experiment as b
def read(name):
 with open(root/'data'/name) as f:return list(csv.DictReader(f))
coef={r['feature']:r for r in read('model_coefficients.csv') if r['model']=='full'}
thr=float(next(r['validation_threshold'] for r in read('extended_thresholds.csv') if r['model']=='full'))
accounts={}
with gzip.open(root/'data/synthetic_accounts.csv.gz','rt') as f:
 for k,g in itertools.groupby(csv.DictReader(f),lambda r:(r['scenario'],r['seed'],r['attack_share'],r['group_size'])):
  rows=list(g); accounts[k]=([int(r['age_days']) for r in rows],{int(r['account_id']) for r in rows if r['is_attack_target']=='1'})
out=[]; clean=None
with gzip.open(root/'data/synthetic_events.csv.gz','rt') as f:
 for k,g in itertools.groupby(csv.DictReader(f),lambda r:(r['scenario'],r['seed'],r['attack_share'],r['group_size'],r['state'])):
  sc,seed,share,gs,state=k
  ev=[(int(r['rater_id']),int(r['target_id']),int(r['rating']),int(r['time_bin'])) for r in g]
  if state=='clean':clean=ev;continue
  ages,targets=accounts[k[:4]]
  feats=b.get_features(ev,ages); flags=set()
  for uid,x in enumerate(feats):
   v=float(coef['intercept']['standardized_coefficient'])
   for j,name in enumerate(b.FEATURES):
    c=coef[name];v+=float(c['standardized_coefficient'])*(x[j]-float(c['training_mean']))/float(c['training_scale'])
   if b.sigmoid(v)>=thr:flags.add(uid)
  def zeros(events,filtered):
   seen={t for r,t,_,_ in events if r not in filtered and t in targets}
   return len(targets-seen)
  def scores(events,filtered):
   d={t:[] for t in targets}
   for r,t,v,_ in events:
    if r not in filtered and t in d:d[t].append(v)
   return d
  aa,cc=scores(ev,flags),scores(clean,flags)
  missing={t for t in targets if not aa[t] or not cc[t]}
  if missing:
   def calc(ts):
    def mean(d):return sum(sum(d[t])/len(d[t]) if d[t] else 0 for t in ts)/len(ts)
    ab,cb=scores(ev,set()),scores(clean,set())
    raw=mean(ab)-mean(cb); adj=mean(aa)-mean(cc)
    return (raw,adj,1-adj/raw)
   print('AFFECTED',k,'missing',missing,'zero_rule',calc(targets),'exclude_paired',calc(targets-missing),flush=True)
  out.append(dict(scenario=sc,seed=seed,share=share,group_size=gs,targets=len(targets),attacked_before=zeros(ev,set()),clean_before=zeros(clean,set()),attacked_after=zeros(ev,flags),clean_after=zeros(clean,flags)))
with open(root/'data/zero_score_audit.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
for k,g in itertools.groupby(sorted(out,key=lambda x:(x['scenario'],x['group_size'])),lambda x:(x['scenario'],x['group_size'])):
 rows=list(g);print(k,len(rows),{v:sum(r[v] for r in rows) for v in ['targets','attacked_before','clean_before','attacked_after','clean_after']})
