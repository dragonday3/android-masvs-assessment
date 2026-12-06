"""Check that each app's PREREG.md commit is an ancestor of its findings.yml
commit (pre-registration happened before analysis), using git history.
Usage: py -3.10 scripts/check_prereg_order.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def first_commit(path):
    out = subprocess.run(["git", "log", "--reverse", "--format=%H", "--", path],
                          capture_output=True, text=True, cwd=ROOT, check=True).stdout.split()
    return out[0] if out else None


def is_ancestor(older, newer):
    return subprocess.run(["git", "merge-base", "--is-ancestor", older, newer], cwd=ROOT).returncode == 0


def main():
    err = []
    for findings in sorted(ROOT.glob("apps/*/findings.yml")):
        app = findings.parent.name
        prereg = findings.parent / "PREREG.md"
        if not prereg.exists():
            err.append(f"{app}: findings.yml exists with no PREREG.md")
            continue
        c_prereg, c_findings = first_commit(str(prereg)), first_commit(str(findings))
        if not c_prereg or not c_findings:
            err.append(f"{app}: could not resolve commit history for PREREG.md/findings.yml")
        elif c_prereg == c_findings:
            err.append(f"{app}: PREREG.md and findings.yml were added in the same commit {c_prereg}")
        elif not is_ancestor(c_prereg, c_findings):
            err.append(f"{app}: PREREG.md commit {c_prereg} is not an ancestor of findings.yml commit {c_findings}")
    print("\n".join(err) if err else "prereg order OK (every findings.yml follows its app's PREREG.md commit)")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
