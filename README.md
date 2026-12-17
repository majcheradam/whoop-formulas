<h1 align="center">whoop-formulas</h1>

<p align="center">
  <b>NOOP's scores were too far from WHOOP's. These get much closer.</b><br>
  Open formulas for recovery, sleep and strain, inspired by wearable5.0.
</p>

## Why this exists

[NOOP](https://github.com/ryanbr/noop) reads your WHOOP strap without WHOOP's app. My problem was its scores. On my data, its recovery missed
WHOOP's by 13.2 points on average (on a 0–100 scale), and its sleep need by 131 minutes.

Then I found [wearable5.0](https://github.com/LeonardSEO/wearable5.0), which showed that WHOOP's secret formulas can be rebuilt from your own
data. It inspired me to try with mine: 660 days and 387 workouts, from January 2025 to November 2026.

**My devices:** WHOOP MG (WHOOP 4.0 before that) and Apple Watch Ultra 2. Heart rate comes from WHOOP during workouts and from the watch the rest of the day.

<p align="center">
  <img src="docs/distance.svg" width="820" alt="How far each score lands from WHOOP, as a percentage of each scale. Recovery: latest 4.3 %, wearable5.0 9.8 %, NOOP 13.2 %. Sleep performance: 1.6 %, 2.1 %, 9.1 %. Sleep need: 0.6 %, 1.1 %, 26.1 %. Day strain: 5.3 %, 6.8 %, 22.5 %. Workout strain: 1.1 %, 1.9 %, 8.7 %. Workout zones: 3.2 %, 4.2 %, 70.3 %.">
</p>

*latest* (this repo) has the smallest average error on all six scores. Each is measured on 195 to 404 nights, days or workouts, and the
fitted formulas only ever saw data from before the one they predict.

To be fair to both projects: NOOP has its own scores and doesn't set out to copy WHOOP's, and wearable5.0 was built on a different person's
data, so the chart shows it with its constants refitted to mine.

## The formulas

Each formula uses only the inputs listed under it. The terms mean the same thing everywhere:

| Term | Exact meaning |
|---|---|
| **HRV** | Heart rate variability during sleep, one value per night (RMSSD, in ms) |
| **Resting heart rate** | WHOOP's nightly resting heart rate, in bpm |
| **Time asleep** | Minutes of light, deep and REM sleep, without time awake in bed |
| **Sleep need** | Minutes of sleep WHOOP says you need tonight |
| **Sleep performance** | WHOOP's 0–100 % sleep score |
| **Sleep consistency** | WHOOP's 0–100 % score for how similar your bed and wake times are over 4 days |
| **Sleep efficiency** | Share of your time in bed that you were asleep, in % |
| **Day strain** | WHOOP's 0–21 score for one day, counted from falling asleep to falling asleep the next night |

### Recovery

Uses your HRV tonight, your HRV on the last 30 nights, tonight's sleep performance and tonight's sleep consistency.

$$\text{recovery} = \frac{100}{1 + e^{-(0.63 + H + S)}}$$

$$H = 2.96a + 5.13a^2 + 3.87b^2 + 0.51\frac{b}{v} - 1.22\max(b - a, 0) - 0.62\ln\frac{v}{0.15}$$

$$S = 0.197p + 0.198\min(p + 1, 0) - 0.006(c - 60)$$

| Symbol | Exact meaning |
|---|---|
| $a$ | ln(tonight's HRV / median HRV of the 7 nights before) |
| $b$ | ln(tonight's HRV / median HRV of the 30 nights before) |
| $v$ | HRV variability: standard deviation of ln(HRV) over the 30 nights before |
| $p$ | (sleep performance − 75) / 10 |
| $c$ | Sleep consistency, in % |

**Example:** both HRV medians are 50 ms, $v$ is 0.15, sleep performance is 80 % and sleep consistency is 60 %. Each row changes one thing:

| Tonight | Recovery |
|---|---:|
| HRV 50 ms, equal to both medians | **67 %** |
| HRV 55 ms (10 % above) | **80 %** |
| HRV 45 ms (10 % below) | **54 %** |
| HRV 50 ms, sleep performance 60 % | **56 %** |
| HRV 50 ms, HRV variability 0.20 | **63 %** |
| HRV 50 ms, sleep consistency 80 % | **65 %** |

### Strain

Uses your heart rate, your resting heart rate and your maximum heart rate. The same formula scores a workout and a whole day.

$$x = \frac{\text{heart rate} - \text{resting}}{\text{maximum} - \text{resting}} \qquad \text{effort points} = \sum_{\text{minutes}} e^{5.99(x - 0.5)}$$

$$\text{strain} = 3.76 + 8.53\ln(1 + 0.0106 \cdot \text{effort points})$$

- $x$ is your effort as a share of heart-rate reserve: 0 at resting heart rate, 1 at maximum. Minutes below about 0.31 earn no points.
- **Resting** is the mean of your resting heart rate on the 28 nights before.
- One minute earns 1 point at $x$ = 0.5, 6 points at 0.8 and 11 points at 0.9.
- WHOOP's workout zones 1 to 5 start at $x$ = 0.4, 0.6, 0.7, 0.8 and 0.9.

**Example:** 45 minutes at 150 bpm, with resting 60 and maximum 190. $x$ is 0.69, so each minute earns 3.2 points. That's 142 points and a strain of **11.6**.

### Sleep need

Uses the strain of the day that just ended, last night's sleep need and time asleep, and today's naps. Everything is in minutes.

$$\text{sleep need} = 465 + 9.57 \cdot \text{strain}^{-0.28} \cdot e^{0.156 \cdot \text{strain}} + \text{sleep debt} - \text{naps}$$

- **465** is my baseline (7 h 45 min).
- **Sleep debt** is a share of (last night's sleep need − last night's time asleep), from 0 to 127.8 minutes. The share is 9/14 (64 %) if last night's sleep performance was above 74 %, otherwise 1/2. This rule is right on about 75 % of nights. WHOOP's own rule is still unknown.
- **Naps** are the minutes asleep in naps since you woke up.

**Example:** day strain was 14, which adds 40 minutes. Last night you slept 80 minutes less than you needed, with 70 % sleep performance, so debt adds 40. 465 + 40 + 40 = **545 minutes (9 h 5 min)**.

### Sleep performance

Uses tonight's time asleep, sleep need, sleep consistency and sleep efficiency.

$$\text{sleep performance} = \frac{71}{1 + e^{-8.35(r - 0.449)}} + 0.19c + 0.37f - 33.8$$

| Symbol | Exact meaning |
|---|---|
| $r$ | Time asleep / sleep need, at most 1: sleeping longer than you need adds nothing |
| $c$ | Sleep consistency, in % |
| $f$ | Sleep efficiency, in % |

**Example:** 420 minutes asleep with 480 needed, 60 % sleep consistency and 90 % sleep efficiency gives **80 %**.

### What each project uses

| Score | latest | wearable5.0 | NOOP |
|---|---|---|---|
| **Recovery** | HRV against the median of the last 7 and 30 nights, HRV variability over 30 nights, sleep performance, sleep consistency | HRV against the average of all earlier nights, sleep performance against your own average, resting heart rate | HRV (55 %), resting heart rate (20 %), its own sleep score (15 %), breathing rate (5 %) and skin temperature (5 %), each against your own baseline, except sleep |
| **Strain** | Every minute above 31 % of heart-rate reserve, weighted by $e^{5.99x}$ | Every minute at 94 bpm or more, weighted by $e^{0.065 \cdot \text{bpm}}$ | Every minute above 50 % of heart-rate reserve, worth 1 to 5 points by zone |
| **Sleep need** | Baseline, day strain, sleep debt (1/2 or 9/14 of last night's missing sleep), naps | The same four inputs with other constants; REM minutes choose between 1/2 and 9/14 | 8 to 9.5 hours from your own longer nights, plus 55 % of the debt carried so far; no strain |
| **Sleep performance** | Time asleep / sleep need, sleep consistency, sleep efficiency | Time asleep / sleep need, sleep consistency, high-stress minutes | Time asleep / sleep need (50 %), sleep efficiency (20 %), share of deep and REM sleep (20 %), sleep consistency (10 %) |

The constants above are rounded and fitted to my data, so yours will differ. The exact ones are in [constants.json](constants.json).

## Try it

1. In NOOP, go to **Settings → Backup & restore → Export…** and save the `.noopbak` file.
2. Run:

```bash
git clone https://github.com/majcheradam/whoop-formulas && cd whoop-formulas
python3 score.py my-backup.noopbak
```

For every night NOOP recorded, you get recovery, sleep performance, time asleep, sleep need and day strain. You need Python 3 and nothing
else, and your data stays on your computer.

- Recovery appears once you have 10 earlier nights with HRV. Imported WHOOP nights count.
- Maximum heart rate is estimated as 208 − 0.7 × your age in NOOP. If you know yours, add `--hr-max 185`.
- NOOP doesn't have WHOOP's sleep consistency, so the script uses the average of your last 30 imported WHOOP nights, or 80 % without any.

**Want to see the error on your own data?** Import your WHOOP export into NOOP, back up again, and add `--check`. It prints the average error
of recovery and sleep performance against your WHOOP scores.

## Contribute

So far this is built on one person's data. Yours can show whether the formulas work for other people too. Sharing is completely voluntary.

**1. Export any of these.** A WHOOP export helps most, and WHOOP plus NOOP from the same days is ideal.

| Export | How to get it | Delete before sharing |
|---|---|---|
| **WHOOP** | WHOOP app → **More → App Settings → Data Export → Create Export**. WHOOP emails you a link. | `journal_entries.csv` (your private journal answers) |
| **NOOP** | **Settings → Backup & restore → Export…** gives you a `.noopbak` file. | Nothing to delete, but it can include your age, weight and journal answers |
| **Apple Health** | iPhone **Health** app → your profile picture → **Export All Health Data** | The `workout-routes` folder (GPS maps), `electrocardiograms` and `export_cda.xml` |

**2. Make it anonymous.** Remove your name from file and folder names. Apple Health's `export.xml` can still contain your date of birth and device names such as "Anna's Apple Watch".

**3. Send a link.** Upload it to Google Drive or Dropbox, share it only with **adammajcher20@gmail.com**, and email the link there. Please don't attach health data to a GitHub issue, because issues are public.

Your files will only be used to test and improve these formulas, and won't be published. Only combined results, such as average errors and group averages, will be. Email any time to have your data deleted. Please share only your own data, and only if you're 18 or older.

**Don't want to share data?** Run `python3 score.py my-backup.noopbak --check` and open an issue with the numbers it prints.

## Go deeper

- [What moves your scores](docs/WHAT_MOVES_SCORES.md): graphs of HRV, sleep performance and strain from my WHOOP data
- [Methods and full results](docs/METHODS.md): the data, the error of every formula, how to reproduce it
- [Changelog](CHANGELOG.md): what each change did to the error, and what didn't help
- [formulas.py](formulas.py): the formulas as Python functions, with every input and unit described
- [score.py](score.py): scores a NOOP backup

<sub>Independent research. Not affiliated with WHOOP. Not a medical device and not medical advice.</sub>
