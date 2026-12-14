"""Summarize independent held-out network rows; standard library only."""
import csv
import math
import statistics
from pathlib import Path

SOURCE = Path('data/per_network_results.csv')
DEST = Path('data/summary_with_ci.csv')
METRICS = ('precision', 'recall', 'f1', 'fpr', 'raw_inflation',
           'adjusted_inflation', 'reduction', 'attack_rep', 'honest_rep',
           'adjusted_attack_rep', 'adjusted_honest_rep', 'flagged_count')
# Two-sided 95% Student-t critical value for df=5 (six test networks).
T_CRITICAL = 2.570582

with SOURCE.open(newline='') as f:
    rows = list(csv.DictReader(f))
out_rows = []
for share in ('5%', '10%', '20%'):
    selected = [r for r in rows if r['attack_share'] == share]
    if len(selected) != 6:
        raise ValueError(f'Expected six test networks for {share}, got {len(selected)}')
    out = {'attack_share': share, 'n_networks': len(selected),
           'networks_meeting_both_criteria': sum(float(r['reduction']) >= .30 and float(r['fpr']) <= .05 for r in selected)}
    for metric in METRICS:
        values = [float(r[metric]) for r in selected]
        mean = statistics.mean(values)
        sd = statistics.stdev(values)
        margin = T_CRITICAL * sd / math.sqrt(len(values))
        out[f'{metric}_mean'] = mean
        out[f'{metric}_sd'] = sd
        out[f'{metric}_ci95_low'] = mean - margin
        out[f'{metric}_ci95_high'] = mean + margin
        out[f'{metric}_min'] = min(values)
        out[f'{metric}_max'] = max(values)
    out_rows.append(out)

DEST.parent.mkdir(parents=True, exist_ok=True)
with DEST.open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(out_rows[0]))
    writer.writeheader()
    writer.writerows(out_rows)
print(DEST)
