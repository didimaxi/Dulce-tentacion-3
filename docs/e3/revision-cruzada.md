# Revisión cruzada del protocolo (para congelar la versión 1.0)

> **Actualización (2026-12-09):** Esteban Yanes y Maximiliano Corrotea hicieron la revisión entre integrantes y llegaron a las mismas conclusiones que la revisión técnica; no registraron discrepancias, así que el protocolo 1.0 queda ratificado sin cambios (ver §9 del protocolo).
>
> **Estado (2026-12-08):** por falta de tiempo, Esteban delegó la revisión técnica en el asistente, que completó el CSV (filas marcadas "[Asistente]"), y el protocolo se congeló en 1.0 con su aprobación. **Esto no reemplaza la revisión entre integrantes que pide la pauta.** Para cumplirla, cada integrante lee sus 17 fichas y anota en el CSV si coincide o no; las discrepancias se registran como cambios posteriores a la 1.0 en el §9 del protocolo, con las pruebas a repetir.

**Para qué sirve.** La Etapa 2 pide que los criterios y protocolos queden fijos **antes** de ejecutar, y el protocolo exige una revisión hecha por otra persona (§9 de [02-criterios-y-protocolos.md](02-criterios-y-protocolos.md)). La prueba de fuego es simple: quien revisa debe poder ejecutar cada ficha y decidir si aprueba **sin interpretar**. Tiempo estimado: una hora por persona.

## Cómo hacerla

1. Abrir [revision-cruzada.csv](revision-cruzada.csv) en Excel (separador `;`). Cada uno revisa las 17 fichas que tienen su nombre en la columna "Revisa": Maximiliano los bloques A–C y Esteban los bloques D–F. Si prefieren otro reparto, cambien esa columna.
2. Por cada ficha, leerla en el §5 del protocolo y responder las 4 preguntas con **Sí** o **No**:
   1. ¿Se puede ejecutar sin interpretar? Cada paso dice qué hacer, dónde y con qué datos.
   2. ¿El resultado esperado se puede observar sin dudas? Hay códigos, mensajes o valores concretos, y no frases como "funciona bien".
   3. ¿Están claros los datos y la preparación?
   4. ¿Las verificaciones indicadas (V-UI, V-RED, V-LOG, V-API, V-DB, V-OUT) bastan para decidir?
3. Ante un **No**, anotar en "Observación del revisor" qué falta y, si se les ocurre, una "Corrección propuesta".
4. La columna "Punto a decidir (del asistente)" marca 9 fichas con una decisión pendiente. Respondan en "Decisión del equipo".

**La suite automatizada también se revisa.** La ejecución 1 la hace [`pruebas-e2e`](../../pruebas-e2e/e2e_bloques.py), con una función por ficha (`def P01` … `def P34`). Al revisar una ficha, conviene mirar también su función y confirmar que comprueba lo mismo que pide el resultado esperado. Si no, anotarlo en "Observación del revisor".

**Qué NO se cambia en la revisión:** los criterios para que una prueba que ya se sabe que falla (P20/A10) pase. Sí se puede aclarar la redacción, agregar una ficha o ajustar un procedimiento que no se pueda ejecutar.

## Después de revisar

1. Si hubo observaciones, me pasan el CSV completado (o me dicen qué ficha y qué cambio). Las incorporo como versión 0.5, con su registro en el §9.
2. Con todo en "Sí", se congela:
   - en la cabecera del protocolo, "Versión del protocolo: **1.0**";
   - en el §9, completar la fila 1.0 con la fecha y los nombres de quienes revisaron;
   - guardar el CSV completado en el repositorio: es la **evidencia** de que la revisión ocurrió.
3. Commit y etiqueta (§1.1 del [guion](guion-ejecucion.md)): `git tag e3-ejecucion-1`. Desde ahí empiezan las corridas.

## Decisiones de la línea base que conviene cerrar en la misma reunión

| Decisión | Estado | Qué hay que decidir |
|---|---|---|
| D02 Pantallas internas | Provisoria | Las pantallas de prioridad 2 ya existen (I06). Confirmar D02 tal como quedó: despacho en prioridad 1; productos y reporte en prioridad 2; clientes y usuarios solo por API (prioridad 3, declarada) |
| D03 WhatsApp | Provisoria | ¿Se mantiene el botón "Consultar por WhatsApp" en el carrito? (hoy está, como consulta, no como compra) |
| D04 Docker y Vault | Pendiente | ¿Alguno tiene Docker Desktop? Si no, P26 queda bloqueada y RI05 se declara no demostrado (lo exige la pauta: no se esconde) |
| Responsables | Pendiente | Columna "Responsable" de [inventario-flujos.csv](inventario-flujos.csv): asignar un nombre por flujo |
