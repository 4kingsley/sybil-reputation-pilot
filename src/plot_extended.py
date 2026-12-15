"""Dependency-free SVG figures for extended validation and test results."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def read(name): return list(csv.DictReader((ROOT/'data'/name).open()))

def pr_plot():
 rows=read('validation_precision_recall.csv'); W,H=760,500; L,R,T,B=85,35,65,85; pw,ph=W-L-R,H-T-B
 x=lambda v:L+v*pw; y=lambda v:T+(1-v)*ph
 points=' '.join(f'{x(float(r["recall"])):.1f},{y(float(r["precision"])):.1f}' for r in rows)
 selected=next(r for r in rows if r['selected_operating_point']=='1')
 p=float(selected['precision']); rec=float(selected['recall'])
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="500" viewBox="0 0 760 500">','<rect width="100%" height="100%" fill="white"/>','<text x="380" y="32" text-anchor="middle" font-family="Arial" font-size="20">Validation precision–recall curve</text>']
 for i in range(0,11):
  v=i/10; out += [f'<line x1="{L}" y1="{y(v):.1f}" x2="{W-R}" y2="{y(v):.1f}" stroke="#ddd"/>',f'<text x="{L-10}" y="{y(v)+4:.1f}" text-anchor="end" font-family="Arial" font-size="12">{v:.1f}</text>',f'<line x1="{x(v):.1f}" y1="{T}" x2="{x(v):.1f}" y2="{H-B}" stroke="#eee"/>',f'<text x="{x(v):.1f}" y="{H-B+22}" text-anchor="middle" font-family="Arial" font-size="12">{v:.1f}</text>']
 out += [f'<polyline points="{points}" fill="none" stroke="#2457a7" stroke-width="3"/>',f'<circle cx="{x(rec):.1f}" cy="{y(p):.1f}" r="7" fill="#d35400"/>',f'<text x="{x(rec)+10:.1f}" y="{y(p)-10:.1f}" font-family="Arial" font-size="12">Frozen threshold: P={p:.2f}, R={rec:.2f}</text>',f'<line x1="{L}" y1="{T}" x2="{L}" y2="{H-B}" stroke="#333"/>',f'<line x1="{L}" y1="{H-B}" x2="{W-R}" y2="{H-B}" stroke="#333"/>',f'<text x="380" y="{H-18}" text-anchor="middle" font-family="Arial" font-size="14">Recall</text>',f'<text x="22" y="250" transform="rotate(-90 22 250)" text-anchor="middle" font-family="Arial" font-size="14">Precision</text>','</svg>']
 (ROOT/'figures/validation_precision_recall.svg').write_text('\n'.join(out))

def reduction_plot():
 rows=read('extended_test_summary.csv'); rows=[r for r in rows if r['scenario']=='full']
 rob=read('extended_robustness_summary.csv')
 W,H=800,500; L,R,T,B=85,35,75,90; pw,ph=W-L-R,H-T-B
 y=lambda v:T+(1-v)*ph
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500">','<rect width="100%" height="100%" fill="white"/>','<text x="400" y="30" text-anchor="middle" font-family="Arial" font-size="18">Frozen model: original and alternate attack scenarios</text>']
 for k in range(0,11):
  v=k/10; out += [f'<line x1="{L}" y1="{y(v):.1f}" x2="{W-R}" y2="{y(v):.1f}" stroke="#ddd"/>',f'<text x="{L-10}" y="{y(v)+4:.1f}" text-anchor="end" font-family="Arial" font-size="12">{v:.1f}</text>']
 categories=[]
 for r in rows: categories.append((f'Original {r["attack_share"]}',r,'#2457a7'))
 for r in sorted(rob,key=lambda r:(int(r['group_size']),int(r['attack_share'].strip('%')))):
  categories.append((f'Alt {r["attack_share"]}, g={r["group_size"]}',r,'#d35400'))
 slot=pw/len(categories)
 for i,(label,r,color) in enumerate(categories):
  xx=L+slot*(i+.5); m=float(r['inflation_reduction_mean']); lo=float(r['inflation_reduction_ci95_low']); hi=float(r['inflation_reduction_ci95_high'])
  out += [f'<line x1="{xx:.1f}" y1="{y(hi):.1f}" x2="{xx:.1f}" y2="{y(lo):.1f}" stroke="{color}" stroke-width="3"/>',f'<circle cx="{xx:.1f}" cy="{y(m):.1f}" r="5" fill="{color}"/>',f'<text x="{xx:.1f}" y="{H-B+19}" transform="rotate(-45 {xx:.1f} {H-B+19})" font-family="Arial" font-size="10">{label}</text>']
 out += [f'<line x1="{L}" y1="{T}" x2="{L}" y2="{H-B}" stroke="#333"/>',f'<line x1="{L}" y1="{H-B}" x2="{W-R}" y2="{H-B}" stroke="#333"/>',f'<text x="22" y="250" transform="rotate(-90 22 250)" text-anchor="middle" font-family="Arial" font-size="13">Inflation reduction (mean; 95% CI)</text>','</svg>']
 (ROOT/'figures/extended_inflation_reduction.svg').write_text('\n'.join(out))
if __name__=='__main__': pr_plot(); reduction_plot(); print('Wrote extended figures')
