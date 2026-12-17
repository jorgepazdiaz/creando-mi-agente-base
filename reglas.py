import json
from pathlib import Path
from llm import chat, extraer_json
from skills import leer_skill

SYSTEM = leer_skill("extraer-reglas")[1]      # el pedido vive en la skill


def validar(data):
    errores = []
    if not data.get("reglas"):
        errores.append("falta la lista 'reglas'")
    for r in data.get("reglas", []):
        if r.get("tipo") not in ("rango", "otra"):
            errores.append(f"{r.get('req')}: tipo debe ser 'rango' u 'otra'")
        rango = (r.get("minimo"), r.get("maximo"), r.get("paso"))
        if r.get("tipo") == "rango" and None in rango:
            errores.append(f"{r.get('req')}: falta minimo, maximo o paso")
    return errores


def pedir_json(messages, intentos=3):
    for n in range(intentos):
        texto = chat(messages)
        try:
            data = extraer_json(texto)
            errores = validar(data)
        except ValueError:
            errores = ["no es un JSON válido"]
        if not errores:
            return data
        messages = messages + [
            {"role": "assistant", "content": texto},
            {"role": "user", "content": f"Corrige: {errores}"}]
    raise RuntimeError("JSON inválido")


hu = Path("hu/hu001.md").read_text(encoding="utf-8")
data = pedir_json([{"role": "system", "content": SYSTEM},
                   {"role": "user", "content": hu}])
print(json.dumps(data, indent=2, ensure_ascii=False))
