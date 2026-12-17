# whoop-formulas

Open formulas that reproduce WHOOP's scores from a wearer's own measurements. Success means a small error against WHOOP, not a better prediction of health.

WHOOP's own word is the canonical one wherever WHOOP has one. NOOP's names (Charge, Rest, Effort) are only used for NOOP's scores.

## Language

### People and projects

**Wearer**:
The one person whose data the formulas are fitted on and measured against.
_Avoid_: User, you (when describing results)

**latest**:
The current formulas of this repo, as a name in result tables. Always lowercase. Charts label them majcheradam/whoop-formulas.
_Avoid_: New, ours

**As shipped**:
Another project's formula with the constants its authors published.
_Avoid_: Original, default

**Refit**:
Another project's formula with its constants fitted again to the wearer.
_Avoid_: Recalibrated, tuned

### Time

**Cycle**:
WHOOP's day: from falling asleep to falling asleep the next night. It can last far less or more than 24 hours, and can have no sleep at all.
_Avoid_: Day (on its own), calendar day

**Main sleep**:
The sleep WHOOP, or the wearer correcting WHOOP, marks as the night's sleep. It is usually but not always the longest.
_Avoid_: Night sleep, longest sleep

**Nap**:
Any sleep marked as a nap, whatever its length. It lowers the next sleep need and never has its own recovery.
_Avoid_: Short sleep

### Measurements

**HRV**:
Heart rate variability during sleep, one value per night.
_Avoid_: HRV score

**HRV variability**:
How much a wearer's nightly HRV has differed from night to night over the last 30 nights.
_Avoid_: Spread, stability, unstable HRV

**Resting heart rate**:
One nightly value. Strain and zones use its mean over the 28 nights before.
_Avoid_: RHR, rest

**Intensity**:
How hard the heart works at one moment: heart rate as a share of heart rate reserve, from 0 % at resting heart rate to 100 % at maximum.
_Avoid_: Effort (NOOP's own score), reserve (on its own)

**Cardiovascular load**:
What strain measures: the minutes of a cycle or workout, each weighted by its intensity. WHOOP publishes no number for it, so any value here is a reconstruction.
_Avoid_: Effort points, training load

**Asleep duration**:
Light, deep and REM sleep together, without time awake in bed.
_Avoid_: Time asleep, sleep duration, time in bed

### Scores

**Score**:
A number WHOOP calculates from measurements, which a formula here tries to reproduce.
_Avoid_: Metric, measurement

**Recovery**:
WHOOP's 0–100 % score for a main sleep.
_Avoid_: Charge (NOOP's own score), readiness

**Sleep performance**:
WHOOP's 0–100 % score for a main sleep, driven mostly by asleep duration against sleep need.
_Avoid_: Rest (NOOP's own score), sleep score, sleep quality

**Sleep consistency**:
WHOOP's 0–100 % score for how similar bed and wake times are over 4 days. Here it is an input and is not reproduced.
_Avoid_: Regularity

**Sleep efficiency**:
The share of time in bed spent asleep. Here it is an input and is not reproduced.

**Sleep need**:
The asleep duration WHOOP asks for in the next main sleep.
_Avoid_: Sleep goal, target

**Sleep debt**:
The part of the previous main sleep's shortfall that WHOOP adds to the next sleep need. It is a share of the missing sleep, not all of it.
_Avoid_: Missing sleep, shortfall

**Day strain**:
WHOOP's 0–21 score for one cycle.
_Avoid_: Effort (NOOP's own score)

**Activity strain**:
WHOOP's 0–21 score for one workout.
_Avoid_: Workout strain

**HR zone**:
One of five bands of intensity, 1 to 5, that WHOOP sorts workout time into.
_Avoid_: Workout zone, training zone

### Accuracy

**Error**:
The mean absolute difference between a formula's score and WHOOP's.
_Avoid_: Distance, miss, accuracy

**Walk-forward**:
Measured only on data later than everything the formula was fitted on.
_Avoid_: Tested, validated
