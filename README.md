# Construye tu agente QA — paso a paso

Guía de lo que **haremos desde el punto actual** del proyecto hasta tener el
agente completo que lee una HU, calcula valores límite, diseña casos, los
guarda y se evalúa.

> Adaptaciones de este proyecto respecto de la guía oficial del taller:
> - El modelo es **`claude-opus-4-8`** (en `llm.py`), no `haiku`.
> - La HU vive en **`hu/hu001.md`** (minúsculas), así que el `hu_id` del agente
>   es **`hu001`** en vez de `HU-001`. Todas las rutas y guardrails ya están
>   adaptados a ese nombre.

---

## 🚀 Ejecutar una HU desde cero

Secuencia completa, desde clonar el repo hasta evaluar los casos generados.
El proyecto **no usa dependencias de pip** (solo la librería estándar de
Python y el CLI de Claude), así que no hace falta `pip install`.

```bash
# 1. Clonar el repositorio y entrar
git clone https://github.com/jorgepazdiaz/creando-mi-agente-base.git
cd creando-mi-agente-base

# 2. Crear y activar el entorno virtual
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Requisito: tener el CLI de Claude instalado y autenticado
claude --version                   # debe responder (si no, instala Claude Code)
#   El modelo por defecto es claude-opus-4-8 (se cambia en llm.py)

# 4. Ejecutar la secuencia completa para la HU hu001
python3 analista.py                # análisis de la HU (+ hu/hu-001-result.md)
python3 reglas.py                  # reglas como JSON validado
python3 probar_herramientas.py     # el modelo pide una tool
python3 agente.py                  # el agente completo → salida/hu001.json
python3 evaluar.py                 # evaluación contra la referencia
```

> **¿Otra HU?** Crea `hu/huXXX.md`, cambia el `hu_id` del pedido en
> `agente.py` (última línea) y vuelve a correr `python3 agente.py`.
> Para evaluarla necesitas también su `referencia/huXXX.json`.

---

## Punto de partida (lo que ya teníamos)

| Archivo | Qué hace |
|---|---|
| `llm.py` | La puerta al modelo: `chat()` ejecuta `claude -p` desde Python. |
| `hola.py` | Prueba mínima de `chat()`. |
| `hu/hu001.md` | La historia de usuario (el contexto). |
| `analista.py` | Usa un `SYSTEM` inline para analizar la HU **y guarda el resultado** en `hu/hu-001-result.md` (esto fue lo último que se agregó). |

A partir de aquí construimos el agente completo en 4 pasos.

---

## Paso 1 · Salida estructurada (nivel 3)

**Objetivo:** que el modelo devuelva un JSON y que **el código lo valide**, no el modelo.

Qué se agregó:
- `llm.py` → función **`extraer_json(texto)`**: toma desde la primera `{` hasta
  la última `}`; si no hay llaves, lanza `ValueError`.
- `skills/extraer-reglas/SKILL.md` → el *pedido* (qué JSON queremos) vive en una skill.
- `reglas.py` → **`validar(data)`** (prueba unitaria de la salida) y
  **`pedir_json()`** (llama a `chat`, valida y **reintenta hasta 3 veces**
  devolviéndole los errores al modelo).

```bash
python3 reglas.py
```
**Esperado:** REQ-1 y REQ-2 como `"rango"`; REQ-3 y REQ-4 como `"otra"`.
(REQ-1: rango 1–5000 paso 0.01 · REQ-2: rango 1–3 paso 1).

---

## Paso 2 · Herramientas (nivel 4)

**Objetivo:** el modelo **decide qué** hacer; el código **lo hace**.
Regla de oro: *lo que se puede calcular no lo hace el LLM.*

Qué se agregó en `herramientas.py`:
- **`valores_limite(minimo, maximo, paso)`** con `Decimal` (sin IA).
- **`leer_hu(hu_id)`** con **guardrail**: solo IDs tipo `hu001`
  (regex `[a-zA-Z]{2,}-?\d+`). El modelo nunca recibe acceso libre al disco
  (no puede pedir `../../.env`).
- **`TOOLS`**: la descripción de cada herramienta en formato JSON Schema.
- **`FUNCIONES`**: nombre → función real (la lista blanca).

```bash
python3 probar_herramientas.py
```
**Esperado (sin IA):** `0.99 · 1.00 · 1.01 · 4999.99 · 5000.00 · 5000.01`
y luego el modelo *pide*:
`{'herramienta': 'leer_hu', 'argumentos': {'hu_id': 'hu001'}}`.
Ojo: aquí el modelo solo **PIDE**; todavía nadie ejecuta (eso es el paso 3).

