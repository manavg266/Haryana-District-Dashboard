"""Create dummy data for the dashboard.

The 23 district names and their divisions are real. Every number and action is made up
and says nothing about how any district is really doing. The seed was picked so that Ambala comes first.
"""
import numpy as np
import pandas as pd

# agenda, indicator, unit, better, floor (score 0), target (score 100), typical start, spread
INDICATORS = [
    ("Road safety", "Deaths per 100 crashes", "", "lower", 60, 30, 47, 5),
    ("Road safety", "Pothole complaints fixed on time", "%", "higher", 30, 95, 62, 10),
    ("Road safety", "Dangerous spots repaired", "%", "higher", 0, 100, 38, 13),
    ("Public grievances", "Complaints closed on time", "%", "higher", 40, 98, 68, 9),
    ("Public grievances", "Complaints reopened", "%", "lower", 30, 5, 16, 4),
    ("Public grievances", "Citizens satisfied when called back", "%", "higher", 30, 85, 55, 8),
    ("Major projects", "Large projects on schedule", "%", "higher", 30, 95, 64, 10),
    ("Major projects", "Capital budget spent", "%", "higher", 30, 95, 63, 9),
    ("Cleanliness", "Waste separated at home", "%", "higher", 0, 90, 30, 11),
    ("Cleanliness", "Sewage plants meeting standards", "%", "higher", 40, 100, 74, 9),
    ("Industry and jobs", "Industry issues resolved", "%", "higher", 20, 90, 52, 11),
    ("Industry and jobs", "Women in the labour force", "%", "higher", 10, 40, 24, 4),
    ("Health", "Children fully immunised", "%", "higher", 70, 99, 88, 4),
    ("Health", "Pregnancies registered early", "%", "higher", 50, 95, 74, 6),
    ("Health", "TB patients treated successfully", "%", "higher", 60, 95, 81, 4),
    ("Girls' welfare", "Girls born per 1,000 boys", "", "higher", 850, 950, 908, 14),
    ("Girls' welfare", "Anganwadis with a working toilet", "%", "higher", 50, 100, 80, 8),
    ("Education", "Class 3 children reading at level", "%", "higher", 20, 80, 45, 8),
    ("Education", "Teacher posts vacant", "%", "lower", 40, 5, 24, 5),
    ("Water", "Flooding spots fixed", "%", "higher", 0, 100, 42, 13),
    ("Water", "Groundwater drawn, share of yearly supply", "%", "lower", 180, 95, 134, 15),
    ("Farming", "Farmers paid on time", "%", "higher", 50, 99, 82, 7),
    ("Farming", "Farmland moved to less thirsty crops", "%", "higher", 0, 30, 10, 4),
    ("Drug prevention", "Villages verified drug-free", "%", "higher", 10, 80, 44, 9),
    ("Drug prevention", "People followed up after treatment", "%", "higher", 20, 95, 53, 11),
    ("E-Office", "Files handled on e-Office", "%", "higher", 20, 100, 63, 10),
    ("E-Office", "Files cleared on time", "%", "higher", 40, 95, 67, 8),
    ("E-Office", "Files pending over 30 days", "%", "lower", 40, 5, 21, 5),
]
DIVISIONS = {"Ambala": ["Ambala", "Kurukshetra", "Panchkula", "Yamunanagar"],
             "Faridabad": ["Faridabad", "Nuh", "Palwal"],
             "Gurugram": ["Gurugram", "Mahendragarh", "Rewari"],
             "Hisar": ["Fatehabad", "Hansi", "Hisar", "Jind", "Sirsa"],
             "Karnal": ["Kaithal", "Karnal", "Panipat"],
             "Rohtak": ["Bhiwani", "Charkhi Dadri", "Jhajjar", "Rohtak", "Sonipat"]}
