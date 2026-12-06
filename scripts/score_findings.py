"""Compute CVSS v4.0 base score/severity from each finding's cvss_vector in apps/*/findings.yml.
Usage: py -3.10 scripts/score_findings.py [--check]    (--check: fail if stored values are stale)
"""
import sys
from pathlib import Path
import yaml
from cvss import CVSS4

ROOT = Path(__file__).resolve().parent.parent
check = "--check" in sys.argv
bad = 0
for f in sorted(ROOT.glob("apps/*/findings.yml")):
    d = yaml.safe_load(f.read_text(encoding="utf8"))
    for x in d.get("findings", []) + d.get("extras", []):
        v = x.get("cvss_vector")
        if not v:
            continue
        c = CVSS4(v)
        score, sev = float(c.base_score), c.severities()[0]
        if check:
            if x.get("cvss_score") != score or x.get("severity") != sev:
                print(f"STALE {f.parent.name}/{x['id']}: stored {x.get('cvss_score')}/{x.get('severity')} vs {score}/{sev}")
                bad += 1
        else:
            x["cvss_score"], x["severity"] = score, sev
    if not check:
        f.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=100), encoding="utf8")
print("scores OK" if not bad else f"{bad} stale")
sys.exit(1 if bad else 0)
