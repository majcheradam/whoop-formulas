# What moves your scores

Black dots are averages of WHOOP's real scores, from my data. Green lines are the formulas in this repo. Terms are defined in the
[glossary](../GLOSSARY.md). These graphs show what goes together in one person's data, not what causes what.

## Recovery: tonight's HRV against your last 30 nights

<p align="center"><img src="recovery.svg" width="820" alt="Two charts of WHOOP recovery. By HRV: 36 % when tonight's HRV is about 26 % below the 30-night median, 69 % when equal and 93 % when about 29 % above. By sleep performance: 28 % on nights below 50 % and about 73 % on nights between 75 and 85 %."></p>

- **HRV moves recovery most.** When tonight's HRV was about 15 % below the median of the last 30 nights, recovery averaged 48 %. About 15 % above it, recovery averaged 87 %.
- **Sleep performance matters up to about 75 %.** Recovery averaged 28 % on the 14 nights with sleep performance below 50 %, and 72 to 73 % on nights between 75 and 85 %. Above 85 % it was not higher, but that is only 13 nights.
- **HRV variability has a small effect.** I took 120 nights with HRV within 6 % of the 30-night median and sleep performance of at least 70 %. On the quarter with the highest variability over the previous 30 nights, recovery averaged 67 %, against 71 % on the rest.
- **Little or no gain:** adding resting heart rate, breathing rate, skin temperature or blood oxygen to a formula that already has HRV and sleep performance.

## Strain: minutes at high heart rate

<p align="center"><img src="strain.svg" width="820" alt="Two charts. Left: WHOOP's activity strain rises quickly with the first cardiovascular load and then flattens. Right: one minute at 90 % intensity counts 11 times a minute at 50 % in whoop-formulas, about 29 times in wearable5.0 and 5 times in NOOP."></p>

Intensity is the share of heart rate reserve: (heart rate − resting) / (maximum − resting).

- **One minute at 80 % intensity adds as much cardiovascular load as six minutes at 50 %.** At 90 % it adds as much as eleven.
- **The formulas weigh hard minutes differently.** With resting 60 and maximum 190 bpm, a minute at 90 % counts 29 times a minute at 50 % in wearable5.0 as shipped, and 5 times in NOOP.
- **The higher the strain, the harder it is to raise.** Going from strain 15 to 16 takes about three times as much load as going from 5 to 6.
- **The Apple Watch measures too rarely at rest.** On 11 full days of per-second strap data, keeping only the moments the watch would have measured lowered day strain by 0.39 on average.

## Sleep need: day strain of the cycle before

<p align="center"><img src="need.svg" width="820" alt="Extra sleep need by day strain: about 14 minutes at strain 4.6, 23 minutes at strain 10 and 70 minutes at strain 18."></p>

| Day strain | Extra sleep need (formula) |
|---:|---:|
| 5 | 13 min |
| 10 | 24 min |
| 14 | 41 min |
| 17 | 61 min |

This comes on top of the baseline and any sleep debt.
