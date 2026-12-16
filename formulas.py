"""WHOOP score approximations: Recovery, Sleep performance, Sleep need, Strain (day or workout) and workout zones.

Standard library only. Constants come from constants.json (written by evaluate.py) and were fitted on one wearer.
Out-of-sample accuracy is in results.md.
"""
import json
import math
import os
import statistics
from datetime import date

K = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'constants.json')))


def recovery(hrv: float, sleep_perf: float, past_hrv: list, consistency: float = None) -> float:
    """hrv: tonight's RMSSD (ms). past_hrv: earlier nights, oldest first (at least 10, ideally 30).
    consistency: WHOOP's sleep consistency %; 0 or missing counts as 80."""
    p, lh, past = K['recovery'], math.log(hrv), [math.log(h) for h in past_hrv[-30:]]
    a, b = lh - statistics.median(past[-7:]), lh - statistics.median(past)
    s, spread = (sleep_perf - 75) / 10, max(statistics.stdev(past), 1e-3)   # spread: how unstable HRV has been lately
    z = (p['b0'] + p['a_hrv7'] * a + p['e_hrv7_sq'] * a * a + p['d_sp'] * s + p['f_sp_below_65'] * min(s + 1, 0)
         + p['g_trend'] * max(b - a, 0) + p['h_hrv30_sq'] * b * b + p['i_hrv30_z'] * b / spread + p['k_log_spread'] * math.log(spread / .15)
         + p['j_consistency'] * ((consistency or 80) - 60) / 20)
    return 100 / (1 + math.exp(-z))


def sleep_performance(asleep_min: float, need_min: float, consistency: float, efficiency: float) -> float:
    """Sleeping past the need earns nothing. Consistency 0 or missing counts as 80, like WHOOP before it has history."""
    p = K['sleep_performance']
    x = min(asleep_min / need_min, 1.0)
    v = p['amp'] / (1 + math.exp(-p['k'] * (x - p['x0']))) + p['w_consistency'] * (consistency or 80) + p['w_efficiency'] * efficiency + p['offset']
    return max(0.0, min(100.0, v))


def sleep_debt(prev_need_min: float, prev_asleep_min: float, prev_sleep_perf: float) -> float:
    """Debt carried from the last main sleep. The shortfall and cap are solid; the 1/2 or 9/14 switch is right ~75 % of the time."""
    f = 9 / 14 if prev_sleep_perf > 74 else 0.5
    return max(0.0, min(K['sleep_need']['debt_cap_min'], math.floor(f * (prev_need_min - prev_asleep_min))))


def sleep_need(onset: date, prev_day_strain: float, debt_min: float, nap_asleep_min: float = 0) -> float:
    p, s = K['sleep_need'], max(prev_day_strain, 0.1)
    return (p['base_min'] + p['drift_min_per_day'] * (onset - date.fromisoformat(p['base_date'])).days
            + p['strain_a'] * s ** p['strain_b'] * math.exp(p['strain_c'] * s) + debt_min - nap_asleep_min)


def reserve(hr: float, rest: float, hr_max: float = None) -> float:
    """Share of heart-rate reserve. rest: mean resting HR of the 28 previous nights, which is what WHOOP uses."""
    return (hr - rest) / ((hr_max or K['strain']['hr_max']) - rest)


def strain(hr: list, minutes: float, rest: float, hr_max: float = None) -> float:
    """Strain of a workout or of a whole cycle: the same curve. hr: evenly spaced samples covering `minutes`."""
    p, load = K['strain'], 0.0
    for h in hr:
        x = max(-0.29, min(1.1, reserve(h, rest, hr_max)))
        load += math.exp(p['k'] * (x - 0.5)) / (1 + math.exp(-max(-50, min(50, (x - p['x0']) / p['softness']))))
    return max(0.0, min(21.0, p['c'] + p['a'] * math.log1p(p['b'] * load / len(hr) * minutes)))


def workout_zones(hr: list, rest: float, hr_max: float = None) -> list:
    """Percent of samples in WHOOP zones 0-5: edges at 40/60/70/80/90 % of heart-rate reserve."""
    z = [0] * 6
    for h in hr:
        z[sum(reserve(h, rest, hr_max) >= e for e in K['zones']['edges'])] += 100 / len(hr)
    return z


if __name__ == '__main__':
    print('recovery', round(recovery(55, 85, [48, 50, 47, 52, 49, 51, 50] * 5), 1))
    print('sleep performance', round(sleep_performance(450, 500, 60, 92), 1))
    d = sleep_debt(510, 420, 70); print('debt', d, 'need', round(sleep_need(date(2026, 12, 1), 12.0, d), 1))
    print('strain, quiet day', round(strain([65] * 1440, 1440, 63), 1), '| with 60 min at 160 bpm', round(strain([65] * 1380 + [160] * 60, 1440, 63), 1))
    print('zones, 30 min ramp', [round(v) for v in workout_zones(list(range(100, 190)), 63)])
