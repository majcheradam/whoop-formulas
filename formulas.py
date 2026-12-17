"""Formulas that approximate five WHOOP scores: recovery, sleep performance, sleep need, strain (day and activity) and HR zones.

Standard library only. The constants are in constants.json, written by evaluate.py and fitted on one wearer.
results.md has the error against WHOOP on data each formula had not been fitted on.

Terms, as used in every function (GLOSSARY.md has them all; they are WHOOP's own words where WHOOP has one):
  HRV                nightly RMSSD in ms, as WHOOP reports it
  resting HR         WHOOP's nightly resting heart rate in bpm
  main sleep         the sleep WHOOP (or the wearer, correcting WHOOP) marks as the night's sleep; naps are marked as naps
  asleep duration    light + deep + REM minutes, without time awake in bed
  sleep performance  WHOOP's 0-100 % sleep score
  sleep consistency  WHOOP's 0-100 % score for how similar bed and wake times are over 4 days
  sleep efficiency   share of the time in bed spent asleep, in %
  cycle              WHOOP's day: from falling asleep to falling asleep the next night
"""
import json
import math
import os
import statistics
from datetime import date

K = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'constants.json')))


def recovery(hrv: float, sleep_perf: float, past_hrv: list, consistency: float = None) -> float:
    """Recovery in %, 0-100.

    hrv          tonight's HRV, ms
    sleep_perf   tonight's sleep performance, %
    past_hrv     HRV of the nights before tonight, oldest first; the last 30 are used (give at least 10)
    consistency  tonight's sleep consistency, %; None or 0 counts as 80
    """
    k, past = K['recovery'], [math.log(h) for h in past_hrv[-30:]]
    vs_7 = math.log(hrv) - statistics.median(past[-7:])      # ln(tonight / median of the last 7 nights)
    vs_30 = math.log(hrv) - statistics.median(past)          # ln(tonight / median of the last 30 nights)
    variability = max(statistics.stdev(past), 1e-3)          # standard deviation of ln(HRV) over the last 30 nights
    sleep = (sleep_perf - 75) / 10                           # sleep performance in steps of 10 points from 75 %
    z = (k['intercept']
         + k['hrv_vs_7_nights'] * vs_7 + k['hrv_vs_7_nights_squared'] * vs_7 * vs_7
         + k['hrv_vs_30_nights_squared'] * vs_30 * vs_30 + k['hrv_vs_30_nights_over_variability'] * vs_30 / variability
         + k['median_7_below_median_30'] * max(vs_30 - vs_7, 0)      # vs_30 - vs_7 = ln(7-night median / 30-night median)
         + k['log_hrv_variability'] * math.log(variability / .15)
         + k['sleep_performance'] * sleep + k['sleep_performance_below_65'] * min(sleep + 1, 0)
         + k['sleep_consistency'] * ((consistency or 80) - 60) / 20)
    return 100 / (1 + math.exp(-z))


def sleep_performance(asleep_min: float, need_min: float, consistency: float, efficiency: float) -> float:
    """Sleep performance in %, 0-100.

    asleep_min   minutes asleep in the main sleep; minutes beyond need_min add nothing
    need_min     that night's sleep need, minutes
    consistency  sleep consistency, %; None or 0 counts as 80, like WHOOP before it has history
    efficiency   sleep efficiency, %
    """
    k = K['sleep_performance']
    share = min(asleep_min / need_min, 1.0)
    v = (k['amplitude'] / (1 + math.exp(-k['steepness'] * (share - k['midpoint'])))
         + k['per_consistency_point'] * (consistency or 80) + k['per_efficiency_point'] * efficiency + k['offset'])
    return max(0.0, min(100.0, v))


def sleep_debt(prev_need_min: float, prev_asleep_min: float, prev_sleep_perf: float) -> float:
    """Minutes of sleep debt carried into tonight from the previous main sleep.

    Debt is a share of (need - asleep), rounded down to a whole minute and capped at 127.8. The share is 9/14 when the previous
    sleep performance was above 74 %, else 1/2. That switch picks the share WHOOP used on about 75 % of nights; WHOOP's own rule is unknown.
    """
    share = 9 / 14 if prev_sleep_perf > 74 else 0.5
    return max(0.0, min(K['sleep_need']['debt_cap_min'], math.floor(share * (prev_need_min - prev_asleep_min))))


def sleep_need(onset: date, prev_day_strain: float, debt_min: float, nap_asleep_min: float = 0) -> float:
    """Sleep need for tonight, in minutes.

    onset            date of falling asleep; the baseline drifts slowly with it
    prev_day_strain  strain of the cycle that ends at this sleep, 0-21
    debt_min         from sleep_debt()
    nap_asleep_min   minutes asleep in naps since the previous main sleep
    """
    k, s = K['sleep_need'], max(prev_day_strain, 0.1)
    baseline = k['baseline_min'] + k['baseline_drift_min_per_day'] * (onset - date.fromisoformat(k['baseline_date'])).days
    from_strain = k['strain_factor'] * s ** k['strain_power'] * math.exp(k['strain_exponent'] * s)
    return baseline + from_strain + debt_min - nap_asleep_min


def reserve(hr: float, rest: float, hr_max: float = None) -> float:
    """Intensity: share of heart rate reserve, 0 at resting heart rate and 1 at maximum.

    rest    mean resting HR of the 28 nights before, bpm
    hr_max  maximum heart rate, bpm; default is the fitted wearer's
    """
    return (hr - rest) / ((hr_max or K['strain']['hr_max']) - rest)


def strain(hr: list, minutes: float, rest: float, hr_max: float = None) -> float:
    """Activity strain of a workout or day strain of a cycle, 0-21: both use the same curve. Muscular load is not modelled.

    hr       evenly spaced heart-rate samples, bpm, covering the whole of `minutes`
    minutes  length of the workout or cycle
    rest, hr_max  as in reserve()
    """
    k, load = K['strain'], 0.0
    for h in hr:
        x = max(-0.29, min(1.1, reserve(h, rest, hr_max)))
        counts = 1 / (1 + math.exp(-max(-50, min(50, (x - k['threshold']) / k['threshold_softness']))))   # about 0 below the threshold, 1 above
        load += math.exp(k['steepness'] * (x - 0.5)) * counts      # cardiovascular load per minute: 1 at 50 % intensity
    load *= minutes / len(hr)
    return max(0.0, min(21.0, k['floor'] + k['log_factor'] * math.log1p(k['load_factor'] * load)))


def workout_zones(hr: list, rest: float, hr_max: float = None) -> list:
    """Percent of samples below zone 1 and in WHOOP's HR zones 1-5. The zones start at 40/60/70/80/90 % of heart rate reserve."""
    z = [0] * 6
    for h in hr:
        z[sum(reserve(h, rest, hr_max) >= e for e in K['zones']['edges'])] += 100 / len(hr)
    return z


if __name__ == '__main__':
    print('recovery', round(recovery(55, 85, [48, 50, 47, 52, 49, 51, 50] * 5), 1), '%')
    print('sleep performance', round(sleep_performance(450, 500, 60, 92), 1), '%')
    d = sleep_debt(510, 420, 70); print('sleep debt', d, 'min | sleep need', round(sleep_need(date(2026, 12, 1), 12.0, d), 1), 'min')
    print('strain: 24 h at 65 bpm', round(strain([65] * 1440, 1440, 63), 1), '| with 60 min of it at 160 bpm', round(strain([65] * 1380 + [160] * 60, 1440, 63), 1))
    print('percent below zone 1 and in zones 1-5, 100 to 189 bpm ramp', [round(v) for v in workout_zones(list(range(100, 190)), 63)])
