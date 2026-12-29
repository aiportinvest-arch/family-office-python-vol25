# Chapter 1: result tag and ruleset hash, rewritten with the standard library
# (made-up rule)
import hashlib
import inspect
import json


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def sha256(obj):
    text = obj if isinstance(obj, str) else canonical(obj)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def status(meta):
    keys = ("source_urls", "effective_date", "verified_date", "reviewer", "test_case_ids")
    have = [bool(meta.get(k)) for k in keys]
    if all(have):
        return "verified"
    return "partly" if any(have[:3]) else "unverified"


def ruleset_hash(rules):
    parts = {}
    for rid, (meta, params, fn) in rules.items():
        src = inspect.getsource(fn) if fn else ""
        parts[rid] = sha256({"meta": meta, "params": params, "fn": src})
    return sha256(parts)[:16]


def annual_payment(params, monthly):
    return monthly * params["months"]


META = {"rule_id": "XX.DEMO.ANNUAL.v1", "title": "annualize (made up)"}
base = {"XX.DEMO.ANNUAL.v1": (META, {"months": 12, "timing": "paid at start of year"}, annual_payment)}
moved = {"XX.DEMO.ANNUAL.v1": (META, {"months": 12, "timing": "paid at end of year"}, annual_payment)}

print("Same hash for two dicts, keys reordered:", sha256({"a": 1, "b": 2}) == sha256({"b": 2, "a": 1}))
print("First ruleset hash      :", ruleset_hash(base))
print("After changing one text :", ruleset_hash(moved))
print("After changing it back  :", ruleset_hash(base))

full = {"source_urls": ("source",), "effective_date": "2026-01-01", "verified_date": "2026-10-01",
        "reviewer": "reviewer", "test_case_ids": ("T1",)}
for drop in (None, "test_case_ids", "reviewer", "source_urls"):
    meta = {k: v for k, v in full.items() if k != drop}
    print("missing field:", drop or "none", "->", status(meta))
print("nothing at all ->", status({}))
print("only reviewer and tests ->", status({"reviewer": "reviewer", "test_case_ids": ("T1",)}))
