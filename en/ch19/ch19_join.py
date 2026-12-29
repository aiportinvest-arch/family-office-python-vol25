"""Chapter 19 (a)+(b): rewrite how answers are joined from fact lines and check
it against the generator's build. The fact lines are made up."""

import copy
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root)))
import make_family_ai as gen

FACTS = {
    "p1": {
        "ko": "[ko] Typed values are not sent out.",
        "en": "Typed values are not sent out.",
        "es": "Los valores escritos no salen.",
    },
    "p2": {
        "ko": "[ko] Do not write names or numbers.",
        "en": "Do not write names or numbers.",
        "es": "No escriba nombres ni números.",
    },
}
SRC = {
    "updated": "2026-01-01",
    "where": {},
    "facts": FACTS,
    "sections": [],
    "qa": [
        {
            "id": "g.sent",
            "screens": ["f_easy"],
            "facts": ["p1", "p2"],
            "q": {
                "ko": "[ko] Is it sent?",
                "en": "Is it sent?",
                "es": "¿Se envía?",
            },
        }
    ],
    "screen_facts": {"f_easy": ["p1"]},
    "screen_names": {
        "f_easy": {"ko": "[ko] Easy view", "en": "Easy view", "es": "Vista fácil"}
    },
}


def mine(ids, lang):
    return " ".join(FACTS[i][lang] for i in ids)


_, qa = gen.build(SRC)
want = {"g.sent": ["p1", "p2"], "f_easy.about": ["p1"]}
ok = all(
    it["a"][l] == mine(want[it["id"]], l) for it in qa["items"] for l in gen.LANGS
)
for it in qa["items"]:
    print(f"{it['id']} screens={it['screens']}\n    question={it['q']['en']}")
    print(f"    answer={it['a']['en']}")
print("same as the rewritten answers:", ok)


def english(msg):  # the generator writes its messages in Korean
    for ko, en in (
        ("\ube60\uc9c4 \uc5b8\uc5b4", "missing language"),
        ("\uc5c6\ub294 fact", "no such fact"),
        ("\uc911\ubcf5 \uc9c8\ubb38 id", "duplicate question id"),
    ):
        msg = msg.replace(ko, en)
    return msg


def broken(label, change):
    s = copy.deepcopy(SRC)
    change(s)
    try:
        gen.build(s)
        print(f"{label}: passes")
    except SystemExit as e:
        print(f"{label}: stops - {english(str(e))}")


broken("Spanish line left blank", lambda s: s["facts"]["p2"].update(es=" "))
broken("missing fact line referenced", lambda s: s["qa"][0]["facts"].append("p9"))
broken("same question id twice", lambda s: s["qa"].append(dict(s["qa"][0])))
broken(
    "fact that contradicts the site",
    lambda s: s["facts"]["p1"].update(en="Typed values are sent too."),
)
