import json
import shutil
import subprocess

MODEL = "claude-opus-4-8"                                        # modelo de Claude a usar
def chat(messages):
    # 1. Separa las instrucciones (system) de la conversación
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    texto = "\n\n".join(f"{m['role'].upper()}:\n{m['content']}"
                        for m in messages if m["role"] != "system")
    # 2. Arma el mismo comando que probaste en la terminal
    comando = [shutil.which("claude") or "claude", "-p", "--output-format", "json",
               "--model", MODEL, "--tools", "", "--no-session-persistence",
               "--system-prompt", system or "Eres un asistente útil."]
    # 3. Lo ejecuta y lee el JSON que devuelve Claude Code
    r = subprocess.run(comando, input=texto, capture_output=True,
                       text=True, encoding="utf-8")
    data = json.loads(r.stdout)
    if data.get("is_error"):
        raise RuntimeError(data["result"])
    # 4. Muestra los tokens y devuelve solo el texto de la respuesta
    u = data.get("usage", {})
    print(f"[tokens] {u.get('input_tokens')} → {u.get('output_tokens')}")
    return data["result"]


# ----- nivel 3 -----
def extraer_json(texto):
    # El modelo a veces escribe texto alrededor: tomamos de la primera { a la última }
    inicio, fin = texto.find("{"), texto.rfind("}")
    if inicio == -1 or fin == -1:
        raise ValueError("la respuesta no tiene un JSON")
    return json.loads(texto[inicio:fin + 1])