---

## Paso 3 · El agente (nivel 5)

**Objetivo:** un solo bucle **razonar → actuar → observar → repetir**, con
*skills* para el **cómo** y *tools* para el **qué**.

Qué se agregó:
- `skills.py` → **`catalogo()`** (una línea por skill, va en el SYSTEM) y
  **`cargar_skill(nombre)`** (el modelo la pide cuando la necesita;
  *progressive disclosure*).
- `herramientas.py` → **`guardar_casos(hu_id, casos)`**: guardrail que **solo
  guarda si cada caso está completo**; si falta un campo, devuelve los errores.
  Escribe en `salida/hu001.json`.
- `skills/disenar-casos-bva/SKILL.md` → el procedimiento del Agente BVA.
- `agente.py` → **`ejecutar()`** (frontera modelo↔mundo real, con lista blanca)
  y **`agente()`** (el bucle, tope `MAX_PASOS = 10`).

```bash
python3 agente.py
```
**Esperado (la secuencia, no el texto exacto):**
`cargar_skill → leer_hu → valores_limite ×2 → guardar_casos (a veces falla y
se corrige solo) → fin`. Deja `salida/hu001.json`.

---

## Paso 4 · Evaluación (nivel 6)

**Objetivo:** medir con datos si el agente lo hizo bien, contra una referencia
escrita por una persona QA.

Qué se agregó:
- `referencia/hu001.json` → los REQ y los valores límite esperados (lo escribe una persona, no la IA).
- `evaluar.py` → compara `salida/hu001.json` con la referencia: cuenta casos,
  cobertura de REQ y qué valores límite faltan.

```bash
python3 agente.py      # primero genera salida/hu001.json
python3 evaluar.py     # luego lo evalúa
```
**Esperado:**
```
Casos: 13
Cobertura de REQ: 4 de 4
REQ-1 valores límite que faltan: ninguno
REQ-2 valores límite que faltan: ninguno
```

---

## Mapa final de archivos

```
mi-agente-qa/
├─ llm.py                        # chat() + extraer_json()
├─ hola.py
├─ hu/hu001.md                   # el contexto
├─ skills/
│  ├─ analizar-hu/SKILL.md       # cómo analizar (nivel 2)
│  ├─ extraer-reglas/SKILL.md    # qué JSON de reglas (nivel 3)
│  └─ disenar-casos-bva/SKILL.md # procedimiento BVA (nivel 5)
├─ skills.py                     # leer_skill, catalogo, cargar_skill
├─ analista.py                   # usa el análisis y guarda el resultado
├─ reglas.py                     # validar() + pedir_json()
├─ herramientas.py               # valores_limite, leer_hu, guardar_casos
├─ probar_herramientas.py        # el modelo pide una tool
├─ agente.py                     # el bucle que orquesta
├─ referencia/hu001.json         # la referencia (la escribe QA)
├─ evaluar.py                    # ¿lo hizo bien?
└─ salida/hu001.json             # lo crea el agente
```

---

## Guardrails (lo que el agente NO puede hacer)

- **Máximo de pasos:** 10 vueltas como tope (sin bucles infinitos ni gasto sin control).
- **Lista blanca:** solo ejecuta funciones de `FUNCIONES`; `leer_hu` acepta
  IDs tipo `hu001` y `cargar_skill` solo nombres de skill válidos.
- **Validar antes de guardar:** `guardar_casos` no escribe nada si falta un campo.
- **Errores al modelo:** un error no rompe el agente; vuelve como texto para que corrija.

---

## Orden recomendado para correr todo

```bash
source .venv/bin/activate     # Windows: .venv\Scripts\activate

python3 analista.py           # análisis de la HU (+ guarda hu/hu-001-result.md)
python3 reglas.py             # reglas como JSON validado
python3 probar_herramientas.py# el modelo pide una tool
python3 agente.py             # el agente completo → salida/hu001.json
python3 evaluar.py            # evaluación contra la referencia
```

> **Nota de costo:** cada corrida llama al modelo (y `agente.py` hace varias
> llamadas por vuelta). Con `claude-opus-4-8` el consumo es mayor que con
> `haiku`. Para practicar barato puedes cambiar `MODEL` en `llm.py` a `"haiku"`.
