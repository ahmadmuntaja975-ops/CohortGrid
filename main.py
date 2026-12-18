"""Compute user retention relative to each user’s first active period."""
import argparse
from html import escape
import json
from pathlib import Path
from collections import defaultdict


def analyze(events):
    active, cohorts = defaultdict(set), defaultdict(list)
    last = max(t for _,t in events)
    for user,t in events:
        active[user].add(t)
    for periods in active.values():
        cohorts[min(periods)].append(periods)
    return {str(t): [sum(i in p for p in group)/len(group) if i<=last else None
                     for i in range(t,t+last-min(cohorts)+1)] for t,group in cohorts.items()}


EXAMPLE = {'events': [['a', 1], ['a', 2], ['b', 1], ['c', 2]]}


def report(data, result):
    """Build a self-contained report with bars scaled by absolute magnitude."""
    points = [(f"{c} +{i}", round(100*v,2)) for c,vs in result.items() for i,v in enumerate(vs) if v is not None]
    peak = max((abs(y) for _,y in points), default=0) or 1
    bars = []
    for label, value in points:
        width = 100*abs(value)/peak
        color = "#ffac81" if value < 0 else "#62e2c8"
        bars.append(f'<div><span>{escape(str(label))}</span><b>{value}</b></div>'
                    f'<aside><i style="background:{color};width:{width:.4f}%"></i></aside>')
    raw = escape(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CohortGrid report</title><style>
body{font:16px/1.5 system-ui;background:#101723;color:#edf3ff;max-width:780px;margin:5vw auto;padding:20px}
h1{font-size:clamp(32px,7vw,56px);letter-spacing:-.05em;margin:0}
small,b{color:#62e2c8}div{display:flex;gap:18px;justify-content:space-between}
aside,i{height:10px;display:block;border-radius:6px}aside{background:#273749;margin:6px 0 18px}
pre{padding:18px;background:#182435;white-space:pre-wrap}body{overflow-wrap:anywhere}
summary{cursor:pointer}details{margin-top:32px}</style>
<small>PYTHON / DATA ANALYSIS</small><h1>CohortGrid</h1>
<p>Retention by cohort and elapsed period (%)</p>""" + "".join(bars) + (
        "<details open><summary>Full results</summary><pre>" + raw + "</pre></details></html>")


def self_test():
    output = analyze(**EXAMPLE)
    if not (output["1"] == [1,0.5]):
        raise AssertionError(output)
    if not (analyze([["a",0],["a",0],["a",2]])["0"] == [1,0,1]):
        raise AssertionError("Boundary case failed")
    if "<title>CohortGrid report</title>" not in report(EXAMPLE, output):
        raise AssertionError("Report failed")
    print("Reference, boundary and report checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="Input JSON file")
    parser.add_argument("--test", action="store_true", help="Check reference case")
    parser.add_argument("--example", action="store_true", help="Print example input")
    parser.add_argument("--report", type=Path, help="Create a new offline HTML report")
    args = parser.parse_args()
    if args.report and (args.example or args.test):
        parser.error("Use --report separately from --example and --test")
    if args.test:
        return self_test()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8")) if args.file else EXAMPLE
        value = data if args.example else analyze(**data)
        if args.report:
            html = report(data, value)
            with args.report.open("x", encoding="utf-8") as stream:
                stream.write(html)
        print(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, KeyError, IndexError, ArithmeticError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
