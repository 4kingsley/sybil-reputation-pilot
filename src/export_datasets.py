"""Export all held-out synthetic events and account labels for the paper."""
import csv, gzip, io
from pathlib import Path
import run_experiment as base
import extended_revision_experiments as ext
ROOT=Path(__file__).resolve().parents[1]

def compressed_writer(path, fields):
    raw=path.open('wb'); gz=gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0); text=io.TextIOWrapper(gz,newline='')
    writer=csv.DictWriter(text,fieldnames=fields); writer.writeheader(); return raw,text,writer

def main():
    epath=ROOT/'data/synthetic_events.csv.gz'; apath=ROOT/'data/synthetic_accounts.csv.gz'
    eraw,etext,ew=compressed_writer(epath,['scenario','seed','attack_share','group_size','state','rater_id','target_id','rating','time_bin'])
    araw,atext,aw=compressed_writer(apath,['scenario','seed','attack_share','group_size','account_id','age_days','simulated_quality','is_attacker','is_attack_target','quiet_pattern'])
    def events(scenario,seed,share,gsize,state,rows):
        for r,t,rating,tbin in rows:
            ew.writerow({'scenario':scenario,'seed':seed,'attack_share':share,'group_size':gsize,'state':state,'rater_id':r,'target_id':t,'rating':rating,'time_bin':tbin})
    def accounts(scenario,seed,share,gsize,quality,ages,attackers=(),targets=(),quiet=()):
        for i in range(base.N):
            aw.writerow({'scenario':scenario,'seed':seed,'attack_share':share,'group_size':gsize,'account_id':i,'age_days':ages[i],'simulated_quality':round(quality[i],6),'is_attacker':int(i in attackers),'is_attack_target':int(i in targets),'quiet_pattern':int(i in quiet)})
    for seed in ext.TEST:
        q,ages,clean=base.make_base(seed); events('original_pattern',seed,'all',10,'clean',clean); accounts('original_pattern',seed,'all',10,q,ages)
        for share in base.SHARES:
            attacked,attackers,targets,quiet=base.attacked_events(seed,share,clean)
            events('original_pattern',seed,f'{share:.0%}',10,'attacked',attacked); accounts('original_pattern',seed,f'{share:.0%}',10,q,ages,attackers,targets,quiet)
    for seed in ext.ROBUST:
        q,ages,clean0=base.make_base(seed); clean,communities=ext.make_alt_clean(seed,clean0,q)
        events('alternate_less_bursty',seed,'all',0,'clean',clean); accounts('alternate_less_bursty',seed,'all',0,q,ages)
        for share in base.SHARES:
            attackers,_,_=base.attacker_groups(seed,share)
            for group_size in (5,20):
                attacked,groups=ext.apply_alt_attacks(seed,share,clean,attackers,group_size)
                targets={g[0] for g in groups if len(g)>1}
                events('alternate_less_bursty',seed,f'{share:.0%}',group_size,'attacked',attacked); accounts('alternate_less_bursty',seed,f'{share:.0%}',group_size,q,ages,attackers,targets)
    etext.close(); eraw.close(); atext.close(); araw.close()
    print(epath.stat().st_size,apath.stat().st_size)
if __name__=='__main__': main()
