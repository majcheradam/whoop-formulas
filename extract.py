"""Splits an Apple Health export.xml into one CSV per data type (hr.csv, sleep.csv, steps.csv, ...): source, start, end, value.
    python extract.py data/<export>/export.xml cache/me
"""
import sys, csv, re, xml.etree.ElementTree as ET
src, out = sys.argv[1], sys.argv[2]
keep = {"HKQuantityTypeIdentifierHeartRate":"hr","HKQuantityTypeIdentifierHeartRateVariabilitySDNN":"sdnn",
 "HKQuantityTypeIdentifierRespiratoryRate":"resp","HKQuantityTypeIdentifierOxygenSaturation":"spo2",
 "HKQuantityTypeIdentifierRestingHeartRate":"rhr","HKCategoryTypeIdentifierSleepAnalysis":"sleep",
 "HKQuantityTypeIdentifierActiveEnergyBurned":"aeb","HKQuantityTypeIdentifierStepCount":"steps",
 "HKQuantityTypeIdentifierAppleSleepingWristTemperature":"wtemp","HKQuantityTypeIdentifierBodyMass":"mass",
 "HKQuantityTypeIdentifierVO2Max":"vo2"}
fh = {}; w = {}
def writer(k):
    if k not in w:
        fh[k]=open(f"{out}/{k}.csv","w",newline=""); w[k]=csv.writer(fh[k]); w[k].writerow(["source","start","end","value"])
    return w[k]
n=0
for ev, el in ET.iterparse(src, events=("end",)):
    if el.tag=="Record":
        k=keep.get(el.get("type"))
        if k: writer(k).writerow([el.get("sourceName"),el.get("startDate"),el.get("endDate"),el.get("value")])
        el.clear(); n+=1
    elif el.tag=="Workout":
        writer("workouts").writerow([el.get("sourceName"),el.get("startDate"),el.get("endDate"),el.get("workoutActivityType")]); el.clear()
    elif el.tag in ("ClinicalRecord","Correlation","ActivitySummary"): el.clear()
for f in fh.values(): f.close()
print("records",n)
