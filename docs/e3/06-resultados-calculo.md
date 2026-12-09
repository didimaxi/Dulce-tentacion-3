# Etapa 6 — Cálculo de indicadores (generado)

> Archivo generado por `e3 indicadores` el 2026-12-09T00:27:31+00:00 sobre la versión `e3-linea-base-23-gb3db699-dirty`. **No editar a mano**: se sobrescribe. El análisis y las conclusiones van en `06-resultados.md`.

## Indicadores

| Indicador | Numerador | Denominador | Resultado | Cuidado de interpretación |
|---|---|---|---|---|
| Cobertura del diseño | 17 requisitos con criterios y pruebas | 17 requisitos en alcance | 100.0 % | Mide planificación, no logro funcional |
| Ejecución del plan | 0 pruebas distintas aprobadas o fallidas | 34 pruebas planificadas | 0.0 % | Bloqueadas: **0** · No ejecutadas: **34** (no se eliminan del plan) |
| Aprobación observada | 0 aprobadas | 0 ejecutadas | no calculable (aún no hay pruebas ejecutadas) | Fallidas: **0**. Ejecuciones individuales: 0 de 97 planificadas con resultado |
| Logro demostrado | 0 requisitos demostrados | 17 requisitos en alcance | 0.0 % | Parciales: **0** · No demostrados: **17** |

Los porcentajes describen esta validación, no la probabilidad de éxito en producción.

**Criterio de consolidación.** Consolidación de repeticiones (por prueba distinta): **fallida** si al menos una ejecución falló; **aprobada** si al menos una aprobó y ninguna falló; **bloqueada** si ninguna aprobó ni falló y al menos una quedó bloqueada; **no ejecutada** en otro caso. Una prueba aprobada es **completa** solo si aprobaron todas sus ejecuciones planificadas (cada viewport y cada repetición) y cada una cita evidencias.

**Criterio de logro.** Un requisito cuenta como **demostrado** solo si todas las pruebas de todos sus criterios están aprobadas y completas. Si hay alguna fallida es **no demostrado**; en cualquier otro caso (aprobadas incompletas, bloqueadas o sin ejecutar) es **parcial** y no suma al indicador, como exige la pauta.

## Pruebas distintas

| Prueba | Ejecuciones planificadas | Aprobadas | Fallidas | Bloqueadas | No ejecutadas | Consolidado | Completa |
|---|---|---|---|---|---|---|---|
| P01 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P02 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P03 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P04 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P05 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P06 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P07 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P08 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P09 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P10 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P11 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P12 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P13 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P14 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P15 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P16 | 2 | 0 | 0 | 0 | 2 | no ejecutada | no |
| P17 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P18 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P19 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P20 | 2 | 0 | 0 | 0 | 2 | no ejecutada | no |
| P21 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P22 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P23 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P24 | 4 | 0 | 0 | 0 | 4 | no ejecutada | no |
| P25 | 2 | 0 | 0 | 0 | 2 | no ejecutada | no |
| P26 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P27 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P28 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P29 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P30 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P31 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P32 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P33 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |
| P34 | 1 | 0 | 0 | 0 | 1 | no ejecutada | no |

## Requisitos

