"""Error against WHOOP's own scores for three sets of formulas: this repo's ("latest"), wearable5.0's and NOOP's.

Within each score, all three are measured on the same nights, cycles or workouts. Everything fitted is walk-forward: fitted only on
data before what it predicts, and refitted every 14 nights, cycles or workouts. One exception: the Apple Watch gap correction in day strain
(watch_gaps.json) was learned from later strap heart rate, without any WHOOP score. "As shipped" means wearable5.0's published constants.
wearable5.0's sleep performance also subtracts 0.0862 points per high-stress minute; the WHOOP export has no such minutes, so it is left out.
NOOP runs unchanged through wearable5.0's harness (re/noop_scores); point NOOP_SCORES at the built binary.
    NOOP_SCORES=<.../re/noop_scores/.build/release/noop-scores> python evaluate.py
Writes results.md, constants.json (final constants, fitted on all usable data) and docs/groups.json (group averages for the graphs).
"""
import json, math, subprocess, warnings
from load import *
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
ERA = pd.Timestamp('2025-05-05')      # WHOOP changed its sleep scoring around this date; sleep fits and all final sleep and recovery constants start here
STEP = 14                             # refit after this many nights, cycles or workouts
sig = lambda z: 100 / (1 + np.exp(-np.clip(z, -30, 30)))
CONST, ROWS, RAW = {}, [], {}

def add(score, name, err, tol, scale, unit=''):
    err = np.asarray(err, float); RAW[score, name] = np.abs(err); err = err[~np.isnan(err)]; a = np.abs(err)
    ROWS.append((score, name, len(a), a.mean(), a.mean() / scale * 100, (a <= tol).mean() * 100, tol, err.mean(), unit))
def fit(f, y, p0, t, fs, loss='soft_l1'):
    return least_squares(lambda p: f(p, t) - y[t], p0, loss=loss, f_scale=fs, max_nfev=3000, x_scale='jac').x
def walk(f, y, p0, start, fs, first=0):
    pr = np.full(len(y), np.nan)
    for a in range(start, len(y), STEP):
        i = np.arange(a, min(a + STEP, len(y))); pr[i] = f(fit(f, y, p0, np.arange(first, a), fs), i)
    return pr

# ================================================================= data
c = cycles().drop_duplicates('start').reset_index(drop=True)
s_all = sleeps(); naps = s_all[s_all.nap]
days = pd.read_pickle(CACHE + 'me/days.pkl'); days = days[days['cov'] > .8].reset_index(drop=True)
wk_all = pd.read_pickle(CACHE + 'me/workouts.pkl'); wk = wk_all[wk_all['cov'].between(.95, 1.05) & (wk_all['min'] >= 5) & wk_all.rest28.notna()].reset_index(drop=True)
Zc = np.c_[100 - wk[['z1', 'z2', 'z3', 'z4', 'z5']].sum(axis=1), wk[['z1', 'z2', 'z3', 'z4', 'z5']]].astype(float)
EDGES = np.array([.4, .6, .7, .8, .9])

# ================================================================= HR zones, and the maximum HR they imply
def zones(hr, rest, mx):
    return np.bincount(((hr[:, None] - rest) / (mx - rest) >= EDGES).sum(1), minlength=6) / len(hr) * 100
zerr = lambda p, q: np.abs(p - q).sum() / 2
GRID = np.arange(180, 206)
Zt = np.array([[zerr(zones(h, r, m), z) for m in GRID] for h, r, z in zip(wk.hr, wk.rest28, Zc)])
def hrmax_before(t):
    """The maximum HR that best explains the zones of the last 20 workouts that ended before t."""
    i = np.where(wk.b.values < t)[0][-20:]
    return float(GRID[Zt[i].mean(0).argmin()]) if len(i) >= 5 else 190.
