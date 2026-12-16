# whoop-formulas

Formulas that approximate WHOOP's Recovery, Sleep performance, Sleep need, Strain and workout zones. They were fitted on one wearer (
660 cycles, 387 workouts, Jan 2025 to Nov 2026) and compared on the same data with
[LeonardSEO/wearable5.0](https://github.com/LeonardSEO/wearable5.0) and [ryanbr/noop](https://github.com/ryanbr/noop) (`2a1de760`, its own Swift code, unchanged).

## Distance from WHOOP (mean error as % of each score's scale; lower is closer)

| Score | This folder | wearable5.0 as shipped | wearable5.0 refit to the wearer | NOOP | n |
|---|---:|---:|---:|---:|---:|
| Recovery | **4.3 %** | 11.9 % | 9.8 % | 13.2 % | 388 |
| Sleep performance | **1.6 %** | 4.3 % | 2.1 % | 9.1 % | 404 |
| Sleep need (of 8.4 h) | **0.6 %** (3.2 min) | n/a | 1.1 % (5.5 min) | 26.1 % (131 min) | 404 |
| Day strain, heart rate only | **5.3 %** (1.10) | 7.0 % (1.48) | 6.8 % (1.43) | 22.5 % (4.72) | 227 |
| Day strain, plus WHOOP's average HR and zones | **4.2 %** (0.89) | | | | 227 |
| Workout strain (WHOOP's own HR) | **1.1 %** (0.23) | 5.3 % (1.11) | 1.9 % (0.39) | 8.7 % (1.83) | 195 |
| Workout zones (time in another zone) | **3.2 %** | 16.1 % | 4.2 % | 70.3 % | 195 |

Every fitted number is walk-forward: fitted only on data before what it predicts. [results.md](results.md) has every variant, bias and
bootstrap intervals. These numbers cannot be put next to the table in wearable5.0's README: that is another wearer, 27 to 31 nights, and
per-second strap heart rate.

## What the data showed

- **Zones** are 40/60/70/80/90 % of heart-rate reserve (as wearable5.0 found), where rest is the **mean resting HR of the previous 28
  nights**. The zone edges move with it at slopes 0.59 and 0.42 (0.60 and 0.40 expected). Maximum HR went from about 189 to about 194 after
  readings of 203 to 206 in December 2025.
- **Strain** is `c + a ln(1 + b load)`, where load is minutes weighted by `exp(6 x reserve)` above about 30 % of reserve. The same curve fits
  workouts and whole days: fitted on workouts alone it predicts day strain about as well (1.25) as when it also sees days (1.23).
  Its floor of about 3.7 is real: 2 of 657 cycles are below 4.
- **Recovery** is a logistic over HRV against its 7- and 30-night medians (also squared, and scaled by the 30-night spread), the spread
  itself (after unstable weeks WHOOP scores lower), a term for nights when the 7-night median is below the 30-night one, sleep performance with
  an extra penalty below 65 %, and sleep consistency. Resting HR, respiration, skin temperature and SpO2 add little or nothing here.
  Boosted trees, extra trees and a Gaussian process on up to about 60 inputs do not clearly improve it, alone or averaged with it. Errors on
  neighbouring nights are still correlated (about 0.4), so something slow is still missing.
- **How much data a wearer needs:** recovery error (earlier version of the formula) was 7.2 when fitted on 30 nights, 5.0 on 90 and 4.8 on 120 or more.
  Workout strain levels off after about 10 workouts (0.24).
- **Tried without success:** filling Apple Watch gaps with steps and active energy (day strain 1.098 vs 1.105); a rule for the sleep-debt
  factor (best single threshold still 75 % right); a rule for max HR (206 in December 2025 came before a rise from about 190 to 194, but
  199 and 197 earlier in 2025 changed nothing).
- **Sleep performance** is a logistic of asleep/need capped at 1, plus consistency and efficiency.
- **Sleep need** is a baseline + strain term + debt - nap. What picks the debt factor (1/2 or 9/14) is still open.
- **Day strain is limited by the heart-rate input.** 11 full days of the wearer's own per-second strap HR (NOOP backup, December 2026), thinned to the
  Apple Watch's sampling times, lose 0.39 strain on average (mean absolute change 0.49). `watch_gaps.py` learns what is lost between samples,
  without any WHOOP score; putting it back takes the workout-only curve from 1.25 to 1.10. It was picked among three variants on the same days.
  The error left is larger than sampling explains, so the watch and the strap probably also read differently.
- Leaving out the data from before September 2025 (a possible band change) does not consistently help.
- WHOOP changed its sleep scoring around 5 May 2025; the sleep fits use data from then on.

## A friend's data

A second person's data was also available. It has **no WHOOP scores** (Garmin, phone and Withings only) and no HRV, so it cannot measure accuracy against WHOOP and is not used in any fit.
`transfer_friend.py` uses it for a sampling test: thinning per-second activities to one sample per 2.5 min moves strain by only 0.14
on average, but those are activities only; on the wearer's whole days the loss is larger (see above).

## Files

| File | What |
|---|---|
| `formulas.py`, `constants.json` | the formulas (standard library only) and their constants |
| `evaluate.py`, `results.md` | the whole comparison and its output |
| `CHANGELOG.md` | what improved, by how much, and what did not work |
| `extract.py`, `prep.py`, `load.py` | Apple Health and WHOOP export readers |
| `watch_gaps.py`, `watch_gaps.json` | what the Apple Watch misses between samples, learned from a NOOP backup |
| `transfer_friend.py` | the tests on a friend's Garmin data |
| `data/`, `cache/` | private health data: do not publish |

## Reproduce

```bash
python3 -m venv .venv && .venv/bin/pip install pandas numpy scipy fitdecode
mkdir -p cache/me cache/friend
.venv/bin/python extract.py data/<your Apple Health export>/export.xml cache/me
.venv/bin/python extract.py data/<friend's export>/export.xml cache/friend
.venv/bin/python prep.py
.venv/bin/python watch_gaps.py data/<NOOP backup>.noopbak
# NOOP's side: clone both repos, then in wearable5.0/re/noop_scores: NOOP_DIR=<noop clone> swift build -c release
NOOP_SCORES=<wearable5.0>/re/noop_scores/.build/release/noop-scores .venv/bin/python evaluate.py
```

## Caveats

- One wearer. The shapes may carry over; the constants are personal, and nothing here tests them on a second WHOOP wearer.
- The model shapes were chosen while looking at this same data, so the margins are somewhat optimistic. The last
  recovery term (HRV spread) was found by looking at errors on all scored nights, so the last 120 nights (error 4.2) are no longer a clean test.
- NOOP is not built to copy WHOOP. Rescaled to the wearer's data, its recovery error drops to 6.7; on the last 120 nights alone it is 6.8
  against our 4.2 (95 % interval of the gap: 1.5 to 3.6).
- Recovery takes WHOOP's nightly HRV, sleep performance takes WHOOP's sleep stages, consistency and efficiency, and sleep need takes
  WHOOP's day strain, nap minutes and (for the debt switch) the previous night's WHOOP sleep performance. Errors in measuring those from a raw strap come on top.
- Day strain uses Apple Watch heart rate outside workouts. Muscular load (weightlifting) is not modelled.
- Not affiliated with WHOOP. Not a medical device.
