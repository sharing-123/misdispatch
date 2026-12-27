"""Each check must speak when it should and stay silent when it should."""

import json
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

import misdispatch as md
from misdispatch.cli import main

BASE = {"first": "first_code", "final": "final_code", "target": ["ARREST"], "created": "created", "arrived": "arrived"}
FULL = {**BASE, "within": ["district"]}


def codes(report):
    return {w.code for w in report.warnings}


@pytest.fixture(scope="module")
def city():
    return md.synthetic_city()


def test_finds_the_true_delay_and_stays_silent(city):
    r = md.audit(city, **FULL, priority="first_priority", incident="incident")
    assert r.lo < 1.3 < r.hi and abs(r.ratio - 1.3) < 0.03
    assert r.fair and codes(r) == set()
    assert abs(r.share - 0.3) < 0.02
    assert set(r.by_priority) == {"2", "3", "4"}


def test_no_delay_is_reported_as_none():
    r = md.audit(md.synthetic_city(delay=1.0, seed=4), **FULL)
    assert r.lo < 1 < r.hi and r.fair


def test_interval_covers_the_truth_about_95_percent_of_the_time():
    hits = 0
    for seed in range(200):
        r = md.audit(md.synthetic_city(calls=2500, delay=1.2, seed=seed), first="first_code", final="final_code",
                     target=["ARREST"], created="created", arrived="arrived", within=["district"])  # fmt: skip
        hits += r.lo < 1.2 < r.hi
    assert 0.90 <= hits / 200 <= 0.99


def test_matches_least_squares_with_dummy_variables():
    rng = np.random.default_rng(0)
    g, x = rng.integers(0, 8, 400), rng.integers(0, 2, 400)
    y = 5 + 0.1 * g + 0.25 * x + rng.normal(0, 0.3, 400)
    design = np.column_stack([x, *(g == k for k in range(8))]).astype(float)
    b, *_ = np.linalg.lstsq(design, y, rcond=None)
    bread, u = np.linalg.inv(design.T @ design), y - design @ b
    meat = sum(np.outer(s, s) for s in (design[g == k].T @ u[g == k] for k in range(8)))
    se = np.sqrt((bread @ meat @ bread)[0, 0] * 8 / 7)
    r = md.ratio(np.exp(y), x, g, g)
    assert np.isclose(np.log(r["ratio"]), b[0]) and np.isclose(np.log(r["hi"]) - b[0], 1.96 * se)


def test_slow_districts_that_code_late_are_called_out():
    r = md.audit(md.synthetic_city(uneven=1.1, seed=2), **FULL)
    assert "confounded" in codes(r)
    assert r.crude > 1.45 and r.lo < 1.3 < r.hi


def test_missing_times(city):
    d = city.copy()
    d.loc[(d.first_code != "ARREST") & (d.index % 5 == 0), "arrived"] = None
    assert "missing-times" in codes(md.audit(d, **FULL))


def test_unit_rows_are_reduced_to_the_first_arrival(city):
    second = city.head(3000).copy()
    second["arrived"] = (pd.to_datetime(second.arrived) + pd.Timedelta(minutes=9)).astype(str)
    r = md.audit(pd.concat([second, city]), **FULL, incident="incident")
    assert "several-units" in codes(r)
    assert r.incidents == len(city) and r.ratio == pytest.approx(md.audit(city, **FULL).ratio)


def test_other_warnings(city):
    small = md.synthetic_city(calls=120, seed=3)
    assert {"few-late", "thin-strata"} <= codes(md.audit(small, **FULL))
    assert "no-place" in codes(md.audit(city, **BASE))
    assert "few-clusters" in codes(md.audit(city[city.district.isin(["D1", "D2", "D3"])], **FULL))
    d = city.assign(seconds=((pd.to_datetime(city.arrived) - pd.to_datetime(city.created)).dt.total_seconds() // 60 + 1) * 60)
    r = md.audit(d, first="first_code", final="final_code", target="ARREST", seconds="seconds", within=["district"])
    assert {"whole-minutes", "no-clock"} <= codes(r)
    blank = city.copy()
    blank.loc[:9, "first_code"] = None
    assert "blank-first-code" in codes(md.audit(blank, **FULL))
    lost = city.copy()
    lost.loc[lost.index % 10 == 0, "district"] = None
    assert "missing-strata" in codes(md.audit(lost, **FULL))


def test_cases_chosen_by_outcome(city):
    d = city.assign(outcome=np.where(city.index % 2, "died", "lived"), final_code="SICK")
    r = md.audit(d, first="first_code", target=["ARREST"], cases=("outcome", ["died"]), created="created",
                 arrived="arrived", within=["district"])  # fmt: skip
    assert r.incidents == len(city) // 2 and r.selected_by == "outcome" and r.fair


def test_impossible_questions_are_refused(city):
    with pytest.raises(ValueError, match="nothing to compare"):
        md.audit(city[city.first_code == "ARREST"], **FULL)
    with pytest.raises(ValueError, match="no emergency"):
        md.audit(city, **{**FULL, "target": ["NOPE"]})
    with pytest.raises(KeyError, match="nowhere"):
        md.audit(city, **{**FULL, "within": ["nowhere"]})
    with pytest.raises(ValueError, match="either seconds"):
        md.audit(city, first="first_code", final="final_code", target=["ARREST"])
    with pytest.raises(ValueError, match="nothing can be compared"):
        md.ratio([1, 2], [1, 0], ["a", "b"], ["a", "b"])


def test_command_line(tmp_path, capsys, city):
    f = tmp_path / "calls.csv"
    city.rename(columns=str.upper).to_csv(f, index=False)
    args = [str(f), "--first", "FIRST_CODE", "--final", "FINAL_CODE", "--target", "ARREST", "--created", "CREATED"]
    assert main([*args, "--arrived", "ARRIVED", "--within", "DISTRICT", "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["fair"] and out["late"] == int((city.first_code != "ARREST").sum())
    assert main([*args, "--arrived", "ARRIVED"]) == 1
    assert "WARNING no-place" in capsys.readouterr().out
    assert main([str(tmp_path / "absent.csv"), "--preset", "nyc"]) == 2
    done = subprocess.run([sys.executable, "-m", "misdispatch", "--demo"], capture_output=True, text=True)
    assert done.returncode == 0 and "Synthetic city" in done.stdout


def test_new_york_preset(tmp_path, capsys, city):
    d = pd.DataFrame({
        "INCIDENT_ID": city.incident, "INCIDENT_DATETIME": city.created, "INITIAL_CALL_TYPE": city.first_code,
        "FINAL_CALL_TYPE": "ARREFC", "INITIAL_SEVERITY_LEVEL_CODE": city.first_priority, "ZIPCODE": city.district,
        "INCIDENT_RESPONSE_SECONDS_QY": (pd.to_datetime(city.arrived) - pd.to_datetime(city.created)).dt.total_seconds(),
    })  # fmt: skip
    d.to_csv(tmp_path / "nyc.csv", index=False)
    assert main([str(tmp_path / "nyc.csv"), "--preset", "nyc", "--json"]) == 0
    assert 1.27 < json.loads(capsys.readouterr().out)["ratio"] < 1.33
