<h1 align="center">whoop-formulas</h1>

<p align="center">
  <b>NOOP's scores were too far from WHOOP's. These get much closer.</b><br>
  Open formulas for recovery, sleep and strain, inspired by wearable5.0.
</p>

## Why this exists

[NOOP](https://github.com/ryanbr/noop) reads your WHOOP strap without WHOOP's app. My problem was its scores. On my data, its recovery missed
WHOOP's by 13.2 points on average (on a 0–100 scale), and its sleep need by 131 minutes.

Then I found [wearable5.0](https://github.com/LeonardSEO/wearable5.0), which showed that WHOOP's secret formulas can be rebuilt from your own
data. It inspired me to try with mine: 660 cycles (WHOOP's days, from one sleep onset to the next) and 387 workouts, from January 2025 to November 2026.

**My devices:** WHOOP MG (WHOOP 4.0 before that) and Apple Watch Ultra 2. Heart rate comes from WHOOP during workouts and from the watch the rest of the cycle.

<p align="center">
  <img src="docs/distance.svg" width="820" alt="Mean error against WHOOP, as a percentage of each scale. Recovery: whoop-formulas 4.3 %, wearable5.0 9.8 %, NOOP 13.2 %. Sleep performance: 1.6 %, 2.1 %, 9.1 %. Sleep need: 0.6 %, 1.1 %, 26.1 %. Sleep debt: 1.6 %, 2.4 %, 30.5 %. Day strain: 5.3 %, 6.8 %, 22.5 %. Activity strain: 1.1 %, 1.9 %, 8.7 %. HR zones: 3.2 %, 4.2 %, NOOP not comparable.">
</p>

**whoop-formulas** (this repo) has the smallest average error on all seven scores. Each is measured on 195 to 404 nights, cycles or workouts, and the
formulas are fitted only on data from before the one they predict. One exception: the correction for gaps in Apple Watch heart rate, used in day strain, comes from
later strap data (without it the error is 6.0 % instead of 5.3 %). I also chose the shape of the formulas while looking at this same data, so the real margins may be a bit smaller.

To be fair to both projects: NOOP has its own scores and doesn't set out to copy WHOOP's. Its HR zones are a share of maximum heart rate, not of heart rate reserve
like WHOOP's, so they are left out. And wearable5.0 was built on a different person's
data, so the chart shows it with its constants refitted to mine.

## The formulas

Every term, such as sleep consistency or intensity, is defined in the [glossary](GLOSSARY.md).

### Recovery

$$\text{recovery} = \frac{100}{1 + e^{-(0.63 + H + S)}}$$

$$H = 2.96a + 5.13a^2 + 3.87b^2 + 0.51\frac{b}{v} - 1.22\max(b - a, 0) - 0.62\ln\frac{v}{0.15}$$

$$S = 0.197p + 0.198\min(p + 1, 0) - 0.006(c - 60)$$

- $a$ and $b$: the natural log of tonight's HRV divided by the median HRV of the last 7 nights ($a$) and the last 30 nights ($b$)
- $v$: HRV variability, the standard deviation of ln(HRV) over the last 30 nights
- $p$: (sleep performance − 75) / 10
- $c$: sleep consistency, in %

**Example:** both medians are 50 ms, $v$ is 0.15, sleep performance is 80 % and sleep consistency is 60 %. HRV of 55 ms gives **80 %**, 50 ms gives **67 %** and 45 ms gives **54 %**.

### Strain

$$\text{strain} = 3.76 + 8.53\ln(1 + 0.0106 \cdot \text{load})$$

$$\text{load} = \sum_{\text{minutes}} e^{5.99(x - 0.5)} \qquad x = \frac{\text{heart rate} - \text{resting}}{\text{maximum} - \text{resting}}$$

- $x$: intensity. Only minutes above 0.31 count
- Load: cardiovascular load of the workout (for activity strain) or the cycle (for day strain)
- Resting: mean resting heart rate of the last 28 nights

**Example:** 45 minutes at 150 bpm, with resting 60 and maximum 190, gives **11.6**.

### HR zones

$$\text{zone starts at} = \text{resting} + z \cdot (\text{maximum} - \text{resting})$$

- $z$: 0.4, 0.6, 0.7, 0.8 and 0.9 for zones 1 to 5
- Resting: mean resting heart rate of the last 28 nights

**Example:** with resting 60 and maximum 190, the zones start at **112, 138, 151, 164 and 177 bpm**.

### Sleep need

$$\text{sleep need} = 465 + 9.57 \cdot d^{-0.28} \cdot e^{0.156d} + \text{debt} - \text{naps}$$

- Everything is in minutes, except $d$: day strain of the cycle that just ended
- Debt: sleep debt, from the next formula
- Naps: minutes asleep in naps since last night's sleep

**Example:** day strain 14, and 80 minutes of missed sleep with 70 % sleep performance: 465 + 40 + 40 = **545 minutes (9 h 5 min)**.

### Sleep debt

$$\text{debt} = k \cdot (\text{last night's sleep need} - \text{last night's asleep duration})$$

- In minutes, from 0 to 127.8
- $k$: 9/14 if last night's sleep performance was above 74 %, otherwise 1/2. This rule is right on about 75 % of nights

**Example:** you needed 480 minutes and slept 400, with 70 % sleep performance: 1/2 · 80 = **40 minutes**.

### Sleep performance

$$\text{sleep performance} = \frac{71}{1 + e^{-8.35(r - 0.449)}} + 0.19c + 0.37f - 33.8$$

- $r$: asleep duration / sleep need, at most 1
- $c$: sleep consistency, in %
- $f$: sleep efficiency, in %

**Example:** 420 minutes asleep with 480 needed, 60 % sleep consistency and 90 % sleep efficiency, gives **80 %**.

The constants above are rounded and fitted to my data, so yours will differ. The exact ones are in [constants.json](constants.json).

## Try it

1. In NOOP, go to **Settings → Backup & restore → Export…** and save the `.noopbak` file.
2. Run:

```bash
git clone https://github.com/majcheradam/whoop-formulas && cd whoop-formulas
python3 score.py my-backup.noopbak
```

For every night NOOP recorded, you get recovery, sleep performance, asleep duration, sleep need and day strain. You need Python 3 and nothing
else, and your data stays on your computer.

- Recovery appears once you have 10 earlier nights with HRV. Imported WHOOP nights count.
- Maximum heart rate is the one you set in NOOP, or else 208 − 0.7 × your age in NOOP. To use another, add `--hr-max 185`.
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
- [Glossary](GLOSSARY.md): what every term means
- [Methods and full results](docs/METHODS.md): the data, the error of every formula, how to reproduce it
- [Changelog](CHANGELOG.md): what each change did to the error, and what didn't help
- [formulas.py](formulas.py): the formulas as Python functions, with every input and unit described
- [score.py](score.py): scores a NOOP backup

<sub>[MIT license](LICENSE). Independent research. Not affiliated with WHOOP. Not a medical device and not medical advice.</sub>
