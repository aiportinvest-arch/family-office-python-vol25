# 1장: 결과 꼬리표와 규칙 묶음 해시를 표준 라이브러리로 다시 쓰기(가상 규칙)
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


META = {"rule_id": "XX.DEMO.ANNUAL.v1", "title": "연 환산(가상)"}
base = {"XX.DEMO.ANNUAL.v1": (META, {"months": 12, "timing": "연 초 지급"}, annual_payment)}
moved = {"XX.DEMO.ANNUAL.v1": (META, {"months": 12, "timing": "연 말 지급"}, annual_payment)}

print("키 순서만 다른 두 dict 의 해시 같음:", sha256({"a": 1, "b": 2}) == sha256({"b": 2, "a": 1}))
print("처음 규칙 묶음 해시  :", ruleset_hash(base))
print("문구 하나 바꾼 뒤    :", ruleset_hash(moved))
print("다시 되돌린 뒤       :", ruleset_hash(base))

full = {"source_urls": ("원문",), "effective_date": "2026-01-01", "verified_date": "2026-10-01",
        "reviewer": "검토자", "test_case_ids": ("T1",)}
for drop in (None, "test_case_ids", "reviewer", "source_urls"):
    meta = {k: v for k, v in full.items() if k != drop}
    print("빠진 칸:", drop or "없음", "->", status(meta))
print("아무것도 없음 ->", status({}))
print("검토자와 시험만 있음 ->", status({"reviewer": "검토자", "test_case_ids": ("T1",)}))
