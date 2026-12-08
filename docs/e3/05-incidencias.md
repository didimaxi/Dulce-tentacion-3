# Etapa 4 y 5 — Registro de incidencias

Una incidencia (INC) nace de una prueba **fallida** en una ejecución formal, o de un comportamiento inesperado observado durante una RUN aunque la prueba apruebe. Se registra con lo observado, no con la causa supuesta; la causa se completa al analizarla (Etapa 5). La corrección se revalida con la misma ficha de prueba, en una RUN nueva y con una etiqueta de versión nueva.

Severidad: **Alta** (cobra mal, expone datos de otro usuario o pierde un pago/pedido), **Media** (incumple un criterio sin esos efectos), **Baja** (cosmética o de registro).

## Resumen

| INC | Fecha (zona) | RUN | Prueba | Criterio | Lo observado (con rid) | Severidad | Estado | Corrección (commit/etiqueta) | Revalidación (RUN) |
|---|---|---|---|---|---|---|---|---|---|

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

## Antecedentes conocidos antes de ejecutar

No son incidencias todavía: lo serán solo si la ejecución formal las confirma.

- **A10 / CA22 (P20):** la pre-verificación del asistente (I04) observó que una consulta de introspección de profundidad 6 es aceptada. Se espera que P20 falle.
- **A27:** S33 arma HTML sin escapar datos del cliente (detectado por revisión de código en el I05; ninguna prueba del protocolo lo ejercita hoy). Si el equipo decide probarlo, se agrega una ficha en la versión del protocolo correspondiente.
