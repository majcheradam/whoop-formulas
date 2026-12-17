"""Scores every night and day NOOP recorded, from a NOOP backup (.noopbak). Standard library only, nothing leaves your computer.

    python3 score.py my-backup.noopbak            recovery, sleep performance, asleep duration, sleep need, day strain
    python3 score.py my-backup.noopbak --check    mean error of recovery and sleep performance against the WHOOP scores
                                                  you imported into NOOP
    --hr-max 185                                  your maximum heart rate (default: the one set in NOOP, else 208 - 0.7 x your age in NOOP)

Inputs: heart rate, HRV, resting heart rate and sleep come from NOOP. Earlier WHOOP nights you imported only serve as history.
Sleep consistency is not in NOOP, so every night uses the mean of your last 30 imported WHOOP nights (80 % if there are none).
Where the cycle before is unknown, its strain counts as 9 and sleep debt as 0. A night without HRV gets no recovery.
"""
import argparse, json, os, sqlite3, tempfile, zipfile
from datetime import datetime
from statistics import mean
from formulas import K, recovery, sleep_debt, sleep_need, sleep_performance, strain

# NOOP's device ids: 'my-whoop' holds strap data and imported WHOOP history; a strap added again in the app gets its own 'whoop-...' id.
# What NOOP computed itself is under the same id plus '-noop'.
STRAP = "(deviceId = 'my-whoop' or deviceId like 'whoop-%') and deviceId not like '%-noop'"
OWN = "(deviceId = 'my-whoop-noop' or deviceId like 'whoop-%-noop')"
local = datetime.fromtimestamp


def read(path):
    """Copies what the scores need out of the backup."""
    with tempfile.TemporaryDirectory() as tmp:
        settings = {}
        if zipfile.is_zipfile(path):
            z = zipfile.ZipFile(path)
            if 'settings.json' in z.namelist(): settings = json.loads(z.read('settings.json'))
            path = z.extract('noop-backup.sqlite', tmp)
        db = sqlite3.connect(path)
        q = lambda sql: db.execute(sql).fetchall()
        whoop = {}
        for day, key, value in q(f"select day, key, value from metricSeries where {STRAP} order by day, deviceId = 'my-whoop'"): whoop.setdefault(day, {})[key] = value
        found = q(f'select coalesce(startTsAdjusted, startTs), endTs, efficiency, restingHr, avgHrv from sleepSession where {OWN} and efficiency > 0')
        sleeps = []                                            # the same sleep can be stored under two ids: keep the longest of any that overlap
        for s in sorted(found, key=lambda s: s[0] - s[1]):
            if all(s[1] <= k[0] or s[0] >= k[1] for k in sleeps): sleeps.append(s)
        sleeps.sort()
        hr = q(f'select ts / 10, avg(bpm) from hrSample where {STRAP} group by 1 order by 1')      # 10-second means
        db.close()
    return settings, whoop, sleeps, hr


def cycle_strain(hr, start, end, rest, hr_max):
    """Day strain of one cycle, from one sleep onset to the next (Unix seconds). None when less than 80 % of it has heart rate."""
    beats = [v for t, v in hr if start <= t * 10 < end]
    return strain(beats, (end - start) / 60, rest, hr_max) if len(beats) * 10 > .8 * (end - start) else None


