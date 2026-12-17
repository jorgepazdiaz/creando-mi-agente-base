# Análisis QA · HU-001 · Transferencia a cuentas de terceros

## Resumen de la historia
Permite a un cliente de banca por internet transferir dinero a cuentas de **terceros del mismo banco**, en **soles (PEN)**, sin acudir a una agencia.

**Fuera de alcance confirmado:** transferencias interbancarias y en dólares.

---

## Análisis por requisito

### REQ-1 · Monto de la transferencia
- **Regla:** El monto debe estar entre **1.00 y 5000.00 PEN**, con **dos decimales**.
- **¿Tiene rango?** ✅ **Sí.** Rango cerrado `[1.00 , 5000.00]`.
- **Técnicas aplicables:**
  - Partición de equivalencia (válido / inválido).
  - Análisis de valores límite (BVA).
  - Pruebas de formato (decimales).

**Datos de prueba (ficticios):**

| Caso | Valor | Resultado esperado | Técnica |
|------|-------|--------------------|---------|
| Límite inferior válido | `1.00` | Aceptado | BVA |
| Justo bajo el mínimo | `0.99` | Rechazado | BVA |
| Valor cero | `0.00` | Rechazado | Partición inválida |
| Valor medio válido | `2500.50` | Aceptado | Partición válida |
| Límite superior válido | `5000.00` | Aceptado | BVA |
| Justo sobre el máximo | `5000.01` | Rechazado | BVA |
| Negativo | `-10.00` | Rechazado | Partición inválida |
| Más de 2 decimales | `100.123` | Rechazado / truncado* | Formato |
| Sin decimales | `100` | ¿Aceptado como `100.00`?* | Formato |
| No numérico | `abc` | Rechazado | Formato |

---

### REQ-2 · Límite diario de transferencias
- **Regla:** Máximo **3 transferencias a terceros por día**. La **4.ª** se rechaza con el mensaje exacto: **«Superaste el límite diario de transferencias»**. El contador se reinicia a las **00:00 (hora de Lima)**.
- **¿Tiene rango?** ✅ **Sí** (conteo): válido `1–3`, inválido `≥4` por día.
- **Técnicas aplicables:**
  - Análisis de valores límite (sobre el contador: 3 vs 4).
  - Partición de equivalencia.
  - Pruebas basadas en estado / temporales (reinicio a medianoche).

**Datos de prueba (ficticios):**

| Caso | Transferencias previas del día | Acción | Resultado esperado |
|------|-------------------------------|--------|--------------------|
| 1.ª del día | 0 | Nueva transferencia | Aceptada |
| 3.ª del día (límite) | 2 | Nueva transferencia | Aceptada |
| 4.ª del día | 3 | Nueva transferencia | Rechazada + mensaje exacto |
| Reinicio | 3 (ayer 23:59) | Transferencia a las 00:01 hora Lima | Aceptada (contador reiniciado) |
| Borde de medianoche | 3 (hoy 23:59) | Transferencia a las 00:00 | ¿Cuenta como nuevo día?* |

---

### REQ-3 · Formato de cuenta destino
- **Regla:** La cuenta destino tiene **13 dígitos numéricos**. Si el formato no es válido se muestra **«Número de cuenta inválido»**.
- **¿Tiene rango?** ⚠️ **Parcial.** No es un rango de valores, sino una **longitud fija (= 13)** y una restricción de tipo (solo dígitos). El "rango" aplica a la longitud: válido = 13, inválido ≠ 13.
- **Técnicas aplicables:**
  - Análisis de valores límite (longitud: 12 / 13 / 14).
  - Partición de equivalencia.
  - Pruebas de formato / sintaxis.

**Datos de prueba (ficticios):**

