"""Capítulo 17 (b): pregunta al código real qué campos tiene el libro de datos
y qué acepta la revisión de solicitudes."""
import os
import sys
from dataclasses import fields
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
    sys.exit(2)
sys.path[:0] = [str(Path(root) / "engine"), str(Path(root) / "coord")]

from aifi_core.ledger import Item, Member
from aifi_coordinator_service import validate

WORDS = ("name", "ssn", "phone", "address", "email", "account_no")
for cls in (Member, Item):
    names = [f.name for f in fields(cls)]
    hit = [w for w in WORDS if any(w == n or n.startswith(w + "_") for n in names)]
    free = [f.name for f in fields(cls) if str(f.type) == "str" and f.default == ""]
    print(f"{cls.__name__}: {len(names)} campos, de identidad {hit or 'ninguno'}, "
          f"texto libre {free or 'ninguno'}")
print("Campos de Member:", ", ".join(f.name for f in fields(Member)))


def ask(label, check, body):
    try:
        check(body)
        print(f"{label}: aceptado")
    except validate.Invalid as e:
        print(f"{label}: rechazado ({e.code})")


ask("name en la raíz de un cálculo", validate.calc_request, {"name": "muestra"})
ask("phone en la raíz del libro", validate.calc_request, {"ledger": {"phone": "000"}})
ask("name dentro de un miembro", validate.calc_request,
    {"ledger": {"members": [{"member_id": "a", "name": "muestra"}]}})
ask("email en una solicitud con texto", validate.extract_request,
    {"narrative": "depósitos 100 millones", "email": "a@b.co"})
ask("texto de 8001 caracteres", validate.extract_request,
    {"narrative": "a" * 8001})
ask("adjunto kind=document", validate.chat_request, {"attachments": [{"kind": "document"}]})
