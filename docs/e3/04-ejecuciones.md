# Etapa 4 — Registro de ejecuciones

Una fila por ejecución (RUN). Las RUN planificadas están en [plan-ejecuciones.csv](plan-ejecuciones.csv) y el paso a paso en [guion-ejecucion.md](guion-ejecucion.md). La ficha de cada RUN la crea `backend\e3.bat nuevo RUNnn` en `evidencias/RUNnn/ficha.md`, con los resultados esperados copiados del protocolo; `e3 cerrar RUNnn` agrega la fila de este resumen y completa [planilla-resultados.csv](planilla-resultados.csv). La plantilla de abajo queda como referencia. El resultado observado se escribe **antes** de clasificar la prueba.

## Resumen

| RUN | Fecha y hora (con zona) | Ejecutor | Versión o commit | Bloque | Viewport | Ejecución n.° | Pruebas | Aprobadas | Fallidas | Bloqueadas | No ejecutadas | Carpeta de logs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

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
