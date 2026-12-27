<p align="center"><a href="https://sharing-123.github.io/misdispatch/"><img src="assets/banner.webp" width="100%" alt="Called something else. A black glass city at night, with amber and wine-red ambulance journeys meeting at one light"></a></p>

<h1 align="center">misdispatch</h1>

<p align="center"><em>One cardiac arrest in three reached New York’s ambulance dispatchers under another name.<br>Help took a third longer to arrive.</em></p>

<p align="center">
  <a href="https://sharing-123.github.io/misdispatch/"><img src="https://img.shields.io/badge/Enter_the-city-ffbe73?style=for-the-badge&labelColor=080605" alt="Open the 3D journey"></a>
  <a href="https://colab.research.google.com/github/sharing-123/misdispatch/blob/main/misdispatch.ipynb"><img src="https://img.shields.io/badge/Open_in-Colab-e0626a?style=for-the-badge&labelColor=080605&logo=googlecolab&logoColor=ffbe73" alt="Open the notebook in Colab"></a>
  <a href="https://doi.org/10.17605/OSF.IO/UDRZG"><img src="https://img.shields.io/badge/OSF-registered-9c1430?style=for-the-badge&labelColor=080605" alt="The registration on OSF"></a>
<a href="https://doi.org/10.5281/zenodo.25680120"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25680120-9c1430?style=for-the-badge&labelColor=080605" alt="Zenodo DOI"></a>
  <a href="https://github.com/sharing-123/misdispatch/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/sharing-123/misdispatch/ci.yml?style=for-the-badge&labelColor=080605&color=6d5f56&label=tests" alt="Test status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Licence-MIT-6d5f56?style=for-the-badge&labelColor=080605" alt="MIT licence"></a>
</p>

<p align="center"><a href="#the-short-answer">Answer</a> &nbsp;·&nbsp; <a href="https://sharing-123.github.io/misdispatch/">3D journey</a> &nbsp;·&nbsp; <a href="#measure-your-own-city">Your own city</a> &nbsp;·&nbsp; <a href="#three-rooms-we-had-not-opened">Tests</a> &nbsp;·&nbsp; <a href="#what-this-cannot-tell-you">Limits</a> &nbsp;·&nbsp; <a href="#reproduce-it">Reproduce</a> &nbsp;·&nbsp; <a href="#cite">Cite</a></p>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
  <img src="assets/stats-dark.svg" width="100%" alt="535,426 cardiac arrests. 32.3% first dispatched as something else. 1.36 times the wait for the first unit. Three of three preregistered tests confirmed the delay.">
</picture>

<p align="center"><img src="assets/journey.webp" width="100%" alt="One uncut flight from the city, down an avenue of results, through the earpiece of a telephone and through a heart to a line of silent minutes"></p>
<p align="center"><sub>One flight without a cut, from the city to the street, the telephone, the heart and the silence after it. Every quantity comes from <a href="docs/evidence.json">evidence.json</a>. <a href="https://sharing-123.github.io/misdispatch/">Fly it yourself</a>, on a phone too.</sub></p>

## The short answer

When somebody collapses, the first word a dispatcher types decides how fast an ambulance is sent. We read 535,426 New York City dispatch records that ended as a cardiac arrest. In 172,848 of them the first word was something else.

Half of the arrests named at once had a unit on scene within 4:43. For the others it took 6:14. Among calls from the same ZIP code, year and part of the day the wait was 1.36 (95% CI 1.35 to 1.37) times as long, and 28.6% waited more than eight minutes against 9.2%. Since 2021 those shares have been 37.7% and 15.5%.

<p align="center"><img src="assets/journeys.webp" width="100%" alt="Amber and wine-red lights run through a dark street grid towards one point while a clock counts. The amber ones arrive first"></p>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/arrivals-light.svg">
  <img src="assets/arrivals-dark.svg" width="100%" alt="Share of patients still waiting by minute. After eight minutes 9.2% of arrests named at once and 28.6% of the others had no unit on scene">
