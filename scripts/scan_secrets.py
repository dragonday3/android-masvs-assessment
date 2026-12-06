"""Scan every git-tracked text file for personal email addresses (only the
dragonday3 noreply address is allowed) and common real-credential patterns.
Known training-app literals (e.g. InsecureBankv2's hardcoded AES key) are
not secrets of ours, but we still don't want *real* keys/tokens committed.
Usage: py -3.10 scripts/scan_secrets.py
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_EMAIL = "148343784+dragonday3@users.noreply.github.com"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
SECRET_PATTERNS = {
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "private key block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "GitHub token": re.compile(r"gh[pousr]_[A-Za-z0-9]{36}"),
    "Slack token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    # quoted ("key": "...") or bare YAML-style (key: ...) assignment; the charset
    # excludes whitespace so a quoted natural-language value (e.g. a recovered
    # training-app secret phrase) can't match the unquoted form.
    "generic bearer/API key assignment": re.compile(
        r"(?im)^\s*[\"']?(api[_-]?key|secret|token|password|passwd|access[_-]?key)[\"']?\s*[=:]\s*"
        r"[\"']?[A-Za-z0-9/+_\-]{20,}[\"']?\s*$"
    ),
}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".apk", ".ipa", ".dex", ".jar", ".pdf"}


def tracked_files():
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=ROOT, check=True).stdout
    return [ROOT / p for p in out.splitlines() if Path(p).suffix.lower() not in SKIP_SUFFIXES]


def main():
    err = []
    for f in tracked_files():
        try:
            text = f.read_text(encoding="utf8")
        except (UnicodeDecodeError, OSError):
            continue
        for m in EMAIL_RE.finditer(text):
            if m.group(0) != ALLOWED_EMAIL:
                err.append(f"{f.relative_to(ROOT)}: email {m.group(0)} (only {ALLOWED_EMAIL} is allowed)")
        for name, pat in SECRET_PATTERNS.items():
            for m in pat.finditer(text):
                err.append(f"{f.relative_to(ROOT)}: possible {name}: {m.group(0)[:40]}...")
    print("\n".join(err) if err else f"secrets scan OK ({len(tracked_files())} files checked)")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
