import json
import re
from decimal import Decimal
from pathlib import Path

from skills import cargar_skill


def valores_limite(minimo, maximo, paso):
    p = Decimal(str(paso))
    mn = Decimal(str(minimo)).quantize(p)
    mx = Decimal(str(maximo)).quantize(p)
    valores = sorted({mn - p, mn, mn + p, mx - p, mx, mx + p})
    return [{"valor": str(v),
             "clase": "válido" if mn <= v <= mx else "inválido"}
            for v in valores]


TOOLS = [{"type": "function", "function": {
    "name": "valores_limite",
    "description": "Calcula los valores límite de un rango.",
    "parameters": {"type": "object", "properties": {
        "minimo": {"type": "number"}, "maximo": {"type": "number"},
        "paso": {"type": "number"}},
        "required": ["minimo", "maximo", "paso"]}}}]


def leer_hu(hu_id):
    if not re.fullmatch(r"[a-zA-Z]{2,}-?\d+", hu_id):        # guardrail
        raise ValueError(f"ID no permitido: {hu_id}")
    return Path(f"hu/{hu_id}.md").read_text(encoding="utf-8")


TOOLS.append({"type": "function", "function": {
    "name": "leer_hu",
    "description": "Lee una historia de usuario por su ID, por ejemplo hu001.",
    "parameters": {"type": "object",
                   "properties": {"hu_id": {"type": "string"}},
                   "required": ["hu_id"]}}})

FUNCIONES = {"leer_hu": leer_hu, "valores_limite": valores_limite}


# ----- nivel 5 -----
CAMPOS = ["id", "titulo", "req", "tecnica", "dado", "cuando", "entonces", "datos"]


def guardar_casos(hu_id, casos):
    leer_hu(hu_id)                                           # valida el ID
    data = json.loads(casos) if isinstance(casos, str) else casos
    errores = []
    for c in data.get("casos", []):
        faltan = [k for k in CAMPOS if not c.get(k)]
        if faltan:
            errores.append(f"{c.get('id', '?')}: faltan {faltan}")
    if not data.get("casos") or errores:                    # guardrail
        return {"guardado": False, "errores": errores or ["sin casos"]}
    Path("salida").mkdir(exist_ok=True)
    texto = json.dumps(data, indent=2, ensure_ascii=False)
    Path(f"salida/{hu_id}.json").write_text(texto, encoding="utf-8")
    return {"guardado": True, "casos": len(data["casos"])}


TOOLS.append({"type": "function", "function": {
    "name": "guardar_casos",
    "description": "Guarda los casos. Solo guarda si están completos.",
    "parameters": {"type": "object",
                   "properties": {"hu_id": {"type": "string"},
                                  "casos": {"type": "object"}},
                   "required": ["hu_id", "casos"]}}})
FUNCIONES["guardar_casos"] = guardar_casos

TOOLS.append({"type": "function", "function": {
    "name": "cargar_skill",
    "description": "Carga el procedimiento completo de una skill por su nombre.",
    "parameters": {"type": "object",
                   "properties": {"nombre": {"type": "string"}},
                   "required": ["nombre"]}}})
FUNCIONES["cargar_skill"] = cargar_skill
