"""Draws the charts. Standard library only.

docs/distance.svg                       from results.md: mean error of each formula against WHOOP
docs/recovery.svg, strain.svg, need.svg   from docs/groups.json (group averages) and constants.json
"""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
R = {}
for l in open(ROOT + '/results.md'):
    c = [x.strip() for x in l.strip().strip('|').split('|')]
    if len(c) == 7 and c[2].isdigit(): R[c[0], c[1]] = (float(c[4].split()[0]), c[3], int(c[2]))
def get(score, start): return next(v for (s, m), v in R.items() if s == score and m.startswith(start) and 'recalibration' not in m)
ROWS = [('Recovery', 'points of 100', 'latest, on its own', 'wearable5.0 REC-L refit', 'NOOP Charge (app path'),
        ('Sleep performance', 'points of 100', 'latest, on its own', 'wearable5.0 SP-C2 refit', 'NOOP Rest'),
        ('Sleep need', "of WHOOP's mean need (8.4 h)", 'latest', 'wearable5.0', 'NOOP'),
        ('Sleep debt', "of WHOOP's maximum (128 min)", 'latest', 'wearable5.0', 'NOOP'),
        ('Day strain', 'of the 0–21 scale', 'latest, heart rate only', 'wearable5.0 DS-E refit', 'NOOP Effort'),
        ('Activity strain', 'of the 0–21 scale', 'latest', 'wearable5.0 DS-E refit', 'NOOP Effort'),
        ('HR zones', 'of workout time in another zone', 'latest', 'wearable5.0 ZR-1 refit', None)]      # NOOP defines zones by maximum HR: not comparable
INK, MUTED, GRID, OURS, WEAR, NOOP = '#1f2328', '#59636e', '#e6e8eb', '#0969da', '#1a7f37', '#cf222e'
REPO = 'majcheradam/whoop-formulas'
W, X0, X1, TOP, H, MAX = 820, 230, 760, 122, 58, 15
BOT = TOP + H * len(ROWS) - 24; HT = BOT + 84
x = lambda v: X0 + (X1 - X0) * min(v, MAX) / MAX
T = lambda px, py, s, size=13, fill=INK, w=400, a='start': f'<text x="{px:.1f}" y="{py:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{s}</text>'
dot = lambda px, py, c, r=7: f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{c}" stroke="#ffffff" stroke-width="2"/>'
def label(v, y, c, s):
    """Value next to its dot, in the dot's colour, kept clear of the WHOOP line and the right edge."""
    half = 3.4 * len(s)
    if v > MAX: return T(X1 - 10, y, s, 12.5, c, 600, 'end')
    return T(X0 + 6, y, s, 12.5, c, 600) if x(v) - half < X0 + 6 else T(x(v), y, s, 12.5, c, 600, 'middle')
o, alt = [], []
for v in (0, 5, 10, 15): o += [f'<line x1="{x(v):.1f}" y1="90" x2="{x(v):.1f}" y2="{BOT}" stroke="{GRID}"/>', T(x(v), BOT + 18, f'{v} %', 12, MUTED, a='middle')]
for i, (name, unit, *models) in enumerate(ROWS):
    y = TOP + H * i; (va, ra, _), (vb, rb, _), (vc, rc, _) = (get(name, m) if m else (None, '', 0) for m in models)
    raw = lambda r: f' ({float(r.split()[0]):.1f} min)' if 'min' in r else f' ({r})' if 'strain' in name else ''      # the error in the score's own unit
    o += [T(24, y - 2, name, 14, INK, 600), T(24, y + 15, unit, 11.5, MUTED), f'<line x1="{X0}" y1="{y}" x2="{x(vb if vc is None else vc):.1f}" y2="{y}" stroke="{WEAR if vc is None else NOOP}" stroke-width="2" stroke-opacity="0.35"/>']
    o += [dot(x(vb), y, WEAR), dot(x(va), y, OURS)] if vc is None else [dot(x(vc), y, NOOP), dot(x(vb), y, WEAR), dot(x(va), y, OURS)]
    if vc is None: o.append(T(X1 - 10, y + 4, 'NOOP defines its zones differently', 12, MUTED, a='end'))
    elif vc > MAX: o.append(f'<path d="M{X1 + 9},{y - 6} l9,6 l-9,6 z" fill="{NOOP}"/>')
    if vc is not None: o.append(label(vc, y - 12, NOOP, f'NOOP {vc:g} %{raw(rc)}'))
    o += [label(va, y - 12, OURS, f'whoop-formulas {va:g} %{raw(ra)}')]
    alt.append(f'{name}: {REPO} {va:g} %, wearable5.0 refit {vb:g} %' + (', NOOP not comparable' if vc is None else f', NOOP {vc:g} %'))
