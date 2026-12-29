"""Chapter 19 (a)+(b): read the real question list, recompute each screen's first
list, and set the panel's tax-rate sentence against the engine."""

import json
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
from aifi_core import taxkr

qa = json.loads(
    (Path(root) / "site" / "assets" / "guide" / "qa_family.json").read_text(
        encoding="utf-8"
    )
)
items = qa["items"]
about = [
    x for x in items if x["id"].startswith("f_")
]  # one description per screen, made by the generator
print(
    f"questions: {len(items)} (screen descriptions: {len(about)}), "
    f"updated {qa['updated']}, status {qa['status']}"
)


def first_and_rest(screen):
    here = [x for x in items if screen in x["screens"]]
    general = [x for x in items if "*" in x["screens"] and x not in here]
    first = here + general[: max(0, 6 - len(here))]
    return len(here), len(first), len(items) - len(first)


for s in ("f_home", "f_easy", "f_expert", "f_solutions", "f_report", "f_privacy"):
    h, f, r = first_and_rest(s)
    print(f"{s:12s} this screen {h:2d} · first list {f:2d} · other {r:2d}")

q = "pension"
hit = [x for x in items if q in (x["q"]["en"] + " " + x["a"]["en"]).lower()]
title = [x for x in hit if q in x["q"]["en"].lower()]
print(
    f"search '{q}': {len(hit)} hits (in the question {len(title)}, "
    f"only in the answer {len(hit) - len(title)})"
)

sents = {}
for x in items:
    for s in re.split(r"(?<=\.) ", x["a"]["en"]):
        sents.setdefault(s, set()).add(x["id"])
print(
    f"distinct answer sentences: {len(sents)}; used by two or more questions: "
    f"{sum(len(v) > 1 for v in sents.values())}"
)

text = next(x for x in items if x["id"] == "f.private_pension")["a"]["en"]
print("panel text:", re.search(r"\(5, [^)]*\)", text).group())
print(
    "engine rates:",
    " · ".join(f"age {a}: {taxkr.private_rate(a):.1%}" for a in (65, 75, 85)),
)