wk['mx'] = [hrmax_before(t) for t in wk.a]; days['mx'] = [hrmax_before(t) for t in days.a]
W0 = 60; wi = np.arange(W0, len(wk))
add('HR zones', 'latest: 40/60/70/80/90 % of reserve, rest = 28-night mean', [zerr(zones(wk.hr[i], wk.rest28[i], wk.mx[i]), Zc[i]) for i in wi], 5, 100, ' %')
add('HR zones', 'wearable5.0 ZR-1 as shipped (rest 57, max 189)', [zerr(zones(wk.hr[i], 57, 189), Zc[i]) for i in wi], 5, 100, ' %')
RG = np.arange(54, 72); Zr = np.array([[[zerr(zones(h, r, m), z) for m in GRID] for r in RG] for h, z in zip(wk.hr, Zc)])
def zr1(i):
    a, b = np.unravel_index(Zr[:i].mean(0).argmin(), Zr.shape[1:]); return Zr[i, a, b]
add('HR zones', 'wearable5.0 ZR-1 refit', [zr1(i) for i in wi], 5, 100, ' %')

# ================================================================= strain: one curve for activity strain and day strain
BINS = np.arange(-.3, 1.12, .01); MID = (BINS[1:] + BINS[:-1]) / 2
def hist(hr, rest, mx, minutes):
    x = hr[~np.isnan(hr)]; return np.histogram(np.clip((x - rest) / (mx - rest), -.29, 1.1), BINS)[0] / len(x) * minutes
Hw = np.array([hist(h, r, m, t) for h, r, m, t in zip(wk.hr, wk.rest28, wk.mx, wk['min'])]); yw = wk.strain.values
def weight(k, x0): return np.exp(k * (MID - .5)) / (1 + np.exp(-np.clip((MID - x0) / .015, -50, 50)))
def curve(H): return lambda p, t: p[2] + p[0] * np.log1p(abs(p[1]) * (H[t] @ weight(p[3], p[4])))
P0 = [8.3, .011, 3.75, 6, .31]; ok = ~wk.act.isin(['Weightlifting']).values   # muscular load is not in heart rate
iw = np.where(ok)[0]; cw = curve(Hw)
def curve_before(t): return fit(cw, yw, P0, iw[wk.b.values[iw] < t], .2)
minute = lambda hr, g: np.array([np.nanmean(hr[i:i + g]) for i in range(0, len(hr), g) if not np.isnan(hr[i:i + g]).all()])
ds = lambda p, m: p[0] * max(sum(np.exp(p[2] * (m[m >= 94] - 100))), 1e-9) ** p[1]
DS = [.78115, .40855, .065]
mw = [minute(h.astype(float), 10) for h in wk.hr]; md = [minute(h.astype(float), 6) for h in days.hr]
pr = np.full(len(wk), np.nan)
for a in range(W0, len(wk), STEP): i = np.arange(a, min(a + STEP, len(wk))); pr[i] = cw(curve_before(wk.a[a]), i)
add('Activity strain', 'latest: floor + a ln(1 + b x cardiovascular load)', (pr - yw)[W0:], .3, 21)
add('Activity strain', 'wearable5.0 DS-E as shipped', [ds(DS, mw[i]) - yw[i] for i in wi], .3, 21)
f = lambda p, t: np.array([ds(p, mw[i]) for i in t]); add('Activity strain', 'wearable5.0 DS-E refit', (walk(f, yw, DS, W0, .2) - yw)[W0:], .3, 21)

yd = days.strain.values; nd = len(days)
D0 = int(np.searchsorted(days.a.values, wk.b.values[W0 - 1]))       # day strain is scored once 60 workouts exist to fit the curve on
Hd = np.array([hist(h, r, m, (b - a) / 60) for h, r, m, a, b in zip(days.hr, days.rest28, days.mx, days.a, days.b)])
# Between Apple Watch samples the true HR swings around the interpolated line; watch_gaps.json (see watch_gaps.py) holds by how much.
GAP = json.load(open(ROOT + '/watch_gaps.json')); GT = np.array(GAP['quantiles'])
_h = pd.read_csv(CACHE + 'me/hr.csv'); _h = _h[_h.source.str.contains(r'Apple\sWatch')]
at_ = np.unique((pd.to_datetime(_h.start, format='%Y-%m-%d %H:%M:%S %z', utc=True) - pd.Timestamp(0, tz='UTC')).dt.total_seconds().values)
def hist_gaps(d):
    hr = d.hr.astype(float); t = d.a + 10 * np.arange(len(hr)); j = np.clip(np.searchsorted(at_, t), 1, len(at_) - 1); g = np.isfinite(hr)
    near = np.minimum(abs(t - at_[j]), abs(t - at_[j - 1])); x = (hr - d.rest28) / (d.mx - d.rest28)
    v = x[g][:, None] + np.where(d.isw[g][:, None], 0, GT[np.digitize(near[g], GAP['near_s']) - 1, np.digitize(x[g], GAP['level']) - 1])
    return np.histogram(np.clip(v, -.29, 1.1), BINS)[0] / v.size * (d.b - d.a) / 60
