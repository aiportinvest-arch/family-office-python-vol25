"""Chapter 18 (a)+(b): a small rewrite of table-only translation, checked against
the engine's translate. The inputs are Korean sentences, written as escapes;
the comment beside each gives its meaning."""

import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "engine"))
from aifi_core import lang_en

# (a) one table for exact sentences, one regex table for sentences with numbers
EXACT = {"household \uac1d\uccb4 \uc5c6\uc74c": None}
PATTERNS = [
    (r"^\uc2e4\uc2dc\uac04 (\d+)\uc77c$", r"Live \1 days"),
    (
        r"^\ud544\uc218 \uc785\ub825 \ub204\ub77d: (.*)$",
        r"Required inputs missing: \1",
    ),
    (r"^(.*) \ub294 true\|false$", r"\1 must be true or false"),
    (r"^(.*) \uc5c6\uc74c$", r"\1 is required"),
]


def mini(s):
    if EXACT.get(s):
        return EXACT[s]
    for pat, rep in PATTERNS:
        if re.match(pat, s):
            return re.sub(pat, rep, s)
    return None


CASES = {  # Korean input: meaning
    "\uc2e4\uc2dc\uac04 30\uc77c": "live 30 days",
    "\ud544\uc218 \uc785\ub825 \ub204\ub77d: death_date": "required input missing",
    "a.present \ub294 true|false": "a.present is true|false",
    "death_date \uc5c6\uc74c": "no death_date",
    "\uc0c8\ub85c \ucd94\uac00\ud55c \uc548\ub0b4 \ubb38\uc7a5\uc785\ub2c8\ub2e4": "a newly added notice",
}
same = 0
for s, meaning in CASES.items():
    a, b = mini(s), lang_en.translate(s)
    same += a == b
    print(f"{meaning!r}\n  -> {b!r} ({'same' if a == b else 'differs'})")
print(f"check: {same}/{len(CASES)} same")
print(
    f"engine tables: {len(lang_en.EXACT)} sentences, {len(lang_en.PATTERNS)} regexes"
)

# Order changes the result: what if the broad regex comes first?
s = "\ud544\uc218 \uc785\ub825 \ub204\ub77d: death_date \uc5c6\uc74c"  # "missing: no death_date"
for label, order in (("narrow first", PATTERNS), ("broad first", PATTERNS[::-1])):
    for pat, rep in order:
        if re.match(pat, s):
            out = re.sub(
                "[\uac00-\ud7a3]+", "<ko>", re.sub(pat, rep, s)
            )  # mark leftover Korean
            print(f"{label}: {out}")
            break
