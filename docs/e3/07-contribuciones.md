# Bitácora de contribuciones (Etapa 7, entregable 6)

La pauta pide los aportes de cada integrante **respaldados por tareas, commits, revisiones o ejecuciones**. Este registro anota solo lo que tiene respaldo verificable (columna "Respaldo") y declara aparte el trabajo hecho con asistencia de IA. Lo que ocurrió fuera de estos registros, como reuniones, revisiones de palabra o pruebas por cuenta propia, lo agrega cada integrante en la §4.

## 1. Esteban Yanes

| Aporte | Respaldo | Fecha |
|---|---|---|
| Frontend base del sitio, punto de partida de la integración | Commit `75b89e9` de la cuenta `yaneskl` en el repositorio del frontend (confirmar que la cuenta es de Esteban) | 2026-09-22 |
| Dirección del trabajo de la Evaluación 3: entregó la pauta y el informe E2, eligió el frontend de referencia (D05), definió el catálogo de 18 productos (D01) y la reutilización de las fotos, y pidió y aceptó cada incremento I00–I06 | Decisiones D01 y D05 en [01-linea-base.md](01-linea-base.md) §2; commit `b755115` (D01); filas I00–I06 de la [bitácora](03-bitacora-integracion.md) | 2026-11-29 a 2026-12-08 |
| Puesta en marcha en su PC con Windows 11: levantó el sistema con `iniciar-windows.bat` y habilitó la virtualización y la red para la máquina de pruebas | Carpeta de logs `backend\logs\20261208-181204\` de su equipo; prueba de `iniciar-windows.bat` registrada en la bitácora (commit `d0baf12`) | 2026-12-08 |
| Coordinación de la publicación en GitHub: estuvo en contacto constante con Maximiliano y le indicó qué hacer en cada envío | Declaración del equipo; coautoría `Esteban Yanes` en el commit de fusión `5982ce4` hecho por Maximiliano | 2026-12-08 |

## 2. Maximiliano Corrotea

| Aporte | Respaldo | Fecha |
|---|---|---|
| Creó el repositorio del equipo y **realizó todos los envíos (push)** a GitHub | Repositorio `didimaxi/Dulce-tentacion-3`; historial de GitHub | 2026-12-08 |
| Modificó `publicar-github.bat` desde GitHub | Commit `724753c` (autor `didimaxi`) | 2026-12-08 |
| Integró esa modificación con la versión de la Etapa 4 y la publicó con la etiqueta `e3-linea-base` | Commit de fusión `5982ce4` (committer Maximiliano Corrotea) | 2026-12-08 |

## 3. Trabajo realizado con asistencia de IA (declarado)

El equipo usó a Claude (Anthropic) como asistente de ingeniería. Por indicación del equipo, el asistente redactó la mayor parte del código y de la documentación de la Evaluación 3:

- el diagnóstico;
- la línea base y los criterios y protocolos (Etapas 1 y 2);
- los incrementos I00–I06 (backend, frontend y pruebas automatizadas);
- los contratos, el guion de ejecución y los scripts de apoyo (`e3_verificar.py`, `e3_run.py`, `e3_indicadores.py`);
- la suite automatizada `pruebas-e2e`, que hace la ejecución 1.

Todos esos commits llevan la línea `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` (apéndice), así que la autoría queda registrada en el historial.

Qué significa y qué no:
- Las **decisiones** de alcance (D01–D06), la aceptación de cada incremento y la publicación son del equipo (§1 y §2).
- Las **pre-verificaciones** que hizo el asistente en una máquina virtual (por ejemplo, I05 16/16 o I06 29/29) sirvieron para detectar defectos durante la integración. **No son evidencia formal de la Etapa 4.** La evidencia formal sale solo de las ejecuciones RUN01–RUN21 que hacen los integrantes en sus equipos.
- El asistente no inventó resultados: cuando contó mal (I04: 13/14 en vez de 12/13), la corrección quedó registrada en la bitácora.

## 4. Aportes pendientes y aportes fuera de estos registros

Estas filas se completan con evidencia a medida que ocurren:

| Aporte | Integrante | Respaldo |
|---|---|---|
| Revisión técnica del protocolo para congelar la 1.0: hecha por el asistente por delegación de Esteban (2026-12-08), por falta de tiempo; Esteban aprobó la congelación | Esteban (decisión), asistente (revisión) | §9 del protocolo; filas "[Asistente]" de [revision-cruzada.csv](revision-cruzada.csv) |
| Revisión entre integrantes del protocolo 1.0 (2026-12-09): mismas conclusiones que la revisión técnica, sin discrepancias | Esteban Yanes y Maximiliano Corrotea | §9 del protocolo (fila "1.0 (revisión entre integrantes)"); [revision-cruzada.md](revision-cruzada.md) |
| Publicación en GitHub de los cambios del 2026-12-09 (commits hasta `48b150b` y etiquetas `e3-ejecucion-1`, `e3-ejecucion-1.1`, `e3-correccion-1`, `e3-ejecucion-2`) y commit propio `caef6d1` | Esteban Yanes | Historial de GitHub |
| Ejecución 1 (RUN01–RUN10, RUN21, RUN22), revalidación (RUN23–RUN28) y ejecución 2 (RUN11–RUN20): la suite corrió en el PC de Esteban, a su pedido | Esteban (equipo y decisión de cada corrida) | Campo "Ejecutor" de cada `evidencias/RUNnn/ficha.md` |
| Video de demostración del recorrido de compra y de un rechazo (2026-12-08, paquete 4) | Maximiliano Corrotea | Zoom Clips; índice de evidencias, "Material complementario" |
| Análisis de incidencias y decisión de correcciones | | [05-incidencias.md](05-incidencias.md) |
| Conclusiones e informe final | | Informe final (documento del equipo) |
| (otros aportes fuera de estos registros) | | |

## Apéndice — Historial de commits

Generado con `git log`. Fechas con su zona horaria.

| Commit | Fecha | Autor | Registrado por | Asunto | Coautoría |
|---|---|---|---|---|---|
| `75b89e9` | 2026-09-22 00:09:16 -0300 | yaneskl | yaneskl | primer commit: web dulce tentacion |  |
| `1726cb8` | 2026-11-29 20:37:35 -0300 | Equipo Dulce Tentación | Equipo Dulce Tentación | Línea base: backend tal como se entregó en la Evaluación 2 | Claude Opus 5.5 |
| `18c4d03` | 2026-11-29 20:37:35 -0300 | Equipo Dulce Tentación | Equipo Dulce Tentación | Línea base: frontend del repositorio yaneskl/dulce-tentacion (75b89e9) | Claude Opus 5.5 |
| `f9b79f9` | 2026-11-29 20:40:14 -0300 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): línea base y alcance (Etapa 1) | Claude Opus 5.5 |
| `4fcef0a` | 2026-11-29 20:44:06 -0300 | Equipo Dulce Tentación | Equipo Dulce Tentación | I00: entorno reproducible y trazable para las evidencias | Claude Opus 5.5 |
| `d873341` | 2026-11-29 20:44:18 -0300 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): I00 en la bitácora, procedimiento de inicio y verificación | Claude Opus 5.5 |
| `5256796` | 2026-12-07 20:04:43 -0300 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): criterios y protocolos de prueba v0.1 (Etapa 2) | Claude Opus 5.5 |
| `5ad6261` | 2026-12-08 20:59:12 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | I00: pre-verificación V1–V15 y lista de paquetes en entorno.txt | Claude Opus 5.5 |
| `b755115` | 2026-12-08 21:01:21 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): D01 confirmada — catálogo de 18 productos del informe E2 | Claude Opus 5.5 |
| `2abd66e` | 2026-12-08 21:07:38 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | I01: cliente HTTP y catálogo real (F01, F02, F05) | Claude Opus 5.5 |
| `d336e7d` | 2026-12-08 21:07:39 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): commit del I01 en la bitácora | Claude Opus 5.5 |
| `d0baf12` | 2026-12-08 21:13:16 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | Inicio con doble clic en Windows (backend/iniciar-windows.bat) | Claude Opus 5.5 |
| `184db7e` | 2026-12-08 21:19:30 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | I02: sesión y registro reales (F03, F04) | Claude Opus 5.5 |
| `0f396b3` | 2026-12-08 21:19:31 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): commit del I02 en la bitácora | Claude Opus 5.5 |
| `4d95ebc` | 2026-12-08 21:20:06 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | Publicación en GitHub con doble clic (publicar-github.bat) | Claude Opus 5.5 |
| `2c4060b` | 2026-12-08 21:39:43 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | I03: checkout, pago con proveedor de prueba y boleta (RC2) | Claude Opus 5.5 |
| `beb2793` | 2026-12-08 21:39:44 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): commit del I03 en la bitácora | Claude Opus 5.5 |
| `9dd8731` | 2026-12-08 21:46:43 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | I04: Mis pedidos con GraphQL (RC3) | Claude Opus 5.5 |
| `83edf40` | 2026-12-08 21:46:44 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): commit del I04 en la bitácora | Claude Opus 5.5 |
| `724753c` | 2026-12-08 18:59:28 -0300 | didimaxi | GitHub | Update publicar-github.bat |  |
| `b183d4f` | 2026-12-08 22:00:24 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | I05: panel de despacho (RC4) | Claude Opus 5.5 |
| `d033f8b` | 2026-12-08 22:00:25 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): commit del I05 en la bitácora | Claude Opus 5.5 |
| `56506ce` | 2026-12-08 22:20:27 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | Etapa 4: preparación de las ejecuciones formales | Claude Opus 5.5 |
| `5982ce4` | 2026-12-08 23:18:35 +0000 | Equipo Dulce Tentación | Maximiliano Corrotea | Ajustes de publicación | Esteban Yanes |
| `c39713f` | 2026-12-08 23:54:01 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | I06: pantallas de prioridad 2 y contratos actualizados | Claude Opus 5.5 |
| `b3db699` | 2026-12-08 23:54:02 +0000 | Equipo Dulce Tentación | Equipo Dulce Tentación | docs(e3): commit del I06 en la bitácora | Claude Opus 5.5 |
