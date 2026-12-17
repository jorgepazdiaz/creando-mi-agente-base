import json
from decimal import Decimal
from pathlib import Path

ref = json.loads(Path("referencia/hu001.json").read_text(encoding="utf-8"))
casos = json.loads(Path("salida/hu001.json").read_text(encoding="utf-8"))["casos"]

req = {c["req"] for c in casos}
print("Casos:", len(casos))
print("Cobertura de REQ:", len(req & set(ref["req"])), "de", len(ref["req"]))
for r, esperados in ref["valores_limite"].items():
    usados = {Decimal(str(v)) for c in casos if c["req"] == r
              for v in c["datos"].values() if str(v).replace(".", "").isdigit()}
    faltan = [v for v in esperados if Decimal(v) not in usados]
    print(r, "valores límite que faltan:", faltan or "ninguno")
