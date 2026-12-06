"""Regenerate matrix/pinned_ids.yml from the pinned MASVS / MASTG upstream commits.
Usage: py -3.10 scripts/pin_ids.py   (needs network + `gh`)
Pins live in matrix/PINNED.yml. The generated file is committed so CI/validator need no network.
"""
import re, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
pins = yaml.safe_load((ROOT / "matrix" / "PINNED.yml").read_text(encoding="utf8"))


def gh_tree(repo, sha):
    out = subprocess.run(["gh", "api", f"repos/{repo}/git/trees/{sha}?recursive=1", "--jq", ".tree[].path"],
                         capture_output=True, text=True, check=True).stdout
    return out.split()


def raw(repo, sha, path):
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/{path}"
    return urllib.request.urlopen(url, timeout=60).read().decode("utf8").replace("\r\n", "\n")


def front(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def main():
    mv, mt = pins["masvs"], pins["mastg"]
    controls = {}
    for p in gh_tree("OWASP/masvs", mv["commit"]):
        m = re.fullmatch(r"controls/(MASVS-[A-Z]+-\d+)\.md", p)
        if m:
            body = raw("OWASP/masvs", mv["commit"], p)
            st = re.search(r"## Control\n\n(.+?)\n\n", body, re.S)
            controls[m.group(1)] = st.group(1).strip() if st else ""
    paths = [p for p in gh_tree("OWASP/mastg", mt["commit"])
             if re.fullmatch(r"tests(-beta)?/android/MASVS-[A-Z]+/MASTG-TEST-\d+\.md", p)]

    def one(p):
        fm = front(raw("OWASP/mastg", mt["commit"], p))
        return Path(p).stem, {"path": p.split("/")[0], "title": fm.get("title"),
                              "category": p.split("/")[2], "weakness": fm.get("weakness"),
                              "masvs_v2_id": fm.get("masvs_v2_id") or [], "status": fm.get("status", "active")}
    with ThreadPoolExecutor(8) as ex:
        tests = dict(sorted(ex.map(one, paths)))
    out = {"masvs_version": mv["version"], "masvs_commit": mv["commit"],
           "mastg_version": mt["version"], "mastg_commit": mt["commit"],
           "controls": dict(sorted(controls.items())), "android_tests": tests}
    (ROOT / "matrix" / "pinned_ids.yml").write_text(yaml.safe_dump(out, sort_keys=False, allow_unicode=True), encoding="utf8")
    print(len(controls), "controls;", len(tests), "android tests")


if __name__ == "__main__":
    main()
