<h1 align="center">whoop-formulas</h1>

<p align="center">
  <b>NOOP's scores were too far from WHOOP's. These get much closer.</b><br>
  Open formulas for recovery, sleep and strain, inspired by wearable5.0.
</p>

## Why this exists

[NOOP](https://github.com/ryanbr/noop) reads your WHOOP strap without WHOOP's app. My problem was its scores. On my data, recovery was 13 points
away from WHOOP's on average, and sleep need was off by more than two hours. That's enough to turn a good day into a bad one.

Then I found [wearable5.0](https://github.com/LeonardSEO/wearable5.0), which showed that WHOOP's secret formulas can be rebuilt from your own
data. It inspired me to try with nearly two years of mine: 660 days and 387 workouts.

**My devices:** WHOOP MG (WHOOP 4.0 before that) and Apple Watch Ultra 2, which fills in heart rate outside workouts.

<p align="center">
  <img src="docs/distance.svg" width="820" alt="How far each score lands from WHOOP, as a percentage of each scale. Recovery: latest 4.3 %, wearable5.0 9.8 %, NOOP 13.2 %. Sleep performance: 1.6 %, 2.1 %, 9.1 %. Sleep need: 0.6 %, 1.1 %, 26.1 %. Day strain: 5.3 %, 6.8 %, 22.5 %. Workout strain: 1.1 %, 1.9 %, 8.7 %. Workout zones: 3.2 %, 4.2 %, 70.3 %.">
</p>

Closest to WHOOP on all six scores. Every formula had to predict days it had not been fitted on.

To be fair to both projects: NOOP has its own scores and doesn't set out to copy WHOOP's, and wearable5.0 was built on a different person's
data, so the chart shows it refitted to mine.

## What moves your scores

**Recovery is mostly HRV, compared with your own normal.** A 50 ms night can be great for you and poor for someone else. Once HRV and sleep
were in, resting heart rate, breathing rate, skin temperature and blood oxygen added almost nothing.

**Stability counts too.** After weeks of HRV swinging up and down, WHOOP scores the same night lower.

**Very short sleep costs extra.** Below about 65 % sleep performance, recovery takes an additional hit.

**Intensity beats minutes.** One minute at 80 % effort counts about as much as six at 50 %. Below roughly 30 %, almost nothing counts.

**Hard days raise your sleep need.** A strain of 10 adds about 24 minutes. A strain of 17 adds about an hour.

**Your smartwatch misses things.** Reading heart rate only every few minutes loses about 0.4 strain a day.

## Try it

No installs, just Python:

```python
from formulas import recovery, strain

my_hrv = [48, 57, 41, 52, 60, 45, 50, 39, 55, 49, 62, 47]          # past nights, ms
recovery(hrv=55, sleep_perf=85, past_hrv=my_hrv, consistency=70)   # 84 of 100
strain(hr=[150] * 45, minutes=45, rest=55, hr_max=185)             # 12.9 of 21
```

The constants fit one person. To tune recovery to yourself, plan on 90 to 120 nights of WHOOP scores. Workout strain needs about 10 workouts.

## Before you trust it

- **One person.** Nobody knows yet whether this holds for you.
- **It copies WHOOP, not biology.** A close match says nothing about whether the score predicts health, performance or lifespan.
- **It needs good inputs.** Recovery and sleep use WHOOP's own nightly HRV and sleep data.
- **The margins are a little optimistic**, because some choices were made on the same data they were tested on.

## Help test it

Have a WHOOP and a few months of data? Compare the formulas with your own scores and open an issue with your error numbers. Please don't post the raw data.
A second wearer is the most useful thing this project could get.

## Go deeper

- [Methods and full results](docs/METHODS.md): the data, every comparison, how to reproduce it
- [Changelog](CHANGELOG.md): what worked, by how much, and what didn't
- [formulas.py](formulas.py): all the formulas in one short file

<sub>Independent research. Not affiliated with WHOOP. Not a medical device and not medical advice.</sub>
