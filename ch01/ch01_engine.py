# 1장: 실제 엔진의 꼬리표 코드를 불러 대조한다
import collections
import inspect
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(root) / "engine"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import ch01_tag as mine
from aifi_core import api, evidence, rulemeta

sample = {"b": 2, "a": "가"}
print("canonical 같음:", evidence.canonical(sample) == mine.canonical(sample), evidence.canonical(sample))
meta = rulemeta.RuleMeta("XX.DEMO.ANNUAL.v1", "XX", "연 환산(가상)")
reg = rulemeta.Registry()
reg.register(meta, mine.annual_payment, {"months": 12, "timing": "연 초 지급"})
own = mine.ruleset_hash({meta.rule_id: (meta.__dict__, {"months": 12, "timing": "연 초 지급"}, mine.annual_payment)})
print("가상 규칙 1개 해시:", reg.ruleset_hash(), "/ 다시 쓴 코드:", own)

R = rulemeta.REGISTRY
ids = R.ids()
print("엔진 버전:", evidence.ENGINE_VERSION)
print("등록 규칙 수:", len(ids))
print("관할별:", dict(sorted(collections.Counter(R.meta(i).jurisdiction for i in ids).items())))
print("상태별:", dict(sorted(collections.Counter(R.meta(i).status for i in ids).items())))
print("규칙 묶음 해시:", R.ruleset_hash())
res = api.explain.rule("US.SS.NOT_A_RULE")
print("없는 규칙 ID:", res.value.category()[0], "/ 값이 모름인가:", res.is_unknown)
try:
    100 + res.value
except TypeError as e:
    print("100 + Unknown ->", "TypeError:", str(e).split(":")[0])
print("bool(Unknown) ->", bool(res.value))
