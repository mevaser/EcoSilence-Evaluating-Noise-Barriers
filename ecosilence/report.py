import csv
import json
from html import escape
from pathlib import Path
from datetime import datetime, timezone


def table(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        csv.writer(f).writerows(rows)


def export(out, report, frames, rows):
    now = datetime.now(timezone.utc)
    target = Path(out or "runs/" + now.strftime("%Y%m%dT%H%M%S%fZ"))
    target.mkdir(parents=True, exist_ok=False)
    report["generated_utc"] = now.isoformat()
    if frames:
        table(
            target / "frames.csv",
            [
                ("seq", "ms", "A0", "A1", "A2", "A3"),
                *((f.seq, f.ms, *f.adc) for f in frames),
            ],
        )
    table(
        target / "windows.csv",
        [
            ("round", "A0", "A1", "A2", "A3"),
            *((i, *row) for i, row in enumerate(rows, 1)),
        ],
    )
    (target / "report.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    (target / "index.html").write_text(dashboard(report, rows), encoding="utf8")
    return target


def dashboard(report, rows):
    r = report["analysis"]
    bars = "".join(
        f'<p>A{i} <meter min="0" max="{max(1, max(r["means"]))}" value="{x}"></meter> {x:.2f}</p>'
        for i, x in enumerate(r["means"])
    )
    tests = "".join(
        f"<tr><td>A{i} / A{j}</td><td>{pair['median_delta']:.2f}</td><td>{pair['p']:.6g}</td><td>{pair['holm']:.6g}</td><td>{'Yes' if pair['significant'] else 'No'}</td></tr>"
        for pair in r["pairs"]
        for i, j in [pair["channels"]]
    )
    data = "".join(
        "<tr><td>"
        + str(i)
        + "</td>"
        + "".join(f"<td>{x:.3f}</td>" for x in row)
        + "</tr>"
        for i, row in enumerate(rows, 1)
    )
    p = "undefined (all tied)" if r["p"] is None else f"{r['p']:.6g}"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EcoSilence | Channel report</title>
<style>body{{font:17px/1.55 system-ui;background:#f3f6ef;color:#183e39;margin:4vw auto;max-width:780px;padding:0 4vw}}h1{{letter-spacing:-.04em}}section,details{{background:white;padding:1em;margin:1em 0;border-radius:16px;overflow:auto}}meter{{width:55%;margin:0 1em}}td,th{{padding:.6em;text-align:left;border-bottom:1px solid #d3ddd8}}summary{{cursor:pointer}}pre{{white-space:pre-wrap}}</style>
<h1>EcoSilence · {escape(report["source"])}</h1>
{len(rows)} rounds · {report["metric"]} · ADC counts · {report["generated_utc"]}
<section><h2>Channel averages</h2>{bars}</section>
<section><h2>Friedman · approximate p = {p}</h2>
<p>Paired signed ranks. Holm correction across six pairs at 0.05. Δ is the median paired difference, first minus second.</p>
<table><tr><th>Pair</th><th>Δ</th><th>Raw p</th><th>Holm p</th><th>Below 0.05</th></tr>{tests}</table>
{"" if tests else "No follow-up tests."}</section>
<p>Exploratory only. Adjacent windows may be dependent. Channel readings cannot establish decibel reduction or material efficacy.</p>
<details><summary>Round values</summary><table><tr><th>Round</th><th>A0</th><th>A1</th><th>A2</th><th>A3</th></tr>{data}</table></details>
<details><summary>Capture metadata</summary><pre>{escape(json.dumps({k: v for k, v in report.items() if k != "analysis"}, indent=2))}</pre></details></html>"""