o += [f'<line x1="{X0}" y1="84" x2="{X0}" y2="{BOT}" stroke="{INK}" stroke-width="3"/>', T(X0, 78, 'WHOOP', 12, INK, 600, 'middle')]
ly = BOT + 64
for px, c, s in ((24, OURS, REPO), (258, WEAR, 'wearable5.0'), (396, NOOP, 'NOOP')): o += [dot(px + 7, ly - 4, c), T(px + 20, ly, s, 12.5)]
o += [f'<line x1="502" y1="{ly - 10}" x2="502" y2="{ly + 2}" stroke="{INK}" stroke-width="3"/>', T(512, ly, 'WHOOP, the reference', 12.5)]
head = [T(24, 36, 'How far each score lands from WHOOP', 20, INK, 600), T(24, 59, "Mean error, as % of each score's scale. wearable5.0 is shown with its constants refitted to the same wearer.", 13, MUTED)]
os.makedirs(ROOT + '/docs', exist_ok=True)
open(ROOT + '/docs/distance.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{HT}" viewBox="0 0 {W} {HT}" role="img" aria-label="Mean error against WHOOP, which is the zero line. {". ".join(alt)}">\n<rect width="{W}" height="{HT}" rx="10" fill="#ffffff"/>\n<style>text{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif}}</style>\n' + '\n'.join(head + o) + '\n</svg>\n')
print('. '.join(alt))


# ---------------------------------------------------------------- what moves the scores: docs/recovery.svg, docs/strain.svg, docs/need.svg
import json, math
G, K = json.load(open(ROOT + '/docs/groups.json')), json.load(open(ROOT + '/constants.json'))
PW, PH, PT = 300, 210, 112                                    # plot width, height, top

