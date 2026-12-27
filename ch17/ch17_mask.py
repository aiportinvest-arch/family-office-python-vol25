"""17장 (a)+(b): 형태로 가리는 방식을 작게 다시 쓰고, 사이트의 가림 함수와 대조한다. 문장은 모두 가상이다."""
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "coord"))
from aifi_coordinator import pii_mask

# (a) 여섯 가지 형태만 다시 적었다. 사이트의 규칙 파일은 더 많다.
MINI = [
    ("email", r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
    ("id_number", r"\b\d{6}-[1-8]\d{6}\b"),
    ("id_number", r"\b\d{3}-\d{2}-\d{4}\b"),
    ("phone", r"\b010[- ]?\d{3,4}[- ]?\d{4}\b"),
    ("account", r"\b\d{3}-\d{2,6}-\d{6}\b"),
    ("name", r"(?:이름은|성함은)\s*[가-힣]{2,3}"),
]


def mini_mask(text):
    counts = {}
    for kind, pat in MINI:
        text, n = re.subn(pat, f"[MASK:{kind}]", text)
        if n:
            counts[kind] = counts.get(kind, 0) + n
    return text, counts


CASES = [
    "제 이름은 홍길동이고 전화 010-0000-1234",
    "메일 nobody@example.com, 계좌 110-123-456789",
    "주민번호 990101-1234567, SSN 123-45-6789",
    "1962년생, 예금 1,200,000,000원, 연금 월 70만 원",
    "저는 홍길동이라고 합니다. 예금 1억 원",
    "공일공에 천이백삼십사 번으로 연락 주세요",
]
same = 0
for i, s in enumerate(CASES, 1):
    a, b = mini_mask(s), pii_mask.mask(s)
    same += a == b
    print(f"[{i}] {b[0]}")
    print(f"    건수 {b[1] or '없음'} · 다시 쓴 것과 {'같음' if a == b else '다름'}")
print(f"대조: {same}/{len(CASES)} 같음")
kinds = {r["kind"] for r in pii_mask.rules()["rules"]}
print(f"사이트 규칙 {len(pii_mask.rules()['rules'])}개, 종류 {len(kinds)}가지")
