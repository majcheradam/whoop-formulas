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

### Recovery

Is tonight's HRV high or low *for you*, how steady has it been, and did you sleep enough?

$$\text{recovery} = \frac{100}{1 + e^{-(0.63 + H + S)}}$$

$$H = 2.96a + 5.13a^2 + 3.87b^2 + 0.51\frac{b}{\sigma} - 1.22\max(b - a, 0) - 0.62\ln\frac{\sigma}{0.15}$$

$$S = 0.197s + 0.198\min(s + 1, 0) - 0.006(c - 60)$$

- $a$ and $b$: the natural log of tonight's HRV divided by your 7-night and 30-night median
- $\sigma$: how much your HRV varied over the last 30 nights (standard deviation of its natural log)
- $s$: (sleep performance − 75) / 10, and $c$: sleep consistency

**Example:** with a normal HRV of 50 ms and decent sleep, a 55 ms night gives **about 80 %** and a 42 ms night gives **about 47 %**.

### Strain

Hard minutes earn far more points than easy ones, and each extra point adds a little less strain.

$$\text{points} = \sum_{\text{minutes}} e^{5.99(x - 0.5)} \qquad x = \frac{\text{heart rate} - \text{resting}}{\text{max} - \text{resting}}$$

$$\text{strain} = 3.76 + 8.53\ln(1 + 0.0106 \cdot \text{points})$$

Only minutes with $x$ above 0.31 count. Resting is your 28-night average.

**Example:** 45 minutes at 150 bpm, with resting 60 and max 190, gives **11.6**.

### Sleep need

Your baseline, plus extra for a hard day and for sleep you missed.

$$\text{need} = 465 + 9.57 \cdot \text{strain}^{-0.28} \cdot e^{0.156 \cdot \text{strain}} + \text{debt} - \text{naps}$$

Everything is in minutes. Debt is 50 or 64 % of last night's missing sleep, up to 128 minutes.

**Example:** after a strain of 14 and 80 minutes of missed sleep, you need **about 9 hours**.

### Sleep performance

Mostly how much of your sleep need you got.

$$\text{sleep performance} = \frac{71}{1 + e^{-8.35(r - 0.449)}} + 0.19c + 0.37f - 33.8$$

Here $r$ is time asleep / sleep need (at most 1), $c$ is consistency and $f$ is efficiency.

**Example:** 7 of 8 hours, with 60 % consistency and 90 % efficiency, gives **80 %**.

### Compared with wearable5.0 and NOOP

| | latest | wearable5.0 | NOOP |
|---|---|---|---|
| **Recovery** | HRV vs your recent nights, sleep | HRV vs all your nights, sleep, resting HR | Fixed mix of 5 signals, HRV 55 % |
| **Strain** | Points by effort | Points by bpm | 1 to 5 points by zone |
| **Sleep need** | Includes yesterday's strain | Includes yesterday's strain | No strain |
| **Sleep performance** | Sleep, consistency, efficiency | Sleep, consistency | Also deep and REM sleep |

The numbers are tuned to me and rounded. The exact ones are in [constants.json](constants.json).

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

- [What moves your scores](docs/WHAT_MOVES_SCORES.md): graphs from real data
- [Methods and full results](docs/METHODS.md): the data, every comparison, how to reproduce it
- [Changelog](CHANGELOG.md): what worked, by how much, and what didn't
- [formulas.py](formulas.py): all the formulas in one short file
- [score.py](score.py): reads the NOOP backup

<sub>Independent research. Not affiliated with WHOOP. Not a medical device and not medical advice.</sub>
