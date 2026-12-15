"""Frozen-model follow-up analyses requested in the Stage 4 review.

Uses the original training and validation seeds, then independent test seeds.
Only Python's standard library is needed. The original Stage 4 outputs remain
unchanged; new outputs use the `extended_` prefix.
"""
import csv
import math
import random
import statistics
from pathlib import Path
import run_experiment as base

ROOT = Path(__file__).resolve().parents[1]
TRAIN = range(18)
VALIDATION = range(18, 24)
TEST = range(24, 54)          # 30 independent test networks per condition
NO_ATTACK = range(54, 84)     # 30 independent all-honest controls
ROBUST = range(84, 114)       # 30 new seeds for held-out alternate patterns


def fit_model(rows, labels):
    n_features = len(rows[0])
    means = [sum(r[j] for r in rows) / len(rows) for j in range(n_features)]
    scales = [math.sqrt(sum((r[j]-means[j])**2 for r in rows)/len(rows)) or 1.0 for j in range(n_features)]
    xrows = [[(r[j]-means[j])/scales[j] for j in range(n_features)] for r in rows]
    pos, neg = sum(labels), len(labels)-sum(labels)
    pw, nw = len(labels)/(2*pos), len(labels)/(2*neg)
    weights, bias = [0.0]*n_features, 0.0
    for epoch in range(100):
        grad, gb = [0.0]*n_features, 0.0
        for x,y in zip(xrows,labels):
            p=base.sigmoid(bias+sum(w*v for w,v in zip(weights,x)))
            err=(p-y)*(pw if y else nw); gb+=err
            for j,v in enumerate(x): grad[j]+=err*v
        step=0.16/(1+0.012*epoch); f=1/len(rows)
        bias-=step*gb*f
        for j in range(n_features): weights[j]-=step*(grad[j]*f+0.001*weights[j])
    return means,scales,weights,bias


def predict_model(rows, model):
    means,scales,weights,bias=model
    return [base.sigmoid(bias+sum(w*((x[j]-means[j])/scales[j]) for j,w in enumerate(weights))) for x in rows]


def threshold_for(probs, labels):
    best=None
    for t in sorted(set(probs),reverse=True):
        m=base.confusion(labels,[int(p>=t) for p in probs])
        if m['fpr']<=.05:
            key=(m['f1'],m['recall'],t)
            if best is None or key>best: best=key
    return best[2] if best else 1.0


def weighted_mean(values):
    return sum(values)/len(values) if values else 0.0


def all_scores(events, omit=()):
    sums=[0.0]*base.N; counts=[0]*base.N
    for r,t,rating,_ in events:
        if r not in omit:
            sums[t]+=rating; counts[t]+=1
    return [sums[i]/counts[i] if counts[i] else 0.0 for i in range(base.N)],counts


def substitute_raters(clean, attacked, raters):
    """Use attacked events only for selected raters; retain all other clean events."""
    by_rater=[[] for _ in range(base.N)]
    for event in attacked:
        if event[0] in raters: by_rater[event[0]].append(event)
    return [event for event in clean if event[0] not in raters] + [e for events in by_rater for e in events]


def rank_changes(events, flagged, honest):
    before,_=all_scores(events)
    after,counts=all_scores(events,flagged)
    def ranks(scores):
        order=sorted(range(len(scores)),key=lambda i:(scores[i],i))
        out=[0]*len(scores)
        for rank,node in enumerate(order,1): out[node]=rank
        return out
    rb,ra=ranks(before),ranks(after)
    moved=[abs(rb[i]-ra[i]) for i in honest]
    return weighted_mean(moved),sum(counts[i]<3 for i in honest)


