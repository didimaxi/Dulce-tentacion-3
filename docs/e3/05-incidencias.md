# Etapa 4 y 5 — Registro de incidencias

Una incidencia (INC) nace de una prueba **fallida** en una ejecución formal, o de un comportamiento inesperado observado durante una RUN aunque la prueba apruebe. Se registra con lo observado, no con la causa supuesta; la causa se completa al analizarla (Etapa 5). La corrección se revalida con la misma ficha de prueba, en una RUN nueva y con una etiqueta de versión nueva.

Severidad: **Alta** (cobra mal, expone datos de otro usuario o pierde un pago/pedido), **Media** (incumple un criterio sin esos efectos), **Baja** (cosmética o de registro).

## Resumen

| INC | Fecha (zona) | RUN | Prueba | Criterio | Lo observado (con rid) | Severidad | Estado | Corrección (commit/etiqueta) | Revalidación (RUN) |
|---|---|---|---|---|---|---|---|---|---|
| INC01 | 2026-12-08T23:39:04-03:00
 | RUN07 | P20 | CA22 | Consulta de introspección de profundidad 6 a G01 → HTTP 200 con `data` y sin `errors` (rid `8e78d822f2c4`; E139, E140); orders no registró llamadas | Media | Abierta | — | — |
| INC02 | 2026-12-08T23:31:04-03:00
 | RUN05 | P08, P09, P10, P11, P13 | CA09, CA10, CA11, CA13, CA15 | La suite esperó 10 s a que el checkout terminara de cargar todo (fotos y fuentes externas) y abortó con la pantalla ya cargada; P11 y P13 cayeron por depender de P08. Incidencia de la herramienta, no del sistema | Baja | Revalidada | `e3-ejecucion-1.1`: espera hasta que el documento esté listo, 30 s de margen | RUN22: 9/9 aprobadas |

Estados: abierta → en análisis → corregida → revalidada (o: no se corrige, con justificación).

## Ficha de incidencia (copiar por cada INC)

```markdown
### INCnn — título corto
- Detectada en: RUNnn, Pnn (CAnn) · fecha y hora con zona · ejecutor
- Lo observado: (copiado de la ficha del RUN, con X-Request-Id y DT-…)
- Lo esperado: (del protocolo, versión __)
- Evidencias: Ennn, Ennn
- Severidad y por qué:
- Análisis de causa: (archivo y línea; qué supuesto falló)
- Relación con la línea base: (Ann si estaba anticipado en el diagnóstico)
- Corrección: (qué se cambió, commit, etiqueta)
- Revalidación: RUNnn con la etiqueta __ → resultado
- Pruebas de regresión repetidas: (cuáles y resultado)
- Aprendizaje: (qué se haría distinto)
```

## Fichas

### INC01 — GraphQL acepta consultas que exceden el límite de profundidad
- Detectada en: RUN07, P20 (CA22) · 2026-12-08 · suite automatizada lanzada por el asistente desde el PC de Esteban Yanes
- Lo observado: HTTP 200, con `data` y sin `errors`, para `{__schema{types{fields{type{ofType{name}}}}}}` (profundidad 6); ninguna línea con ese rid en `orders.log`
- Lo esperado (protocolo 1.0): rechazo con `errors` y sin `data`; orders sin llamadas
- Evidencias: E139 (V-RED) y E140 (V-LOG) de RUN07; rid `8e78d822f2c4`
- Severidad: Media. No expone datos de pedidos (orders no recibió llamadas), pero el límite configurado no protege contra consultas costosas de introspección
- Análisis de causa: `QueryDepthLimiter(max_depth=4)` de Strawberry no cuenta los campos de introspección `__schema`/`__type`; además el esquema propio no supera 3 niveles. Anticipado en la línea base (A10)
- Corrección (Etapa 5, `e3-correccion-1`): `services/graphql/main.py` reemplaza `QueryDepthLimiter` por la regla propia `LimiteProfundidad`, con el mismo límite (4, primer nivel = 0) pero contando también los campos de introspección y los fragmentos. Las consultas de la aplicación (Mis pedidos) tienen profundidad 2 y siguen aceptadas. Pruebas unitarias en `backend/tests/test_correcciones.py` (5/5)
- Revalidación (2026-12-09, suite lanzada por el asistente desde el PC de Esteban Yanes, versión `e3-correccion-1`): en RUN25 la misma consulta recibe `errors` y `data` vacía (rid `6cf911f6c760`; E395 y E396) y orders no registra llamadas: **P20 aprobada**. Regresión del bloque D: 6/6 en RUN25 (escritorio) y 4/4 en RUN26 (móvil). El criterio CA22 no se cambió. La fila fallida de RUN07 sigue en la planilla, marcada como corregida y revalidada. En la ejecución 2 (RUN17) P20 se vuelve a probar a mano sobre la versión corregida

