"""Build per-cycle and per-workout heart rate from the wearer's Apple Health export (run extract.py into cache/me first).

WHOOP writes its own HR to Apple Health during workouts (one sample per 6 s); the Apple Watch covers the rest of the day.
Writes cache/me/days.pkl (10 s grid, WHOOP HR where present, Apple Watch interpolated over gaps up to 30 min otherwise)
and cache/me/workouts.pkl (raw WHOOP HR samples per WHOOP workout).
"""
from load import *
G = 10
h = pd.read_csv(CACHE + 'me/hr.csv'); h['t'] = pd.to_datetime(h.start, format='%Y-%m-%d %H:%M:%S %z', utc=True)
h['s'] = (h.t - pd.Timestamp(0, tz='UTC')).dt.total_seconds()
get = lambda m: h[m].sort_values('s').drop_duplicates('s')
W, A = get(h.source == 'WHOOP'), get(h.source.str.contains(r'Apple\sWatch'))
ws, wv, as_, av = W.s.values, W.value.values, A.s.values, A.value.values
secs = lambda t, tz: (pd.to_datetime(t) - pd.Timestamp(0)).dt.total_seconds() - tz.str.extract(r'UTC([+-]\d+)')[0].astype(int) * 3600

def series(ts, v, a, b, mx):
    g = np.arange(a, b, G); i, j = np.searchsorted(ts, [a - mx, b + mx]); t, x = ts[i:j], v[i:j]
    if len(t) < 2: return np.full(len(g), np.nan)
    y = np.interp(g, t, x); k = np.clip(np.searchsorted(t, g), 1, len(t) - 1)
    y[(t[k] - t[k - 1] > mx) | (g < t[0]) | (g > t[-1])] = np.nan
    return y

c = cycles().drop_duplicates('start').reset_index(drop=True)
c['rest28'] = c.rhr.shift(1).rolling(28, min_periods=3).mean()   # WHOOP's resting HR for zones and strain: mean of the 28 previous nights
c['a'], c['b'] = secs(c.start, c.tz), secs(c.end, c.tz)
d = c.dropna(subset=['b', 'strain', 'rest28']).copy()
hr, isw = [], []
for a, b in zip(d.a, d.b):
    x, y = series(ws, wv, a, b, 30), series(as_, av, a, b, 1800)
    isw.append(~np.isnan(x)); hr.append(np.where(np.isnan(x), y, x).astype(np.float32))
d['hr'], d['isw'] = hr, isw; d['cov'] = [np.mean(~np.isnan(x)) for x in hr]
d[['start', 'a', 'b', 'strain', 'rest28', 'rhr', 'avghr', 'maxhr', 'cov', 'hr', 'isw']].to_pickle(CACHE + 'me/days.pkl')
w = workouts()
tz = w['Cycle timezone']; w['a'], w['b'] = secs(w['Workout start time'], tz), secs(w['Workout end time'], tz)
w['hr'] = [wv[slice(*np.searchsorted(ws, [a, b + 1]))] for a, b in zip(w.a, w.b)]; w['min'] = (w.b - w.a) / 60
w['cov'] = [len(x) / m / 10 for x, m in zip(w.hr, w['min'])]
w['rest28'] = w['Cycle start time'].map(c.set_index('start').rest28)
w = w.rename(columns={'Activity Strain': 'strain', 'Activity name': 'act', **{f'HR Zone {i} %': f'z{i}' for i in range(1, 6)}})
w.sort_values('a')[['a', 'b', 'min', 'act', 'strain', 'rest28', 'cov', 'hr'] + [f'z{i}' for i in range(1, 6)]].to_pickle(CACHE + 'me/workouts.pkl')
print(len(d), 'cycles,', (d['cov'] > .8).sum(), 'with > 80 % HR;', len(w), 'workouts,', w['cov'].between(.95, 1.05).sum(), 'with full WHOOP HR')
