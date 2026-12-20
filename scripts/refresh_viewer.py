"""Regenerate the offline dashboard using public inputs and scripted policies."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apocalypsebringer.engine import run
from apocalypsebringer.evaluate import evaluate
from apocalypsebringer.policies import POLICIES
from apocalypsebringer.scenarios import cases


def build():
    clean, disrupted = cases("clean"), cases("disrupted")
    payload = {"policies": {}, "episodes": {}}
    for name, rule in POLICIES.items():
        report = evaluate(clean, disrupted, rule)
        payload["policies"][name] = report
        for case in clean + disrupted:
            entry = payload["episodes"].setdefault(case["id"], {
                key: case[key] for key in ("task", "unit", "threshold")
            })
            entry.setdefault(name, {})[case["condition"]] = run(case, rule)
    return payload


if __name__ == "__main__":
    path = ROOT / "docs/index.html"
    html = path.read_text(encoding="utf8")
    prefix, marker, tail = html.partition("/*DATA*/")
    if not marker or ";\n" not in tail:
        raise SystemExit("Missing data marker")
    payload = json.dumps(build(), allow_nan=False, separators=(",", ":"))
    path.write_text(prefix + marker + payload.replace("<", r"\u003c") + ";\n" +
                    tail.split(";\n", 1)[1], encoding="utf8")
