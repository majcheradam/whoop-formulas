"""Reads the WHOOP CSV export in data/ and gives its columns short names. Durations are in minutes, heart rate in bpm, HRV in ms.

rec recovery %, sp sleep performance %, cons sleep consistency %, eff sleep efficiency %, rhr resting heart rate, asleep light + deep + REM,
need sleep need, debt sleep debt, onset falling asleep, wake waking up, start/end the WHOOP cycle (one sleep onset to the next).
"""
import pandas as pd, numpy as np
import os, glob
ROOT=os.path.dirname(os.path.abspath(__file__))
D=sorted(glob.glob(ROOT+'/data/*my_whoop_data*/'))[-1]
CACHE=ROOT+'/cache/'
REN={'Recovery score %':'rec','Resting heart rate (bpm)':'rhr','Heart rate variability (ms)':'hrv','Skin temp (celsius)':'temp',
'Blood oxygen %':'spo2','Day Strain':'strain','Energy burned (cal)':'kcal','Max HR (bpm)':'maxhr','Average HR (bpm)':'avghr',
'Sleep onset':'onset','Wake onset':'wake','Sleep performance %':'sp','Respiratory rate (rpm)':'resp','Asleep duration (min)':'asleep',
'In bed duration (min)':'inbed','Light sleep duration (min)':'light','Deep (SWS) duration (min)':'deep','REM duration (min)':'rem',
'Awake duration (min)':'awake','Sleep need (min)':'need','Sleep debt (min)':'debt','Sleep efficiency %':'eff','Sleep consistency %':'cons',
'Cycle start time':'start','Cycle end time':'end','Cycle timezone':'tz','Nap':'nap'}
def cycles():
    c=pd.read_csv(D+'physiological_cycles.csv').rename(columns=REN)
    for k in ('start','end','onset','wake'): c[k]=pd.to_datetime(c[k])
    return c.sort_values('start').reset_index(drop=True)
def sleeps():
    s=pd.read_csv(D+'sleeps.csv').rename(columns=REN)
    for k in ('start','end','onset','wake'): s[k]=pd.to_datetime(s[k])
    return s.sort_values('onset').reset_index(drop=True)
def workouts():
    w=pd.read_csv(D+'workouts.csv')
    for k in ('Cycle start time','Workout start time','Workout end time'): w[k]=pd.to_datetime(w[k])
    return w
