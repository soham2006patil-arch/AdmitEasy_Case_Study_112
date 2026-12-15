"""Run with python3 reproduce.py in this directory. Uses the standard library."""
import csv
import json
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = (ROOT / "eligibility.py").read_text()
CUTOFF = date(2030, 6, 30)  # Fictional age reference date, unrelated to admissions opening.
RULES = {
    ("A", "current"): dict(minimum=Decimal("60"), youngest=17, oldest=23, approved=True),
    ("B", "current"): dict(minimum=Decimal("70"), youngest=18, oldest=None, approved=True),
    ("A", "prior"): dict(minimum=Decimal("55"), youngest=17, oldest=23, approved=True),
    ("X", "current"): dict(minimum=Decimal("60"), youngest=17, oldest=23, approved=False),
}
# Explicit seeded faults used to demonstrate staged defect accounting.
SEEDS = [
    ('percent < rule["minimum"]', 'percent <= rule["minimum"]'),
    ('age > rule["oldest"]', 'age >= rule["oldest"]'),
    ('return "REVIEW"', 'return "INELIGIBLE"'),
    ('rules.get((programme, cycle))', 'rules.get((programme, "current"))'),
]

def candidate(seeds):
    text = SOURCE
    for index in seeds:
        good, faulty = SEEDS[index]
        assert text.count(good) == 1
        text = text.replace(good, faulty)
    namespace = {}
    exec(compile(text, "fixture_candidate", "exec"), namespace)
    return namespace["evaluate"]

def birthday(years):
    return date(CUTOFF.year - years, CUTOFF.month, CUTOFF.day)

cases = []
def case(key, prog, mark, years, expected, cycle="current", dob=None, suite="system"):
    cases.append((key, suite, prog, cycle, mark, dob if dob is not None else birthday(years), expected))

for prog, minimum, youngest in [("A", 60, 17), ("B", 70, 18)]:
    for tag, delta in [("below", "-0.01"), ("at", "0"), ("above", "0.01")]:
        case(prog+"-mark-"+tag, prog, str(Decimal(minimum)+Decimal(delta)), 20,
             "INELIGIBLE" if tag == "below" else "ELIGIBLE")
    for delta in [-1, 0, 1]:
        case(prog+"-min-age"+str(delta), prog, "80", youngest+delta,
             "INELIGIBLE" if delta < 0 else "ELIGIBLE")
    for offset in [-1, 0, 1]:
        case(prog+"-birthday"+str(offset), prog, "80", 20,
             "INELIGIBLE" if offset > 0 else "ELIGIBLE", dob=birthday(youngest)+timedelta(days=offset))
for delta in [-1, 0, 1]:
    case("A-max-age"+str(delta), "A", "80", 23+delta, "INELIGIBLE" if delta>0 else "ELIGIBLE")
for offset in [-1, 0, 1]:
    case("A-turns-24-"+str(offset), "A", "80", 20, "ELIGIBLE" if offset>0 else "INELIGIBLE",
         dob=birthday(24)+timedelta(days=offset))
for value, result in [("-0.01","INVALID"),("0","INELIGIBLE"),("0.01","INELIGIBLE"),
                      ("99.99","ELIGIBLE"),("100","ELIGIBLE"),("100.01","INVALID"),
                      ("60.001","INVALID"),("NaN","INVALID"),("","INVALID"),("abc","INVALID")]:
    case("domain-"+(value or "empty"), "A", value, 20, result)
case("unknown", "Z", "80", 20, "REVIEW")
case("unsigned", "X", "80", 20, "REVIEW")
case("future-birth", "A", "80", 20, "INVALID", dob=CUTOFF+timedelta(days=1))
case("both-fail", "A", "59", 16, "INELIGIBLE")
case("B-no-maximum", "B", "80", 49, "ELIGIBLE")
case("A-same-input", "A", "65", 20, "ELIGIBLE")
case("B-same-input", "B", "65", 20, "INELIGIBLE")
case("prior-cycle", "A", "58", 20, "ELIGIBLE", cycle="prior", suite="held-out")
case("absent-cycle", "B", "80", 20, "REVIEW", cycle="next", suite="held-out")

rows = []
counts = {}
for phase, seeds, suites in [("initial", range(4), ["system"]),
                              ("system-retest", [3], ["system"]),
                              ("handover", [3], ["held-out"]),
                              ("final", [], ["system","held-out"])]:
    run = candidate(seeds)
    tally = Counter()
    for key, suite, prog, cycle, mark, dob, expected in cases:
        if suite not in suites:
            continue
        actual = run(RULES, prog, cycle, mark, dob, CUTOFF)
        status = "PASS" if expected == actual else "FAIL"
        rows.append([phase,key,prog,cycle,mark,dob,expected,actual,status])
        tally[status] += 1
    counts[phase] = dict(tally)
with (ROOT/"execution_log.csv").open("w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["stage","case","programme","cycle","percent","date_of_birth","expected","actual","status"])
    out.writerows(rows)
sloc = sum(bool(s.strip()) and not s.lstrip().startswith(("#",'"""')) for s in SOURCE.splitlines())
assert counts["initial"]["FAIL"] and counts["handover"]["FAIL"] == 2
assert "FAIL" not in counts["final"]
print(json.dumps(dict(counts=counts,sloc=sloc,density_per_kloc=4000/sloc),indent=2))

