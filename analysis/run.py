"""Downloads the public records and repeats the study in ./work. Needs pandas<3, requests, scipy, statsmodels, matplotlib.

python analysis/run.py            # everything
python analysis/run.py download   # only the records seen before registration
"""

import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
WORK, DATA = ROOT / "work", ROOT / "data"
NYC = "https://data.cityofnewyork.us/resource/76xm-jjuj.csv"
SF = "https://data.sf.gov/resource/nuek-vuh3.csv"
ARREST = "('ARREST','ARREFC','ARREFT','ARRERF','ARSTFC','T-ARST')"
NYC_COLUMNS = (
    "incident_id,incident_datetime,initial_call_type,initial_severity_level_code,final_call_type,"
    "final_severity_level_code,dispatch_response_seconds_qy,incident_response_seconds_qy,incident_travel_tm_seconds_qy,"
    "valid_incident_rspns_time_indc,valid_dispatch_rspns_time_indc,first_on_scene_datetime,first_hosp_arrival_datetime,"
    "incident_disposition_code,borough,zipcode,held_indicator,reopen_indicator,transfer_indicator"
)
SF_COLUMNS = (
    "incident_number,original_priority,final_priority,received_dttm,entry_dttm,dispatch_dttm,response_dttm,"
    "on_scene_dttm,unit_type,unit_id,zipcode_of_incident,neighborhoods_analysis_boundaries"
)


def fetch(job):
    url, path, columns, where, order = job
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        query = {"$select": columns, "$where": where, "$order": order, "$limit": 1_000_000}
        for attempt in range(5):  # the portals sometimes cut a long reply short
            try:
                reply = requests.get(url, params=query, timeout=900)
                reply.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 4:
                    raise
                time.sleep(10 * (attempt + 1))
        path.write_text(reply.text, encoding="utf8")
    print(path.name, flush=True)
    return path


def download():
    year = "between '{0}-01-01T00:00:00' and '{0}-12-31T23:59:59'"
    arrests = f"(initial_call_type in{ARREST} OR final_call_type in{ARREST}) AND incident_datetime "
    jobs = [(NYC, DATA / f"nyc/a{y}.csv", NYC_COLUMNS, arrests + year.format(y), "incident_id") for y in range(2005, 2027)]
    deaths = "call_final_disposition='Medical Examiner' AND call_type='Medical Incident'"
    jobs.append((SF, DATA / "sf/me.csv", SF_COLUMNS, deaths, "incident_number"))
    with ThreadPoolExecutor(6) as pool:
        paths = list(pool.map(fetch, jobs))
    d = pd.concat([pd.read_csv(p, low_memory=False) for p in paths[:-1]]).drop_duplicates("incident_id")
    d["t"] = pd.to_datetime(d["incident_datetime"])
    d["y"] = d["t"].dt.year
    d["incident_disposition_code"] = d["incident_disposition_code"].astype(str)
    d.to_pickle(DATA / "nyc/nyc_wide.pkl")
    seen = ["ARREST", "ARREFC", "ARREFT"]  # the study asked for these three only, see protocol/AMENDMENTS.md
    d[d.initial_call_type.isin(seen) | d.final_call_type.isin(seen)].to_pickle(DATA / "nyc/nyc.pkl")


def main():
    if int(pd.__version__.split(".")[0]) > 2:
        sys.exit("The frozen scripts were written for pandas 2. Please install 'pandas<3'.")
    for folder in ("skrip", "hasil", "data", "naskah/gambar"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    for script in (ROOT / "analysis").glob("*.py"):
        shutil.copy(script, WORK / "skrip")
    download()
    if sys.argv[1:] == ["download"]:
        return
    steps = [
        ["01_download_nyc_deaths.py"],
        ["04_locked_tests.py", "download"],
        *(["04_locked_tests.py", b] for b in ("B1", "B2", "B3")),
    ]
    steps += [
        ["05_part_a.py"],
        ["06_census.py"],
        *(["07_robust.py", k] for k in ("B1", "B2", "B3", "eco", "ppv")),
        ["12_code_check.py", "../data/nyc/nyc_wide.pkl"],
        ["08_figures.py"],
    ]
    for script, *args in steps:
        print("::", script, *args, flush=True)
        subprocess.run([sys.executable, f"skrip/{script}", *args], cwd=WORK, check=True)


if __name__ == "__main__":
    main()