</picture>

## It was the priority, not the word

<p align="center"><img src="assets/words.webp" width="100%" alt="The words unconscious, breathing, injury, unknown and sick standing in a street, each as deep as the time it cost"></p>

An arrest first called unconscious waited 28% longer. For unknown problems it was 52%, and for other illnesses 56%. The dispatch system gives every code a level from 1 to 9. Arrests misnamed at level 1, the level of an arrest itself, had a ratio of only 1.05 (95% CI 1.03 to 1.07). At level 6 it was 1.78 (95% CI 1.73 to 1.82).

<p align="center"><img src="assets/priority.webp" width="100%" alt="Seven glass columns filled with light, rising as the first priority becomes less urgent"></p>

## Three rooms we had not opened

We had explored the arrest records before writing the protocol, so those results are descriptive. Then we wrote down three predictions, froze the code, [registered both](https://doi.org/10.17605/OSF.IO/UDRZG) and only afterwards downloaded the records.

<p align="center"><img src="assets/sealed.webp" width="100%" alt="Three sealed black cases lift one after another and show pairs of light, the wine-red one always taller"></p>

| Preregistered test | Later code / all | Median response | After 8 minutes | Ratio |
|:--|--:|:--:|:--:|:--|
| **B1** Choking in New York, first given a lower priority | 6,063 / 49,613 | 361 s and 282 s | 24.6% and 9.7% | **1.31 (95% CI 1.29 to 1.33)** |
| **B2** First coded unconscious against first coded arrest | 1,618,456 / 2,009,464 | 373 s and 286 s | 27.8% and 10.0% | **1.32 (95% CI 1.31 to 1.34)** |
| **B3** Emergency transport in San Francisco, first Code 2 | 4,473 / 83,570 | 536 s and 360 s | 60.7% and 22.0% | **1.59 (95% CI 1.56 to 1.63)** |
| **B4** New York arrests from October 2026 | | | | not yet released |

B2 matters most. Slow ambulances give callers time to ring back, and a second call can change the code, so slowness could cause late coding instead of the reverse. B2 sorts patients only by their first code, which nothing later can touch.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/forest-light.svg">
  <img src="assets/forest-dark.svg" width="100%" alt="Ratios with 95% intervals for three analyses of seen records and three preregistered tests, all above 1">
</picture>

## Twenty-one years, the same skyline

<p align="center"><img src="assets/years.webp" width="100%" alt="A row of towers, one for each year from 2005 to 2026, nearly level"></p>

The share first called something else was 29.7% in 2005 and 34.6% in the first nine months of 2026. Within neighbourhoods it rose by 1.0 percentage points a decade (95% CI 0.8 to 1.3).

## Measure your own city

`misdispatch` is also a small Python package. It takes any dispatch log with a first code, a final code and two times.

```bash
pip install misdispatch
misdispatch --demo
```

```bash
misdispatch calls.csv --first first_code --final final_code --target ARREST \
  --created created --arrived arrived --within zip --priority first_priority
```

```python
import misdispatch as md

calls = md.read("nyc.csv")  # an export of NYC Open Data 76xm-jjuj
print(
    md.audit(
        calls,
        first="initial_call_type",
        final="final_call_type",
        target=["ARREST"],
        created="incident_datetime",
        seconds="incident_response_seconds_qy",
        within=["zipcode"],
    )
)
```

It prints the share coded late, both medians, a stratified ratio with its interval, and a warning for every reason to distrust the comparison. `--json` gives the same to a machine. The exit code is 0 for a fair comparison, 1 when there are warnings and 2 when nothing could be measured.

| Warning | What it caught |
|:--|:--|
| `confounded` | The crude and the stratified ratio disagree, so slow districts pass for late codes |
| `no-place`, `no-clock` | Nothing holds place, or year and hour, constant |
| `missing-times`, `missing-strata`, `blank-first-code` | Calls were lost on the way |
| `several-units` | The file lists units and not incidents |
| `no-revision` | First and final codes never differ, so the log may keep only one |
| `few-late`, `few-clusters`, `thin-strata` | The interval promises more than the data hold |
| `whole-minutes` | Times are rounded |

```mermaid
flowchart LR
  A[dispatch log] --> B{final code is an arrest}
  B --> C[first code is an arrest]
  B --> D[first code is something else]
  C --> E[same ZIP, year and 4-hour block]
  D --> E
  E --> F[ratio of response times]
  E --> G[warnings]
```

The estimator is least squares on log seconds with an intercept for each stratum and CR1 intervals. The tests compare it with the full dummy-variable regression, and check on 200 synthetic cities with a known delay that the 95% interval covers the truth.

## What this cannot tell you

<p align="center"><img src="assets/heart.webp" width="100%" alt="A dark glass heart turning slowly in front of a red disc, without a beat"></p>

- **Whether anyone died of the delay.** The records hold no survival. In [San Antonio](https://doi.org/10.1017/S1049023X19005077) arrests dispatched as another complaint did not have worse neurological survival.
- **Whether the dispatcher was wrong.** Some patients were alive when the call came in and arrested later. For them the first code was right.
- **A clinical diagnosis.** The final code rests on what callers said, not on what the crew found.
- **What to do.** Sending the top priority to every unconscious patient would mean about 22 urgent responses for each arrest found.

Of 233,540 incidents closed as pronounced dead, 31,110 were never coded as an arrest at all.

## Choose the first word

<p align="center"><img src="assets/silence.webp" width="100%" alt="A visitor picks a first word and a line of light runs through panes of glass, one for each minute, until half of the patients have been reached"></p>

The [last stop](https://sharing-123.github.io/misdispatch/) of the journey is yours. Pick a word and watch how many minutes of glass the light has to cross. It works on a phone.

<p align="center"><img src="assets/phone-journey.webp" width="270" alt="The same journey on the screen of a phone"></p>

## Reproduce it

The [notebook](https://colab.research.google.com/github/sharing-123/misdispatch/blob/main/misdispatch.ipynb) opens with every output in place. It downloads a year of real calls and repeats the measurement.

```bash
git clone https://github.com/sharing-123/misdispatch && cd misdispatch
pip install -e ".[test]" && pytest
python analysis/run.py          # about 450 MB of public records
```

| Folder | Contents |
|:--|:--|
| [`src`](src/misdispatch) | The package |
| [`protocol`](protocol) | The frozen protocol, its hashes and its amendments |
| [`analysis`](analysis) | The study scripts, two of them frozen |
| [`results`](results) | Every estimate and aggregate table. No individual calls |
| [`docs`](docs) | The 3D journey |
| [`showcase`](showcase) | Draws the pictures, writes this page and builds the notebook |

## Cite

Rafi MA, Liastuti LD, Suwana AG. *misdispatch: cardiac arrests first dispatched as something else, and the time they lost.* 2026. Zenodo. [doi.org/10.5281/zenodo.25680120](https://doi.org/10.5281/zenodo.25680120). GitHub turns [CITATION.cff](CITATION.cff) into other formats.

## Sources and licences

Dispatch records come from [NYC Open Data](https://data.cityofnewyork.us/d/76xm-jjuj) and [DataSF](https://data.sf.gov/d/nuek-vuh3). The heart is the female heart of the [HuBMAP Human Reference Atlas](https://humanatlas.io/3d-reference-library), CC BY 4.0, recoloured. Instrument Serif and Instrument Sans are under the Open Font License. The code is under the [MIT licence](LICENSE).

<p align="center"><a href="https://sharing-123.github.io/misdispatch/"><img src="assets/phone.webp" width="100%" alt="A black telephone receiver standing on a wet street, amber rings leaving its mouthpiece"></a></p>
