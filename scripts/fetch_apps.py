"""Download pinned training apps into artifacts/ and verify SHA-256.
Usage: py -3.10 scripts/fetch_apps.py [--check-only]
"""
import hashlib, sys, urllib.request
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "artifacts"


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    apps = yaml.safe_load((ROOT / "DATA" / "apps.yml").read_text(encoding="utf8"))["apps"]
    OUT.mkdir(exist_ok=True)
    bad = 0
    for a in apps:
        dest = OUT / a["file"]
        if not a["url"] or not a["sha256"]:
            # unpinned apps (DIVA until Phase 3) are skipped, not failed
            print(f"SKIP {a['id']}: no pinned download (see DATA/apps.yml)")
            continue
        fresh = not dest.exists()
        if fresh:
            if "--check-only" in sys.argv:
                print(f"MISSING {a['id']}"); bad += 1; continue
            req = urllib.request.Request(a["url"], headers={"User-Agent": "mobile-assessment-fetch"})
            dest.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        got = sha256(dest)
        ok = got == a["sha256"]
        print(("OK   " if ok else "FAIL ") + f"{a['id']} {got}")
        if not ok:
            bad += 1
            if fresh:  # never delete a pre-existing file (check-only is read-only)
                dest.unlink()
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
