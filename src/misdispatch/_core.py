"""The measurement and the checks on whether the comparison is fair."""

from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

NYC_ARREST = ("ARREST", "ARREFC", "ARREFT", "ARRERF", "ARSTFC", "T-ARST")
PRESETS = {
    # New York City EMS Incident Dispatch Data, dataset 76xm-jjuj.
    "nyc": {
        "first": "initial_call_type",
        "final": "final_call_type",
        "target": NYC_ARREST,
        "created": "incident_datetime",
        "seconds": "incident_response_seconds_qy",
        "within": ("zipcode",),
        "priority": "initial_severity_level_code",
        "incident": "incident_id",
    },
}


@dataclass(frozen=True)
class Warning_:
    """One reason to distrust the comparison."""

    code: str
    message: str


@dataclass
class Report:
    """What the log says about emergencies whose first code was something else."""

    incidents: int
    late: int
    median_at_once: float
    median_late: float
    over_at_once: float
    over_late: float
    threshold: float
    ratio: float
    lo: float
    hi: float
    crude: float
    informative: int
    clusters: int
    selected_by: str
    first_codes: dict[str, int]
    by_priority: dict[str, dict] = field(default_factory=dict)
    warnings: list[Warning_] = field(default_factory=list)

    @property
    def share(self) -> float:
        """Share of the emergencies first given another code."""
        return self.late / self.incidents

    @property
    def fair(self) -> bool:
        return not self.warnings

    def to_dict(self) -> dict:
        return {**asdict(self), "share": self.share, "fair": self.fair}

    def __str__(self) -> str:
        cut = f"{self.threshold / 60:g} min"
        lines = [
            f"{self.incidents:,} emergencies, selected by {self.selected_by}",
            f"first coded as something else   {self.late:,} ({self.share:.1%})",
            "",
            f"{'':30}{'at once':>10}{'late':>10}",
            f"{'median response, s':30}{self.median_at_once:>10.0f}{self.median_late:>10.0f}",
            f"{'no unit after ' + cut:30}{self.over_at_once:>10.1%}{self.over_late:>10.1%}",
            "",
            f"response time ratio, late / at once   {self.ratio:.2f}  (95% CI {self.lo:.2f} to {self.hi:.2f})",
            f"without stratification                {self.crude:.2f}",
            "",
            "most frequent first codes when late   " + ", ".join(f"{k} {v:,}" for k, v in self.first_codes.items()),
        ]
        if self.by_priority:
            lines += ["", "by first priority"]
            lines += [
                f"  {k:<8}{v['ratio']:>6.2f}  ({v['lo']:.2f} to {v['hi']:.2f})  n = {v['late']:,}"
                for k, v in self.by_priority.items()
            ]
        lines.append("")
        lines += [f"WARNING {w.code}: {w.message}" for w in self.warnings] or [
            "No warning. The checks found the comparison fair."
        ]
        return "\n".join(lines)


def read(path: str | Path) -> pd.DataFrame:
    """Read a CSV as text, so codes such as 01 survive. Column names are lower-cased."""
    frame = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])
    frame.columns = [c.strip().lower() for c in frame.columns]
    if frame.columns.duplicated().any():
        raise ValueError("two columns have the same name once case is ignored")
    return frame


def ratio(seconds, late, stratum, cluster) -> dict:
    """Ratio of geometric mean times, late over at once, among calls in the same stratum.

    Least squares on log seconds with one intercept per stratum. The standard
    error is robust to correlation inside a cluster (CR1).
    """
    d = pd.DataFrame(
        {
            "y": np.log(np.asarray(seconds, float)),
            "x": np.asarray(late, float),
            "g": np.asarray(stratum),
            "c": np.asarray(cluster),
        }
    ).dropna()
    mean = d.groupby("g")[["y", "x"]].transform("mean")
    x, y = d["x"] - mean["x"], d["y"] - mean["y"]
    size = float((x**2).sum())
    if size < 1e-9:
        raise ValueError("no stratum holds both late calls and calls coded at once, so nothing can be compared")
    b = float((x * y).sum()) / size
    score = (x * (y - b * x)).groupby(d["c"]).sum()
    k = len(score)
    if k < 2:
        raise ValueError("a confidence interval needs at least two clusters")
    se = float(np.sqrt((score**2).sum() * k / (k - 1))) / size
    return {
        "ratio": float(np.exp(b)),
        "lo": float(np.exp(b - 1.96 * se)),
        "hi": float(np.exp(b + 1.96 * se)),
        "informative": int((x.abs() > 1e-12).sum()),
        "clusters": k,
    }