| Caso | Valor | Resultado esperado | Técnica |
|------|-------|--------------------|---------|
| Longitud válida | `1234567890123` (13 díg.) | Aceptado | Partición válida |
| 12 dígitos | `123456789012` | Rechazado + mensaje | BVA longitud |
| 14 dígitos | `12345678901234` | Rechazado + mensaje | BVA longitud |
| Con letras | `12345ABC90123` | Rechazado + mensaje | Formato |
| Con símbolos/espacios | `1234-5678-9012` | Rechazado + mensaje | Formato |
| Vacío | `` (vacío) | Rechazado + mensaje | Formato |

---

### REQ-4 · Resumen previo a la confirmación
- **Regla:** Antes de confirmar, el cliente ve un resumen con: **cuenta destino**, **monto** y **comisión** (`0.00 PEN` para el mismo banco).
- **¿Tiene rango?** ❌ **No.** Es una regla de visualización / contenido. La comisión es un valor fijo (`0.00`) para el mismo banco.
- **Técnicas aplicables:**
  - Pruebas de interfaz / verificación de contenido.
  - Pruebas de transición de estados (paso resumen → confirmación).
  - Prueba de consistencia de datos (lo mostrado = lo ingresado).

**Datos de prueba (ficticios):**

| Caso | Entrada | Resultado esperado en el resumen |
|------|---------|----------------------------------|
| Resumen correcto | Cuenta `1234567890123`, monto `350.00` | Muestra cuenta `1234567890123`, monto `350.00 PEN`, comisión `0.00 PEN` |
| Consistencia de monto | monto `5000.00` | Resumen muestra `5000.00`, no redondeado |
| Comisión mismo banco | cualquier transferencia válida | Comisión siempre `0.00 PEN` |

---

## Tabla resumen (regla / rango / técnicas)

| REQ | Regla principal | ¿Rango? | Técnicas principales |
|-----|-----------------|---------|----------------------|
| REQ-1 | Monto `1.00–5000.00` PEN, 2 decimales | Sí (valores) | Partición, BVA, formato |
| REQ-2 | Máx. 3 transferencias/día; 4.ª rechazada | Sí (conteo) | BVA, partición, estado/tiempo |
| REQ-3 | Cuenta = 13 dígitos numéricos | Parcial (longitud) | BVA longitud, partición, formato |
| REQ-4 | Resumen con destino, monto, comisión 0.00 | No | Interfaz, transición de estado |

---

## Preguntas abiertas (datos faltantes — no asumidos)

Marcadas con `*` arriba. Requieren aclaración antes de cerrar los casos:

1. **REQ-1:** Si el usuario ingresa más de 2 decimales (`100.123`), ¿se **rechaza** o se **trunca/redondea**? No está definido.
2. **REQ-1:** Si ingresa un entero sin decimales (`100`), ¿se **normaliza** a `100.00` o se rechaza?
3. **REQ-1:** ¿Cuál es el **mensaje de error** cuando el monto está fuera de rango o mal formado? Solo están definidos los mensajes de REQ-2 y REQ-3.
4. **REQ-2:** ¿La transferencia **rechazada** (4.ª) o las **fallidas** cuentan para el límite diario, o solo las exitosas?
5. **REQ-2:** En el borde exacto de las `00:00` hora de Lima, ¿la transferencia cuenta para el día anterior o el nuevo?
6. **REQ-2:** El límite, ¿es por **cliente**, por **cuenta origen** o por **dispositivo**?
7. **REQ-3:** ¿Debe validarse que la cuenta destino **exista** y sea del **mismo banco**, o solo el formato de 13 dígitos? (La HU describe solo el formato.)
8. **REQ-3 / general:** ¿Se valida que la cuenta destino sea **distinta** de la cuenta origen (no auto-transferencia)?
9. **REQ-4:** ¿Qué ocurre si hay **saldo insuficiente**? No está contemplado en la HU.
10. **General:** ¿Se requiere algún paso de **autenticación/confirmación** (OTP, token) antes de ejecutar? No se menciona.

¿Quieres que convierta estos casos en un set de casos de prueba formal (Gherkin / formato tabular para gestor de pruebas) o que priorice por riesgo?