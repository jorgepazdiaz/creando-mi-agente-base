from pathlib import Path
from llm import chat
from skills import leer_skill

meta, instrucciones = leer_skill("analizar-hu")
print("usando skill:", meta["name"])

hu_path = Path("hu/hu002.md")
hu = hu_path.read_text(encoding="utf-8")
r = chat([
    {"role": "system", "content": instrucciones},
    {"role": "user", "content": f"Analiza esta HU:\n\n{hu}"},
])
print(r)

# Guarda el resultado en hu/hu-n-result.md (n = número de la HU)
n = "".join(c for c in hu_path.stem if c.isdigit())
out_path = hu_path.with_name(f"hu-{n}-result.md")
out_path.write_text(r, encoding="utf-8")
print(f"\nResultado guardado en: {out_path}")
