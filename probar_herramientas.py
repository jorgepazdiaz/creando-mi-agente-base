import json
from herramientas import TOOLS, valores_limite
from llm import chat, extraer_json

print(valores_limite(1, 5000, 0.01))          # sin IA
print(valores_limite(1, 3, 1))

SYSTEM = ("Tienes estas herramientas: " + json.dumps(TOOLS, ensure_ascii=False)
          + '\nResponde SOLO con un JSON: '
          + '{"herramienta": "...", "argumentos": {...}}')
texto = chat([{"role": "system", "content": SYSTEM},
              {"role": "user", "content": "Lee la HU hu001."}])
print("el modelo pide:", extraer_json(texto))
