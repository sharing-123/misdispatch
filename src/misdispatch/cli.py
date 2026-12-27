"""misdispatch calls.csv --first COLUMN --final COLUMN --target CODE ..."""

import argparse
import json
import sys

from . import __version__
from ._core import PRESETS, audit, read
from ._demo import synthetic_city


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="misdispatch",
        description="How often was an emergency first coded as something else, and how much later did help arrive?",
        epilog="Exit code 0: fair comparison. 1: measured, with warnings. 2: could not be measured.",
    )
    add = p.add_argument
    add("csv", nargs="?", help="a dispatch log, one row per call")
    add("--demo", action="store_true", help="use a synthetic city with a true ratio of 1.30")
    add("--preset", choices=sorted(PRESETS), help="column names and codes of a known public file")
    add("--first", help="column with the first call code")
    add("--final", help="column with the final call code")
    add("--target", nargs="+", metavar="CODE", help="codes that name the emergency")
    add("--created", help="column with the time the call was created")
    add("--arrived", help="column with the time the first unit arrived")
    add("--seconds", help="column with the response time in seconds, instead of --arrived")
    add("--within", nargs="+", metavar="COLUMN", help="compare only calls that share these, such as ZIP code")
    add("--cluster", help="column for the clustered standard error, the first --within column by default")
    add("--cases", metavar="COLUMN=VALUE[,VALUE]", help="choose emergencies by an outcome instead of the final code")
    add("--priority", help="column with the first priority, to see whether the delay follows it")
    add("--incident", help="column with the incident number, if the file lists units")
    add("--minutes", type=float, default=8, help="count calls still waiting after this long (default 8)")
    add("--json", action="store_true", help="print JSON")
    add("--version", action="version", version=f"misdispatch {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    p = parser()
    a = p.parse_args(argv)
    if a.demo == bool(a.csv):
        p.error("give a CSV file or --demo")
    names = ("first", "final", "target", "created", "arrived", "seconds", "within", "cluster", "priority", "incident")
    options = dict(PRESETS.get(a.preset, {}))
    if a.demo:
        options = {"first": "first_code", "final": "final_code", "target": ["ARREST"], "created": "created"}
        options |= {"arrived": "arrived", "within": ["district"], "priority": "first_priority", "incident": "incident"}
    for name in names:
        value = getattr(a, name)
        if value is not None:
            lower = (
                (lambda v: v) if name == "target" else (lambda v: [x.lower() for x in v] if isinstance(v, list) else v.lower())
            )
            options[name] = lower(value)
    if a.cases:
        column, _, values = a.cases.partition("=")
        if not values:
            p.error("--cases needs COLUMN=VALUE")
        options["cases"] = (column.strip().lower(), values.split(","))
    if "first" not in options or "target" not in options:
        p.error("--first and --target are required without a preset")
    try:
        report = audit(synthetic_city() if a.demo else read(a.csv), threshold=a.minutes * 60, **options)
    except (OSError, ValueError, KeyError) as e:
        print(f"misdispatch: {e.args[0] if isinstance(e, KeyError) else e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(("Synthetic city, true ratio 1.30. No real calls.\n\n" if a.demo else "") + str(report))
    return 0 if report.fair else 1


if __name__ == "__main__":
    sys.exit(main())
