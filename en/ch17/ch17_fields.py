"""Chapter 17 (b): ask the real code which ledger fields exist and what the
request check accepts."""

import os
import sys
from dataclasses import fields
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.path[:0] = [str(Path(root) / "engine"), str(Path(root) / "coord")]

from aifi_core.ledger import Item, Member
from aifi_coordinator_service import validate

WORDS = ("name", "ssn", "phone", "address", "email", "account_no")
for cls in (Member, Item):
    names = [f.name for f in fields(cls)]
    hit = [w for w in WORDS if any(w == n or n.startswith(w + "_") for n in names)]
    free = [f.name for f in fields(cls) if str(f.type) == "str" and f.default == ""]
    print(
        f"{cls.__name__}: {len(names)} fields, identifying {hit or 'none'}, "
        f"free text {free or 'none'}"
    )
print("Member fields:", ", ".join(f.name for f in fields(Member)))


def ask(label, check, body):
    try:
        check(body)
        print(f"{label}: accepted")
    except validate.Invalid as e:
        print(f"{label}: rejected ({e.code})")


ask("name at the top of a calc request", validate.calc_request, {"name": "sample"})
ask(
    "phone at the top of the ledger",
    validate.calc_request,
    {"ledger": {"phone": "000"}},
)
ask(
    "name inside a member",
    validate.calc_request,
    {"ledger": {"members": [{"member_id": "a", "name": "sample"}]}},
)
ask(
    "email in a narrative request",
    validate.extract_request,
    {"narrative": "deposits 100 million", "email": "a@b.co"},
)
ask("8001-character narrative", validate.extract_request, {"narrative": "a" * 8001})
ask(
    "attachment kind=document",
    validate.chat_request,
    {"attachments": [{"kind": "document"}]},
)
