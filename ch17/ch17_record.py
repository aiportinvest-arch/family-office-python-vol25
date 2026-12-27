"""17장 (b): 남는 것만 임시 폴더에 써 보고 읽는다. 가상의 서술과 가상의 추출 결과를 쓴다."""
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "coord"))
from aifi_coordinator import observation_log as obs
from aifi_coordinator_service.usage_store import UsageStore

TEXT = "전화 010-0000-1234, 예금 1억 원"
EXT = {"members": [{"id": "a", "birth_year": {"value": 1962}}],
       "items": [{"item_id": "i1", "cat": "cash", "fields": {"amount": {"value": 100000000}}}]}
with tempfile.TemporaryDirectory() as td:
    for consent in (False, True):
        d = Path(td) / str(consent)
        obs.log_extraction(EXT, narrative=TEXT, lang="ko", session="s1",
                           consent_store=consent, env={"AIFI_OBS_DIR": str(d)})
        kinds = sorted(p.name.split("_")[0] for p in d.glob("*.jsonl"))
        print(f"선택 동의 {consent}: 파일 종류 {kinds}")
        rec = json.loads(next(d.glob("obs_*.jsonl")).read_text(encoding="utf-8"))
        print("  기록한 칸:", ", ".join(sorted(rec)))
        print("  fields:", rec["fields"])
        if consent:
            narr = json.loads(next(d.glob("narr_*.jsonl")).read_text(encoding="utf-8"))
            print("  보관 문장:", narr["text_masked"])
        blob = "".join(p.read_text(encoding="utf-8") for p in d.glob("*.jsonl"))
        print("  금액 100000000 이 파일에 있나:", "100000000" in blob)
    u = UsageStore(Path(td) / "u")
    u.add(1)
    u.add(1)
    print("사용 횟수 파일의 칸:", sorted(u.get()), "값:", u.get()["household_runs"])

# 해시는 익명이 아니다: 솔트 없는 해시는 후보를 만들어 맞혀 볼 수 있다
target = rec["narr_sha"]
tried = 0
for n in range(10000):
    guess = f"전화 010-0000-{n:04d}, 예금 1억 원"
    tried += 1
    if hashlib.sha256(guess.encode("utf-8")).hexdigest()[:16] == target:
        print(f"해시 {len(target)}자리 복원: {tried}번째 후보에서 '{guess}'")
        break
