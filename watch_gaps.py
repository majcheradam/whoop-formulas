"""What the Apple Watch's sparse heart rate misses between samples, learned from per-second strap HR in a NOOP backup.

Full strap days are thinned to the sampling times of real Apple Watch days, interpolated again, and compared with the original.
Writes watch_gaps.json: 25 quantiles of (true - interpolated), as a share of heart rate reserve, per distance to the nearest sample
and per heart-rate level. No WHOOP score is used.
    python watch_gaps.py data/<backup>.noopbak
"""
import glob, json, sqlite3, sys, tempfile, zipfile
from load import *
NEAR, LEVEL, Q = [0, 15, 60, 150, 300, 600, 1e9], [-9, .05, .12, .2, .3, .45, 9], (np.arange(25) + .5) / 25
with tempfile.TemporaryDirectory() as tmp:
    z = zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob(ROOT + '/data/*.noopbak'))[-1])
    con = sqlite3.connect(z.extract('noop-backup.sqlite', tmp)); x = pd.read_sql('select ts, bpm from hrSample order by ts', con).drop_duplicates('ts'); con.close()
day = x.ts // 86400; n = day.value_counts(); keep = sorted(n[n > .9 * 86400].index)
full = [pd.Series(g.bpm.values, g.ts.values - k * 86400).reindex(np.arange(86400)).interpolate(limit=60).values for k, g in x.groupby(day) if k in keep]
rest = float(cycles().rhr.dropna().tail(28).mean()); mx = json.load(open(ROOT + '/constants.json'))['strain']['hr_max']
h = pd.read_csv(CACHE + 'me/hr.csv'); h = h[h.source.str.contains(r'Apple\sWatch')]
s = np.unique((pd.to_datetime(h.start, format='%Y-%m-%d %H:%M:%S %z', utc=True) - pd.Timestamp(0, tz='UTC')).dt.total_seconds().values).astype(int)
grid, rows, rng = np.arange(5, 86400, 10), [], np.random.default_rng(1)
for k in range(s[-1] // 86400 - 200, s[-1] // 86400):
    t = s[(s >= k * 86400) & (s < (k + 1) * 86400)] - k * 86400
    if len(t) < 150: continue
    for i in rng.choice(len(full), 2, replace=False):
        v = full[i][t]; q, v = t[np.isfinite(v)], v[np.isfinite(v)]; j = np.clip(np.searchsorted(q, grid), 1, len(q) - 1)
        ok = (q[j] - q[j - 1] <= 1800) & (grid >= q[0]) & (grid <= q[-1]) & np.isfinite(full[i][grid])
        rows.append(np.c_[np.interp(grid, q, v), np.minimum(abs(grid - q[j]), abs(grid - q[j - 1])), full[i][grid]][ok])
r = np.concatenate(rows); a, b = np.digitize(r[:, 1], NEAR) - 1, np.digitize((r[:, 0] - rest) / (mx - rest), LEVEL) - 1; res = (r[:, 2] - r[:, 0]) / (mx - rest)
T = [[np.quantile(res[(a == i) & (b == j)], Q).round(5).tolist() if ((a == i) & (b == j)).sum() > 200 else [0.] * 25 for j in range(6)] for i in range(6)]
json.dump(dict(near_s=NEAR, level=LEVEL, quantiles=T), open(ROOT + '/watch_gaps.json', 'w')); print(len(full), 'strap days,', len(rows), 'thinned days,', len(r), 'points')
