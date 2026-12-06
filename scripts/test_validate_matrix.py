"""Run: py -3.10 scripts/test_validate_matrix.py  (asserts the validator rejects bad input)."""
import copy
from pathlib import Path
import yaml
from validate_matrix import validate

R = Path(__file__).resolve().parent.parent
load = lambda p: yaml.safe_load((R / p).read_text(encoding="utf8"))
M, P, PIN = load("matrix/masvs_matrix.yml"), load("matrix/pinned_ids.yml"), load("matrix/PINNED.yml")
APPS = {a["id"] for a in load("DATA/apps.yml")["apps"]}


def errs(mutate):
    m = copy.deepcopy(M)
    mutate(m["controls"])
    return validate(m, P, PIN, APPS)


assert validate(M, P, PIN, APPS) == []
assert errs(lambda c: c["MASVS-STORAGE-1"]["tests"].append("MASTG-TEST-9999"))          # unknown test
assert errs(lambda c: c["MASVS-STORAGE-1"]["tests"].append("MASTG-TEST-0001"))          # deprecated test
assert errs(lambda c: c["MASVS-STORAGE-1"]["tests"].append("MASTG-TEST-0212"))          # wrong category
assert errs(lambda c: c.__setitem__("MASVS-FAKE-1", {"status": "pending"}))             # unknown control
assert errs(lambda c: c.pop("MASVS-PRIVACY-4"))                                         # missing control
assert errs(lambda c: c["MASVS-AUTH-1"].pop("reason"))                                  # no reason
assert errs(lambda c: c["MASVS-STORAGE-1"].__setitem__("apps", ["nope"]))               # unknown app
print("validator self-test OK")