### INC02 — Espera de navegación de la suite demasiado corta (herramienta de prueba)
- Detectada en: RUN05, P08–P11 y P13 · 2026-12-08
- Lo observado: `Page.wait_for_url` venció a los 10 s; la captura de error muestra el checkout cargado y operable
- Severidad: Baja (no es un defecto del sistema; impidió ejecutar 5 pruebas)
- Causa: la suite esperaba el evento `load`, que depende de fotos y fuentes de internet; en el ensayo cargaron antes de 10 s, en la corrida formal no
- Corrección: `wait_until="domcontentloaded"` y 30 s de margen en todas las esperas de navegación (`e3-ejecucion-1.1`; código de la aplicación sin cambios)
- Revalidación: RUN22, repetición completa del bloque C en escritorio: 9/9 aprobadas. Las 5 ejecuciones bloqueadas de RUN05 siguen registradas y figuran como "Reemplazada por RUN22" en la planilla
- Aprendizaje: una espera debe atarse a lo que la prueba necesita (el formulario visible), no a recursos externos que no controla

## Antecedentes conocidos antes de ejecutar

No son incidencias todavía: lo serán solo si la ejecución formal las confirma.

- **A10 / CA22 (P20):** la pre-verificación del asistente (I04) observó que una consulta de introspección de profundidad 6 es aceptada. Se espera que P20 falle.
- **A27:** S33 arma HTML sin escapar datos del cliente (detectado por revisión de código en el I05; ninguna prueba del protocolo lo ejercita hoy). Si el equipo decide probarlo, se agrega una ficha en la versión del protocolo correspondiente.

## Correcciones preventivas de la Etapa 5

No nacen de una prueba fallida, sino de la revisión de código (A27) y de la revisión cruzada; por eso no son incidencias. Se corrigen en la misma etiqueta `e3-correccion-1` y se revalida que no rompan nada con la regresión de los bloques que tocan.

| ID | Hallazgo | Corrección | Verificación |
|---|---|---|---|
| C11 (A27) | S33 (orden de despacho) insertaba nombre, teléfono, dirección, comuna y productos en el HTML sin escapar: un nombre como `<img src=x onerror=…>` se ejecutaría en el iframe del panel (que ya usa `sandbox=""`, lo que limitaba el daño) | `services/orders/main.py`: `esc()` (`html.escape`) en cada dato y `int()` en cantidades | `test_c11_esc_neutraliza_comillas_y_etiquetas`; regresión del bloque E: 3/3 en RUN27 y 2/2 en RUN28 |
| C12 (A27) | S17 (boleta) insertaba los nombres de producto sin escapar; la misma boleta se envía por correo | `boleta_html` escapa los nombres y da formato a los montos con `clp()`, sin el reemplazo de comas sobre todo el HTML | `test_c12_boleta_escapa_nombres_de_producto`; regresión del bloque C: 9/9 en RUN23 y 8/8 en RUN24 |

Quedan sin corregir, como riesgo declarado en el informe: C07 (crear un pedido no es idempotente en el servidor) y C13 (un pedido pagado y luego anulado sigue en el reporte de ventas).
