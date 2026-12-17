import re
from pathlib import Path

CARPETA = Path("skills")


def leer_skill(nombre):
    texto = (CARPETA / nombre / "SKILL.md").read_text(encoding="utf-8")
    _, cabecera, cuerpo = texto.split("---", 2)
    meta = {}
    for linea in cabecera.strip().splitlines():
        clave, valor = linea.split(":", 1)
        meta[clave.strip()] = valor.strip()
    return meta, cuerpo.strip()


# ----- nivel 5 -----
def catalogo():
    lineas = []
    for carpeta in sorted(CARPETA.iterdir()):
        if (carpeta / "SKILL.md").exists():
            meta, _ = leer_skill(carpeta.name)
            lineas.append(f"- {meta['name']}: {meta['description']}")
    return "\n".join(lineas)


def cargar_skill(nombre):
    if not re.fullmatch(r"[a-z0-9-]+", nombre):          # guardrail
        raise ValueError(f"nombre de skill no permitido: {nombre}")
    return leer_skill(nombre)[1]