Hg = np.array([hist_gaps(d) for d in days.itertuples()])
# "+ WHOOP export" input: the Apple Watch level is shifted to WHOOP's average HR for the cycle, and a workout without WHOOP HR
# gets WHOOP's own zone percentages instead of the Apple Watch (both are WHOOP measurements, not scores)
CENTRE = np.array([.33, .48, .65, .75, .85, .95])
def aided(d):
    h, known = d.hr.astype(float).copy(), d.isw.copy()
    for w in wk_all[(wk_all.a >= d.a) & (wk_all.a < d.b) & (wk_all['cov'] < .5)].itertuples():
        i, j = int((w.a - d.a) // 10), min(int((w.b - d.a) // 10), len(h)); k = j - i
        if k < 6: continue
        z = np.array([w.z1, w.z2, w.z3, w.z4, w.z5], float); z = np.r_[max(0, 100 - z.sum()), z]; z /= z.sum()
        h[i:j] = d.rest28 + np.repeat(CENTRE, np.diff(np.r_[0, np.round(np.cumsum(z) * k)]).astype(int)) * (d.mx - d.rest28); known[i:j] = True
    if (~known).any(): h[~known] -= (np.nanmean(h) - d.avghr) / max(np.mean(~known), .5)
    return hist(h, d.rest28, d.mx, (d.b - d.a) / 60)
Hs = np.array([aided(d) for d in days.itertuples()])
def joint_before(H, t, ndays):
    """One curve fitted on past workouts and past days together; a day's residual counts 1/5 of a workout's (its HR is noisier)."""
    i, j = iw[wk.b.values[iw] < t], np.arange(ndays); f2 = curve(H)
    return least_squares(lambda p: np.r_[(cw(p, i) - yw[i]) / .2, (f2(p, j) - yd[j]) / 1.], P0, loss='soft_l1', max_nfev=3000, x_scale='jac').x
day = {k: np.full(nd, np.nan) for k in ('w', 'j', 's', 'g')}
for a in range(D0, nd, STEP):
    i = np.arange(a, min(a + STEP, nd)); pw_ = curve_before(days.a[a]); day['w'][i] = curve(Hd)(pw_, i); day['g'][i] = curve(Hg)(pw_, i)
    day['j'][i] = curve(Hd)(joint_before(Hd, days.a[a], a), i); day['s'][i] = curve(Hs)(joint_before(Hs, days.a[a], a), i)
add('Day strain', 'latest, heart rate only: workout curve + Apple Watch gap correction', (day['g'] - yd)[D0:], .3, 21)
add('Day strain', 'heart rate only, no gap correction, curve fitted on workouts and days', (day['j'] - yd)[D0:], .3, 21)
add('Day strain', 'heart rate only, no gap correction, curve fitted on workouts alone', (day['w'] - yd)[D0:], .3, 21)
add('Day strain', "latest + WHOOP's average HR and HR zones from the export", (day['s'] - yd)[D0:], .3, 21)
add('Day strain', 'wearable5.0 DS-E as shipped', [ds(DS, m) - y for m, y in zip(md[D0:], yd[D0:])], .3, 21)
f = lambda p, t: np.array([ds(p, md[i]) for i in t]); add('Day strain', 'wearable5.0 DS-E refit', (walk(f, yd, DS, D0, .5) - yd)[D0:], .3, 21)

# ================================================================= sleep need (chained) and sleep performance
mainsl = s_all[~s_all.nap].reset_index(drop=True)          # naps and debt belong to the main sleep right before, even one exported with need 0
mainsl['wake_prev'], mainsl['need_prev'] = mainsl.wake.shift(1), mainsl.need.shift(1)
m = mainsl[(mainsl.onset >= ERA) & (mainsl.need > 0) & mainsl.sp.notna()].reset_index(drop=True)
m['strain_prev'] = m.onset.map(c.dropna(subset=['end']).drop_duplicates('end').set_index('end').strain)
m['nap_min'] = [naps[(naps.onset > a) & (naps.onset < b)].asleep.sum() if pd.notna(a) else 0 for a, b in zip(m.wake_prev, m.onset)]
m = m.dropna(subset=['strain_prev']).reset_index(drop=True); nm, S0 = len(m), 120
base = (m.need - m.debt + m.nap_min).values.astype(float); st_, day = m.strain_prev.values.clip(.1), (m.onset - ERA).dt.days.values
y_need, y_sp = m.need.values.astype(float), m.sp.values.astype(float)
repo_sn = lambda x: 25995.162137 * x ** .728090984 * np.exp(.167421361 * x) / 60000
parts = lambda p, t: p[0] + p[1] * day[t] + p[2] * st_[t] ** p[3] * np.exp(p[4] * st_[t])
def chain(b, factor):
    need, owed = np.zeros(nm), np.full(nm, np.nan); need[0] = m.need[0]
    for i in range(1, nm):
        debt = 0 if m.need_prev[i] == 0 else max(0, min(127.8, math.floor(factor(i - 1) * (need[i - 1] - m.asleep[i - 1]))))
        need[i] = b[i] + debt - m.nap_min[i]; owed[i] = debt
    return need, owed
pw = walk(lambda p, t: p[0] + repo_sn(st_[t]), base, [460.], S0, 2); pw[:S0] = base[:S0]
pn = walk(parts, base, [470, 0, 9, -.3, .16], S0, 2); pn[:S0] = base[:S0]
need_w, debt_w = chain(pw, lambda i: 9 / 14 if m.rem[i] > 6_800_000 / 60000 else .5); need_n, debt_n = chain(pn, lambda i: 9 / 14 if m.sp[i] > 74 else .5)
NS = y_need[S0:].mean()
add('Sleep need', 'latest: drifting baseline, refit strain term, SP > 74 debt switch', (need_n - y_need)[S0:], 15, NS, ' min')
add('Sleep need', 'wearable5.0 (baseline refit; as-shipped baseline is personal)', (need_w - y_need)[S0:], 15, NS, ' min')
y_debt, DS_ = m.debt.values.astype(float), 127.8              # sleep debt is scored as a share of WHOOP's maximum
add('Sleep debt', 'latest: SP > 74 switch, on its own sleep need', (debt_n - y_debt)[S0:], 15, DS_, ' min')
add('Sleep debt', 'wearable5.0: REM switch, on its own sleep need', (debt_w - y_debt)[S0:], 15, DS_, ' min')
C, E = m.cons.fillna(80).replace(0, 80).values, m.eff.values
def sp_new(X): return lambda p, t: p[0] / (1 + np.exp(-p[1] * (np.minimum(X[t], 1) - p[2]))) + p[3] * C[t] + p[4] * E[t] + p[5]
def sp_c2(X): return lambda p, t: p[0] - p[1] * np.clip(X[t], .35, None) ** -np.clip(p[2], 0, 8) + p[3] * (C[t] - 80)
SP0 = [60, 8, .6, .2, .3, 0]; xn, xw, xt = (m.asleep.values / q for q in (need_n, need_w, y_need))
sp_own = walk(sp_new(xn), y_sp, SP0, S0, 2)
add('Sleep performance', 'latest, on its own sleep need', (sp_own - y_sp)[S0:], 2, 100)
add('Sleep performance', "latest, on WHOOP's sleep need", (walk(sp_new(xt), y_sp, SP0, S0, 2) - y_sp)[S0:], 2, 100)
add('Sleep performance', 'wearable5.0 SP-C2 as shipped, on its own sleep need', (sp_c2(xw)([94.81929, 4.67893, 2.8839, .23588], np.arange(nm)) - y_sp)[S0:], 2, 100)
add('Sleep performance', 'wearable5.0 SP-C2 refit, on its own sleep need', (walk(sp_c2(xw), y_sp, [95, 5, 3, .2], S0, 2) - y_sp)[S0:], 2, 100)

# ================================================================= recovery
r = c.dropna(subset=['rec', 'hrv', 'rhr', 'sp']).reset_index(drop=True); n = len(r); R0, LOCK = 250, n - 120
y = r.rec.values.astype(float); lh = np.log(r.hrv); med = lambda w: lh.shift(1).rolling(w, min_periods=3).median()
# A, B: ln of tonight's HRV over its 7- and 30-night median; RC: sleep consistency in steps of 20 points from 60 %
A, B = (lh - med(7)).fillna(0).values, (lh - med(30)).fillna(0).values
SD = lh.shift(1).rolling(30, min_periods=10).std().bfill().values                       # HRV variability: standard deviation of ln HRV, last 30 nights
RC = (r.cons.fillna(80).replace(0, 80).values - 60) / 20
def feats(sp): S = (sp - 75) / 10; return np.c_[np.ones(n), A, A ** 2, S, np.minimum(S + 1, 0), np.maximum(B - A, 0), B ** 2, B / SD, RC, np.log(SD / .15)]
def rec_fit(sp, t):                                                                    # robust logistic fit with a light ridge
    F = feats(sp)[t]; return least_squares(lambda p: np.r_[sig(F @ p) - y[t], .3 * p[1:]], np.zeros(F.shape[1]), loss='soft_l1', f_scale=5, max_nfev=3000, x_scale='jac').x
def rec_walk(sp):
    pr, F = np.full(n, np.nan), feats(sp)
    for a in range(R0, n, STEP): i = np.arange(a, min(a + STEP, n)); pr[i] = sig(F[i] @ rec_fit(sp, np.arange(10, a)))
    return pr
own = r.sp.values.astype(float).copy(); o = pd.Series(sp_own, m.onset); o = o[~o.index.duplicated()].reindex(r.onset).values
own = np.where(np.isnan(o), own, o)             # nights before the sleep model is trained keep WHOOP's value (training only)
LH = lh.values; N = np.arange(n); CS = np.r_[0, np.cumsum(LH)[:-1]]
def recl(sp):
    mean = np.r_[sp[0], np.cumsum(sp)[:-1] / np.maximum(N[1:], 1)]
    def g(p, t):
        w0, m0 = abs(p[0]), abs(p[1]) + 1
        return sig(p[2] + p[3] * (LH - (w0 * np.log(m0) + CS) / (w0 + N)) + p[4] * (sp - mean) / 10 + p[5] * (r.rhr.values - 60))[t]
    return g
RL = [5.0265, 102.2555, 1.57883, 2.45494, .20044, -.11481]
rec = {'latest, on its own sleep performance': rec_walk(own),
       "latest, on WHOOP's sleep performance": rec_walk(r.sp.values.astype(float)),
       'wearable5.0 REC-L as shipped': recl(own)(RL, N), 'wearable5.0 REC-L refit': walk(recl(own), y, RL, R0, 5, 10)}

# ================================================================= NOOP, unchanged
binary = os.environ.get('NOOP_SCORES')
if binary:
    num = lambda v: None if pd.isna(v) else float(v)
    def run(**k): return json.loads(subprocess.run([binary], input=json.dumps(dict(dict(nights=[], cycles=[], workouts=[]), **k)), text=True, capture_output=True, check=True).stdout)
    main = c[c.asleep.notna() & c.onset.notna()].reset_index(drop=True); nxt = main.onset.shift(-1)
    nap_after = [naps[(naps.onset > a) & (naps.onset < b)].asleep.sum() if pd.notna(b) else 0 for a, b in zip(main.wake, nxt)]
    q = run(nights=[dict(hrv=num(x.hrv), rhr=num(x.rhr), resp=num(x.resp), sleepPerf=num(x.sp), skinTemp=num(x.temp), tst=x.asleep * 60, inBed=x.inbed * 60,
                         efficiency=x.eff / 100, restorative=(x.deep + x.rem) * 60, deep=x.deep * 60, consistency=None if pd.isna(x.cons) else x.cons / 100,
                         creditedSleepMin=float(x.asleep + k)) for x, k in zip(main.itertuples(), nap_after)])
    at = lambda v, key: pd.Series([np.nan if z is None else z for z in v], main.onset).pipe(lambda z: z[~z.index.duplicated()]).reindex(key).values
    v = at(q['chargeOwnRest'], r.onset); rec['NOOP Charge (app path, own Rest)'] = v
    v0 = np.nan_to_num(v, nan=np.nanmedian(v)); rec['NOOP Charge + linear recalibration to the wearer'] = walk(lambda p, t: p[0] + p[1] * v0[t], y, [0, 1.], R0, 5, 10); rec["NOOP Charge on WHOOP's sleep performance"] = at(q['charge'], r.onset)
    add('Sleep need', 'NOOP', (at(q['needMin'], m.onset) - y_need)[S0:], 15, NS, ' min')
    owed = [None if a is None else a - 60 * h for a, h in zip(q['needMin'], q['needHours'])]
    add('Sleep debt', 'NOOP', (at(owed, m.onset) - y_debt)[S0:], 15, DS_, ' min')
    add('Sleep performance', 'NOOP Rest', (at(q['rest'], m.onset) - y_sp)[S0:], 2, 100)
    wz = run(workouts=[dict(hr=[[int(6 * j), int(round(v))] for j, v in enumerate(wk.hr[i])], maxHR=wk.mx[i]) for i in wi])['zones']
    add('HR zones', 'NOOP (zones are % of maximum HR, so not comparable)', [zerr(np.array(z) / sum(z) * 100, Zc[i]) for z, i in zip(wz, wi)], 5, 100, ' %')
    cyc = lambda hr, g, rest, mx: dict(hr=[[int(g * j), int(round(float(v)))] for j, v in enumerate(hr) if not np.isnan(v)], restingHR=float(rest), maxHR=float(mx))
    e = [np.nan if v is None else v * .21 for v in run(cycles=[cyc(wk.hr[i].astype(float), 6, wk.rest28[i], wk.mx[i]) for i in range(len(wk))])['effort']]
    add('Activity strain', 'NOOP Effort', (np.array(e) - yw)[W0:], .3, 21)
    e = []
    for a in range(0, nd, 40):
        e += run(cycles=[cyc(days.hr[i], 10, days.rhr[i] if pd.notna(days.rhr[i]) else days.rest28[i], days.mx[i]) for i in range(a, min(a + 40, nd))])['effort']
    e = np.array([np.nan if v is None else v * .21 for v in e]); add('Day strain', 'NOOP Effort', (e - yd)[D0:], .3, 21)
    g = np.isfinite(e); e2 = np.where(g, e, np.nanmedian(e)); add('Day strain', 'NOOP Effort + linear recalibration to the wearer', (walk(lambda p, t: p[0] + p[1] * e2[t], yd, [0, 1.], D0, .5) - yd)[D0:], .3, 21)
for k, v in rec.items():
    add('Recovery', k, (v - y)[R0:], 3, 100); add('Recovery, last 120 nights', k, (v - y)[LOCK:], 3, 100)

# ================================================================= constants on all data
al = np.arange(nm); rd = lambda v: [round(float(x), 6) for x in v]
CONST['recovery'] = dict(zip(['intercept', 'hrv_vs_7_nights', 'hrv_vs_7_nights_squared', 'sleep_performance', 'sleep_performance_below_65', 'median_7_below_median_30', 'hrv_vs_30_nights_squared', 'hrv_vs_30_nights_over_variability', 'sleep_consistency', 'log_hrv_variability'], rd(rec_fit(r.sp.values.astype(float), np.where(r.start >= ERA)[0]))))
CONST['sleep_performance'] = dict(zip(['amplitude', 'steepness', 'midpoint', 'per_consistency_point', 'per_efficiency_point', 'offset'], rd(fit(sp_new(xt), y_sp, SP0, al, 2))))
CONST['sleep_need'] = dict(zip(['baseline_min', 'baseline_drift_min_per_day', 'strain_factor', 'strain_power', 'strain_exponent'], rd(fit(parts, base, [470, 0, 9, -.3, .16], al, 2))), baseline_date=str(ERA.date()), debt_cap_min=127.8)
CONST['strain'] = dict(zip(['log_factor', 'load_factor', 'floor', 'steepness', 'threshold'], rd(curve_before(np.inf))), hr_max=hrmax_before(np.inf), threshold_softness=.015)
CONST['zones'] = dict(edges=EDGES.tolist(), rest='mean resting HR of the 28 previous nights')
json.dump(CONST, open(ROOT + '/constants.json', 'w'), indent=2)

# ================================================================= group averages for the graphs (no single night is written)
def groups(x, v, edges, pred=None, centre='mean'):
    q = pd.DataFrame(dict(x=x, y=v, p=np.nan if pred is None else pred)).dropna(subset=['x', 'y']); g = q.groupby(pd.cut(q.x, edges), observed=True)
    t = g.agg(x=('x', 'mean'), y=('y', centre), lo=('y', lambda k: k.quantile(.25)), hi=('y', lambda k: k.quantile(.75)), p=('p', 'mean'), n=('y', 'size'))
    return [{k: round(float(z[k]), 2) for k in t if not pd.isna(z[k])} for _, z in t[t.n >= 8].iterrows()]
pr_, pn_ = rec['latest, on its own sleep performance'], CONST['sleep_need']; t_ = np.arange(R0, n); wl = np.where(ok)[0]
load = Hw[wl] @ weight(CONST['strain']['steepness'], CONST['strain']['threshold'])
json.dump(dict(
    recovery_hrv=groups((np.exp(B[t_]) - 1) * 100, y[t_], [-60, -20, -12, -6, -2, 2, 6, 12, 20, 80], pr_[t_]),
    recovery_sleep=groups(r.sp.values[t_], y[t_], [0, 50, 60, 65, 70, 75, 80, 85, 100], pr_[t_]),
    need_strain=groups(st_, base - pn_['baseline_min'] - pn_['baseline_drift_min_per_day'] * (m.onset - ERA).dt.days.values, [0, 5, 7, 9, 11, 13, 15, 17, 21], centre='median'),
    workout_load=groups(load, yw[wl], np.r_[-1, np.unique(np.quantile(load, np.arange(.1, 1, .1))), 1e9])), open(ROOT + '/docs/groups.json', 'w'), indent=1)

order = ['Recovery', 'Recovery, last 120 nights', 'Sleep performance', 'Sleep need', 'Sleep debt', 'Day strain', 'Activity strain', 'HR zones']
out = ['| Score | Model | n | Mean error | % of scale | Within | Bias |', '|---|---|---:|---:|---:|---:|---:|']
for sc in order:
    for x in sorted((x for x in ROWS if x[0] == sc), key=lambda x: x[3]):
        out.append(f'| {sc} | {x[1]} | {x[2]} | {x[3]:.2f}{x[8]} | {x[4]:.1f} % | {x[5]:.0f} % (±{x[6]:g}) | {x[7]:+.2f} |')
rng = np.random.default_rng(0); out += ['', 'Paired bootstrap, 95 % interval of (error of the other formula − error of latest); above 0 means latest is closer:', '']
for sc, new in (('Recovery', 'latest, on its own sleep performance'), ('Recovery, last 120 nights', 'latest, on its own sleep performance'), ('Sleep performance', 'latest, on its own sleep need'),
                ('Sleep need', 'latest: drifting baseline, refit strain term, SP > 74 debt switch'), ('Sleep debt', 'latest: SP > 74 switch, on its own sleep need'), ('Day strain', 'latest, heart rate only: workout curve + Apple Watch gap correction'),
                ('Activity strain', 'latest: floor + a ln(1 + b x cardiovascular load)'), ('HR zones', 'latest: 40/60/70/80/90 % of reserve, rest = 28-night mean')):
    for (s2, nme), e in RAW.items():
        if s2 == sc and not nme.startswith('latest'):
            d_ = e - RAW[sc, new]; d_ = d_[~np.isnan(d_)]
            bl = 7; st = rng.integers(0, len(d_) - bl + 1, (4000, len(d_) // bl)); bs = d_[(st[..., None] + np.arange(bl))].mean((1, 2))
            out.append(f'- {sc} vs {nme}: {np.percentile(bs, 2.5):+.2f} to {np.percentile(bs, 97.5):+.2f}')
open(ROOT + '/results.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out)); print(json.dumps(CONST, indent=1))