DISTRICTS = {d: v for v, names in DIVISIONS.items() for d in names}
QUARTERS = [f"{y} Q{q}" for y in (2025, 2026) for q in (1, 2, 3, 4)]
OWNERS = {"Road safety": "Roads officer", "Public grievances": "Grievance officer", "Major projects": "Projects officer",
          "Cleanliness": "Municipal officer", "Industry and jobs": "Industries officer", "Health": "Health officer",
          "Girls' welfare": "Women and child officer", "Education": "Education officer", "Water": "Water officer",
          "Farming": "Agriculture officer", "Drug prevention": "Social justice officer", "E-Office": "E-Office officer"}
STEPS = {"Road safety": ["Repair the five most dangerous spots", "Clear overdue pothole complaints"],
         "Public grievances": ["Call back one in ten citizens before closing", "Clear complaints past their time limit"],
         "Major projects": ["Fix a firm date for each delayed project", "Release pending contractor payments"],
         "Cleanliness": ["Start four-bin collection in every ward", "Repair sewage plants below standard"],
         "Industry and jobs": ["Hold the monthly industry meeting", "Open a creche at the industrial estate"],
         "Health": ["Visit homes of children who missed vaccines", "Register pregnancies in the first three months"],
         "Girls' welfare": ["Inspect ultrasound centres with unusual patterns", "Build missing anganwadi toilets"],
         "Education": ["Start a daily reading hour", "Move teachers to schools with the largest gaps"],
         "Water": ["Clean drains before the monsoon", "Prepare village water budgets"],
         "Farming": ["Settle verified farmer payments", "Hold village camps on crop change"],
         "Drug prevention": ["Recheck villages declared drug-free", "Follow up people who finished treatment"],
         "E-Office": ["Review files pending over 30 days each week", "Start all new files on e-Office"]}


def make(seed=27):
    rng = np.random.default_rng(seed)
    ability = {d: rng.normal(0, .55) for d in DISTRICTS}
    rows = []
    for a, name, unit, better, floor, target, start, spread in INDICATORS:
        good = 1 if better == "higher" else -1
        lo, hi = min(floor, target), max(floor, target)
        for d in DISTRICTS:
            v = start + good * spread * (ability[d] + rng.normal(0, .75))
            pace = good * (hi - lo) * rng.normal(.018, .017)
            inflate = max(0, rng.normal(.02, .035)) + (.13 if rng.random() < .07 else 0)
            for q, quarter in enumerate(QUARTERS):
                true = v + pace * q + rng.normal(0, (hi - lo) * .012)
                cap = (0, 100) if unit == "%" and target <= 100 and "Groundwater" not in name else (0, 2000)
                reported = np.clip(true + good * inflate * (hi - lo), *cap)
                checked = np.clip(true, *cap) if q >= 4 else np.nan  # field checks began in 2026
                nd = 0 if target > 200 else 1
                rows.append([d, name, quarter, round(reported, nd), round(checked, nd)])
    data = pd.DataFrame(rows, columns=["district", "indicator", "quarter", "reported", "checked"])
    acts = []
    for d in DISTRICTS:
        for a in rng.choice(list(STEPS), 5, replace=False):
            due = pd.Timestamp("2026-10-15") + pd.Timedelta(days=int(rng.integers(0, 170)))
            status = rng.choice(["Not started", "In progress", "Done"], p=[.25, .45, .3])
            acts.append([d, a, STEPS[a][int(rng.integers(0, 2))], OWNERS[a], due.date().isoformat(), status,
                         "yes" if status == "Done" and rng.random() < .6 else "no"])
    return data, pd.DataFrame(acts, columns=["district", "agenda", "action", "owner", "due", "status", "proof"])


if __name__ == "__main__":
    data, actions = make()
    data.to_csv("data.csv", index=False)
    actions.to_csv("actions.csv", index=False)
    pd.DataFrame([i[:6] for i in INDICATORS], columns=["agenda", "indicator", "unit", "better", "floor", "target"]
                 ).to_csv("indicators.csv", index=False)
    pd.DataFrame(DISTRICTS.items(), columns=["district", "division"]).to_csv("districts.csv", index=False)
