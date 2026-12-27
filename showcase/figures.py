"""Draws the SVG plates and writes README.md from showcase/readme.md. Every number comes from docs/evidence.json."""

import json
import math
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
E = json.loads((ROOT / "docs" / "evidence.json").read_text(encoding="utf8"))
SERIF, SANS = (
    "'Instrument Serif', Didot, 'Bodoni 72', Georgia, serif",
    "'Instrument Sans', 'Segoe UI', Helvetica, Arial, sans-serif",
)
THEMES = {
    "dark": {
        "a": "#1a100d",
        "b": "#080605",
        "ink": "#f4ebdf",
        "soft": "#a99c90",
        "amber": "#ffbe73",
        "wine": "#e0626a",
        "line": "#ffbe73",
    },
    "light": {
        "a": "#fffdf9",
        "b": "#f6efe6",
        "ink": "#1d1210",
        "soft": "#6d5f56",
        "amber": "#a85f10",
        "wine": "#9c1430",
        "line": "#a85f10",
    },
}
pct = lambda x: f"{100 * x:.1f}%"  # noqa: E731
clock = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"  # noqa: E731
ci = lambda r: f"{r[0]:.2f} (95% CI {r[1]:.2f} to {r[2]:.2f})"  # noqa: E731


def text(x, y, s, size, fill, family=SANS, anchor="start"):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{s}</text>'
    )


def plate(w, h, t, body):
    grad = f'<linearGradient id="g" x2="0.5" y2="1"><stop stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><defs>{grad}</defs>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="url(#g)" stroke="{t["line"]}" stroke-opacity=".28"/>{body}</svg>\n'
    )


def stats(t):
    cells = [
        (f"{E['arrests']:,}", ["cardiac arrests,", "New York City, 2005 to 2026"], "ink"),
        (pct(E["share"]), ["were first dispatched", "as something else"], "wine"),
        (f"{E['main'][0]:.2f}×", ["the time until", "the first unit arrived"], "wine"),
        ("3 of 3", ["preregistered tests", "confirmed the delay"], "amber"),
    ]
    body = ""
    for i, (value, words, color) in enumerate(cells):
        x = 44 + i * 292
        body += text(x, 92, value, 66, t[color], SERIF)
        body += "".join(text(x, 130 + 23 * j, w, 17, t["soft"]) for j, w in enumerate(words))
        if i:
            body += f'<path d="M{x - 24} 44V156" stroke="{t["line"]}" stroke-opacity=".28"/>'
    return plate(1200, 188, t, body)


def arrivals(t):
    """Share of patients still waiting, minute by minute."""
    x, y, body = lambda s: 90 + s / 900 * 1040, lambda p: 440 - p * 3.6, ""
    for p in (0, 25, 50, 75, 100):
        body += f'<path d="M90 {y(p):.1f}H1130" stroke="{t["ink"]}" stroke-opacity="{0.3 if not p else 0.09}"/>'
        body += text(76, y(p) + 5, f"{p}%", 15, t["soft"], anchor="end")
    body += "".join(text(x(60 * m), 468, str(m), 15, t["soft"], anchor="middle") for m in range(0, 16, 2))
    body += text(1130, 494, "minutes since the call was created", 15, t["soft"], anchor="end")
    for key, color in (("once", "amber"), ("late", "wine")):
        points = [(0, 100)] + [(s, 99 - i) for i, s in enumerate(E["quantiles"][key]) if s <= 900]
        body += f'<path d="M{" ".join(f"{x(s):.1f},{y(p):.1f}" for s, p in points)}" fill="none" stroke="{t[color]}" stroke-width="3.5" stroke-linejoin="round"/>'
    a, b = E["over8"]
    body += f'<path d="M{x(480):.1f} {y(100):.1f}V{y(0):.1f}" stroke="{t["ink"]}" stroke-opacity=".45" stroke-dasharray="2 6"/>'
    for share, color, words in ((a, "amber", "named at once"), (b, "wine", "first called something else")):
        body += f'<circle cx="{x(480):.1f}" cy="{y(100 * share):.1f}" r="7" fill="{t[color]}"/>'
        late = color == "wine"
        spot = (x(480) + 20, y(100 * share) - 26) if late else (x(480) - 18, y(100 * share) + 12)
        words = f'<tspan font-family="{SERIF}" font-size="34">{pct(share)}</tspan>  {words}'
        body += text(*spot, words, 17, t[color], anchor="start" if late else "end")
    body += text(90, 48, "Still waiting for the first unit", 30, t["ink"], SERIF) + text(
        x(480), 62, "8 minutes", 15, t["soft"], anchor="middle"
    )
    return plate(1200, 516, t, body)


