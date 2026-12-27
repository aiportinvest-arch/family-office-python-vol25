"""17장 (b): 장부의 칸과 요청 검사가 무엇을 받는지 실제 코드에 묻는다."""
import os
import sys
from dataclasses import fields
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path[:0] = [str(Path(root) / "engine"), str(Path(root) / "coord")]

from aifi_core.ledger import Item, Member
from aifi_coordinator_service import validate

WORDS = ("name", "ssn", "phone", "address", "email", "account_no")
for cls in (Member, Item):
    names = [f.name for f in fields(cls)]
    hit = [w for w in WORDS if any(w == n or n.startswith(w + "_") for n in names)]
    free = [f.name for f in fields(cls) if str(f.type) == "str" and f.default == ""]
    print(f"{cls.__name__}: 칸 {len(names)}개, 식별 칸 {hit or '없음'}, 자유 글 칸 {free or '없음'}")
print("Member 칸:", ", ".join(f.name for f in fields(Member)))


def ask(label, check, body):
    try:
        check(body)
        print(f"{label}: 통과")
    except validate.Invalid as e:
        print(f"{label}: 거절 ({e.code})")


ask("계산 요청 맨 위에 name", validate.calc_request, {"name": "가상"})
ask("장부 맨 위에 phone", validate.calc_request, {"ledger": {"phone": "000"}})
ask("구성원 안에 name", validate.calc_request, {"ledger": {"members": [{"member_id": "a", "name": "가상"}]}})
ask("서술 요청에 email", validate.extract_request, {"narrative": "예금 1억", "email": "a@b.co"})
ask("8001자 서술", validate.extract_request, {"narrative": "가" * 8001})
ask("첨부 kind=document", validate.chat_request, {"attachments": [{"kind": "document"}]})
