"""19장 (a)+(b): 실제 질문 목록 파일을 읽어 화면별 첫 목록을 다시 계산하고, 패널의 세율 문장을 엔진과 맞대 본다."""
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "engine"))
from aifi_core import taxkr

qa = json.loads((Path(root) / "site" / "assets" / "guide" / "qa_family.json").read_text(encoding="utf-8"))
items = qa["items"]
about = [x for x in items if x["id"].startswith("f_")]  # 생성기가 화면마다 만든 설명
print(f"질문 {len(items)}개 (화면 설명 {len(about)}개), 갱신 {qa['updated']}, 상태 {qa['status']}")


def first_and_rest(screen):
    here = [x for x in items if screen in x["screens"]]
    general = [x for x in items if "*" in x["screens"] and x not in here]
    first = here + general[:max(0, 6 - len(here))]
    return len(here), len(first), len(items) - len(first)


for s in ("f_home", "f_easy", "f_expert", "f_solutions", "f_report", "f_privacy"):
    h, f, r = first_and_rest(s)
    print(f"{s:12s} 이 화면 {h:2d} · 첫 목록 {f:2d} · 다른 질문 {r:2d}")

q = "연금"
hit = [x for x in items if q in x["q"]["ko"] + " " + x["a"]["ko"]]
title = [x for x in hit if q in x["q"]["ko"]]
print(f"'{q}' 검색: {len(hit)}개 (질문 글에 있는 것 {len(title)}개, 답에만 있는 것 {len(hit) - len(title)}개)")

sents = {}
for x in items:
    for s in re.split(r"(?<=\.) ", x["a"]["ko"]):
        sents.setdefault(s, set()).add(x["id"])
print(f"답 문장 {len(sents)}종 중 두 질문 이상이 함께 쓰는 것 {sum(len(v) > 1 for v in sents.values())}종")

text = next(x for x in items if x["id"] == "f.private_pension")["a"]["ko"]
print("패널 문장:", re.search(r"나이별 [^)]*", text).group())
print("엔진 세율:", " · ".join(f"{a}세 {taxkr.private_rate(a):.1%}" for a in (65, 75, 85)))
