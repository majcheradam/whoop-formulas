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

## The formulas

These are the real formulas with rounded constants. The constants fit me, so yours will differ. The exact ones are in [constants.json](constants.json).

### Recovery

```
a      = ln(HRV tonight / median HRV of the last 7 nights)
b      = ln(HRV tonight / median HRV of the last 30 nights)
spread = standard deviation of ln(HRV) over the last 30 nights
s      = (sleep performance − 75) / 10

z = 0.63 + 2.96·a + 5.13·a² + 0.51·b/spread + 3.87·b²
  − 1.22·max(b − a, 0) − 0.62·ln(spread / 0.15)
  + 0.197·s + 0.198·min(s + 1, 0) − 0.12·(consistency − 60) / 20

recovery = 100 / (1 + e^−z)
```

**In words:** is tonight's HRV high or low for *you*, how steady has it been, and did you sleep enough? The last line keeps the result between 0 and 100.

**Example:** your normal HRV is 50 ms, your spread is 0.15, and you had 80 % sleep performance and 60 % consistency.

| Tonight | Recovery |
|---|---:|
| HRV 55 ms | **81 %** |
| HRV 42 ms | **47 %** |
| HRV 55 ms after unstable weeks (spread 0.20) | **76 %** |
| HRV 55 ms with 50 % sleep performance | **63 %** |

### Strain

```
effort = (heart rate − resting) / (max − resting)      resting = average of the last 28 nights
points = sum over minutes of e^(5.99 · (effort − 0.5))      only minutes above about 31 % effort
strain = 3.76 + 8.53 · ln(1 + 0.0106 · points)
```

**In words:** harder minutes earn far more points, and each extra point adds a little less strain. Workouts and whole days use the same formula.

**Example:** 45 minutes at 150 bpm, resting 60, max 190. That's 69 % effort and 3.2 points a minute, so 142 points and a strain of **11.6**.

### Sleep need

```
need = 465 min + 9.57 · strain^−0.28 · e^(0.156 · strain) + debt − naps
debt = 50 % or 64 % of last night's missing sleep, at most 128 min
```

**Example:** yesterday's strain was 14 and you slept 80 minutes too little. 465 + 40 + 40 = **545 min, about 9 h**.

### Sleep performance

```
x = time asleep / sleep need, at most 1
sleep performance = 71 / (1 + e^(−8.35 · (x − 0.449))) + 0.19 · consistency + 0.37 · efficiency − 33.8
```

**Example:** 7 h asleep with 8 h needed, 60 % consistency and 90 % efficiency gives **80 %**.

### How they differ from wearable5.0 and NOOP

| | latest | wearable5.0 | NOOP |
|---|---|---|---|
| **Recovery** | HRV against your last 7 and 30 nights, HRV stability, sleep | HRV against the average of all your nights, sleep, resting HR | Weighted mix: HRV 55 %, resting HR 20 %, sleep 15 %, breathing 5 %, skin temperature 5 % |
| **Strain** | Exponential points by effort, then a logarithm | Exponential points by bpm above 94, then a power | 1 to 5 points a minute by zone, from 50 % effort, then a logarithm |
| **Sleep need** | Baseline + strain + debt − naps | Same structure, other constants | 8 to 9.5 h + 55 % of carried-over debt, no strain |
| **Sleep performance** | S-curve of sleep against need, consistency, efficiency | Power curve of sleep against need, consistency | Sleep against need 50 %, efficiency 20 %, deep and REM 20 %, consistency 10 % |
| **Zones** | 40/60/70/80/90 % of reserve, with a moving 28-night resting HR | Same limits, fixed resting HR | 50/60/70/80/90 % of max HR |

Two differences stand out: latest compares HRV with your *recent* nights instead of all of them, and lets your resting heart rate move with you.

## What moves your scores

The dots are WHOOP's real scores from my data, averaged in groups. The blue line is the formula.

### Recovery: your HRV against your own normal

<p align="center"><img src="docs/recovery.svg" width="820" alt="Two charts. WHOOP recovery averages 36 % when HRV is about 26 % below normal, 69 % at normal and 93 % when about 29 % above. By sleep performance it averages 28 % on very short nights and about 73 % at 80 %."></p>

- **HRV does most of the work.** About 15 % below my normal, recovery averaged 48 %. About 15 % above, it averaged 87 %.
- **Sleep helps up to a point.** Recovery climbs until about 75 to 80 % sleep performance, then levels off. On very short nights it averaged 28 %.
- **Steady HRV helps a little.** With HRV near normal, recovery was about 4 points lower when the last 30 nights had been the least stable.
- **What barely mattered:** resting heart rate, breathing rate, skin temperature and blood oxygen, once HRV and sleep were in.

### Strain: intensity beats minutes

<p align="center"><img src="docs/strain.svg" width="820" alt="Two charts. Workout strain flattens as effort points add up, and WHOOP's real workouts sit on the curve. One minute at 90 % effort counts 11 times a minute at 50 % in latest, about 29 times in wearable5.0 and 5 times in NOOP."></p>

- **One minute at 80 % effort counts like six at 50 %.** At 90 % it counts like eleven.
- **The projects disagree most here.** NOOP gives hard minutes too little credit to match WHOOP. wearable5.0 as shipped gives them more than my data supports.
- **Each point is worth less than the last.** That's why 15 to 16 is much harder than 5 to 6.
- **A smartwatch alone reads low.** Checking heart rate only every few minutes loses about 0.4 strain a day.

### Sleep need: hard days cost sleep

<p align="center"><img src="docs/need.svg" width="820" alt="Extra sleep need rises from about 14 minutes after an easy day to about 23 minutes after a strain of 10 and about 70 minutes after a strain of 18."></p>

- **Easy days barely count.** A strain of 5 adds about 13 minutes, and 10 adds about 24.
- **Very hard days add up fast.** A strain of 17 adds about an hour, on top of any sleep debt.

## Try it

1. In NOOP, go to **Settings → Backup & restore → Export…** and save the `.noopbak` file.
2. Run:

```bash
git clone https://github.com/majcheradam/whoop-formulas && cd whoop-formulas
python3 score.py my-backup.noopbak
```

You get recovery, sleep and strain for every day NOOP recorded. There's nothing to install, and your data stays on your computer.
Recovery needs 10 earlier nights to learn your normal.

**Want to see how close it is for you?** Import your WHOOP export into NOOP, back up again, and add `--check`.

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

Your files will only be used to test and improve these formulas, and won't be published. Only combined results, such as average errors, will be. Email any time to have your data deleted. Please share only your own data, and only if you're 18 or older.

**Don't want to share data?** Run `python3 score.py my-backup.noopbak --check` and open an issue with the numbers it prints.

## Go deeper

- [Methods and full results](docs/METHODS.md): the data, every comparison, how to reproduce it
- [Changelog](CHANGELOG.md): what worked, by how much, and what didn't
- [formulas.py](formulas.py): all the formulas in one short file
- [score.py](score.py): reads the NOOP backup

<sub>Independent research. Not affiliated with WHOOP. Not a medical device and not medical advice.</sub>
