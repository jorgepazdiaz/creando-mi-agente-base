---
name: disenar-casos-bva
description: Diseña y guarda casos de valores límite (BVA) a partir de una HU.
---
Procedimiento:
1. Lee la HU con leer_hu.
2. Por cada criterio con rango llama a valores_limite. No calcules tú.
3. Diseña un caso por valor límite y uno por cada criterio sin rango.
4. Guarda con guardar_casos; si hay errores, corrígelos y guarda otra vez.
5. Termina con {"fin": "resumen y preguntas para el PO"}.
Formato de "casos" para guardar_casos:
{"casos": [{"id": "TC-001", "titulo": "...", "req": "REQ-1", "tecnica": "BVA",
  "dado": "...", "cuando": "...", "entonces": "...", "datos": {"monto": "0.99"}}]}