def audit(
    frame: pd.DataFrame,
    *,
    first: str,
    final: str | None = None,
    target: Collection[str],
    created: str | None = None,
    arrived: str | None = None,
    seconds: str | None = None,
    within: Sequence[str] = (),
    cluster: str | None = None,
    cases: tuple[str, Collection[str]] | None = None,
    priority: str | None = None,
    incident: str | None = None,
    threshold: float = 480,
    longest: float = 7200,
) -> Report:
    """Compare emergencies coded at once with those first coded as something else.

    The emergencies are the calls whose ``final`` code is in ``target``. Pass
    ``cases=(column, values)`` to choose them by an outcome instead, such as death
    on scene, which avoids selecting on a code that a long wait can change.

    Response time is either the column ``seconds`` or ``arrived`` minus ``created``.
    Calls are compared inside the same values of the ``within`` columns and, when
    ``created`` is given, the same year and four-hour block.
    """
    target = {str(t).strip() for t in ([target] if isinstance(target, str) else target)}
    if not target:
        raise ValueError("target is empty")
    if seconds is None and (created is None or arrived is None):
        raise ValueError("give either seconds, or both created and arrived")
    if final is None and cases is None:
        raise ValueError("give either final or cases, to say which calls were emergencies")
    used = [first, final, created, arrived, seconds, *within, cluster, priority, incident, cases and cases[0]]
    missing = sorted({c for c in used if c} - set(frame.columns))
    if missing:
        raise KeyError(f"columns not in the file: {', '.join(missing)}. It has: {', '.join(map(str, frame.columns))}")

    warnings: list[Warning_] = []
    warn = lambda code, text: warnings.append(Warning_(code, text))  # noqa: E731
    text = lambda c: frame[c].astype("string").str.strip()  # noqa: E731

    if cases is None:
        chosen, selected_by = text(final).isin(target), "their final code"
        if (text(first) == text(final)).all():
            warn("no-revision", "The first and final codes are identical in every row. The log may keep only one code.")
    else:
        values = {str(v).strip() for v in ([cases[1]] if isinstance(cases[1], str) else cases[1])}
        chosen, selected_by = text(cases[0]).isin(values), f"{cases[0]}"
    d = frame[chosen.fillna(False).to_numpy(bool)].reset_index(drop=True)
    if d.empty:
        raise ValueError("no emergency found. Check the target codes and the column names")

    if incident:
        repeated = int(d[incident].duplicated().sum())
        if repeated:
            warn(
                "several-units",
                f"{repeated:,} rows repeat an incident. The file seems to list units, "
                "so only the earliest arrival of each incident was kept.",
            )

    when = pd.to_datetime(d[created], errors="coerce", format="mixed") if created else None
    if seconds:
        time = pd.to_numeric(d[seconds], errors="coerce")
    else:
        time = (pd.to_datetime(d[arrived], errors="coerce", format="mixed") - when).dt.total_seconds()
    d["_t"], d["_late"] = time.astype(float), ~d[first].astype("string").str.strip().isin(target).fillna(False)
    d["_late"] = d["_late"].astype(bool)
    blank = int(d[first].isna().sum())
    if blank:
        warn("blank-first-code", f"{blank:,} emergencies have no first code and were left out.")
        d = d[d[first].notna()]
    if incident:
        d = d.sort_values("_t").drop_duplicates(incident)

    total, late = len(d), int(d["_late"].sum())
    if not 0 < late < total:
        which = "Every" if late else "No"
        raise ValueError(f"{which} emergency was first coded as something else, so there is nothing to compare")
    usable = d["_t"].between(1, longest)
    lost_once, lost_late = 1 - usable[~d["_late"]].mean(), 1 - usable[d["_late"]].mean()
    if max(lost_once, lost_late) > 0.05:
        warn(
            "missing-times",
            f"{lost_once:.1%} of calls coded at once and {lost_late:.1%} of late ones have no usable response time. "
            "Calls without an arrival are often cancelled ones.",
        )
    first_codes = d.loc[d["_late"], first].astype(str).str.strip().value_counts().head(5).to_dict()
    within = list(within)
    keys = [d[c].astype("string") for c in within]
    ok = usable.copy()
    for k in keys:
        ok &= k.notna()
    if created:
        when = when.reindex(d.index)
        ok &= when.notna()
        keys += [when.dt.year.astype("string"), (when.dt.hour // 4).astype("string")]
    if int(usable.sum()) and ok.sum() / usable.sum() < 0.95:
        warn("missing-strata", f"{1 - ok.sum() / usable.sum():.1%} of timed calls lack a place or a date and were left out.")
    if not within:
        warn("no-place", "No place was given, so a slow district can pass for a late code. Name one with within.")
    if not created:
        warn("no-clock", "No creation time was given, so year and time of day are not held constant.")
    stratum = pd.Series("all", index=d.index, dtype="string")
    for k in keys:
        stratum = stratum + "|" + k.fillna("?")
    d["_g"] = stratum
    d["_c"] = d[cluster or within[0]].astype("string") if (cluster or within) else np.arange(len(d)).astype(str)
    d = d[ok.to_numpy(bool)]
    if d["_late"].nunique() < 2:
        raise ValueError("one of the two groups has no usable response time")

    r = ratio(d["_t"], d["_late"], d["_g"], d["_c"])
    logs = np.log(d["_t"])
    crude = float(np.exp(logs[d["_late"]].mean() - logs[~d["_late"]].mean()))
    if d["_late"].sum() < 50:
        warn("few-late", f"Only {int(d['_late'].sum())} late calls have a time. The interval is unreliable.")
    if r["clusters"] < 30:
        warn("few-clusters", f"Only {r['clusters']} clusters. Cluster-robust intervals are too narrow below about 30.")
    if r["informative"] < 0.5 * len(d):
        warn(
            "thin-strata",
            f"Only {r['informative'] / len(d):.0%} of calls sit in a stratum that holds both groups. "
            "Use broader strata, or the ratio speaks for a minority.",
        )
    if abs(np.log(crude / r["ratio"])) > np.log(1.1):
        warn("confounded", f"The crude ratio is {crude:.2f} and the stratified one {r['ratio']:.2f}. Never quote the crude one.")
    if len(d) >= 200 and (d["_t"] % 60 == 0).mean() > 0.9:
        warn("whole-minutes", "Times are rounded to whole minutes. Small delays will be blurred.")

    by_priority = {}
    if priority:
        first_level = d[priority].astype("string").str.strip()
        for level in sorted(first_level[d["_late"]].dropna().unique()):
            part = d[(~d["_late"]) | (first_level == level).fillna(False).to_numpy(bool)]
            if part["_late"].sum() >= 50:
                try:
                    p = ratio(part["_t"], part["_late"], part["_g"], part["_c"])
                except ValueError:
                    continue
                by_priority[str(level)] = {"late": int(part["_late"].sum()), **{k: p[k] for k in ("ratio", "lo", "hi")}}
    a, b = d.loc[~d["_late"], "_t"], d.loc[d["_late"], "_t"]
    return Report(
        incidents=total,
        late=late,
        median_at_once=float(a.median()),
        median_late=float(b.median()),
        over_at_once=float((a > threshold).mean()),
        over_late=float((b > threshold).mean()),
        threshold=float(threshold),
        ratio=r["ratio"],
        lo=r["lo"],
        hi=r["hi"],
        crude=crude,
        informative=r["informative"],
        clusters=r["clusters"],
        selected_by=selected_by,
        first_codes={str(k): int(v) for k, v in first_codes.items()},
        by_priority=by_priority,
        warnings=warnings,
    )
