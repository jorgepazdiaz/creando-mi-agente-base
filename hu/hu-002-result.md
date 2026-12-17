# Análisis QA · HU-002 · Consulta de stock de un producto

## Resumen
HU de consulta (lectura) con 7 criterios de aceptación. A continuación detallo por cada REQ: regla, si tiene rango, datos de prueba ficticios, técnicas aplicables y las preguntas abiertas por datos faltantes.

---

## Análisis por requisito

### REQ-1 · Búsqueda del producto
- **Regla:** Se puede buscar por **código**, **código de barras** o **nombre** (admite coincidencia parcial del nombre).
- **¿Rango?** No numérico. Sí hay *clases/particiones* por criterio de búsqueda (3 vías) y por tipo de coincidencia (exacta vs. parcial).
- **Datos de prueba ficticios:**
  - Código exacto: `PRD-1001`
  - Código de barras: `7750182000113` (13 dígitos, EAN-13)
  - Nombre completo: `Taladro percutor Bosch 650W`
  - Nombre parcial: `Taladro`, `percu`, `bosch`
- **Técnicas:** Partición de equivalencia (por tipo de búsqueda), Pruebas negativas (término vacío, caracteres especiales), Tabla de decisión (criterio × coincidencia).
- **Preguntas abiertas:**
  - ¿La búsqueda por nombre es *case-insensitive* y/o ignora acentos (`Taladró` vs `Taladro`)?
  - ¿Cuántos caracteres mínimos se exigen para buscar por parte del nombre?
  - Si la búsqueda parcial devuelve varios resultados, ¿se muestra una lista o se exige seleccionar uno antes de ver el stock?
  - ¿El código de barras tiene un formato/longitud fijo (EAN-13, UPC)?

### REQ-2 · Resultado de la consulta
- **Regla:** El sistema muestra **código, descripción, unidad de medida, stock disponible** y **stock reservado si existe**.
- **¿Rango?** No. Es una regla de completitud de campos; el stock reservado es condicional ("si existe").
- **Datos de prueba ficticios:**
  - `PRD-1001` | `Taladro percutor Bosch 650W` | UM: `UND` | Disponible: `25` | Reservado: `4`
  - `PRD-1002` | `Cinta métrica 5m` | UM: `UND` | Disponible: `12` | Reservado: *(sin reserva)*
- **Técnicas:** Tabla de decisión (presencia/ausencia de reservado), Pruebas de interfaz/validación de campos.
- **Preguntas abiertas:**
  - Cuando NO hay stock reservado, ¿el campo se **oculta** o se muestra en **0**?
  - ¿"Stock disponible" ya es *(físico − reservado)* o se muestran por separado el físico, el reservado y el disponible?
  - ¿Qué unidades de medida existen (UND, KG, MT, CAJA…)?

### REQ-3 · Stock por almacén
- **Regla:** Si hay **más de un almacén/sede**, se muestra el stock de **cada uno** y el **total**.
- **¿Rango?** Sí, implícito: condición sobre número de almacenes → **1 almacén** (no desglosa) vs **≥ 2 almacenes** (desglosa + total). Valores límite: 1 y 2.
- **Datos de prueba ficticios:**
  - Almacén Central: `15` · Sede Norte: `7` · Sede Sur: `3` → **Total: 25**
  - Producto con 1 solo almacén: `Central: 25` (verificar que no muestre desglose innecesario)
- **Técnicas:** Valores límite (0, 1, 2 almacenes), Partición de equivalencia, Prueba de suma/cálculo del total.
- **Preguntas abiertas:**
  - ¿El total suma solo el stock disponible o también el reservado?
  - ¿Se muestran los almacenes con stock 0, o se ocultan?
  - ¿El usuario filtra por almacén o siempre ve todos?
  - ¿Hay límite de almacenes/sedes a mostrar?

### REQ-4 · Producto sin stock
- **Regla:** Si el stock es **0**, aparece el mensaje **«Sin stock disponible»** bien visible.
- **¿Rango?** Sí, punto crítico en el límite: `stock = 0`. Valores a probar: `-1` (inválido/no debería existir), `0` (mensaje), `1` (sin mensaje).
- **Datos de prueba ficticios:**
  - `PRD-2001` | `Guantes de nitrilo talla M` | Disponible: `0` → muestra «Sin stock disponible»
  - `PRD-2002` | Disponible: `1` → NO muestra el mensaje
- **Técnicas:** Valores límite (0 / 1), Pruebas negativas.
- **Preguntas abiertas:**
  - En multi-almacén, ¿el mensaje aparece cuando el **total** es 0, o también por almacén individual con 0?
  - Si disponible = 0 pero reservado > 0, ¿sigue mostrando «Sin stock disponible»?

