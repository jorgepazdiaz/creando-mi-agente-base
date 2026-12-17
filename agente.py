import json
from herramientas import FUNCIONES, TOOLS
from llm import chat, extraer_json
from skills import catalogo

MAX_PASOS = 10                                               # guardrail

SYSTEM = """Eres un agente QA que trabaja en un bucle con herramientas.
Antes de una tarea, carga la skill que corresponda con cargar_skill
y sigue su procedimiento.
Responde SIEMPRE con UN solo JSON, una herramienta por vez:
{"herramienta": "leer_hu", "argumentos": {"hu_id": "hu001"}}
Para terminar: {"fin": "resumen y preguntas para el PO"}
Skills disponibles:
""" + catalogo() + "\nHerramientas: " + json.dumps(TOOLS, ensure_ascii=False)


def ejecutar(nombre, argumentos):
    if nombre not in FUNCIONES:                             # guardrail: lista blanca
        return f"Error: herramienta no permitida: {nombre}"
    try:
        resultado = FUNCIONES[nombre](**argumentos)
    except Exception as error:                              # el error vuelve al modelo
        return f"Error: {error}"
    return json.dumps(resultado, ensure_ascii=False)


def agente(pedido):
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": pedido}]
    for paso in range(MAX_PASOS):                           # guardrail
        texto = chat(messages)
        messages.append({"role": "assistant", "content": texto})
        try:
            decision = extraer_json(texto)
        except ValueError:
            messages.append({"role": "user", "content": "Responde en JSON."})
            continue
        if "fin" in decision:                               # terminó
            return decision["fin"]
        nombre = decision.get("herramienta")
        resultado = ejecutar(nombre, decision.get("argumentos", {}))
        print(nombre, "→", resultado[:60])
        messages.append({"role": "user",
                         "content": f"Resultado de {nombre}: {resultado}"})
    return "Me detuve: máximo de pasos (guardrail)"


print(agente("Diseña y guarda los casos de prueba de la HU hu001."))
