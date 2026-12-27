# Protocol: cardiac arrests first coded as something else, and how long the ambulance took

Working title: The first code. Dispatch coding of cardiac arrest and time to ambulance arrival in New York City, 2005 to 2026, with tests in choking, unconscious patients and San Francisco.
Design: retrospective analysis of public, de-identified dispatch records. Reporting: STROBE and RECORD.

## 1. What had been seen before this protocol was frozen
Seen, so NOT preregistered (Part A):
- New York City EMS Incident Dispatch Data (76xm-jjuj), every incident with a first or final code of ARREST, 1 Jan 2005 to 30 Sep 2026, and every incident closed as "patient pronounced dead" (disposition 83). Response times, trends, hours, first codes and severity levels were all examined on 26 and 27 Dec 2026. The Part A estimates in this protocol are therefore descriptive.
- San Francisco Fire Department and EMS Dispatched Calls for Service (nuek-vuh3), every incident with final disposition "Medical Examiner", to 25 Dec 2026.
- Average response times by first and final code for the New York codes CARD, CARDBR, CVA, CVAC and DIFFBR. None of these is used below.
- For Toronto Fire Services 2016, code lists only. The dispatched type is reduced to "Medical" and the attended type to "89 Other medical", so Toronto cannot answer the question and is not used.

Not seen (Part B, preregistered): no response time, code cross-tabulation or count has been examined for
- B1. New York incidents whose FINAL code is choking (CHOKE, CHOKFC, CHOKRF).
- B2. New York incidents whose FIRST code is unconscious patient (UNC, UNCFC, UNCFT, UNCRF) and whose final code is not an arrest code and whose disposition is not 83. The UNC incidents that ended as arrest or death were seen in Part A.
- B3. San Francisco incidents with final disposition "Code 3 Transport". Only the number of unit records (224,085) is known.
- B4. New York arrests from 1 Oct 2026 onward. Not yet released on the date of freezing.

## 2. Definitions
- The New York data dictionary states that the first code is assigned when the incident is created, that the final code is the code when the incident closes, that both rest on information from the caller, and that the code does not change with the findings of the crew. A final arrest code is therefore an arrest recognised by the dispatch centre at some point. It is not a clinical diagnosis.
- Arrest codes: ARREST, ARREFC, ARREFT, ARRERF, ARSTFC, T-ARST. "Late-coded" means that the first code is not an arrest code and the final code is.
- Response time: seconds from creation of the incident to the first unit on scene. Dispatch interval: creation to first assignment. Travel interval: first assignment to first unit on scene.
- Exclusions in New York: response time flagged invalid, outside 1 to 7,200 s, reopened incidents, inter-facility transfers, missing ZIP code.
- First-code groups: unconscious, unknown, breathing or choking, other medical, injury or other (lists in skrip/lib.py).

## 3. Estimator, used everywhere
Ordinary least squares of log response time on exposure, with fixed effects for ZIP code x calendar year x four-hour block of the day, and CR1 standard errors clustered on ZIP code. The exponentiated coefficient is a ratio of geometric means. 95% CI = exp(b +/- 1.96 SE). Two-sided tests.

## 4. Part A, New York and San Francisco (descriptive, data seen)
- Main estimate: ratio of response times, late-coded versus coded as arrest from the start, among incidents with a final arrest code, 2005 to Sep 2026.
- Second cohort free of selection by recoding: every incident closed as pronounced dead, exposure = first code only. Within it, deaths never coded as arrest at any time.
- Proportion late-coded per year. Trend: linear probability model on calendar year with fixed effects for ZIP x four-hour block, clustered on ZIP.
- Decomposition into dispatch and travel intervals. First severity level 1 to 8 as a gradient. Late-coded incidents first given severity 1 serve as a negative control, because their priority equals that of an arrest. Expected ratio near 1.
- With and without the unconscious codes, by first-code group, periods 2005-2012, 2013-2019, 2020, 2021-2026, weekend, season, hour, borough. Excess seconds and share arriving after 8 minutes, same fixed effects.
- San Francisco: disposition Medical Examiner and final priority 3. First priority 2 versus E, and 3 versus E, fixed effects for calendar year, clustered on ZIP code; ZIP x year as sensitivity. Codes A and B are reported separately and never pooled with 2.
- Ecological, secondary: ZIP-level late-coding share against census poverty and limited-English households (ACS five-year estimates). No individual-level inference.

## 5. Part B, preregistered tests (each run once)
- B1 choking. Among final choking codes, exposure = first severity level above 1, reference = first severity level 1. Hypothesis: ratio > 1.
- B2 unconscious at the start. Every incident first coded unconscious, whatever happened later, versus every incident first coded arrest, whatever happened later. Nothing after the first code enters the selection apart from a valid arrival time. Hypothesis: ratio > 1. This tests whether the Part A gap arises only because long waits leave more time for a code to be changed.
- B3 San Francisco Code 3 transports with final priority 3. Exposure = first priority 2, reference = first priority 3 or E. Hypothesis: ratio > 1. Incident level: first original priority by received time, earliest on-scene time of any unit, 20 to 3,600 s, as in the pilot. Fixed effects ZIP x year x four-hour block.
- B4 prospective. New York arrests from 1 Oct 2026, main estimate of Part A repeated on the first release that holds at least one complete calendar month. Hypotheses: ratio > 1, and point estimate between 1.20 and 1.50. If the release is not available when the paper is written, B4 is reported as pending.
- Success for each test: lower 95% limit above 1. A lower limit at or below 1 is reported as not confirmed. The tests are separate claims with no pooled verdict, and all are reported. For B1 to B3 Holm-adjusted p values are also given.

## 6. Bias checks
- Time-dependent recoding: B2 and the deaths cohort.
- True arrest after the call: repeat without injury codes, and separately by first-code group.
- E-value for the main ratio is not used, because the outcome is a time. Instead: report how the ratio moves as fixed effects are coarsened and refined (none; year; ZIP x year; ZIP x year x hour block; ZIP x month x hour block).
- Winsorising at 1st and 99th percentile, and median-based contrast.

## 7. Limits fixed in advance
No survival data, no patient age, no CPR data, no clinical confirmation of arrest. A difference in time is not a difference in survival. San Antonio (doi 10.1017/S1049023X19005077) found 23.6% unrecognised with no difference in neurologically intact survival, and this will be discussed openly.

## 8. Changes
Any change after freezing goes to AMANDEMEN.md with its date and whether results had been seen.
