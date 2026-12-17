"""How much sparse heart rate changes strain, tested on a friend's Garmin data. It has no WHOOP scores, so it cannot measure accuracy against WHOOP.

1. Sampling: score the friend's per-second Garmin activities, then score them again thinned to one sample per 2.5 min, the rate the Apple
   Watch gives at rest. The gap is error caused only by sparse heart rate.
2. Plausibility: day strain on the friend's full days of data with the friend's own resting and maximum HR.
    pip install fitdecode; python extract.py data/<friend's export>/export.xml cache/friend; python transfer_friend.py
"""
import glob, sys
import fitdecode
from load import *
from formulas import strain, workout_zones
rng = np.random.default_rng(0)
rr = pd.read_csv(CACHE + 'friend/rhr.csv'); rr = rr.assign(d=pd.to_datetime(rr.start.str[:10])).groupby('d').value.mean().sort_index()
rest28 = lambda d: rr[rr.index < d].tail(28).mean()
acts, mx = [], []
for f in sorted(glob.glob(ROOT + '/data/*Garmin-FIT*/ACTIVITY/*')):
    t, h = [], []
    with fitdecode.FitReader(f, check_crc=fitdecode.CrcCheck.DISABLED, error_handling=fitdecode.ErrorHandling.IGNORE) as r:
        for m in r:
            if not isinstance(m, fitdecode.FitDataMessage): continue
            if m.name == 'record' and m.has_field('heart_rate') and m.get_value('heart_rate'): t.append(m.get_value('timestamp')); h.append(m.get_value('heart_rate'))
            if m.name == 'time_in_zone' and m.has_field('max_heart_rate') and m.get_value('max_heart_rate'): mx.append(m.get_value('max_heart_rate'))
    if len(h) > 300: acts.append((pd.Timestamp(t[0]).tz_localize(None), np.array([(x - t[0]).total_seconds() for x in t]), np.array(h, float)))
HM = float(sys.argv[1]) if len(sys.argv) > 1 else float(np.median(mx)); print(len(acts), 'activities, max HR setting', HM, '| highest seen', max(a[2].max() for a in acts))
E = []
for d, s, h in acts:
    g = np.arange(0, s[-1], 5.); full = np.interp(g, s, h); mins = s[-1] / 60; rest = rest28(d)
    if mins < 10 or np.isnan(rest): continue
    k = np.arange(rng.uniform(0, 150), s[-1], 150.); thin = np.interp(g, k, np.interp(k, s, h)) if len(k) > 1 else full * np.nan
    E.append((d, mins, strain(full, mins, rest, HM), strain(thin, mins, rest, HM), np.abs(np.subtract(workout_zones(full, rest, HM), workout_zones(thin, rest, HM))).sum() / 2))
E = pd.DataFrame(E, columns='d min full thin zone'.split()).dropna(); e = E.thin - E.full
print(f'{len(E)} activities: thinning to 2.5 min moves strain by {e.abs().mean():.2f} on average (p90 {e.abs().quantile(.9):.2f}, bias {e.mean():+.2f}) and {E.zone.mean():.1f} % of zone time')
h = pd.read_csv(CACHE + 'friend/hr.csv'); h = h[h.source == 'Connect']; h['t'] = pd.to_datetime(h.start.str[:19]); h = h[h.t >= '2024-01-01'].sort_values('t').drop_duplicates('t')
R = []
for d, q in h.groupby(h.t.dt.normalize()):
    s = (q.t - d).dt.total_seconds().values; g = np.arange(0, 86400, 60.)
    if len(s) < 200 or np.diff(np.r_[0, s, 86400]).max() > 3 * 3600 or np.isnan(rest28(d)): continue
    R.append((d, strain(np.interp(g, s, q.value.values), 1440, rest28(d), HM), rest28(d), len(s)))
R = pd.DataFrame(R, columns='d strain rest n'.split()); print(len(R), 'full days; samples/day', R.n.median(), '; resting HR', R.rest.median().round(1)); print('day strain percentiles', R.strain.quantile([.05, .25, .5, .75, .95]).round(1).to_dict(), '| capped at 21:', (R.strain >= 21).sum())
act = set(E.d.dt.normalize()); z = R[R.d >= E.d.min().normalize()]; print('days with a recorded activity', z[z.d.isin(act)].strain.mean().round(1), '| without', z[~z.d.isin(act)].strain.mean().round(1), len(z))
