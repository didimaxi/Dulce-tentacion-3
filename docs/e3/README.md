# Expediente de validación — Evaluación 3

Integración frontend–backend de Dulce Tentación y su validación basada en evidencias.

Regla que sigue todo el expediente: **requisito → criterio de aceptación → prueba → ejecución → evidencia → conclusión**. Ninguna afirmación de logro se escribe sin una ejecución (RUN) y una evidencia (E) que la respalden.

## Índice y estado

| Entregable | Etapa | Archivo | Estado |
|---|---|---|---|
| Ficha del entorno y versiones | 1 | [01-linea-base.md §1, §8](01-linea-base.md); `backend/logs/*/entorno.txt` por sesión | Redactada; falta comprobación por un segundo integrante (§8.6) |
| Decisiones de alcance | 1 | [01-linea-base.md §2](01-linea-base.md) | D05 y D06 confirmadas; D01–D04 provisorias |
| Inventario de flujos con riesgo y prioridad | 1 | [01-linea-base.md §6](01-linea-base.md), [inventario-flujos.csv](inventario-flujos.csv) | Redactado; falta asignar responsables |
| Diagrama del recorrido de las solicitudes | 1 | [01-linea-base.md §7](01-linea-base.md) | Redactado |
| Limitaciones iniciales y clasificación de dependencias | 1 | [01-linea-base.md §4.4, §5](01-linea-base.md) | Redactado |
| Matriz de requisitos y criterios de aceptación | 2 | [02-criterios-y-protocolos.md §1, §2, §7](02-criterios-y-protocolos.md), [matriz-requisitos-ca-pruebas.csv](matriz-requisitos-ca-pruebas.csv) | Versión 1.0 (congelada el 2026-12-08): 17 requisitos, 35 criterios |
| Fichas de prueba (protocolos) | 2 | [02-criterios-y-protocolos.md §5](02-criterios-y-protocolos.md) | Versión 1.0: 34 fichas; revisión entre integrantes pendiente |
| Bitácora de integración | 3 | [03-bitacora-integracion.md](03-bitacora-integracion.md) | I00–I06 integrados y pre-verificados; verificación del equipo pendiente ([verificacion-I00.md](verificacion-I00.md)). Guías para la defensa en [explicaciones/](explicaciones/) |
| Guion de ejecución (paso a paso en Windows) | 4 | [guion-ejecucion.md](guion-ejecucion.md) | Listo; usar con el protocolo 1.0 |
| Plan de ejecuciones (21 RUN) | 4 | [plan-ejecuciones.csv](plan-ejecuciones.csv) | Listo: ejecución 1 automatizada, ejecución 2 manual |
| Suite E2E (ejecución 1) | 4 y 7 | [pruebas-e2e/](../../pruebas-e2e/README.md), `ejecutar-suite-e2e.bat` | Lista y ensayada en la VM del asistente (el ensayo no es evidencia); espera el protocolo 1.0 |
| Planilla de resultados (97 filas) | 4 y 6 | [planilla-resultados.csv](planilla-resultados.csv) | Vacía; la completa `e3 cerrar` |
| Revisión cruzada del protocolo | 2 | [revision-cruzada.md](revision-cruzada.md), [revision-cruzada.csv](revision-cruzada.csv) | Revisión técnica del asistente hecha (protocolo 1.0 por delegación de Esteban); **revisión entre integrantes pendiente** |
| Contratos actualizados | 3 | [contratos.md](contratos.md) | Redactado: 36 rutas, GraphQL, contratos internos y 14 diferencias (C01–C14) |
| Registro de ejecuciones y fichas RUN | 4 | [04-ejecuciones.md](04-ejecuciones.md), `evidencias/RUNnn/ficha.md` | Ejecución 1 (RUN01–RUN10, RUN21, RUN22) y revalidación de la Etapa 5 (RUN23–RUN28) cerradas; ejecución 2 (RUN11–RUN20) pendiente |
| Paquete de evidencias | 4 | [evidencias/](evidencias/README.md) | Evidencias de las RUN cerradas, con índice en su README; video complementario enlazado |
| Registro de incidencias | 4 y 5 | [05-incidencias.md](05-incidencias.md) | INC01 (revalidada en RUN25) e INC02 (revalidada en RUN22); correcciones preventivas C11 y C12 |
| Indicadores (cálculo) | 6 | [06-resultados-calculo.md](06-resultados-calculo.md), generado por `e3 indicadores` | Al cierre de la Etapa 5: cobertura 100 %, ejecución del plan 97,1 %, aprobación observada 100 %, logro demostrado 23,5 % (espera la ejecución 2) |
| Análisis y conclusiones | 6 | Informe final, secciones 7 y 8 | En el informe; se actualiza al cerrar la ejecución 2 |
| Matriz de trazabilidad | 7 | [trazabilidad.xlsx](trazabilidad.xlsx) (y `.csv`), generada por `e3 indicadores` | Lista: 55 filas requisito–flujo–pantalla–rol–servicio–criterio–prueba; ejecución, evidencia y conclusión se llenan con las corridas |
| Informe final y guion de defensa | 7 | Documento compartido del equipo (se exporta a PDF para la entrega) | Borrador completo; pendiente actualizar con la ejecución 2 |
| Bitácora de contribuciones | 7 | [07-contribuciones.md](07-contribuciones.md) | Redactada con lo verificable y la asistencia de IA declarada; la completan los integrantes |

## Convención de identificadores

Ver [01-linea-base.md §3](01-linea-base.md). Se conservan `RF01–RF11` y `S01–S34` de la Evaluación 2; las pantallas pasan a `PAN01–PAN14`.

## Reglas de protección

Ningún archivo de este expediente puede contener contraseñas, tokens, cookies, valores de `SECRET_*` ni `DEMO_PASSWORD`. Antes de agregar capturas, exports HAR o logs, revisarlos y anotar cualquier enmascaramiento en la ficha de la ejecución.
