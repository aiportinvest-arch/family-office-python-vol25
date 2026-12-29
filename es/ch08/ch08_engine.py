"""Cap. 8 (b) Compara trayectorias, huella y cadena del motor con (a)."""
import copy
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin las fuentes del sitio: lea la salida guardada en out/")
    sys.exit(2)
sys.dont_write_bytecode = True
engine = Path(root) / "engine"
sys.path[:0] = [str(engine), str(Path(__file__).parent)]
from aifi_core import api, evidence, seal  # noqa: E402
import ch08_export as mine  # noqa: E402

HH = {"members": [{"id": "m1", "birth_year": 1976, "citizenship": ["US"]}],
      "items": [{"id": "i1", "kind": "asset", "cat": "cash", "owner": "m1",
                 "amount": 100000, "currency": "USD", "period": "once", "liquid": True},
                {"id": "i2", "kind": "flow", "cat": "pension_income", "owner": "m1",
                 "amount": 2500, "currency": "USD", "period": "month",
                 "pension_kind": "us_ss_pia"}]}
ASS = {k: {"inflation": 0.025, "residence": "US", "tax_year": 2026, "filing": "single",
           "base_currency": "USD", "start_age": {"member": "m1", "age": 65}, "end_age": 95,
           "withdrawal_tax_rate": 0.15, "real_return": r, "claim_ages": {"i2": 67}}
       for k, r in mine.RATE.items()}

sc = api.cashflow.spending_range(HH, ASS, include_paths=True,
                                 test_spending_monthly=mine.TARGET).value["scenarios"]
for k in mine.RATE:
    t = sc[k]["test_spending"]["asset_balance_end_by_year"]
    s = sc[k]["asset_balance_end_by_year"]
    gap = max(abs(a - b) for a, b in zip(t + s, mine.TARGET_PATHS[k] + mine.S_PATHS[k]))
    print(f"{k:<4} fin con objetivo {t[-1]:>8,.0f} | fin sostenible {abs(s[-1]):.2f}"
          f" | dif. {'menos de 1 centavo' if gap < 0.01 else gap}")
print("Las huellas coinciden:", evidence.sha256(mine.ROWS) == mine.digest(mine.ROWS))

lines = mine.chain([{"memo": "primer guardado"}, {"memo": "segundo guardado"}])
print("Sin tocar:", seal.verify_chain(lines))
for label, key, value in (("Contenido editado", "payload", {"memo": "primer guardado!"}),
                          ("Hash anterior editado", "prev", "f" * 64)):
    bad = copy.deepcopy(lines)
    bad[0 if key == "payload" else 1][key] = value
    print(f"{label}:", [(i["seq"], i["code"]) for i in seal.verify_chain(bad)])
forged = mine.chain([{"memo": "primer guardado!"}, {"memo": "segundo guardado"}])
print("Falsificada y rehecha:", seal.verify_chain(forged))

callers = sorted({p.name for p in engine.joinpath("aifi_core").glob("*.py")
                  for line in p.read_text(encoding="utf-8").splitlines()
                  if ("seal_hash(" in line or "verify_chain(" in line)
                  and not line.lstrip().startswith("def ")})
print("Archivos core que llaman a hash/cadena:", callers)
