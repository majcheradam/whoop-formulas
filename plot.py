"""Draws docs/distance.svg from results.md (standard library only)."""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
R = {}
for l in open(ROOT + '/results.md'):
    c = [x.strip() for x in l.strip().strip('|').split('|')]
    if len(c) == 7 and c[2].isdigit(): R[c[0], c[1]] = (float(c[4].split()[0]), c[3], int(c[2]))
def get(score, start): return next(v for (s, m), v in R.items() if s == score and m.startswith(start) and 'recalibration' not in m)
ROWS = [('Recovery', 'points of 100', 'NEW, on its own', 'wearable5.0 REC-L refit', 'NOOP Charge (app path'),
        ('Sleep performance', 'points of 100', 'NEW, on its own', 'wearable5.0 SP-C2 refit', 'NOOP Rest'),
        ('Sleep need', "of WHOOP's mean need", 'NEW', 'wearable5.0', 'NOOP'),
        ('Day strain', 'of the 0–21 scale', 'NEW, heart rate only', 'wearable5.0 DS-E refit', 'NOOP Effort'),
        ('Workout strain', 'of the 0–21 scale', 'NEW', 'wearable5.0 DS-E refit', 'NOOP Effort'),
        ('Workout zones', 'of time in another zone', 'NEW', 'wearable5.0 ZR-1 refit', 'NOOP')]
INK, MUTED, GRID, OURS, WEAR, NOOP = '#191919', '#666666', '#e6e6e6', '#257de0', '#00b894', '#f47230'
W, X0, X1, TOP, H, MAX = 820, 216, 744, 112, 60, 15
BOT = TOP + H * len(ROWS) - 8; HT = BOT + 74
x = lambda v: X0 + (X1 - X0) * v / MAX
T = lambda px, py, s, size=13, fill=INK, w=400, a='start': f'<text x="{px:.1f}" y="{py:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{s}</text>'
dot = lambda px, py, c, r=7: f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{c}" stroke="#ffffff" stroke-width="2"/>'
o, alt = [], []
for v in (0, 5, 10, 15):
    o.append(f'<line x1="{x(v):.1f}" y1="{TOP - 14}" x2="{x(v):.1f}" y2="{BOT}" stroke="{INK if v == 0 else GRID}" stroke-width="{2 if v == 0 else 1}"/>')
    o.append(T(x(v), BOT + 18, f'{v} %', 12, MUTED, a='middle'))
o.append(T(x(0), TOP - 22, 'WHOOP', 12, INK, 600, 'middle'))
for i, (name, unit, a, b, c) in enumerate(ROWS):
    y, (va, _, n), (vb, _, _), (vc, _, _) = TOP + H * i + 20, get(name, a), get(name, b), get(name, c)
    o += [T(24, y - 1, name, 14, INK, 600), T(24, y + 16, unit, 11.5, MUTED)]
    o.append(f'<line x1="{x(va):.1f}" y1="{y}" x2="{x(min(vc, MAX)):.1f}" y2="{y}" stroke="#d0d0d0" stroke-width="2"/>')
    if vc > MAX: o += [f'<path d="M{x(MAX) - 4:.1f},{y - 8} l14,8 l-14,8 z" fill="{NOOP}"/>', T(x(MAX) + 10, y - 14, f'{vc:g} %', 12.5, INK, a='end')]
    else: o += [dot(x(vc), y, NOOP), T(x(vc), y - 14, f'{vc:g} %', 12.5, INK, a='middle')]
    o += [dot(x(vb), y, WEAR), T(x(vb), y - 14, f'{vb:g} %', 12.5, INK, a='middle'), dot(x(va), y, OURS, 8)]
    o.append(T(max(x(va), x(0) + 22), y + 23, f'{va:g} %', 13, INK, 700, 'middle')); alt.append(f'{name}: latest {va:g} %, wearable5.0 refit {vb:g} %, NOOP {vc:g} %')
ly = BOT + 50
for px, c, s in ((24, OURS, 'latest'), (170, WEAR, 'wearable5.0, refit to the same wearer'), (440, NOOP, 'NOOP, unchanged'), ):
    o += [dot(px + 7, ly - 4, c), T(px + 20, ly, s, 12.5)]
o += [f'<path d="M590,{ly - 11} l12,7 l-12,7 z" fill="{NOOP}"/>', T(608, ly, 'off the chart', 12.5)]
head = [T(24, 36, 'How far each score lands from WHOOP', 20, INK, 600), T(24, 59, 'Average miss on the same nights and workouts, as % of each scale. Closer to the line is better.', 13, MUTED)]
os.makedirs(ROOT + '/docs', exist_ok=True)
open(ROOT + '/docs/distance.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{HT}" viewBox="0 0 {W} {HT}" role="img" aria-label="Distance from WHOOP. {". ".join(alt)}">\n<rect width="{W}" height="{HT}" rx="10" fill="#ffffff"/>\n<style>text{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif}}</style>\n' + '\n'.join(head + o) + '\n</svg>\n')
print('. '.join(alt))
