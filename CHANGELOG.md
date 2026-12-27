# Changelog

## 0.1.0

First release.

- `misdispatch` reads a dispatch log and reports how often an emergency was first coded as something else and how much later the first unit arrived.
- Calls are compared inside the same place, year and four-hour block, with cluster-robust intervals.
- Twelve checks warn when the comparison is not fair.
- Preset for the New York City EMS Incident Dispatch Data.
