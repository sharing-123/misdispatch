"""Builds misdispatch.ipynb and runs it, so that it is published with its outputs.

pip install nbformat nbclient ipykernel matplotlib requests
python showcase/build_notebook.py
"""

import os
import re
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/sharing-123/misdispatch/main"
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))  # noqa: E731


def code(s, form=False):
    cells.append(nbf.v4.new_code_cell(s.strip(), metadata={"cellView": "form"} if form else {}))


md(f"""
<p align="center"><a href="https://sharing-123.github.io/misdispatch/"><img src="{RAW}/assets/banner.webp" width="100%" alt="Called something else, a black glass city at night"></a></p>

<p align="center"><a href="https://sharing-123.github.io/misdispatch/">3D journey</a> · <a href="https://github.com/sharing-123/misdispatch">GitHub</a> · <a href="https://osf.io/udrzg">Registration</a></p>

<p align="center"><img src="{RAW}/assets/journey.webp" width="100%" alt="One uncut flight from the city to a silent heart"></p>
""")
md("""
## The live 3D journey

Scroll inside the frame to fly from the city to the last chapter. Run the cell if the frame is empty.
""")
code(
    """
from IPython.display import IFrame

IFrame("https://sharing-123.github.io/misdispatch/", width="100%", height=720)
""",
    form=True,
)
md("""
# When a cardiac arrest is called something else

This notebook measures how often New York City dispatchers first coded a cardiac arrest as something else, and how much later the first unit arrived. It downloads real public records while it runs. In Colab choose Runtime, then Run all. It takes about two minutes and needs no account.

| Chapter | |
|:--|:--|
| 1 | Install |
| 2 | A made-up city where the answer is known |
| 3 | A year of real calls |
| 4 | The clock, minute by minute |
| 5 | Priority or word |
| 6 | Twenty-one years |
| 7 | The preregistered tests |
| 8 | When the comparison is not fair |
| 9 | Your own file |

## 1. Install
""")
code("%pip install -q git+https://github.com/sharing-123/misdispatch matplotlib requests")
code("""
import io, json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

import misdispatch as md

INK, SILK, MUTED, AMBER, WINE = "#0a0706", "#f4ebdf", "#a99c90", "#ffbe73", "#e0626a"
plt.rcParams.update({
    "figure.facecolor": INK, "axes.facecolor": INK, "savefig.facecolor": INK, "figure.dpi": 130,
    "text.color": SILK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": "#3a2e28", "axes.spines.top": False, "axes.spines.right": False,
    "font.family": "serif", "font.size": 11, "axes.titlesize": 17, "axes.titlelocation": "left", "axes.titlepad": 14,
})
print("misdispatch", md.__version__)
""")
md("""
## 2. A made-up city where the answer is known

Before trusting a ruler, measure something of known length. `synthetic_city` draws a dispatch log in which late-coded arrests take exactly 1.30 times as long. No row describes a real person.
""")
code("""
print(md.audit(md.synthetic_city(), first="first_code", final="final_code", target=["ARREST"],
               created="created", arrived="arrived", within=["district"]))
""")
md("""
The interval should hold 1.30. One city could be luck, so here are forty.
""")
code("""
runs = [md.audit(md.synthetic_city(calls=4000, seed=s), first="first_code", final="final_code", target=["ARREST"],
                 created="created", arrived="arrived", within=["district"]) for s in range(40)]
fig, ax = plt.subplots(figsize=(9, 3.2))
for i, r in enumerate(runs):
    hit = r.lo < 1.3 < r.hi
    ax.plot([i, i], [r.lo, r.hi], color=AMBER if hit else WINE, lw=2)
    ax.plot(i, r.ratio, "o", color=AMBER if hit else WINE, ms=4)
ax.axhline(1.3, color=SILK, lw=0.8, ls=":")
ax.set(title="Forty synthetic cities, one truth", ylabel="ratio", xticks=[])
plt.show()
print(sum(r.lo < 1.3 < r.hi for r in runs), "of 40 intervals hold the truth")
""")
md("""
## 3. A year of real calls

Now New York. The next cell asks [NYC Open Data](https://data.cityofnewyork.us/d/76xm-jjuj) for every incident of 2025 that ended with an arrest code. The records are public and carry no names, ages or addresses.
""")
code("""
YEAR = 2025
arrest = "('ARREST','ARREFC','ARREFT','ARRERF','ARSTFC','T-ARST')"
reply = requests.get("https://data.cityofnewyork.us/resource/76xm-jjuj.csv", timeout=300, params={
    "$select": "incident_id,incident_datetime,initial_call_type,initial_severity_level_code,final_call_type,"
               "incident_response_seconds_qy,valid_incident_rspns_time_indc,reopen_indicator,transfer_indicator,zipcode",
    "$where": f"final_call_type in{arrest} AND incident_datetime between '{YEAR}-01-01T00:00:00' and '{YEAR}-12-31T23:59:59'",
    "$limit": 100000})
reply.raise_for_status()
Path("nyc.csv").write_text(reply.text, encoding="utf8")

calls = md.read("nyc.csv")
calls = calls[(calls.valid_incident_rspns_time_indc == "Y") & (calls.reopen_indicator != "Y") & (calls.transfer_indicator != "Y")]
print(f"{len(calls):,} arrests in {YEAR}")
""")
code("""
nyc = dict(final="final_call_type", target=["ARREST", "ARREFC", "ARREFT", "ARRERF", "ARSTFC", "T-ARST"], first="initial_call_type",
           created="incident_datetime", seconds="incident_response_seconds_qy", within=["zipcode"],
           priority="initial_severity_level_code", incident="incident_id")
year = md.audit(calls, **nyc)
print(year)
""")
md("""
One year is a small part of the study, which used all of them and compared calls inside the same ZIP code, year and four-hour block.

## 4. The clock, minute by minute

What share of patients was still waiting?
""")
code("""
seconds = pd.to_numeric(calls.incident_response_seconds_qy).clip(1, 7200)
late = ~calls.initial_call_type.isin(nyc["target"])
grid = np.arange(0, 901, 5)
fig, ax = plt.subplots(figsize=(9, 4.4))
for mask, color, name in ((~late, AMBER, "named at once"), (late, WINE, "first called something else")):
    waiting = [(seconds[mask] > g).mean() * 100 for g in grid]
    ax.plot(grid / 60, waiting, color=color, lw=2.6)
    ax.fill_between(grid / 60, waiting, color=color, alpha=0.07)
    at8 = (seconds[mask] > 480).mean() * 100
    ax.plot(8, at8, "o", color=color)
    ax.annotate(f"{at8:.0f}%  {name}", (8, at8), xytext=(-10, -14) if color == AMBER else (10, 8),
                textcoords="offset points", ha="right" if color == AMBER else "left", color=color)
ax.axvline(8, color=MUTED, lw=0.7, ls=":")
ax.set(title=f"Still waiting for the first unit, {YEAR}", xlabel="minutes since the call was created", ylabel="patients, %", xlim=(0, 15), ylim=(0, 100))
plt.show()
""")
md("""
## 5. Priority or word

Every first code carries a severity level, with 1 the most urgent. If the word were the problem, a wrong word at level 1 would cost as much as any other. These are the results of the full study, read from the repository.
""")
code(f"""
BASE = "results" if Path("results/part_a.json").exists() else "{RAW}/results"

def fetch(name):
    text = Path(f"{{BASE}}/{{name}}").read_text(encoding="utf8") if BASE == "results" else requests.get(f"{{BASE}}/{{name}}", timeout=60).text
    return json.loads(text) if name.endswith("json") else pd.read_csv(io.StringIO(text))

part = fetch("part_a.json")
levels = [part[f"sev:{{k}}"] for k in range(1, 8)]
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(range(1, 8), [r["ratio"] - 1 for r in levels], bottom=1, color=[AMBER] + [WINE] * 6, width=0.55)
for k, r in enumerate(levels, 1):
    ax.plot([k, k], [r["lo"], r["hi"]], color=SILK, lw=1.4)
    ax.text(k, r["hi"] + 0.02, f"{{r['ratio']:.2f}}", ha="center", fontsize=13)
ax.set(title="The wait follows the first priority", xlabel="first severity level", ylabel="ratio to arrests coded at once", ylim=(1, 1.95))
plt.show()
""")
md("""
## 6. Twenty-one years

Has it become rarer?
""")
code("""
years = fetch("yearly.csv")
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.bar(years.year, years.late * 100, color="#4a1720", width=0.7)
ax.plot(years.year, years.late * 100, color=WINE, lw=2.4, marker="o", ms=4)
ax.set(title="Arrests first coded as something else", ylabel="%", ylim=(0, 40))
plt.show()
t = part["trend_A"]
print(f"Within neighbourhoods: {t['pp_per_decade']:+.2f} percentage points per decade (95% CI {t['lo']:.2f} to {t['hi']:.2f})")
""")
md("""
## 7. The preregistered tests

The arrest records had been explored before the protocol was written. These three tests had not been touched. They were [registered](https://osf.io/udrzg), the code was frozen, and each ran once.
""")
code("""
names = {"B1": "Choking, New York", "B2": "First coded unconscious, New York", "B3": "Emergency transport, San Francisco"}
tests = {k: fetch(f"locked_{k}.json") for k in names}
pd.DataFrame([{"test": k, "what": names[k], "calls": f"{t['n']:,}", "median, at once": f"{t['median_ref']:.0f} s", "median, late": f"{t['median_exp']:.0f} s",
               "ratio (95% CI)": f"{t['ratio']:.2f} ({t['lo']:.2f} to {t['hi']:.2f})", "confirmed": t["confirmed"]} for k, t in tests.items()]).set_index("test")
""")
md("""
## 8. When the comparison is not fair

Suppose slow districts also code late more often. The crude ratio then blames the code for the district. The package holds the district constant and says so.
""")
code("""
unfair = md.synthetic_city(uneven=1.1, seed=2)     # the true ratio is still 1.30
r = md.audit(unfair, first="first_code", final="final_code", target=["ARREST"], created="created", arrived="arrived", within=["district"])
print(f"crude {r.crude:.2f}, stratified {r.ratio:.2f}\\n")
for w in r.warnings:
    print(w.code, "|", w.message)
""")
md("""
## 9. Your own file

Any CSV with a first code, a final code and a response time will do. Replace the names below with yours.

```python
mine = md.read("calls.csv")            # column names become lower case
print(md.audit(mine, first="first_code", final="final_code", target=["ARREST"],
               created="created", arrived="arrived", within=["zip"]))
```

Or without Python:

```bash
misdispatch calls.csv --first first_code --final final_code --target ARREST --created created --arrived arrived --within zip
```

## What this cannot tell you

The records hold no survival, so a delay here is not a death. The final code rests on what callers said and not on a diagnosis. Some patients were alive when the call came in and arrested later, and for them the first code was right.
""")

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata = {
    "colab": {"provenance": [], "toc_visible": True},
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
}
for i, c in enumerate(nb.cells):
    c["id"] = f"cell-{i:02d}"
install = next(c for c in nb.cells if c.cell_type == "code" and c.source.startswith("%pip"))
source, install.source = install.source, "pass"  # the package is already here
os.environ["PYTHONWARNINGS"] = "ignore"
work = ROOT / ".cache" / "notebook"
(work / "results").mkdir(parents=True, exist_ok=True)
for f in (ROOT / "results").iterdir():
    (work / "results" / f.name).write_bytes(f.read_bytes())
NotebookClient(nb, timeout=400, resources={"metadata": {"path": str(work)}}).execute()
install.source, install.outputs = source, []
for c in nb.cells:
    c.metadata.pop("execution", None)
text = nbf.writes(nb) + "\n"
leak = re.search(r"[A-Z]:\\\\|/Users/|/home/", text)
assert not leak, f"local path in the notebook: {leak}"
(ROOT / "misdispatch.ipynb").write_text(text, encoding="utf8", newline="\n")
print(f"misdispatch.ipynb, {len(cells)} cells, {len(text) / 1e6:.1f} MB")
