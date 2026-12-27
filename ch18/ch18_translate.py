"""18장 (a)+(b): 표로만 번역하는 방식을 작게 다시 쓰고, 엔진의 translate 와 대조한다."""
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
from aifi_core import lang_en

# (a) 문장 그대로 맞추는 표 하나, 숫자가 끼는 문장의 정규식 표 하나
EXACT = {"household 객체 없음": None}
PATTERNS = [
    (r"^실시간 (\d+)일$", r"Live \1 days"),
    (r"^필수 입력 누락: (.*)$", r"Required inputs missing: \1"),
    (r"^(.*) 는 true\|false$", r"\1 must be true or false"),
    (r"^(.*) 없음$", r"\1 is required"),
]


def mini(s):
    if EXACT.get(s):
        return EXACT[s]
    for pat, rep in PATTERNS:
        if re.match(pat, s):
            return re.sub(pat, rep, s)
    return None


CASES = ["실시간 30일", "필수 입력 누락: death_date", "a.present 는 true|false",
         "death_date 없음", "새로 추가한 안내 문장입니다"]
same = 0
for s in CASES:
    a, b = mini(s), lang_en.translate(s)
    same += a == b
    print(f"{s!r} -> {b!r} ({'같음' if a == b else '다름'})")
print(f"대조: {same}/{len(CASES)} 같음")
print(f"엔진 표: 문장 {len(lang_en.EXACT)}개, 정규식 {len(lang_en.PATTERNS)}개")

# 순서가 결과를 바꾼다: 넓은 정규식을 앞에 두면 어떻게 되나
s = "필수 입력 누락: death_date 없음"
for label, order in (("좁은 것 먼저", PATTERNS), ("넓은 것 먼저", PATTERNS[::-1])):
    for pat, rep in order:
        if re.match(pat, s):
            print(f"{label}: {re.sub(pat, rep, s)}")
            break
