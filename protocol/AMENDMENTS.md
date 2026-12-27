# Amendments

The protocol and the two scripts in `sha256.txt` were frozen on 27 December 2026 at 01:09:59 UTC. The registration at https://osf.io/udrzg was submitted at 01:22:38 UTC, before any locked record was downloaded.

Tests B1 to B4 have not changed. One analysis was added after their results were known and is labelled exploratory. It counts the calls received under each first code for every one that ended as an arrest (`analysis/07_robust.py`).

Two deviations were found when the download was repeated. The protocol defines six arrest codes, but the arrests of Part A had been retrieved with ARREST, ARREFC and ARREFT only. That missed 486 incidents under the other three, 440 of which would have entered the analysis. With all six codes the main ratio is 1.3576 instead of 1.3578 and the share coded late stays at 32.3%. The published numbers are those of the original retrieval (`analysis/12_code_check.py`, `results/code_check.json`).

The San Francisco deaths of Part A cover calls of the type Medical Incident, 63,481 of the 66,902 unit records with the disposition Medical Examiner. The protocol says every incident, which was too broad a description. Alarms, service calls and similar types were never retrieved.

The whole study was repeated from a fresh download on 27 December 2026 with `analysis/run.py`. Of 3,993 numbers in `results/`, 3,947 agreed and every New York result was among them. The other 46 concern San Francisco and differ by at most 0.16%, with B3 at 1.5898 instead of 1.5899. For the deaths the two downloads hold the same records in a different order, so the difference comes from row order and not from the data. The published numbers are those of the first run.
