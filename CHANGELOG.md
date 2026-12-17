# Changelog

Mean error against WHOOP's own scores, on one wearer. Walk-forward: every prediction comes from a formula fitted only on earlier data
(except the Apple Watch gap correction, see 26.1217.1).
[results.md](results.md) has every variant. Versions are `YY.MDD.n`: year, month and day, number of the release that day.

| Score | 26.1216.1 (first) | 26.1217.7 (now) | Error reduced by | wearable5.0 refit to the wearer |
|---|---:|---:|---:|---:|
| Recovery (points of 100) | 5.38 | **4.34** | 19 % | 9.76 |
| Sleep performance (points of 100) | 1.88 | **1.58** | 16 % | 2.13 |
| Sleep need (minutes) | 6.5 | **3.2** | 50 % | 5.5 |
| Sleep debt (minutes) | not measured | **2.0** | – | 3.1 |
| Day strain, heart rate only (points of 21) | 1.23 | **1.10** | 10 % | 1.43 |
| Activity strain (points of 21) | 0.23 | **0.23** | – | 0.39 |
| HR zones (share of time in the wrong zone) | 3.2 % | **3.2 %** | – | 4.2 % |

## 26.1217.7: fixes from a review

- `score.py` finds nights and heart rate of a strap that was added again in NOOP (it has its own device id).
- `score.py` no longer counts a night without HRV as a nap, which could make the next sleep need far too low. Such a night now shows no recovery.
- `score.py` uses the maximum heart rate set in NOOP, skips incomplete nights in `--check` and explains when a file is not a NOOP backup.
- NOOP's HR zones are no longer compared: they are a share of maximum heart rate, WHOOP's of heart rate reserve.
- README and methods say that the Apple Watch gap correction was learned from later data, and that the chart shows wearable5.0 refitted.
- Added the MIT license.
- The formulas, constant values and errors are unchanged.

## 26.1217.6: sleep debt measured on its own

- New comparison: sleep debt error is 2.0 min, against 3.1 for wearable5.0 and 39.0 for NOOP. It was already part of sleep need.
- README has separate formulas for sleep debt and HR zones.
- The formulas, constant values and other errors are unchanged.

## 26.1217.5: WHOOP's own words

- Terms now follow WHOOP's: cycle, activity strain, HR zones, intensity, cardiovascular load, asleep duration. [GLOSSARY.md](GLOSSARY.md) defines them.
- Corrected: the main sleep is the one WHOOP or the wearer marks as such, not always the longest.
- The formulas, constant values and errors are unchanged.

## 26.1217.4: exact definitions

- README, docs and code now define every input and unit. Constants have descriptive names, such as `hrv_vs_7_nights` instead of `a_hrv7`.
- The formulas, constant values and errors are unchanged.

## 26.1217.3: score straight from a NOOP backup

- `score.py` turns a `.noopbak` file into recovery, sleep performance, sleep need and day strain, with no other input. `--check` compares with imported WHOOP scores.
- The formulas and their accuracy are unchanged.

## 26.1217.2: HRV variability

- Recovery 4.63 → 4.34. New input: HRV variability, the standard deviation of ln(HRV) over the last 30 nights. The higher it is, the lower the recovery.
- It replaces the plain term for tonight's HRV against the 30-night median, so the formula has the same number of terms.

## 26.1217.1: Apple Watch gap correction

- Day strain 1.23 → 1.10. Per-second strap heart rate from a NOOP backup showed what the watch misses between readings
  (`watch_gaps.py`); that is now added back. That strap data is from December 2026, after the days scored, and contains no WHOOP score.
- The strain curve is now fitted on workouts only and never sees a day strain.

## 26.1216.3: four new recovery terms

Recovery 5.11 → 4.63 (last 120 nights: 5.16 → 4.70).

| Term added, in order | Recovery error after |
|---|---:|
| How far the 7-night HRV median is below the 30-night median | 4.97 |
| Square of ln(tonight's HRV / 30-night median) | 4.84 |
| ln(tonight's HRV / 30-night median) divided by HRV variability | 4.71 |
| Sleep consistency | 4.63 |

## 26.1216.2: nap bug fixed

- Two long sleeps labelled as naps were credited to the wrong night.
- Recovery 5.38 → 5.11, sleep performance 1.88 → 1.58, sleep need 6.5 → 3.2 min.
- This corrected a mistake in `evaluate.py` and is not a finding about WHOOP. It also improved wearable5.0's results.

## 26.1216.1: first full comparison

- HR zones use the mean resting heart rate of the 28 nights before: 3.2 % error, against 4.2 % for wearable5.0 refit.
- Strain uses one logarithmic curve for activity strain and day strain: error 0.23 on workouts, against 0.39 for wearable5.0 refit.
- Recovery has an extra penalty when sleep performance is below 65 %: 6.2 → about 5.6 on the nights used for development.

## Tried, not kept

| Idea | Result |
|---|---|
| Resting HR, respiration, skin temperature or SpO2 in recovery | Little or no gain |
| Machine learning for recovery | No clear gain over the formula |
| Steps and active energy to fill watch gaps | Day strain 1.105 → 1.098, too small to keep |
| Fitting only on data from September 2025 on | No consistent gain |
| Finding when WHOOP charges 1/2 and when 9/14 of missing sleep as debt | Best rule is right on about 75 % of nights |
| Finding when WHOOP changes your maximum heart rate | Not solved |

## How sure

- **Most solid:** HR zones and activity strain, which use WHOOP's own heart rate.
- **Good:** the recovery terms of 26.1216.3, chosen without the last 120 nights and confirmed on them.
- **Less certain:** 26.1217.1 and 26.1217.2 were chosen on the same days they are measured on, so the real gains may be a bit smaller.
- **Unknown:** whether any of this carries over to another wearer.
