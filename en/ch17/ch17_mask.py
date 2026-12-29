"""Chapter 17 (a)+(b): a small rewrite of pattern masking, checked against the
site's masking function. Every sentence is made up."""

import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "coord"))
from aifi_coordinator import pii_mask

# (a) Only six patterns are rewritten here. The site's rule file has more.
MINI = [
    ("email", r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
    ("id_number", r"\b\d{6}-[1-8]\d{6}\b"),
    ("id_number", r"\b\d{3}-\d{2}-\d{4}\b"),
    ("phone", r"\b010[- ]?\d{3,4}[- ]?\d{4}\b"),
    ("account", r"\b\d{3}-\d{2,6}-\d{6}\b"),
    ("name", r"\b[Mm]y name is\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}"),
]


def mini_mask(text):
    counts = {}
    for kind, pat in MINI:
        text, n = re.subn(pat, f"[MASK:{kind}]", text)
        if n:
            counts[kind] = counts.get(kind, 0) + n
    return text, counts


CASES = [
    "My name is Gildong Hong, phone 010-0000-1234",
    "Mail nobody@example.com, account 110-123-456789",
    "Resident ID 990101-1234567, SSN 123-45-6789",
    "Born 1962, deposits KRW 1,200,000,000, pension KRW 700,000 a month",
    "I'm Gildong Hong. Deposits of KRW 100 million",
    "Call me at oh one oh, then twelve thirty-four",
]
same = 0
for i, s in enumerate(CASES, 1):
    a, b = mini_mask(s), pii_mask.mask(s)
    same += a == b
    print(f"[{i}] {b[0]}")
    print(
        f"    counts {b[1] or 'none'} · "
        f"{'same as' if a == b else 'differs from'} the rewrite"
    )
print(f"check: {same}/{len(CASES)} same")
kinds = {r["kind"] for r in pii_mask.rules()["rules"]}
print(f"site rules: {len(pii_mask.rules()['rules'])}, kinds: {len(kinds)}")
