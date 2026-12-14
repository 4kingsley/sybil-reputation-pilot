import numpy as np
import pandas as pd

N=1000; M=10000; SEEDS=range(10); SHARES=[.05,.10,.20]

def sim(seed,share):
 rng=np.random.default_rng(seed+int(share*10000))
 na=round(N*share); labels=np.zeros(N,dtype=np.int8); labels[:na]=1; rng.shuffle(labels)
 # Generate identities' baseline trustworthiness.
 quality=rng.beta(5,5,N)
 r=rng.integers(0,N,M); t=rng.integers(0,N,M)
 same=r==t
 while same.any(): t[same]=rng.integers(0,N,same.sum()); same=r==t
 times=rng.integers(0,10000,M)
 scores=np.clip(quality[t]+rng.normal(0,.15,M),0,1)
 is_attack=(labels[r]==1)&(rng.random(M)<.55)
 # Attackers preferentially rate attacker-controlled targets positively and in bursts.
 atarget=np.flatnonzero(labels==1)
 t[is_attack]=rng.choice(atarget,is_attack.sum())
 scores[is_attack]=rng.uniform(.90,1.0,is_attack.sum())
 times[is_attack]=rng.integers(0,1000,is_attack.sum())
 # Account-level observed signals: incoming mean rating, number of ratings, burst concentration, reciprocal edge share.
 sums=np.bincount(t,weights=scores,minlength=N); cnt=np.bincount(t,minlength=N)
 mean=sums/np.maximum(cnt,1)
 burst=np.zeros(N); reciprocal=np.zeros(N)
 # group rating events in 100-step time bins; burst signal is maximum fraction within one bin
 bins=times//100
 flat=t*100+bins
 uniq,cc=np.unique(flat,return_counts=True)
 max_bin=np.zeros(N)
 np.maximum.at(max_bin,uniq//100,cc)
 burst=max_bin/np.maximum(cnt,1)
 # reciprocal if target has also rated the source (directed edges both ways)
 edges=set(zip(r.tolist(),t.tolist()))
 # keep performant via set membership
 rec_counts=np.zeros(N)
 for rr,tt in zip(r,t):
  if (tt,rr) in edges: rec_counts[tt]+=1
 reciprocal=rec_counts/np.maximum(cnt,1)
 # Transparent rule scores (no model training): flag only if >=2 coordination indicators among burst, reciprocal, extreme mean.
 pred=((burst>=.20).astype(int)+(reciprocal>=.15).astype(int)+(mean>=.82).astype(int))>=2
 # Baseline: simple mean reputation threshold; use top share proportion by score to avoid oracle threshold.
 baseline=np.zeros(N,dtype=bool); k=max(1,na)
 baseline[np.argsort(mean)[-k:]]=True
 return labels,mean,burst,reciprocal,pred,baseline

def metrics(y,p):
 tp=np.sum((y==1)&p); fp=np.sum((y==0)&p); fn=np.sum((y==1)&(~p)); tn=np.sum((y==0)&(~p))
 prec=tp/(tp+fp) if tp+fp else 0; rec=tp/(tp+fn) if tp+fn else 0; f1=2*prec*rec/(prec+rec) if prec+rec else 0; fpr=fp/(fp+tn)
 return prec,rec,f1,fpr

for share in SHARES:
 vals=[]
 for seed in SEEDS:
  y,mean,burst,rec,pred,base=sim(seed,share)
  pm=metrics(y,pred); bm=metrics(y,base)
  # reputation inflation: mean score of malicious targets minus honest targets
  gap0=mean[y==1].mean()-mean[y==0].mean()
  # Evaluate idealized flag/review mitigation: flagged account's effective reputation set to honest median (flag review; not a deployed result)
  controlled=mean.copy(); controlled[pred]=np.median(mean[y==0])
  gap1=controlled[y==1].mean()-controlled[y==0].mean()
  red=100*(gap0-gap1)/abs(gap0) if abs(gap0)>1e-12 else 0
  vals.append([*pm,*bm,gap0,red, (pred[y==0]).mean(),pred.mean()])
 a=np.array(vals)
 print(f'attack_share={share:.0%}; averages over 10 seeds; rule detector [precision recall f1 fpr], mean-score baseline [precision recall f1 fpr], base inflation gap, idealized flag mitigation % reduction, honest FPR, flag share')
 print(np.round(a.mean(axis=0),4).tolist())
 print('std',np.round(a.std(axis=0,ddof=1),4).tolist())
