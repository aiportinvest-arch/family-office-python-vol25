# Chapter 1: call the real engine's tag code and compare
import collections
import inspect
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output in out/")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(root) / "engine"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import ch01_tag as mine
from aifi_core import api, evidence, rulemeta

sample = {"b": 2, "a": "é"}
print("canonical equal:", evidence.canonical(sample) == mine.canonical(sample), evidence.canonical(sample))
meta = rulemeta.RuleMeta("XX.DEMO.ANNUAL.v1", "XX", "annualize (made up)")
reg = rulemeta.Registry()
params = {"months": 12, "timing": "paid at start of year"}
reg.register(meta, mine.annual_payment, params)
own = mine.ruleset_hash({meta.rule_id: (meta.__dict__, params, mine.annual_payment)})
print("one made-up rule:", reg.ruleset_hash(), "/ rewritten code:", own)

R = rulemeta.REGISTRY
ids = R.ids()
print("engine version:", evidence.ENGINE_VERSION)
print("registered rules:", len(ids))
print("by jurisdiction:", dict(sorted(collections.Counter(R.meta(i).jurisdiction for i in ids).items())))
print("by status:", dict(sorted(collections.Counter(R.meta(i).status for i in ids).items())))
print("ruleset hash:", R.ruleset_hash())
res = api.explain.rule("US.SS.NOT_A_RULE")
print("unknown rule ID:", res.value.category()[0], "/ value unknown?", res.is_unknown)
try:
    100 + res.value
except TypeError as e:
    # The engine writes this message in Korean; print it in English.
    print("100 + Unknown ->", "TypeError: UNKNOWN cannot be used as a number")
print("bool(Unknown) ->", bool(res.value))