def score(whoop, sleeps, hr, hr_max):
    """One dict per night NOOP recorded, for the longest sleep that ended on that date; the other sleeps count as naps.
    Recovery is None until 10 earlier nights have HRV, and on nights without HRV."""
    asleep = lambda s: (s[1] - s[0]) / 60 * s[2]
    nights = {}
    for s in sleeps: nights.setdefault(local(s[1]).date(), []).append(s)
    main = [max(v, key=asleep) for _, v in sorted(nights.items())]
    if not main: return []
    first = str(local(main[0][1]).date()); past = [v for d, v in whoop.items() if d < first]
    hrv, rhr = [v['hrv'] for v in past if v.get('hrv')], [v['rhr'] for v in past if v.get('rhr')]
    regular = [v['sleep_consistency'] for v in past if v.get('sleep_consistency')][-30:]
    consistency = mean(regular) if regular else None          # NOOP has no WHOOP-style sleep consistency
    out, prev = [], None
    for i, s in enumerate(main):
        end = main[i + 1][0] if i + 1 < len(main) else (hr[-1][0] * 10 if hr else s[1])
        near = prev and s[0] - prev['end'] < 36 * 3600        # the cycle before is known
        nap = sum(asleep(n) for n in sleeps if near and prev['end'] <= n[0] < s[0])
        need = sleep_need(local(s[0]).date(), prev['strain'] if near and prev['strain'] else 9, sleep_debt(prev['need'], prev['asleep'], prev['sleep']) if near else 0, nap)
        sp = sleep_performance(asleep(s), need, consistency, s[2] * 100)
        rest = mean(rhr[-28:]) if rhr else s[3]                # None when no night so far has a resting heart rate
        prev = dict(day=local(s[1]).date(), end=s[1], asleep=asleep(s), need=need, sleep=sp, recovery=recovery(s[4], sp, hrv, consistency) if s[4] and len(hrv) >= 10 else None,
                    strain=cycle_strain(hr, s[0], end, rest, hr_max) if rest and end - s[0] < 36 * 3600 else None, open=i + 1 == len(main))
        out.append(prev)
        if s[4]: hrv.append(s[4])
        if s[3]: rhr.append(s[3])
    return out


def check(whoop):
    """(score, nights, mean absolute error in points) against the imported WHOOP scores, from 5 May 2025 on.
    Inputs are WHOOP's own HRV, sleep and sleep need, so this checks the formulas and not NOOP's measurements."""
    hrv, rec, slp = [], [], []
    for day, v in whoop.items():
        if not v.get('hrv'): continue
        if day < '2025-05-05': hrv.append(v['hrv']); continue      # WHOOP scored sleep differently before this date
        need, cons, sp, asleep, eff = (v.get(k) for k in ('sleep_need_min', 'sleep_consistency', 'sleep_performance', 'sleep_total_min', 'sleep_efficiency'))
        if sp and need and asleep and eff: slp.append(abs(sleep_performance(asleep, need, cons, eff) - sp))
        if sp and v.get('recovery') and len(hrv) >= 30: rec.append(abs(recovery(v['hrv'], sp, hrv, cons) - v['recovery']))
        hrv.append(v['hrv'])
    return [(n, len(e), mean(e)) for n, e in (('Recovery', rec), ('Sleep performance', slp)) if e]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Recovery, sleep performance, sleep need and day strain from a NOOP backup.')
    p.add_argument('backup'); p.add_argument('--check', action='store_true'); p.add_argument('--hr-max', type=float)
    a = p.parse_args()
    if not os.path.isfile(a.backup): p.error(f'no such file: {a.backup}')
    try: settings, whoop, sleeps, hr = read(a.backup)
    except (sqlite3.DatabaseError, KeyError, ValueError, zipfile.BadZipFile): p.error(f'{a.backup} is not a NOOP backup this script can read')
    if a.check:
        rows = check(whoop)
        if not rows: raise SystemExit('No WHOOP scores in this backup. Import your WHOOP export into NOOP first, then back up again.')
        print('Mean error against your WHOOP scores, in points on the 0-100 scale:')
        for name, n, e in rows: print(f'  {name:18s} {e:4.1f}   ({n} nights)')
        raise SystemExit
    age = settings.get('profile.age')
    hr_max = a.hr_max or settings.get('profile.hrMax') or (208 - .7 * age if age else K['strain']['hr_max'])
    days = score(whoop, sleeps, hr, hr_max)
    if not days: raise SystemExit('NOOP has not recorded a full night in this backup yet.')
    hm = lambda m: f'{int(m // 60)}h{int(m % 60):02d}'
    print('Night ending   Recovery   Sleep performance   Asleep   Sleep need   Day strain')
    for d in days:
        r = '   –' if d['recovery'] is None else f"{d['recovery']:3.0f}%"; s = '   –' if d['strain'] is None else f"{d['strain']:4.1f}"
        print(f"{d['day']}     {r:>8s}   {d['sleep']:16.0f}%   {hm(d['asleep']):>6s}   {hm(d['need']):>10s}   {s:>10s}{' so far' if d['open'] and d['strain'] else ''}")
    print(f'\nMaximum heart rate used: {hr_max:.0f} bpm. Change it with --hr-max.')