def forest(t):
    T = E["tests"]
    rows = [
        ("Cardiac arrests, New York", E["main"], "amber"),
        ("Pronounced dead on scene, New York", E["deaths"]["ratio"], "amber"),
        ("Died on scene, San Francisco", E["sf_deaths"]["ratio"], "amber"),
        ("B1  Choking, New York", T["B1"]["ratio"], "wine"),
        ("B2  First coded unconscious, New York", T["B2"]["ratio"], "wine"),
        ("B3  Emergency transport, San Francisco", T["B3"]["ratio"], "wine"),
    ]
    x = lambda v: 420 + math.log(v) / math.log(1.9) * 520  # noqa: E731
    body = text(40, 48, "How many times longer the wait was", 30, t["ink"], SERIF)
    body += f'<path d="M{x(1):.1f} 74V400" stroke="{t["ink"]}" stroke-opacity=".5"/>'
    for v in (1, 1.2, 1.4, 1.6, 1.8):
        body += text(x(v), 426, f"{v:g}", 15, t["soft"], anchor="middle")
    for i, (name, (m, lo, hi), color) in enumerate(rows):
        y = 104 + i * 50 + (24 if i > 2 else 0)
        body += text(40, y + 6, name, 18, t["ink"])
        body += f'<path d="M{x(lo):.1f} {y}H{x(hi):.1f}" stroke="{t[color]}" stroke-width="3"/><circle cx="{x(m):.1f}" cy="{y}" r="8" fill="{t[color]}"/>'
        body += text(
            1160,
            y + 7,
            f'<tspan font-family="{SERIF}" font-size="25" fill="{t[color]}">{m:.2f}</tspan>  {lo:.2f} to {hi:.2f}',
            15,
            t["soft"],
            anchor="end",
        )
    body += text(
        40,
        462,
        "Amber: records we had already seen. Wine: preregistered tests on records we had not. Bars are 95% intervals.",
        15,
        t["soft"],
    )
    return plate(1200, 486, t, body)


for name, theme in THEMES.items():
    for plot in (stats, arrivals, forest):
        (ROOT / "assets" / f"{plot.__name__}-{name}.svg").write_text(plot(theme), encoding="utf8", newline="\n")

T, W = E["tests"], {w["word"]: w for w in E["words"]}
names = {
    "arrests": f"{E['arrests']:,}",
    "late": f"{E['late']:,}",
    "share": pct(E["share"]),
    "main": ci(E["main"]),
    "main2": f"{E['main'][0]:.2f}",
    "m0": clock(E["median"][0]),
    "m1": clock(E["median"][1]),
    "s0": f"{E['median'][0]:.0f}",
    "s1": f"{E['median'][1]:.0f}",
    "o0": pct(E["over8"][0]),
    "o1": pct(E["over8"][1]),
    "or0": pct(E["over8recent"][0]),
    "or1": pct(E["over8recent"][1]),
    "p1": ci(E["priority"][0]["ratio"]),
    "p6": ci(E["priority"][5]["ratio"]),
    "y0": pct(E["years"][0][1]),
    "y1": pct(E["years"][-1][1]),
    "trend": f"{E['trend'][0]:.1f} percentage points a decade (95% CI {E['trend'][1]:.1f} to {E['trend'][2]:.1f})",
    "deaths": f"{E['deaths']['n']:,}",
    "never": f"{E['deaths']['never']:,}",
    "d": ci(E["deaths"]["ratio"]),
    "cpa": f"{E['calls_per_arrest']['UNC']:.0f}",
    **{w: f"{100 * (W[w]['ratio'][0] - 1):.0f}%" for w in W},
    **{
        k: SimpleNamespace(
            ratio=ci(t["ratio"]),
            n=f"{t['n']:,}",
            x=f"{t['exposed']:,}",
            med=f"{t['median'][1]:.0f} s and {t['median'][0]:.0f} s",
            over=f"{pct(t['over8'][1])} and {pct(t['over8'][0])}",
        )
        for k, t in T.items()
    },
}
page = (ROOT / "showcase" / "readme.md").read_text(encoding="utf8").format(**names)
(ROOT / "README.md").write_text(page, encoding="utf8", newline="\n")
print("README.md and six plates written")
