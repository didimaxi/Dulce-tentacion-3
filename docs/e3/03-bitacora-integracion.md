# Etapa 3 — Bitácora de integración

Cada incremento conecta una parte de la interfaz con un servicio real, tiene una prueba registrada y termina con una regresión de los incrementos anteriores. El commit de cada fila identifica exactamente qué se probó.

| Incremento | Fecha | Commit | Flujo | Diferencia de contrato encontrada | Cambio realizado | Prueba asociada | Estado | Siguiente acción |
|---|---|---|---|---|---|---|---|---|
| I00 | 2026-11-29 | `4fcef0a` | Todos (entorno) | No es de contrato: la línea base no permitía correlacionar solicitudes ni repetir pruebas (A06–A09, A22) | `X-Request-Id` en respuestas, logs con hora y zona por sesión, rid propagado, límite estricto solo en S03–S05, `run_all.py` con `--reset --seed --excluir --demorar` y órdenes detener/iniciar | Verificación V1–V15 ([verificacion-I00.md](verificacion-I00.md)) | Implementado; pre-verificado por el asistente en Linux el 2026-12-08 (V1–V15 conformes tras corregir la lista de paquetes de `entorno.txt`) | Ejecución del equipo en Windows (V1, V3, V4, V6, V8, V10–V12, V14) |
