"""Recalculate one paired reputation outcome from the archived CSV outputs."""
import csv
import gzip
import math
from pathlib import Path

import run_experiment as base

ROOT = Path(__file__).resolve().parents[1]
SEED = '24'
SHARE = '5%'
GROUP_SIZE = '10'


def rows(path):
    opener = gzip.open if path.suffix=='.gz' else open
    with opener(path, 'rt', newline='') as f:
        return list(csv.DictReader(f))


def event_rows():
    p = ROOT/'data'/'synthetic_events.csv.gz'
    with gzip.open(p, 'rt', newline='') as f:
        for r in csv.DictReader(f):
            if (r['scenario']=='original_pattern' and r['seed']==SEED and
                    r['group_size']==GROUP_SIZE and
                    ((r['state']=='clean' and r['attack_share']=='all') or
                     (r['state']=='attacked' and r['attack_share']==SHARE))):
                yield r


def mean_target_score(events, targets, flagged=None):
    sums={t:0.0 for t in targets}; counts={t:0 for t in targets}
    for rater,target,score,tbin in events:
        if target in sums and (flagged is None or rater not in flagged):
            sums[target]+=score; counts[target]+=1
    scores=[sums[t]/counts[t] if counts[t] else 0.0 for t in targets]
    return sum(scores)/len(scores), sum(count==0 for count in counts.values())


def main():
    accounts=rows(ROOT/'data'/'synthetic_accounts.csv.gz')
    accounts=[r for r in accounts if r['scenario']=='original_pattern' and r['seed']==SEED and r['attack_share']==SHARE and r['group_size']==GROUP_SIZE]
    targets={int(r['account_id']) for r in accounts if r['is_attack_target']=='1'}
    attackers={int(r['account_id']) for r in accounts if r['is_attacker']=='1'}
    ages=[0]*base.N
    for r in accounts: ages[int(r['account_id'])]=int(r['age_days'])
    clean=[]; attacked=[]
    for r in event_rows():
        e=(int(r['rater_id']),int(r['target_id']),int(r['rating']),int(r['time_bin']))
        if r['state']=='clean': clean.append(e)
        else: attacked.append(e)
    if not clean or not attacked or not targets: raise SystemExit('Archived network rows missing')

    coef_rows=rows(ROOT/'data'/'model_coefficients.csv')
    c={r['feature']:r for r in coef_rows if r['model']=='full'}
    feature_names=('reciprocity','local_density','burst','age','diversity')
    feat=base.get_features(attacked,ages)
    flagged=set()
    for uid,x in enumerate(feat):
        z=float(c['intercept']['standardized_coefficient'])
        for j,name in enumerate(feature_names):
            entry=c[name]
            z+=float(entry['standardized_coefficient'])*((x[j]-float(entry['training_mean']))/float(entry['training_scale']))
        p=base.sigmoid(z)
        if p>=float(next(r['validation_threshold'] for r in rows(ROOT/'data'/'extended_thresholds.csv') if r['model']=='full')):
            flagged.add(uid)

    a0,z_a0=mean_target_score(attacked,targets)
    c0,z_c0=mean_target_score(clean,targets)
    a1,z_a1=mean_target_score(attacked,targets,flagged)
    c1,z_c1=mean_target_score(clean,targets,flagged)
    raw=a0-c0; adjusted=a1-c1
    reduction=1-adjusted/raw if raw>0 else math.nan
    expected=next(r for r in rows(ROOT/'data'/'extended_test_networks.csv') if r['seed']==SEED and r['attack_share']==SHARE and r['scenario']=='full')
    print('seed',SEED,'share',SHARE,'n_targets',len(targets))
    print('attacked_target_mean_before',a0,'clean_target_mean_before',c0,'baseline_inflation',raw,'zero_score_targets_before_attack_clean',z_a0,z_c0)
    print('n_flagged_accounts',len(flagged),'n_flagged_attacker_accounts',len(flagged&attackers),'n_flagged_honest_accounts',len(flagged-attackers))
    print('attacked_target_mean_after',a1,'clean_target_mean_after',c1,'adjusted_inflation',adjusted,'zero_score_targets_after_attack_clean',z_a1,z_c1)
    print('recalculated_reduction',reduction)
    print('saved_reduction',expected['inflation_reduction'],'difference',reduction-float(expected['inflation_reduction']))
    print('saved_fpr',expected['fpr'],'recalculated_fpr',len(flagged-attackers)/(base.N-len(attackers)))
    if abs(reduction-float(expected['inflation_reduction']))>1e-10:
        raise SystemExit('Independent recalculation does not match archived network row')


if __name__=='__main__': main()