def panel(left, title, xlab, xr, yr, xt, yt, pts=(), lines=(), width=PW):
    """pts: WHOOP group averages with the middle half of nights as a bar. lines: (points, colour, end label)."""
    fx = lambda v: left + width * (v - xr[0]) / (xr[1] - xr[0]); fy = lambda v: PT + PH * (1 - (v - yr[0]) / (yr[1] - yr[0])); q = [T(left - 34, PT - 22, title, 13.5, INK, 600)]
    for v, s in yt: q += [f'<line x1="{left}" y1="{fy(v):.1f}" x2="{left + width}" y2="{fy(v):.1f}" stroke="{GRID}"/>', T(left - 8, fy(v) + 4, s, 12, MUTED, a='end')]
    for v, s in xt: q.append(T(fx(v), PT + PH + 18, s, 12, MUTED, a='middle'))
    q.append(T(left + width / 2, PT + PH + 38, xlab, 12, MUTED, a='middle'))
    for p, c, lab in lines:
        q.append(f'<polyline points="{" ".join(f"{fx(a):.1f},{fy(b):.1f}" for a, b in p)}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
        if lab: q.append(T(fx(p[-1][0]) + 8, fy(p[-1][1]) + 4, lab, 12.5, INK, 600))
    for d in pts:
        if 'lo' in d: q.append(f'<line x1="{fx(d["x"]):.1f}" y1="{fy(d["lo"]):.1f}" x2="{fx(d["x"]):.1f}" y2="{fy(d["hi"]):.1f}" stroke="#b5b5b5" stroke-width="2"/>')
        q.append(dot(fx(d['x']), fy(d['y']), INK, 5.5))
    return q

def save(name, title, sub, body, legend, alt, width=W):
    ly, px, o = PT + PH + 72, 24, []
    for kind, c, s in legend:
        o += [f'<line x1="{px}" y1="{ly - 4}" x2="{px + 18}" y2="{ly - 4}" stroke="{c}" stroke-width="3"/>' if kind == 'line' else dot(px + 9, ly - 4, c, 5.5), T(px + 26, ly, s, 12.5)]; px += 50 + 6.6 * len(s)
    h = ly + 22
    open(f'{ROOT}/docs/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{alt}">\n<rect width="{width}" height="{h}" rx="10" fill="#ffffff"/>\n<style>text{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif}}</style>\n' + '\n'.join([T(24, 36, title, 20, INK, 600), T(24, 59, sub, 13, MUTED)] + body + o) + '\n</svg>\n')

pct = lambda *v: [(i, f'{i} %') for i in v]
both = [('dot', INK, "WHOOP's recovery, group mean (bar: middle 50 % of nights)"), ('line', OURS, REPO)]
h_, s_ = G['recovery_hrv'], G['recovery_sleep']
save('recovery', 'What moves recovery', '388 nights in groups. Each night was predicted by a formula fitted only on earlier nights.',
     panel(66, 'Recovery by HRV', "tonight's HRV vs median of the last 30 nights", (-30, 34), (0, 100), [(-20, '−20 %'), (0, 'equal'), (20, '+20 %')], pct(0, 50, 100), h_, [([(d['x'], d['p']) for d in h_], OURS, '')])
     + panel(476, 'Recovery by sleep performance', 'sleep performance', (34, 94), (0, 100), pct(40, 60, 80), pct(0, 50, 100), s_, [([(d['x'], d['p']) for d in s_], OURS, '')]), both,
     f"Average WHOOP recovery rises from {h_[0]['y']:.0f} % when HRV is about 26 % below the 30-night median to {h_[-1]['y']:.0f} % when about 29 % above, and from {s_[0]['y']:.0f} % on nights below 50 % sleep performance to about {s_[-3]['y']:.0f} % at 78 %.")
p = K['strain']; stt = lambda l: p['floor'] + p['log_factor'] * math.log1p(p['load_factor'] * l); w_ = G['workout_load']
eff = [i / 100 for i in range(32, 91)]; rest, mx = 60, 190; bpm = lambda e: rest + e * (mx - rest)
noop = []
for e in (.5, .6, .7, .8, .9): v = int(round(e * 10)) - 4; noop += ([(e * 100, 0)] if v == 1 else [(e * 100, v - 1)]) + [(e * 100, v)]
save('strain', 'What moves strain', 'Left: 253 workouts in ten groups. Right: what one minute counts in each formula, with resting 60 and max 190 bpm.',
     panel(66, 'Activity strain by cardiovascular load', 'cardiovascular load of the workout', (0, 150), (0, 15), [(0, '0'), (50, '50'), (100, '100'), (150, '150')], [(0, '0'), (5, '5'), (10, '10'), (15, '15')], w_, [([(i, stt(i)) for i in range(0, 151, 3)], OURS, '')])
     + panel(476, 'One minute, compared with a minute at 50 %', 'intensity (% of heart rate reserve)', (30, 90), (0, 30), pct(30, 50, 70, 90), [(0, '0×'), (10, '10×'), (20, '20×'), (30, '30×')], (),
             [([(e * 100, math.exp(.065 * (bpm(e) - bpm(.5))) if bpm(e) >= 94 else 0) for e in eff], WEAR, ''), (noop, NOOP, 'NOOP'), ([(e * 100, math.exp(p['steepness'] * (e - .5))) for e in eff], OURS, '')], 280),
     [('dot', INK, "WHOOP's activity strain, group mean"), ('line', OURS, REPO), ('line', WEAR, 'wearable5.0 as shipped'), ('line', NOOP, 'NOOP')],
     'Activity strain flattens as cardiovascular load adds up. One minute at 90 % intensity counts 11 times a minute at 50 % in whoop-formulas, about 29 times in wearable5.0 and 5 times in NOOP.')
q_ = K['sleep_need']; nd = G['need_strain']; ex = lambda s: q_['strain_factor'] * s ** q_['strain_power'] * math.exp(q_['strain_exponent'] * s)
save('need', 'What strain does to sleep need', "WHOOP's sleep need minus the baseline and sleep debt, with nap minutes added back.",
     panel(76, 'Extra sleep need by day strain', 'day strain of the cycle that ends at this sleep', (3, 20), (0, 90), [(i, str(i)) for i in (5, 10, 15, 20)], [(i, f'{i} min') for i in (0, 30, 60, 90)], nd, [([(i / 4, ex(i / 4)) for i in range(16, 78)], OURS, '')], 700), [('dot', INK, "WHOOP's extra sleep need, group median (bar: middle 50 % of nights)"), both[1]],
     f"Extra sleep need rises from about {nd[0]['y']:.0f} minutes after an easy day to about {nd[-1]['y']:.0f} minutes after a strain of {nd[-1]['x']:.0f}.")
