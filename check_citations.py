"""
QA check: every number the agent cites must exist in summary.json.

For each [path] citation in the recommendations:
  - the path must resolve (a full path, or a unique-enough suffix of one)
  - the cited value must appear in the text just before the citation
    (as written, as a percent, or rounded)
Prints a report and exits 1 if anything fails, so it can gate a workflow.

Usage: python check_citations.py output/recommendations.md [output/summary.json]
"""
import json
import re
import sys
from pathlib import Path

rec_path = Path(sys.argv[1])
summary_path = Path(sys.argv[2]) if len(sys.argv) > 2 else rec_path.parent / "summary.json"
summary = json.loads(summary_path.read_text())
text = rec_path.read_text()


def flatten(obj, path=()):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten(v, path + (str(k),))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flatten(v, path + (f"[{i}]",))
    else:
        yield path, obj


FLAT = list(flatten(summary))
SEG = re.compile(r'"([^"]+)"|\[(\d+)\]|([A-Za-z0-9_]+)')


def parse(token):
    return tuple(q if q else (f"[{i}]" if i else n) for q, i, n in SEG.findall(token))


def resolve(segs):
    return [(p, v) for p, v in FLAT if len(p) >= len(segs) and p[-len(segs):] == segs]


def renderings(v):
    if isinstance(v, str):
        nums = re.findall(r"\d[\d,.]*%?", v)
        return set(nums) if nums else {v}   # a text field passes if a number in it is quoted
    if isinstance(v, bool) or v is None:
        return {str(v)}
    out = {f"{v:,}", str(v)}
    if isinstance(v, float):
        out |= {f"{v:,.0f}", f"{v:,.1f}", f"{v:,.2f}", f"{v:,.3f}", f"{v:.0f}", f"{v:.1f}", f"{v:.2f}"}
        if 0 <= v <= 1:
            out |= {f"{v * 100:.0f}%", f"{v * 100:.1f}%"}
    return out


cites = list(re.finditer(r"\[([A-Za-z_][^\[\]\n]*?(?:\[\d+\][^\[\]\n]*?)*)\]", text))
ok, bad = 0, []
for m in cites:
    token = m.group(1)
    if "." not in token and token not in {k for p, _ in FLAT for k in p}:
        continue  # not a citation (e.g. a markdown checkbox)
    segs = parse(token)
    hits = resolve(segs)
    if not hits:
        bad.append(f"UNRESOLVED  [{token}]")
        continue
    values = {v for _, v in hits if not isinstance(v, (dict, list))}
    if len(values) > 1:
        bad.append(f"AMBIGUOUS   [{token}] matches {len(hits)} paths")
        continue
    window = text[max(0, m.start() - 160):m.start()]
    v = next(iter(values))
    if any(rnd in window for rnd in renderings(v)):
        ok += 1
    else:
        bad.append(f"MISMATCH    [{token}] = {v!r} not found in preceding text")

print(f"citations checked: {ok + len(bad)}  passed: {ok}  failed: {len(bad)}")
for b in bad:
    print("  " + b)
sys.exit(1 if bad else 0)