### REQ-5 · Producto inexistente
- **Regla:** Si el producto **no existe**, aparece el mensaje **«Producto no encontrado»**.
- **¿Rango?** No. Es un caso negativo binario (existe / no existe).
- **Datos de prueba ficticios:**
  - Código inexistente: `PRD-9999`
  - Código de barras inexistente: `0000000000000`
  - Nombre sin coincidencias: `xyzqwerty`
- **Técnicas:** Pruebas negativas, Partición de equivalencia (clase inválida), Adivinación de errores.
- **Preguntas abiertas:**
  - ¿Se distingue entre "producto inexistente" y "producto existe pero sin coincidencia en el criterio elegido"?
  - ¿Un producto **inactivo/dado de baja** se trata como "no encontrado" o se muestra con una marca?

### REQ-6 · Stock actualizado
- **Regla:** La consulta muestra el **stock real al momento**, reflejando ventas, compras y ajustes registrados.
- **¿Rango?** No numérico. Hay clases de evento que afectan el stock (venta ↓, compra ↑, ajuste ±).
- **Datos de prueba ficticios:**
  - Stock inicial `25` → registrar venta de `5` → consultar = `20`
  - Luego compra de `10` → consultar = `30`
  - Luego ajuste de `-2` → consultar = `28`
- **Técnicas:** Pruebas de integración/flujo (end-to-end), Transición de estados (del stock), Pruebas de concurrencia.
- **Preguntas abiertas:**
  - ¿"Al momento" significa tiempo real, o se acepta un retardo (caché / sincronización)? ¿Cuánto?
  - ¿Qué ocurre ante operaciones **concurrentes** (dos ventas simultáneas del mismo producto)?
  - ¿Una venta en estado "pendiente/no confirmada" descuenta stock o solo lo reserva?

### REQ-7 · Tiempo de respuesta
- **Regla:** La consulta responde en **menos de 3 segundos**.
- **¿Rango?** **Sí, numérico.** Umbral: `< 3 s`. Valores límite: `2,9 s` (pasa), `3,0 s` (frontera a confirmar), `3,1 s` (falla).
- **Datos de prueba ficticios:**
  - Catálogo de `50.000` productos, `1`, `10` y `50` usuarios concurrentes.
  - Producto con stock distribuido en `10` almacenes.
- **Técnicas:** Pruebas de rendimiento/carga, Valores límite (en el tiempo), Pruebas de estrés.
- **Preguntas abiertas:**
  - ¿El límite de 3 s es "igual o menor" o "estrictamente menor"? (¿3,000 s pasa o falla?)
  - ¿Bajo qué condiciones se mide (nº de usuarios concurrentes, volumen de datos, red)?
  - ¿Se mide en servidor (backend) o extremo a extremo incluyendo render en el cliente?

---

## Preguntas transversales (datos faltantes, no supuestos)
1. **Permisos/roles:** ¿Vendedor y encargado de almacén ven exactamente lo mismo, o el encargado ve datos adicionales (costo, ubicación, lote)?
2. **Autenticación:** ¿La consulta exige usuario logueado? ¿Qué pasa si la sesión expira durante la consulta?
3. **Fallo del sistema:** No hay criterio para "error de conexión / servicio caído". ¿Qué mensaje se muestra?
4. **Múltiples resultados en REQ-1:** ¿Hay paginación o límite de resultados listados?
5. **Internacionalización:** ¿Los mensajes están definidos solo en español? ¿Formato de miles/decimales del stock (ej. `1,250` vs `1.250`)?
6. **Unidades fraccionadas:** ¿El stock admite decimales (p. ej. `12,5 KG`) o solo enteros?

---

## Tabla resumen (REQ → regla, rango, técnica)

| REQ | ¿Tiene rango? | Técnica(s) principal(es) |
|------|----------------|--------------------------|
| REQ-1 | No (clases por criterio) | Partición de equivalencia, Pruebas negativas, Tabla de decisión |
| REQ-2 | No (campo condicional) | Tabla de decisión, Validación de campos |
| REQ-3 | Sí (1 vs ≥2 almacenes) | Valores límite, Partición, Verificación de total |
| REQ-4 | Sí (stock = 0) | Valores límite (0/1), Pruebas negativas |
| REQ-5 | No (existe/no existe) | Pruebas negativas, Adivinación de errores |
| REQ-6 | No (clases de evento ±) | Integración E2E, Transición de estados, Concurrencia |
| REQ-7 | **Sí (< 3 s)** | Rendimiento/carga, Valores límite, Estrés |

---

¿Quieres que convierta esto en **casos de prueba formales** (ID, precondición, pasos, datos, resultado esperado) listos para una matriz de pruebas? También puedo generarlo como documento. Si me respondes las preguntas abiertas, afino los casos sin asumir nada.