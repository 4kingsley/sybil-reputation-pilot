"""Create two dependency-free SVG plots from the saved Stage 4 summary table."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / 'data/summary_with_ci.csv').open(newline='') as f:
    rows = list(csv.DictReader(f))


def chart(filename, title, mean_key, low_key, high_key, ylabel, maximum):
    width, height = 760, 470
    left, right, top, bottom = 90, 35, 65, 75
    plot_w, plot_h = width-left-right, height-top-bottom
    xs = [left + plot_w*(i+0.5)/len(rows) for i in range(len(rows))]
    y = lambda v: top + plot_h*(1-v/maximum)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{width/2}" y="32" text-anchor="middle" font-family="Arial" font-size="20">{title}</text>']
    for tick in range(0, int(maximum*100)+1, 10):
        value=tick/100
        yy=y(value)
        parts += [f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="#dddddd"/>',
                  f'<text x="{left-12}" y="{yy+5:.1f}" text-anchor="end" font-family="Arial" font-size="13">{tick}%</text>']
    parts += [f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="#333"/>',
              f'<line x1="{left}" y1="{height-bottom}" x2="{width-right}" y2="{height-bottom}" stroke="#333"/>',
              f'<text x="22" y="{height/2}" transform="rotate(-90 22 {height/2})" text-anchor="middle" font-family="Arial" font-size="14">{ylabel}</text>']
    for i, row in enumerate(rows):
        xx=xs[i]; mean=float(row[mean_key]); lo=float(row[low_key]); hi=float(row[high_key])
        parts += [f'<line x1="{xx:.1f}" y1="{y(hi):.1f}" x2="{xx:.1f}" y2="{y(lo):.1f}" stroke="#2457a7" stroke-width="3"/>',
                  f'<line x1="{xx-8:.1f}" y1="{y(hi):.1f}" x2="{xx+8:.1f}" y2="{y(hi):.1f}" stroke="#2457a7" stroke-width="2"/>',
                  f'<line x1="{xx-8:.1f}" y1="{y(lo):.1f}" x2="{xx+8:.1f}" y2="{y(lo):.1f}" stroke="#2457a7" stroke-width="2"/>',
                  f'<circle cx="{xx:.1f}" cy="{y(mean):.1f}" r="7" fill="#2457a7"/>',
                  f'<text x="{xx:.1f}" y="{height-bottom+24}" text-anchor="middle" font-family="Arial" font-size="14">{row["attack_share"]}</text>']
    parts.append('<text x="380" y="450" text-anchor="middle" font-family="Arial" font-size="14">Attacker share</text>')
    parts.append('<text x="380" y="465" text-anchor="middle" font-family="Arial" font-size="11">Points: mean across six held-out networks; bars: 95% Student-t intervals across networks</text>')
    parts.append('</svg>')
    (ROOT/'figures'/filename).write_text('\n'.join(parts), encoding='utf-8')

chart('inflation_reduction.svg','Offline reputation inflation reduction','reduction_mean','reduction_ci95_low','reduction_ci95_high','Inflation reduction',1.0)
chart('false_positive_rate.svg','False-positive rate among honest accounts','fpr_mean','fpr_ci95_low','fpr_ci95_high','False-positive rate',0.10)
print('Wrote figures/inflation_reduction.svg and figures/false_positive_rate.svg')
