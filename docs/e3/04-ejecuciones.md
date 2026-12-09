# Etapa 4 — Registro de ejecuciones

Una fila por ejecución (RUN). Las RUN planificadas están en [plan-ejecuciones.csv](plan-ejecuciones.csv) y el paso a paso en [guion-ejecucion.md](guion-ejecucion.md). La ficha de cada RUN la crea `backend\e3.bat nuevo RUNnn` en `evidencias/RUNnn/ficha.md`, con los resultados esperados copiados del protocolo; `e3 cerrar RUNnn` agrega la fila de este resumen y completa [planilla-resultados.csv](planilla-resultados.csv). La plantilla de abajo queda como referencia. El resultado observado se escribe **antes** de clasificar la prueba.

## Resumen

| RUN | Fecha y hora (con zona) | Ejecutor | Versión o commit | Bloque | Viewport | Ejecución n.° | Pruebas | Aprobadas | Fallidas | Bloqueadas | No ejecutadas | Carpeta de logs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RUN01 | 2026-12-08T23:10:29-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | A | 1366x768 | 1 | P01, P02, P03, P34 | 4 | 0 | 0 | 0 | 20261208-231022, 20261208-231053, 20261208-231151 |
| RUN02 | 2026-12-08T23:12:08-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | A | 390x844 (emulado) | 1 | P01, P02, P03 | 3 | 0 | 0 | 0 | 20261208-231202, 20261208-231235, 20261208-231333 |
| RUN03 | 2026-12-08T23:13:48-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | B | 1366x768 | 1 | P04, P05, P06, P07 | 4 | 0 | 0 | 0 | 20261208-231342 |
| RUN04 | 2026-12-08T23:30:28-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | B | 390x844 (emulado) | 1 | P04, P05, P07 | 3 | 0 | 0 | 0 | 20261208-233022 |
| RUN05 | 2026-12-08T23:31:04-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | C | 1366x768 | 1 | P09, P10, P08, P14, P11, P13, P12, P15, P16 | 4 | 0 | 5 | 0 | 20261208-233058 |
| RUN06 | 2026-12-08T23:37:25-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | C | 390x844 (emulado) | 1 | P09, P10, P08, P14, P11, P13, P12, P15 | 8 | 0 | 0 | 0 | 20261208-233719 |
| RUN07 | 2026-12-08T23:39:04-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | D | 1366x768 | 1 | P17, P18, P19, P20, P21, P22 | 5 | 1 | 0 | 0 | 20261208-233857 |
| RUN08 | 2026-12-08T23:39:48-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | D | 390x844 (emulado) | 1 | P17, P18, P19, P21 | 4 | 0 | 0 | 0 | 20261208-233942 |
| RUN09 | 2026-12-08T23:41:03-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | E | 1366x768 | 1 | P23, P24, P25 | 3 | 0 | 0 | 0 | 20261208-234057 |
| RUN10 | 2026-12-08T23:41:49-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | E | 390x844 (emulado) | 1 | P23, P24 | 2 | 0 | 0 | 0 | 20261208-234143 |
| RUN21 | 2026-12-08T23:42:22-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1` | F | 1366x768 y 390x844 | 1 | P26, P27, P28, P29, P30, P31, P32, P33 | 7 | 0 | 1 | 0 | 20261208-234215, 20261208-234449 |
| RUN22 | 2026-12-08T23:54:10-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-1.1` | C | 1366x768 | 1 | P09, P10, P08, P14, P11, P13, P12, P15, P16 | 9 | 0 | 0 | 0 | 20261208-235404 |
| RUN23 | 2026-12-09T00:11:33-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-correccion-1` | C | 1366x768 | 1 | P09, P10, P08, P14, P11, P13, P12, P15, P16 | 9 | 0 | 0 | 0 | 20261209-001126 |
| RUN24 | 2026-12-09T00:15:28-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-correccion-1` | C | 390x844 (emulado) | 1 | P09, P10, P08, P14, P11, P13, P12, P15 | 8 | 0 | 0 | 0 | 20261209-001522 |
| RUN25 | 2026-12-09T00:20:27-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-correccion-1` | D | 1366x768 | 1 | P17, P18, P19, P20, P21, P22 | 6 | 0 | 0 | 0 | 20261209-002022 |
| RUN26 | 2026-12-09T00:21:10-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-correccion-1` | D | 390x844 (emulado) | 1 | P17, P18, P19, P21 | 4 | 0 | 0 | 0 | 20261209-002104 |
| RUN27 | 2026-12-09T00:21:51-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-correccion-1` | E | 1366x768 | 1 | P23, P24, P25 | 3 | 0 | 0 | 0 | 20261209-002145 |
| RUN28 | 2026-12-09T00:22:27-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-correccion-1` | E | 390x844 (emulado) | 1 | P23, P24 | 2 | 0 | 0 | 0 | 20261209-002220 |
| RUN11 | 2026-12-09T01:30:09-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | A | 1366x768 | 2 | P01, P02, P03 | 3 | 0 | 0 | 0 | 20261209-013002, 20261209-013034, 20261209-013130 |
| RUN12 | 2026-12-09T01:31:46-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | A | 390x844 (emulado) | 2 | P01, P02, P03 | 3 | 0 | 0 | 0 | 20261209-013140, 20261209-013212, 20261209-013309 |
| RUN13 | 2026-12-09T01:33:24-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | B | 1366x768 | 2 | P04, P05, P07 | 3 | 0 | 0 | 0 | 20261209-013319 |
| RUN14 | 2026-12-09T01:33:48-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | B | 390x844 (emulado) | 2 | P04, P05, P07 | 3 | 0 | 0 | 0 | 20261209-013342 |
| RUN15 | 2026-12-09T01:34:12-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | C | 1366x768 | 2 | P09, P10, P08, P14, P11, P13, P12, P15, P16 | 9 | 0 | 0 | 0 | 20261209-013406 |
| RUN16 | 2026-12-09T01:35:49-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | C | 390x844 (emulado) | 2 | P09, P10, P08, P14, P11, P13, P12, P15 | 8 | 0 | 0 | 0 | 20261209-013543 |
| RUN17 | 2026-12-09T01:37:26-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | D | 1366x768 | 2 | P17, P18, P19, P20, P21 | 5 | 0 | 0 | 0 | 20261209-013720 |
| RUN18 | 2026-12-09T01:38:09-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | D | 390x844 (emulado) | 2 | P17, P18, P19, P21 | 4 | 0 | 0 | 0 | 20261209-013803 |
| RUN19 | 2026-12-09T01:38:50-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | E | 1366x768 | 2 | P23, P24, P25 | 3 | 0 | 0 | 0 | 20261209-013844 |
| RUN20 | 2026-12-09T01:39:25-03:00 | Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido | `e3-ejecucion-2` | E | 390x844 (emulado) | 2 | P23, P24 | 2 | 0 | 0 | 0 | 20261209-013919 |

