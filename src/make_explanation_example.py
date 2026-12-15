"""Save one transparent illustrative false-positive example from a held-out robustness run."""
import csv
from pathlib import Path
import run_experiment as base
import extended_revision_experiments as ext
ROOT=Path(__file__).resolve().parents[1]
# Refit exactly the documented frozen full model on seeds 0-17.
xs=[]; ys=[]
for seed in ext.TRAIN:
    _,ages,clean=base.make_base(seed)
    for share in base.SHARES:
        events,attackers,_,_=base.attacked_events(seed,share,clean)
        feats=base.get_features(events,ages)
        xs.extend(feats); ys.extend(int(i in attackers) for i in range(base.N))
model=ext.fit_model(xs,ys)
threshold=float(next(csv.DictReader((ROOT/'data/extended_thresholds.csv').open()))['validation_threshold'])
seed=84; share=.05; group_size=5
quality,ages,clean0=base.make_base(seed)
clean,communities=ext.make_alt_clean(seed,clean0,quality)
attackers,_,_=base.attacker_groups(seed,share)
attacked,_=ext.apply_alt_attacks(seed,share,clean,attackers,group_size)
features=base.get_features(attacked,ages)
probs=ext.predict_model(features,model)
means,scales,weights,bias=model
examples=[]
for label,eligible in [('false_positive',communities-set(attackers)),('true_positive',set(attackers))]:
    candidates=[]
    for i in eligible:
        p=probs[i]
        if p>=threshold:
            z=[(v-m)/s for v,m,s in zip(features[i],means,scales)]
            contrib=[w*v for w,v in zip(weights,z)]
            candidates.append((p,i,z,contrib))
    if candidates: examples.append((label,max(candidates)))
if len(examples)<2: raise SystemExit('Could not find both a true and false positive in selected illustrative network')
fields=['seed','scenario','group_size','example_type','account_id','known_label','probability','threshold','intercept','feature','observed_value','standardized_value','logit_contribution']
out=[]
for label,(p,i,z,contrib) in examples:
    for feat,val,zv,c in zip(base.FEATURES,features[i],z,contrib):
        out.append(dict(seed=seed,scenario='alternate_less_bursty',group_size=group_size,example_type=label,account_id=i,known_label='attacker' if label=='true_positive' else 'honest_dense_community_member',probability=p,threshold=threshold,intercept=bias,feature=feat,observed_value=val,standardized_value=zv,logit_contribution=c))
with (ROOT/'data/illustrative_explanations.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(out)
for label,(p,i,z,contrib) in examples: print(label,'account',i,'probability',p,'threshold',threshold,'contributions',dict(zip(base.FEATURES,contrib)))