def make_alt_clean(seed, base_events, quality):
    """Clean alternate-condition control with deterministic honest communities."""
    rng=random.Random(310_000+seed)
    events_by_user=[[] for _ in range(base.N)]
    for e in base_events: events_by_user[e[0]].append(e)
    nodes=list(range(base.N)); rng.shuffle(nodes)
    honest_groups=[nodes[i:i+10] for i in range(0,200,10)]
    for g in honest_groups:
        timebin=rng.randrange(100)
        for ix,node in enumerate(g):
            repl=[]
            for j in range(base.EVENTS_PER_USER):
                if j<3:
                    target=g[(ix+j+1)%len(g)]; tb=timebin
                else:
                    target=rng.randrange(base.N-1); target+=int(target>=node); tb=rng.randrange(100)
                rating=int(round(min(5,max(1,rng.gauss(quality[target],.75)))))
                repl.append((node,target,rating,tb))
            events_by_user[node]=repl
    return [e for per_user in events_by_user for e in per_user], set(node for g in honest_groups for node in g)


def apply_alt_attacks(seed, share, clean_events, attackers, group_size):
    """Apply dispersed, moderately positive attacks while preserving event budget."""
    rng=random.Random(410_000+seed*31+int(share*1000)+group_size)
    shuffled=list(attackers); rng.shuffle(shuffled)
    groups=[shuffled[i:i+group_size] for i in range(0,len(shuffled),group_size)]
    events_by_user=[[] for _ in range(base.N)]
    for e in clean_events: events_by_user[e[0]].append(e)
    for group in groups:
        if len(group)<2: continue
        target=group[0]
        for node in group:
            repl=[]
            for j in range(base.EVENTS_PER_USER):
                if node!=target and j<2: recipient=target
                else:
                    recipient=rng.randrange(base.N-1); recipient+=int(recipient>=node)
                rating=int(round(min(5,max(1,rng.gauss(4.25,.65)))))
                repl.append((node,recipient,rating,rng.randrange(100)))
            events_by_user[node]=repl
    events=[e for per_user in events_by_user for e in per_user]
    return events,groups


def target_reputation_weighted(events,targets,flagged,flag_weight):
    buckets={t:[] for t in targets}
    for r,t,score,_ in events:
        if t in buckets: buckets[t].append((score,flag_weight if r in flagged else 1.0))
    scores=[]
    for vals in buckets.values():
        den=sum(w for _,w in vals)
        scores.append(sum(score*w for score,w in vals)/den if den else 0.0)
    return weighted_mean(scores) if scores else 0.0

def metric_row(seed, share, scenario, group_size, labels, probs, threshold, events, clean, targets, attackers, quiet_users=None):
    preds=[int(p>=threshold) for p in probs]
    stats=base.confusion(labels,preds)
    flagged={i for i,p in enumerate(preds) if p}
    honest=set(range(base.N))-attackers
    baseline_attack=base.target_reputation(events,targets)
    baseline_clean=base.target_reputation(clean,targets)
    adjusted_attack=base.target_reputation(events,targets,flagged)
    adjusted_clean=base.target_reputation(clean,targets,flagged)
    raw=baseline_attack-baseline_clean; adj=adjusted_attack-adjusted_clean
    reduction=1-adj/raw if raw>0 else float('nan')
    before_scores, before_n=all_scores(events)
    _,after_n=all_scores(events,flagged)
    rank_move, honest_under3=rank_changes(events,flagged & honest,honest)
    quiet=set(quiet_users or ()) & attackers; overt=attackers-quiet
    quiet_recall=sum(preds[i] for i in quiet)/len(quiet) if quiet else ''
    overt_recall=sum(preds[i] for i in overt)/len(overt) if overt else ''
    oracle_attack=base.target_reputation(events,targets,attackers)
    oracle_clean=base.target_reputation(clean,targets,attackers)
    oracle_raw=base.target_reputation(events,targets)-base.target_reputation(clean,targets)
    oracle_adj=oracle_attack-oracle_clean
    oracle_reduction=1-oracle_adj/oracle_raw if oracle_raw>0 else float('nan')
    down_attack=target_reputation_weighted(events,targets,flagged,.5)
    down_clean=target_reputation_weighted(clean,targets,flagged,.5)
    down_adj=down_attack-down_clean
    down_reduction=1-down_adj/raw if raw>0 else float('nan')
    quiet_inflation=''; overt_inflation=''
    if quiet_users is not None:
        quiet_inflation=base.target_reputation(substitute_raters(clean,events,quiet),targets)-baseline_clean
        overt_inflation=base.target_reputation(substitute_raters(clean,events,overt),targets)-baseline_clean
    return {'seed':seed,'attack_share':f'{share:.0%}','scenario':scenario,'group_size':group_size,
      **stats,'threshold':threshold,'quiet_recall':quiet_recall,'overt_recall':overt_recall,
      'quiet_only_target_inflation':quiet_inflation,'overt_only_target_inflation':overt_inflation,
      'oracle_inflation_reduction':oracle_reduction,'half_weight_inflation_reduction':down_reduction,'baseline_inflation':raw,'adjusted_inflation':adj,'inflation_reduction':reduction,
      'honest_accounts_flagged':len(flagged&honest),'honest_ratings_removed':base.EVENTS_PER_USER*len(flagged&honest),
      'honest_mean_rank_movement':rank_move,'honest_accounts_under_3_ratings_after_filter':sum(after_n[i]<3 for i in honest),
      'targets_below_3_ratings_after_filter':sum(after_n[t]<3 for t in targets)}