## Plantilla de ficha (copiar a `evidencias/RUNnn/ficha.md`)

```markdown
# RUNnn

## Contexto
- Prueba(s): Pnn, Pnn            - Criterio(s): CAnn
- Versión o commit: `git describe --tags --always --dirty` →
- Fecha y hora de inicio (zona):  - Ejecutor:
- Entorno: Windows __ / Python __ / modo local o Docker
- Navegador y versión:            - Viewport: 1366×768 | 390×844 (emulado)
- Ejecución n.°: 1 | 2 del bloque
- Carpeta de logs: backend/logs/AAAAMMDD-HHMMSS/

## Preparación
- Estado inicial: EI (`run_all.py --reset --seed`) + preparación del bloque:
- Cuentas usadas (sin claves):
- Datos ficticios (PROD-A/B/C con id, comunas):
- Condición de las dependencias (activas, detenida X, demora Y ms):

## Observación (una sección por prueba)
### Pnn
- Resultado esperado: (copiar de la ficha del protocolo, versión __)
- Resultado observado: (lo que pasó, con códigos, ids y mensajes, antes de interpretar)
- Estado: aprobada | fallida | bloqueada | no ejecutada
- Motivo (si no aprobó):

## Fuentes
| Evidencia | Tipo (V-UI, V-RED, V-LOG, V-API, V-DB, V-OUT) | Archivo | Prueba |
|---|---|---|---|

## Vinculación
- X-Request-Id de las acciones principales:
- Pedido(s) DT-… / pago(s) PAG-…:

## Seguimiento
- Incidencia asociada (INCnn):
- Restricciones de interpretación (qué NO permite concluir):
- Enmascaramientos o recortes realizados:
- ¿Requiere repetición? Sí/No, por qué:
```
