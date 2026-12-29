"""Chapter 17 (b): write what is kept into a temporary folder and read it back.
The narrative and the extraction result are made up."""

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "coord"))
from aifi_coordinator import observation_log as obs
from aifi_coordinator_service.usage_store import UsageStore

TEXT = "Phone 010-0000-1234, deposits KRW 100 million"
EXT = {
    "members": [{"id": "a", "birth_year": {"value": 1962}}],
    "items": [
        {"item_id": "i1", "cat": "cash", "fields": {"amount": {"value": 100000000}}}
    ],
}
with tempfile.TemporaryDirectory() as td:
    for consent in (False, True):
        d = Path(td) / str(consent)
        obs.log_extraction(
            EXT,
            narrative=TEXT,
            lang="en",
            session="s1",
            consent_store=consent,
            env={"AIFI_OBS_DIR": str(d)},
        )
        kinds = sorted(p.name.split("_")[0] for p in d.glob("*.jsonl"))
        print(f"opt-in {consent}: file kinds {kinds}")
        rec = json.loads(next(d.glob("obs_*.jsonl")).read_text(encoding="utf-8"))
        print("  recorded fields:", ", ".join(sorted(rec)))
        print("  fields:", rec["fields"])
        if consent:
            narr = json.loads(
                next(d.glob("narr_*.jsonl")).read_text(encoding="utf-8")
            )
            print("  kept text:", narr["text_masked"])
        blob = "".join(p.read_text(encoding="utf-8") for p in d.glob("*.jsonl"))
        print("  is the amount 100000000 in a file:", "100000000" in blob)
    u = UsageStore(Path(td) / "u")
    u.add(1)
    u.add(1)
    print(
        "usage file fields:", sorted(u.get()), "value:", u.get()["household_runs"]
    )

# A hash is not anonymous: without a salt, candidates can be tried until one fits
target = rec["narr_sha"]
tried = 0
for n in range(10000):
    guess = f"Phone 010-0000-{n:04d}, deposits KRW 100 million"
    tried += 1
    if hashlib.sha256(guess.encode("utf-8")).hexdigest()[:16] == target:
        print(
            f"{len(target)}-digit hash recovered at candidate {tried}:\n  '{guess}'"
        )
        break
