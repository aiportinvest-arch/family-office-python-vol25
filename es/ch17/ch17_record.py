"""Capítulo 17 (b): escribe lo que se conserva en una carpeta temporal y lo lee.
El texto y el resultado de la extracción son inventados."""
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "coord"))
from aifi_coordinator import observation_log as obs
from aifi_coordinator_service.usage_store import UsageStore

TEXT = "Teléfono 010-0000-1234, depósitos KRW 100 millones"
EXT = {"members": [{"id": "a", "birth_year": {"value": 1962}}],
       "items": [{"item_id": "i1", "cat": "cash", "fields": {"amount": {"value": 100000000}}}]}
with tempfile.TemporaryDirectory() as td:
    for consent in (False, True):
        d = Path(td) / str(consent)
        obs.log_extraction(EXT, narrative=TEXT, lang="es", session="s1",
                           consent_store=consent, env={"AIFI_OBS_DIR": str(d)})
        kinds = sorted(p.name.split("_")[0] for p in d.glob("*.jsonl"))
        print(f"consentimiento {consent}: tipos de archivo {kinds}")
        rec = json.loads(next(d.glob("obs_*.jsonl")).read_text(encoding="utf-8"))
        print("  campos registrados:", ", ".join(sorted(rec)))
        print("  fields:", rec["fields"])
        if consent:
            narr = json.loads(next(d.glob("narr_*.jsonl")).read_text(encoding="utf-8"))
            print("  texto guardado:", narr["text_masked"])
        blob = "".join(p.read_text(encoding="utf-8") for p in d.glob("*.jsonl"))
        print("  ¿está el monto 100000000 en algún archivo?", "100000000" in blob)
    u = UsageStore(Path(td) / "u")
    u.add(1)
    u.add(1)
    print("archivo de uso:", sorted(u.get()), "valor:", u.get()["household_runs"])

# Un hash no es anónimo: sin sal se pueden probar candidatos hasta acertar
target = rec["narr_sha"]
tried = 0
for n in range(10000):
    guess = f"Teléfono 010-0000-{n:04d}, depósitos KRW 100 millones"
    tried += 1
    if hashlib.sha256(guess.encode("utf-8")).hexdigest()[:16] == target:
        print(f"hash de {len(target)} dígitos recuperado en el intento {tried}:\n"
              f"  '{guess}'")
        break