def main():
    full_train=[]; full_y=[]; age_train=[]; no_age_train=[]; no_graph_train=[]; loo_train={name:[] for name in base.FEATURES}; rule_val=[]; val_y=[]; val_full=[]; val_age=[]; val_no_age=[]; val_no_graph=[]; loo_val={name:[] for name in base.FEATURES}
    for seed in TRAIN:
        _,ages,clean=base.make_base(seed)
        for share in base.SHARES:
            ev,attackers,_,_quiet=base.attacked_events(seed,share,clean)
            feat=base.get_features(ev,ages); y=[int(i in attackers) for i in range(base.N)]
            full_train+=feat; full_y+=y
            age_train += [[x[3]] for x in feat]
            no_age_train += [[x[0],x[1],x[2],x[4]] for x in feat]
            no_graph_train += [[x[2],x[3]] for x in feat]
            for j,name in enumerate(base.FEATURES): loo_train[name] += [[x[k] for k in range(len(base.FEATURES)) if k!=j] for x in feat]
    full=fit_model(full_train,full_y); age=fit_model(age_train,full_y); no_age=fit_model(no_age_train,full_y); no_graph=fit_model(no_graph_train,full_y)
    loo_models={name:fit_model(rows,full_y) for name,rows in loo_train.items()}
    # Validation data for fixed operating thresholds across all attacker shares.
    for seed in VALIDATION:
        _,ages,clean=base.make_base(seed)
        for share in base.SHARES:
            ev,attackers,_,_quiet=base.attacked_events(seed,share,clean)
            feat=base.get_features(ev,ages); y=[int(i in attackers) for i in range(base.N)]
            val_y+=y; val_full+=predict_model(feat,full); val_age+=predict_model([[x[3]] for x in feat],age)
            val_no_age+=predict_model([[x[0],x[1],x[2],x[4]] for x in feat],no_age)
            val_no_graph+=predict_model([[x[2],x[3]] for x in feat],no_graph)
            for j,name in enumerate(base.FEATURES): loo_val[name] += predict_model([[x[k] for k in range(len(base.FEATURES)) if k!=j] for x in feat],loo_models[name])
            rule_val += [max(x[0],x[1],x[2],1-x[4]) for x in feat]
    thresholds={'full':threshold_for(val_full,val_y),'age_only':threshold_for(val_age,val_y),
                'no_age':threshold_for(val_no_age,val_y),'no_graph':threshold_for(val_no_graph,val_y),'rule_score':threshold_for(rule_val,val_y),
                **{f'omit_{name}':threshold_for(probs,val_y) for name,probs in loo_val.items()}}
    models={'full':(full,lambda f:f),'age_only':(age,lambda f:[[x[3]] for x in f]),
            'no_age':(no_age,lambda f:[[x[0],x[1],x[2],x[4]] for x in f]),
            'no_graph':(no_graph,lambda f:[[x[2],x[3]] for x in f]),
            **{f'omit_{name}':(model,lambda f,j=j:[[x[k] for k in range(len(base.FEATURES)) if k!=j] for x in f]) for j,(name,model) in enumerate(loo_models.items())}}
    rows=[]; noattack=[]; pr=[]
    # 30 original-pattern test networks per share, all thresholds frozen on validation.
    for seed in TEST:
        _,ages,clean=base.make_base(seed)
        cleanfeat=base.get_features(clean,ages)
        probs=predict_model(cleanfeat,full)
        m=base.confusion([0]*base.N,[int(p>=thresholds['full']) for p in probs])
        noattack.append({'seed':seed,'fpr':m['fpr'],'fp':m['fp'],'tn':m['tn']})
        for share in base.SHARES:
            ev,attackers,targets,quiet_users=base.attacked_events(seed,share,clean)
            feat=base.get_features(ev,ages); y=[int(i in attackers) for i in range(base.N)]
            for name,(model,transform) in models.items():
                p=predict_model(transform(feat),model)
                rows.append(metric_row(seed,share,name,10,y,p,thresholds[name],ev,clean,targets,attackers,quiet_users))
            p=predict_model(feat,full)
            rule=[max(x[0],x[1],x[2],1-x[4]) for x in feat]
            rows.append(metric_row(seed,share,'rule_score',10,y,rule,thresholds['rule_score'],ev,clean,targets,attackers,quiet_users))
    # Alternative held-out attack, new seeds, varied group size, honest cohesive communities.
    robust_rows=[]
    for seed in ROBUST:
        quality,ages,clean0=base.make_base(seed)
        clean,community_members=make_alt_clean(seed,clean0,quality)
        for share in base.SHARES:
            attackers,_,_=base.attacker_groups(seed,share)
            # Both group sizes are independent conditions, with the frozen original model.
            for group_size in (5,20):
                attacked,groups=apply_alt_attacks(seed,share,clean,attackers,group_size)
                alt_targets=[g[0] for g in groups if len(g)>1]
                feat=base.get_features(attacked,ages); y=[int(i in attackers) for i in range(base.N)]
                probs=predict_model(feat,full)
                robust_rows.append(metric_row(seed,share,'alternate_less_bursty',group_size,y,probs,thresholds['full'],attacked,clean,alt_targets,attackers))
    # Validation precision-recall operating points and interpretable standardized coefficients.
    for t in sorted(set([0.0,1.0,thresholds['full']]+[i/100 for i in range(1,100)])):
        stats=base.confusion(val_y,[int(p>=t) for p in val_full])
        pr.append({'threshold':t,**stats,'selected_operating_point':int(abs(t-thresholds['full'])<1e-12)})
    out=ROOT/'data'; out.mkdir(exist_ok=True)
    def write(name,data):
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    write('extended_test_networks.csv',rows)
    write('extended_no_attack_control.csv',noattack)
    write('extended_robustness_networks.csv',robust_rows)
    write('validation_precision_recall.csv',pr)
    coeff=[]
    for name,model in [('full',full),('age_only',age),('no_age',no_age),('no_graph',no_graph)]+[(f'omit_{feature}',model) for feature,model in loo_models.items()]:
        means,scales,weights,bias=model
        feature_names=({'full':base.FEATURES,'age_only':('age',),'no_age':('reciprocity','local_density','burst','diversity'),'no_graph':('burst','age')}[name] if name in ('full','age_only','no_age','no_graph') else tuple(f for f in base.FEATURES if f != name.removeprefix('omit_')))
        for feat,weight,scale in zip(feature_names,weights,scales):
            coeff.append({'model':name,'feature':feat,'standardized_coefficient':weight,'training_scale':scale})
        coeff.append({'model':name,'feature':'intercept','standardized_coefficient':bias,'training_scale':''})
    write('model_coefficients.csv',coeff)
    with (out/'extended_thresholds.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['model','validation_threshold']); w.writerows(thresholds.items())
    print('thresholds',thresholds)
    print('wrote 30-network original tests, all-honest controls, varied-size alternate attack tests, PR curve, coefficients')

if __name__=='__main__': main()
