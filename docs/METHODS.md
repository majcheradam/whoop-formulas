# Methods and full results

Data: one wearer, 660 cycles and 387 workouts, January 2025 to November 2026. A cycle is WHOOP's day: from falling asleep to falling asleep the next night. Devices: WHOOP MG (WHOOP 4.0 earlier; the
switch date is not known) and Apple Watch Ultra 2. Compared on the same nights with
[LeonardSEO/wearable5.0](https://github.com/LeonardSEO/wearable5.0) and [ryanbr/noop](https://github.com/ryanbr/noop) (`2a1de760`, its own Swift code, unchanged).

## Mean error against WHOOP

Mean absolute error, as % of each score's scale: 0-100 for recovery and sleep performance, 0-21 for strain, WHOOP's mean sleep need (8.4 h) for sleep
need, WHOOP's maximum of 127.8 min for sleep debt (WHOOP charged none on 56 % of nights, which makes it easier to match), and the share of workout time put in the wrong zone for zones. Lower is closer. *latest* is this repo; *n* is the number of nights, cycles or workouts scored.

| Score | latest | wearable5.0 as shipped | wearable5.0 refit to the wearer | NOOP | n |
|---|---:|---:|---:|---:|---:|
| Recovery | **4.3 %** | 11.9 % | 9.8 % | 13.2 % | 388 |
| Sleep performance | **1.6 %** | 4.3 % | 2.1 % | 9.1 % | 404 |
| Sleep need (of 8.4 h) | **0.6 %** (3.2 min) | n/a | 1.1 % (5.5 min) | 26.1 % (131 min) | 404 |
| Sleep debt (of 127.8 min, WHOOP's maximum) | **1.6 %** (2.0 min) | n/a | 2.4 % (3.1 min) | 30.5 % (39 min) | 404 |
| Day strain, heart rate only | **5.3 %** (1.10) | 7.0 % (1.48) | 6.8 % (1.43) | 22.5 % (4.72) | 227 |
| Day strain, also using WHOOP's average HR and HR zones | **4.2 %** (0.89) | | | | 227 |
| Activity strain (WHOOP's own HR) | **1.1 %** (0.23) | 5.3 % (1.11) | 1.9 % (0.39) | 8.7 % (1.83) | 195 |
| HR zones (time in another zone) | **3.2 %** | 16.1 % | 4.2 % | not comparable | 195 |

Every fitted number is walk-forward: fitted only on data before what it predicts, and refitted every 14 nights, cycles or workouts. The one exception is the Apple Watch gap
correction in day strain: it was learned from strap heart rate of December 2026, after the cycles it is scored on, though without any WHOOP score. Without it the error is 6.0 % (1.25).
NOOP's HR zones are a share of maximum heart rate and WHOOP's of heart rate reserve, so the two are not comparable (70.3 % of workout time lands in another zone).
NOOP gave no activity strain for 5 of the 195 workouts, so its 8.7 % is over 190. Recovery uses each
formula's own sleep score, and sleep performance uses its own sleep need. wearable5.0's sleep performance also subtracts 0.0862 points per high-stress
minute; the WHOOP export has no such minutes, so that term is left out here. [results.md](../results.md) has every variant, bias and
bootstrap intervals. These numbers cannot be put next to the table in wearable5.0's README: that is another wearer, 27 to 31 nights, and
per-second strap heart rate.

## What each project uses

| Score | latest | wearable5.0 | NOOP |
|---|---|---|---|
| **Recovery** | HRV against the median of the last 7 and 30 nights, HRV variability over 30 nights, sleep performance, sleep consistency | HRV against the average of all earlier nights, sleep performance against your own average, resting heart rate | HRV (55 %), resting heart rate (20 %), its own sleep score (15 %), breathing rate (5 %) and skin temperature (5 %), each against your own baseline, except sleep |
| **Strain** | Every minute above 31 % intensity, weighted by $e^{5.99x}$ | Every minute at 94 bpm or more, weighted by $e^{0.065 \cdot \text{bpm}}$ | Every minute above 50 % intensity, worth 1 to 5 points by zone |
| **Sleep need** | Baseline, day strain, sleep debt (1/2 or 9/14 of last night's missing sleep), naps | The same four inputs with other constants; REM minutes choose between 1/2 and 9/14 | 8 to 9.5 hours from your own longer nights, plus 55 % of the debt carried so far; no strain |
| **Sleep performance** | Asleep duration / sleep need, sleep consistency, sleep efficiency | Asleep duration / sleep need, sleep consistency, high-stress minutes | Asleep duration / sleep need (50 %), sleep efficiency (20 %), share of deep and REM sleep (20 %), sleep consistency (10 %) |

## What the data showed

- **Zones** are 40/60/70/80/90 % of heart rate reserve (as wearable5.0 found), where rest is the **mean resting HR of the previous 28
  nights**. The zone edges move with it at slopes 0.59 and 0.42 (0.60 and 0.40 expected). Maximum HR went from about 189 to about 194 after
  readings of 203 to 206 in December 2025.
- **Why 28 nights of resting HR:** one WHOOP article speaks of 14. On these workouts the HR zone error is 3.7 % with 14 nights, 3.1 % with 21, 3.2 % with 28
  and 3.6 % with 42, so 14 fits worse and 21 to 35 cannot be told apart.
- **Strain** is `c + a ln(1 + b load)`, where load (cardiovascular load) is the sum over minutes of `exp(5.99 (x - 0.5))`, x is intensity (the share of heart rate reserve), and minutes below about 31 % do not count. The same curve fits
  workouts and whole cycles: fitted on workouts alone it predicts day strain about as well (1.25) as when it also sees cycles (1.23).
  The lowest strain it can give a cycle is 3.76, which fits the data: 2 of 657 cycles are below 4.
- **Recovery** is a logistic over: ln of tonight's HRV over the 7-night median (also squared); ln of tonight's HRV over the 30-night median (squared, and
  divided by HRV variability); HRV variability itself, the standard deviation of ln HRV over 30 nights (higher variability, lower recovery); a term for nights
  when the 7-night median is below the 30-night one; sleep performance, with an extra penalty below 65 %; and sleep consistency (20 points more lowers
  recovery by about 3 points at equal sleep performance). Resting HR, respiration, skin temperature and SpO2 add little or nothing here.
  Boosted trees, extra trees and a Gaussian process on up to about 60 inputs do not clearly improve it, alone or averaged with it. Errors on
  neighbouring nights are still correlated (about 0.4), so an input that changes over several nights is still missing.
- **How much data a wearer needs:** recovery error (with the formula before HRV variability was added) was 7.2 points when fitted on 30 nights, 5.0 on 90 and 4.8 on 120 or more.
  Activity strain error stops falling after about 10 workouts (0.24).
- **Tried without success:** filling Apple Watch gaps with steps and active energy (day strain 1.098 vs 1.105); a rule for the sleep-debt
  factor (best single threshold still 75 % right); a rule for max HR (206 in December 2025 came before a rise from about 190 to 194, but
  199 and 197 earlier in 2025 changed nothing).
- **Sleep performance** is a logistic of asleep duration / sleep need (capped at 1), plus 0.19 points per point of sleep consistency and 0.37 per point of sleep efficiency.
- **Sleep need** is a baseline + a term for the previous cycle's strain + sleep debt - minutes asleep in naps. Debt is 1/2 or 9/14 of (previous sleep need -
  previous asleep duration), at most 127.8 min. What makes WHOOP pick 1/2 or 9/14 is unknown; "9/14 when the previous sleep performance is above 74 %" is right on about 75 % of nights.
- **Day strain is limited by the heart-rate input.** 11 full days of the wearer's own per-second strap HR (NOOP backup, December 2026), thinned to the
  Apple Watch's sampling times, lose 0.39 strain on average (mean absolute change 0.49). `watch_gaps.py` learns what is lost between samples,
  without any WHOOP score; putting it back takes the workout-only curve from 1.25 to 1.10. It was picked among three variants on the same days.
  The error left is larger than sampling explains, so the watch and the strap probably also read differently.
- Leaving out the data from before September 2025 (a possible band change) does not consistently lower the error.
- WHOOP changed its sleep scoring around 5 May 2025; the sleep fits use data from then on.

## A friend's data

A second person's data was also available. It has **no WHOOP scores** (Garmin, phone and Withings only) and no HRV, so it cannot measure accuracy against WHOOP and is not used in any fit.
`transfer_friend.py` uses it for a sampling test: thinning per-second activities to one sample per 2.5 min moves strain by only 0.14
on average, but those are activities only; on the wearer's whole cycles the loss is larger (see above).

## Scoring from a NOOP backup

`score.py` needs only a `.noopbak` file: per-second heart rate, NOOP's nightly HRV and sleep, and (if imported) the WHOOP history as baseline.
It differs from the evaluation above in six ways:

- HRV, sleep and resting heart rate of new nights are NOOP's, not WHOOP's. There is no night yet with both, so the error this adds is unknown.
- NOOP has no WHOOP-style sleep consistency, so the average of the last 30 imported nights is used (80 if there are none).
- Maximum heart rate is the one set in NOOP, or else 208 − 0.7 × the age set in NOOP, unless `--hr-max` is given.
- NOOP does not say which sleep is the main one, so the longest sleep ending on a date counts as the main sleep and the others as naps.
- `--check` uses the final constants. For the wearer they were fitted on, that is in-sample, so it is not a fair test.
- When the cycle before is unknown, its strain counts as 9 and sleep debt as 0.

The evaluation itself still needs the WHOOP CSV export and Apple Health: the backup has no heart rate from the cycles WHOOP scored.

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
python3 plot.py   # redraws the charts from results.md, constants.json and docs/groups.json (group averages of 8 or more)
```

## Caveats

- Matching WHOOP does not show that a score predicts health, performance or lifespan.
- One wearer. The shapes may carry over; the constants are personal, and nothing here tests them on a second WHOOP wearer.
- The model shapes were chosen while looking at this same data, so the margins are somewhat optimistic. The last
  recovery term (HRV variability) was found by looking at errors on all scored nights, so the last 120 nights (error 4.2) are no longer a clean test.
- NOOP is not built to copy WHOOP. Rescaled to the wearer's data, its recovery error drops to 6.7; on the last 120 nights alone it is 6.8
  against 4.2 for latest (95 % interval of the gap: 1.5 to 3.6).
- Inputs are WHOOP's own measurements. Recovery takes its nightly HRV and sleep consistency; sleep performance takes its asleep duration, sleep consistency
  and sleep efficiency; sleep need takes its day strain, asleep duration, nap minutes and (for the debt switch) the previous night's sleep performance. Errors in measuring those from a raw strap come on top.
- Day strain uses Apple Watch heart rate outside workouts. Muscular load (weightlifting) is not modelled.
- Not affiliated with WHOOP. Not a medical device.
