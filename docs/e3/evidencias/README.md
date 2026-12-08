# Paquete de evidencias

Las evidencias se guardan por ejecución: `evidencias/RUNnn/`. Cada archivo lleva su identificador al inicio del nombre:

`E<nnn>-P<nn>-<fuente>-<descripcion>.<ext>` → ejemplo: `E014-P11-VRED-S16b-aprobar.json`

- Los identificadores E son correlativos para todo el expediente (no se reinician por RUN) y no se reutilizan.
- Fuentes: `VUI` (captura), `VRED` (solicitud y respuesta copiadas desde DevTools, sin cookies), `VLOG` (extracto de log con el rid), `VAPI`/`VDB` (salida de `scripts/e3_verificar.py`), `VOUT` (correo de prueba de `data/outbox`), `PYTEST` (reporte).
- Un extracto de log se obtiene filtrando por el rid: `Select-String -Path backend\logs\<sesión>\*.log -Pattern <rid>`.
- Las capturas incluyen la hora del sistema y el viewport visible (barra de DevTools).
- Antes de agregar un archivo: revisar que no tenga contraseñas, `session_token`, `Set-Cookie`, valores `SECRET_*` ni `DEMO_PASSWORD`. Si se enmascara algo, se anota en la ficha del RUN.
- Ayudas (`backend\e3.bat`): `e3 siguiente-e` da el próximo número libre; `e3 rid <rid>` extrae las líneas de log; `e3 revisar RUNnn` busca cookies, claves y valores de `.env` en los archivos de texto (no imprime los valores); `e3 cerrar RUNnn` copia los logs de la sesión a `RUNnn/logs-<sesión>/`.
- Los fallos se conservan igual que los éxitos. Ninguna evidencia se edita después de registrada.

## Índice

| Evidencia | RUN | Prueba | Criterio | Fuente | Archivo | Referencia de vinculación (rid, DT-…, PAG-…) |
|---|---|---|---|---|---|---|
