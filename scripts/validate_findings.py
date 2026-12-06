"""Validate every apps/*/findings.yml:
  - MASVS/MASTG IDs cited anywhere must exist in the pinned ID list (and
    MASTG ones must be active, in the right category).
  - Every item that carries a 'masvs' key (a finding or protection observed)
    has a non-empty 'title' and 'evidence'.
  - Every 'id' value in a file is unique within that file.
Walks the YAML generically (any dict with a 'masvs'/'id' key), so it works
across the different shapes findings.yml takes per app type.
Usage: py -3.10 scripts/validate_findings.py
"""
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_ON_MASVS_ITEM = ("title", "evidence")


def walk(node, path, masvs_items, ids):
    if isinstance(node, dict):
        if "masvs" in node:
            masvs_items.append((path, node))
        if "id" in node:
            ids.append((path, node["id"]))
        for k, v in node.items():
            walk(v, f"{path}.{k}", masvs_items, ids)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, f"{path}[{i}]", masvs_items, ids)


def main():
    pinned = yaml.safe_load((ROOT / "matrix" / "pinned_ids.yml").read_text(encoding="utf8"))
    err = []
    files = sorted(ROOT.glob("apps/*/findings.yml"))
    for f in files:
        d = yaml.safe_load(f.read_text(encoding="utf8"))
        if d.get("app") != f.parent.name:
            err.append(f"{f}: app key {d.get('app')!r} does not match folder {f.parent.name!r}")

        masvs_items, ids = [], []
        walk(d, "root", masvs_items, ids)

        for path, item in masvs_items:
            masvs, mastg = item.get("masvs"), item.get("mastg")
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
            for field in REQUIRED_ON_MASVS_ITEM:
                if not item.get(field):
                    err.append(f"{f}:{path}: missing or empty required field '{field}'")

        seen = {}
        for path, item_id in ids:
            if item_id in seen:
                err.append(f"{f}:{path}: duplicate id {item_id!r} (also at {seen[item_id]})")
            seen[item_id] = path

    print("\n".join(err) if err else f"findings OK ({len(files)} files)")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
