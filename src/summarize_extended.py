"""Summarize extended network-level results with t intervals (stdlib only)."""
import csv, math, statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def t95(df):
    # Two-sided 95% Student-t critical values, df 1..30; linear interpolation thereafter.
    vals=[0,12.706,4.303,3.182,2.776,2.571,2.447,2.365,2.306,2.262,2.228,2.201,2.179,2.160,2.145,2.131,2.120,2.110,2.101,2.093,2.086,2.080,2.074,2.069,2.064,2.060,2.056,2.052,2.048,2.045,2.042]
    return vals[df] if df<len(vals) else 1.96

def summarize(rows, group_keys, metrics):
    groups={}
    for r in rows: groups.setdefault(tuple(r[k] for k in group_keys),[]).append(r)
    out=[]
    for key,rs in sorted(groups.items()):
        entry=dict(zip(group_keys,key)); entry['n']=len(rs)
        for metric in metrics:
            vals=[float(r[metric]) for r in rs if r.get(metric,'') not in ('','nan','NaN')]
            if not vals: continue
            mean=statistics.mean(vals); sd=statistics.stdev(vals) if len(vals)>1 else 0
            half=t95(len(vals)-1)*sd/math.sqrt(len(vals)) if len(vals)>1 else 0
            entry[metric+'_mean']=mean; entry[metric+'_sd']=sd; entry[metric+'_min']=min(vals); entry[metric+'_max']=max(vals); entry[metric+'_ci95_low']=mean-half; entry[metric+'_ci95_high']=mean+half
        if 'inflation_reduction_mean' in entry:
            entry['networks_meeting_both_targets']=sum(float(r['inflation_reduction'])>=.30 and float(r['fpr'])<=.05 for r in rs)
        out.append(entry)
    return out

def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    d=ROOT/'data'
    tests=list(csv.DictReader((d/'extended_test_networks.csv').open()))
    orig=[r for r in tests if r['scenario'] in ('full','age_only','no_age','no_graph','rule_score') or r['scenario'].startswith('omit_')]
    mets=['precision','recall','f1','fpr','inflation_reduction','half_weight_inflation_reduction','quiet_recall','overt_recall','quiet_only_target_inflation','overt_only_target_inflation','honest_accounts_flagged','honest_ratings_removed','honest_mean_rank_movement','honest_accounts_under_3_ratings_after_filter','targets_below_3_ratings_after_filter']
    write(d/'extended_test_summary.csv',summarize(orig,['scenario','attack_share'],mets))
    rob=list(csv.DictReader((d/'extended_robustness_networks.csv').open()))
    write(d/'extended_robustness_summary.csv',summarize(rob,['attack_share','group_size'],mets))
    ctrl=list(csv.DictReader((d/'extended_no_attack_control.csv').open()))
    write(d/'extended_no_attack_summary.csv',summarize([{'condition':'all_honest', **r} for r in ctrl],['condition'],['fpr','fp','tn']))
    print('Wrote extended summaries')
if __name__=='__main__': main()
