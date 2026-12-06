"""Check every frida/*.js script has a Provenance, Status and MASVS/MASTG header line.
Usage: py -3.10 scripts/lint_frida.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = {
    "Provenance": re.compile(r"Provenance:\s*(ORIGINAL|ADAPTED)\b"),
    "Status": re.compile(r"Status:\s*DRAFTED BY AI, NOT YET DEVICE-VERIFIED"),
    "MASVS": re.compile(r"MASVS-[A-Z]+-\d"),
}


def main():
    scripts = sorted((ROOT / "frida").glob("*.js"))
    if not scripts:
        print("no .js files under frida/ (nothing to lint)")
        return
    bad = []
    for f in scripts:
        head = f.read_text(encoding="utf8")[:6000]
        for name, pat in REQUIRED.items():
            if not pat.search(head):
                bad.append(f"{f.name}: missing {name} header")
    print("\n".join(bad) if bad else f"frida lint OK ({len(scripts)} scripts)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
