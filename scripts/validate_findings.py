"""Validate every apps/*/findings.yml: MASVS/MASTG IDs cited anywhere in the
file must exist in the pinned ID list (and MASTG ones must be active).
Walks the YAML generically (any dict with a 'masvs' or 'mastg' key), so it
works across the different shapes findings.yml takes per app type.
Usage: py -3.10 scripts/validate_findings.py
"""
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent


def walk(node, path, out):
    if isinstance(node, dict):
        if "masvs" in node:
            out.append((path, node.get("masvs"), node.get("mastg")))
        for k, v in node.items():
            walk(v, f"{path}.{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, f"{path}[{i}]", out)


def main():
    pinned = yaml.safe_load((ROOT / "matrix" / "pinned_ids.yml").read_text(encoding="utf8"))
    err = []
    for f in sorted(ROOT.glob("apps/*/findings.yml")):
        d = yaml.safe_load(f.read_text(encoding="utf8"))
        if d.get("app") != f.parent.name:
            err.append(f"{f}: app key {d.get('app')!r} does not match folder {f.parent.name!r}")
        hits = []
        walk(d, "root", hits)
        for path, masvs, mastg in hits:
            if masvs not in pinned["controls"]:
                err.append(f"{f}:{path}: unknown MASVS control {masvs!r}")
            if mastg:
                info = pinned["android_tests"].get(mastg)
                if not info:
                    err.append(f"{f}:{path}: unknown MASTG test {mastg!r}")
                elif info["status"] != "active":
                    err.append(f"{f}:{path}: {mastg} is {info['status']}, use an active test")
                elif masvs and info["category"] != masvs.rsplit("-", 1)[0]:
                    err.append(f"{f}:{path}: {mastg} belongs to {info['category']}, not {masvs}")
    print("\n".join(err) if err else f"findings OK ({len(list(ROOT.glob('apps/*/findings.yml')))} files)")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