| Requisito | Descripción | Criterios | Pruebas | Estado | Motivo |
|---|---|---|---|---|---|
| RF01 | Armar un pedido con productos disponibles | CA01, CA04, CA09, CA10, CA14, CA15 | P01, P08, P09, P10, P11, P14, P34 | no demostrado | sin pruebas aprobadas todavía (P01: no ejecutada, P08: no ejecutada, P09: no ejecutada, P10: no ejecutada, P11: no ejecutada, P14: no ejecutada, P34: no ejecutada) |
| RF02 | Preparar la orden solo después de confirmar el pago | CA11, CA12, CA13, CA17, CA25, CA26 | P11, P12, P13, P16, P23, P25 | no demostrado | sin pruebas aprobadas todavía (P11: no ejecutada, P12: no ejecutada, P13: no ejecutada, P16: no ejecutada, P23: no ejecutada, P25: no ejecutada) |
| RF03 | Anular la compra indicando motivo | CA31 | P29 | no demostrado | sin pruebas aprobadas todavía (P29: no ejecutada) |
| RF04 | Venta de pedidos de clientes registrados en caja virtual | CA11, CA13 | P11, P13 | no demostrado | sin pruebas aprobadas todavía (P11: no ejecutada, P13: no ejecutada) |
| RF05 | Registro de clientes por web o por administrador, con validación real del correo | CA30, CA32 | P28, P30 | no demostrado | sin pruebas aprobadas todavía (P28: no ejecutada, P30: no ejecutada) |
| RF06 | Consultar y actualizar la disponibilidad de productos | CA01, CA02, CA33 | P01, P02, P31 | no demostrado | sin pruebas aprobadas todavía (P01: no ejecutada, P02: no ejecutada, P31: no ejecutada) |
| RF07 | Boleta digital por venta enviada al correo del cliente | CA11, CA18 | P11, P17 | no demostrado | sin pruebas aprobadas todavía (P11: no ejecutada, P17: no ejecutada) |
| RF08 | Reporte de ventas por período para el dueño | CA34 | P32 | no demostrado | sin pruebas aprobadas todavía (P32: no ejecutada) |
| RF09 | Mantenedores de productos, usuarios y clientes | CA33, CA35 | P31, P33 | no demostrado | sin pruebas aprobadas todavía (P31: no ejecutada, P33: no ejecutada) |
| RF10 | Autenticación y acceso según perfil | CA05, CA06, CA08 | P04, P05, P07 | no demostrado | sin pruebas aprobadas todavía (P04: no ejecutada, P05: no ejecutada, P07: no ejecutada) |
| RF11 | Órdenes de despacho para cocina en orden de llegada | CA24, CA25, CA26 | P23, P25 | no demostrado | sin pruebas aprobadas todavía (P23: no ejecutada, P25: no ejecutada) |
| RI01 | Las pantallas operan con los servicios reales a través del API Gateway, sin datos locales que sustituyan respuestas del backend | CA01, CA05, CA09, CA11, CA15 | P01, P04, P08, P11 | no demostrado | sin pruebas aprobadas todavía (P01: no ejecutada, P04: no ejecutada, P08: no ejecutada, P11: no ejecutada) |
| RI02 | Identidad y permisos se respetan de extremo a extremo: sin sesión, sesión expirada, rol sin permiso y recurso ajeno se rechazan sin modificar datos | CA07, CA19, CA23, CA27 | P06, P18, P21, P24 | no demostrado | sin pruebas aprobadas todavía (P06: no ejecutada, P18: no ejecutada, P21: no ejecutada, P24: no ejecutada) |
| RI03 | Ante una dependencia privada indisponible o demorada, la interfaz informa de forma comprensible, no deja estados inconsistentes y se recupera | CA03, CA16, CA21 | P03, P15, P19 | no demostrado | sin pruebas aprobadas todavía (P03: no ejecutada, P15: no ejecutada, P19: no ejecutada) |
| RI04 | GraphQL agrega al menos dos subsistemas en una pantalla real, respeta la autorización de campos y recursos, trata errores parciales y rechaza consultas que exceden el límite | CA18, CA19, CA20, CA21, CA22 | P17, P18, P19, P20, P22 | no demostrado | sin pruebas aprobadas todavía (P17: no ejecutada, P18: no ejecutada, P19: no ejecutada, P20: no ejecutada, P22: no ejecutada) |
| RI05 | Los componentes obtienen sus secretos del administrador de secretos sin exponer sus valores | CA28 | P26 | no demostrado | sin pruebas aprobadas todavía (P26: no ejecutada) |
| RI06 | Los recorridos críticos funcionan en escritorio y móvil contra el mismo backend | CA29 | P27 | no demostrado | sin pruebas aprobadas todavía (P27: no ejecutada) |

## Matriz de conclusiones (esqueleto)

Las columnas marcadas con ✎ las redacta el equipo en `06-resultados.md`; el resto sale de las ejecuciones. Evitar afirmaciones universales ("sin errores", "totalmente seguro", "listo para producción").

| Requisito | Afirmación ✎ | Criterios | Ejecuciones y evidencias | Resultado | Límite de validez ✎ | Riesgo pendiente ✎ | Próxima acción ✎ |
|---|---|---|---|---|---|---|---|
| RF01 | | CA01, CA04, CA09, CA10, CA14, CA15 | —; sin evidencias aún | no demostrado | | | |
| RF02 | | CA11, CA12, CA13, CA17, CA25, CA26 | —; sin evidencias aún | no demostrado | | | |
| RF03 | | CA31 | —; sin evidencias aún | no demostrado | | | |
| RF04 | | CA11, CA13 | —; sin evidencias aún | no demostrado | | | |
| RF05 | | CA30, CA32 | —; sin evidencias aún | no demostrado | | | |
| RF06 | | CA01, CA02, CA33 | —; sin evidencias aún | no demostrado | | | |
| RF07 | | CA11, CA18 | —; sin evidencias aún | no demostrado | | | |
| RF08 | | CA34 | —; sin evidencias aún | no demostrado | | | |
| RF09 | | CA33, CA35 | —; sin evidencias aún | no demostrado | | | |
| RF10 | | CA05, CA06, CA08 | —; sin evidencias aún | no demostrado | | | |
| RF11 | | CA24, CA25, CA26 | —; sin evidencias aún | no demostrado | | | |
| RI01 | | CA01, CA05, CA09, CA11, CA15 | —; sin evidencias aún | no demostrado | | | |
| RI02 | | CA07, CA19, CA23, CA27 | —; sin evidencias aún | no demostrado | | | |
| RI03 | | CA03, CA16, CA21 | —; sin evidencias aún | no demostrado | | | |
| RI04 | | CA18, CA19, CA20, CA21, CA22 | —; sin evidencias aún | no demostrado | | | |
| RI05 | | CA28 | —; sin evidencias aún | no demostrado | | | |
| RI06 | | CA29 | —; sin evidencias aún | no demostrado | | | |
