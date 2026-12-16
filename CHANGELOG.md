# Changelog

Average error against WHOOP, walk-forward, on one wearer. Current numbers for every variant are in [results.md](results.md).

| Score | First version | Now | Error reduced by | wearable5.0 refit to the wearer |
|---|---:|---:|---:|---:|
| Recovery (points) | 5.38 | **4.34** | 19 % | 9.76 |
| Sleep performance (points) | 1.88 | **1.58** | 16 % | 2.13 |
| Sleep need (min) | 6.5 | **3.2** | 50 % | 5.5 |
| Day strain, heart rate only | 1.23 | **1.10** | 10 % | 1.43 |
| Workout strain | 0.23 | **0.23** | – | 0.39 |
| Workout zones (time in another zone) | 3.2 % | **3.2 %** | – | 4.2 % |

## v6: score straight from a NOOP backup (2026-12-17)

- `score.py` turns a `.noopbak` file into recovery, sleep and strain, with no other input. `--check` compares with imported WHOOP scores.
- The formulas and their accuracy are unchanged.

## v5: HRV stability (2026-12-17)

- Recovery 4.63 → 4.34. After weeks of unstable HRV (30-night spread), WHOOP scores lower; the formula now does too.
- The new term replaces the plain 30-night HRV term, so the formula has the same number of terms.

## v4: Apple Watch gap correction (2026-12-17)

- Day strain 1.23 → 1.10. Per-second strap heart rate from a NOOP backup showed what the watch misses between readings
  (`watch_gaps.py`); that is now added back.
- The strain curve is now fitted on workouts only and never sees a day score.

## v3: better recovery formula (2026-12-16)

Recovery 5.11 → 4.63 (last 120 nights: 5.16 → 4.70).

| Added, in order | Error after |
|---|---:|
| Whether the last 7 nights are below the last 30 | 4.97 |
| Extra weight for HRV far from the 30-night normal | 4.84 |
| HRV compared with how much it usually varies | 4.71 |
| Sleep consistency | 4.63 |

## v2: nap bug fixed (2026-12-16)

- Two long sleeps labelled as naps were credited to the wrong night.
- Recovery 5.38 → 5.11, sleep performance 1.88 → 1.58, sleep need 6.5 → 3.2 min.
- This corrected a mistake in `evaluate.py` and is not a finding about WHOOP. It also improved wearable5.0's results.

## v1: first full comparison (2026-12-16)

- Zones use the 28-night average resting heart rate: 3.2 % error, against 4.2 % for wearable5.0 refit.
- Strain uses one logarithmic curve for workouts and whole days: 0.23 on workouts, against 0.39 for wearable5.0 refit.
- Recovery has an extra penalty when sleep performance is below 65 %: 6.2 → about 5.6 on the nights used for development.

## Tried, not kept

| Idea | Result |
|---|---|
| Resting HR, respiration, skin temperature or SpO2 in recovery | Little or no gain |
| Machine learning for recovery | No clear gain over the formula |
| Steps and active energy to fill watch gaps | Day strain 1.105 → 1.098, too small to keep |
| Ignoring data from before September 2025 | No consistent gain |
| Finding the sleep debt rule | Still right only about 75 % of the time |
| Finding the max heart rate rule | Not solved |

## How sure

- **Most solid:** zones and workout strain, which use WHOOP's own heart rate.
- **Good:** the v3 recovery terms, chosen without the last 120 nights and confirmed on them.
- **Less certain:** v4 and v5 were chosen on the same days they are measured on, so the real gains may be a bit smaller.
- **Unknown:** whether any of this carries over to another wearer.
