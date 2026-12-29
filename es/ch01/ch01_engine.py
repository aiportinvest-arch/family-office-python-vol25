# Capítulo 1: llama al código de etiquetas del motor y compara
import collections
import inspect
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(root) / "engine"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import ch01_tag as mine
from aifi_core import api, evidence, rulemeta

sample = {"b": 2, "a": "é"}
print("canonical igual:", evidence.canonical(sample) == mine.canonical(sample), evidence.canonical(sample))
meta = rulemeta.RuleMeta("XX.DEMO.ANNUAL.v1", "XX", "anualizar (ficticia)")
reg = rulemeta.Registry()
params = {"months": 12, "timing": "pago a inicio de año"}
reg.register(meta, mine.annual_payment, params)
own = mine.ruleset_hash({meta.rule_id: (meta.__dict__, params, mine.annual_payment)})
print("una regla ficticia:", reg.ruleset_hash(), "/ código propio:", own)

R = rulemeta.REGISTRY
ids = R.ids()
print("versión del motor:", evidence.ENGINE_VERSION)
print("reglas registradas:", len(ids))
print("por jurisdicción:", dict(sorted(collections.Counter(R.meta(i).jurisdiction for i in ids).items())))
print("por estado:", dict(sorted(collections.Counter(R.meta(i).status for i in ids).items())))
print("hash del conjunto:", R.ruleset_hash())
res = api.explain.rule("US.SS.NOT_A_RULE")
print("ID de regla inexistente:", res.value.category()[0], "/ ¿valor desconocido?", res.is_unknown)
try:
    100 + res.value
except TypeError as e:
    # El motor escribe este mensaje en coreano; se imprime en español.
    print("100 + Unknown ->",
          "TypeError: UNKNOWN no puede usarse como número")
print("bool(Unknown) ->", bool(res.value))
