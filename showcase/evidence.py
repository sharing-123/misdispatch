"""Collects every number shown on the page and in the README from results/. Nothing is typed by hand."""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"


def load(name):
    return json.loads((RES / f"{name}.json").read_text(encoding="utf8"))


def est(r, digits=6):
    return [round(r[k], digits) for k in ("ratio", "lo", "hi")]


part = load("part_a")
flow, risk, recent = part["flow"], part["risk_main"], part["risk_recent"]
years, hours = pd.read_csv(RES / "yearly.csv"), pd.read_csv(RES / "hourly.csv")
q = pd.read_csv(RES / "quantiles.csv")
calls = pd.read_csv(RES / "calls_per_arrest.csv", index_col=0)["calls_per_arrest"]
words = {
    "unconscious": "unconscious",
    "breathing": "breathing",
    "injury or other": "injury",
    "unknown": "unknown",
    "other medical": "sick",
}
evidence = {
    "arrests": flow["analysed"],
    "late": flow["late"],
    "share": round(flow["late_share"], 6),
    "zips": flow["zips"],
    "main": est(part["main"]),
    "median": [part["main"]["med0"], part["main"]["med1"]],
    "over8": [round(risk["over8_0"], 6), round(risk["over8_1"], 6)],
    "over8recent": [round(recent["over8_0"], 6), round(recent["over8_1"], 6)],
    "seconds": [round(risk[k], 6) for k in ("sec", "sec_lo", "sec_hi")],
    "quantiles": {"once": q["arrest_first"].tolist(), "late": q["late"].tolist()},
    "words": [
        {
            "word": label,
            "ratio": est(part[f"group:{g}"]),
            "median": part[f"group:{g}"]["med1"],
            "n": part[f"group:{g}"]["exposed"],
        }
        for g, label in words.items()
    ],
    "priority": [{"level": k, "ratio": est(part[f"sev:{k}"]), "n": part[f"sev:{k}"]["exposed"]} for k in range(1, 8)],
    "deaths": {
        "n": flow["deaths"],
        "never": flow["deaths_never"],
        "ratio": est(part["deaths"]),
        "ratio_never": est(part["deaths_never"]),
    },
    "sf_deaths": {"ratio": est(part["sf:2"]), "n": part["sf:2"]["exposed"]},
    "tests": {
        k: {
            "ratio": est(t),
            "n": t["n"],
            "exposed": t["exposed"],
            "median": [t["median_ref"], t["median_exp"]],
            "over8": [round(t["over8_ref"], 6), round(t["over8_exp"], 6)],
            "confirmed": t["confirmed"],
        }
        for k, t in ((k, load(f"locked_{k}")) for k in ("B1", "B2", "B3"))
    },
    "trend": [round(part["trend_A"][k], 2) for k in ("pp_per_decade", "lo", "hi")],
    "years": [[int(y), round(s, 6)] for y, s in zip(years["year"], years["late"], strict=True)],
    "hours": [round(s, 6) for s in hours["late"]],
    "calls_per_arrest": {k: round(float(calls[k]), 1) for k in ("UNC", "DIFFBR", "UNKNOW", "INJURY")},
}
text = json.dumps(evidence, indent=1) + "\n"
(ROOT / "docs" / "evidence.json").write_text(text, encoding="utf8", newline="\n")
print(f"docs/evidence.json, {len(text):,} characters")
