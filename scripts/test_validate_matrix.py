"""Run: py -3.10 scripts/test_validate_matrix.py  (asserts the validator rejects bad input, for the right reason)."""
import copy
from pathlib import Path
import yaml
from validate_matrix import validate

R = Path(__file__).resolve().parent.parent
load = lambda p: yaml.safe_load((R / p).read_text(encoding="utf8"))
M, P, PIN = load("matrix/masvs_matrix.yml"), load("matrix/pinned_ids.yml"), load("matrix/PINNED.yml")
APPS = {a["id"] for a in load("DATA/apps.yml")["apps"]}


def has(needle, mutate, pin=None, pinned=None):
    m = copy.deepcopy(M)
    mutate(m["controls"])
    errs = validate(m, pinned or P, pin or PIN, APPS)
    assert any(needle in e for e in errs), (needle, errs)


assert validate(M, P, PIN, APPS) == []
has("unknown MASTG test", lambda c: c["MASVS-STORAGE-1"]["tests"].append("MASTG-TEST-9999"))
has("deprecated", lambda c: c["MASVS-STORAGE-1"]["tests"].append("MASTG-TEST-0001"))
has("belongs to", lambda c: c["MASVS-STORAGE-1"]["tests"].append("MASTG-TEST-0212"))
has("unknown MASVS control", lambda c: c.__setitem__("MASVS-FAKE-1", {"status": "pending"}))
has("missing from matrix", lambda c: c.pop("MASVS-PRIVACY-4"))
has("needs a reason", lambda c: c["MASVS-AUTH-1"].pop("reason"))
has("unknown app", lambda c: c["MASVS-STORAGE-1"].__setitem__("apps", ["nope"]))
has("status must be", lambda c: c["MASVS-STORAGE-1"].__setitem__("status", "done"))
has("at least one app and one test", lambda c: c["MASVS-STORAGE-1"].__setitem__("tests", []))
has("RESILIENCE challenge", lambda c: c["MASVS-STORAGE-1"]["apps"].append("uncrackable-l1"))
bad_pin = copy.deepcopy(PIN)
bad_pin["mastg"]["commit"] = "0" * 40
has("does not match", lambda c: None, pin=bad_pin)
print("validator self-test OK")
