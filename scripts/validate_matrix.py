"""Validate matrix/masvs_matrix.yml against the pinned MASVS/MASTG ID list.
Usage: py -3.10 scripts/validate_matrix.py      (exit 1 on any error)
"""
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
STATUSES = {"pending", "tested", "not-testable"}


def validate(matrix, pinned, pins, app_ids):
    """Return a list of error strings (empty = valid)."""
    err = []
    for k in ("masvs", "mastg"):
        if pins[k]["version"] != pinned[f"{k}_version"] or pins[k]["commit"] != pinned[f"{k}_commit"]:
            err.append(f"PINNED.yml {k} does not match pinned_ids.yml (regenerate with scripts/pin_ids.py)")
    ctrls = matrix.get("controls", {})
    for c in pinned["controls"]:
        if c not in ctrls:
            err.append(f"{c}: missing from matrix (every MASVS control needs an entry)")
    for c, e in ctrls.items():
        if c not in pinned["controls"]:
            err.append(f"{c}: unknown MASVS control for {pinned['masvs_version']}")
            continue
        st = e.get("status")
        if st not in STATUSES:
            err.append(f"{c}: status must be one of {sorted(STATUSES)}, got {st!r}")
        if st == "not-testable" and not e.get("reason"):
            err.append(f"{c}: not-testable needs a reason")
        if st != "not-testable" and not (e.get("apps") and e.get("tests")):
            err.append(f"{c}: {st} needs at least one app and one test")
        for a in e.get("apps") or []:
            if a not in app_ids:
                err.append(f"{c}: unknown app {a!r}")
        cat = c.rsplit("-", 1)[0]
        if cat != "MASVS-RESILIENCE":
            for a in e.get("apps") or []:
                if a.startswith("uncrackable-"):
                    err.append(f"{c}: {a} is a RESILIENCE challenge; map it to MASVS-RESILIENCE only")
        for t in e.get("tests") or []:
            info = pinned["android_tests"].get(t)
            if not info:
                err.append(f"{c}: unknown MASTG test {t} for {pinned['mastg_version']}")
            elif info["status"] != "active":
                err.append(f"{c}: {t} is {info['status']}, use an active test")
            elif info["category"] != cat:
                err.append(f"{c}: {t} belongs to {info['category']}")
    return err


def main():
    load = lambda p: yaml.safe_load((ROOT / p).read_text(encoding="utf8"))
    apps = load("DATA/apps.yml")["apps"]
    err = validate(load("matrix/masvs_matrix.yml"), load("matrix/pinned_ids.yml"), load("matrix/PINNED.yml"),
                   {a["id"] for a in apps})
    print("\n".join(err) if err else "matrix OK")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
