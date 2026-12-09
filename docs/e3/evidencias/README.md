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

## Revisión de protección de las capturas (2026-12-09)

Control final de la pauta: "¿Las capturas y logs están libres de credenciales?".

- **Archivos de texto** (respuestas, logs, fichas): revisados por `e3 revisar` en cada RUN al cerrarla; 0 hallazgos.
- **Imágenes (249 capturas de RUN01–RUN28):** se extrajo el texto de todas con OCR (`tesseract`) y se buscaron los 9 valores de `backend/.env`, `session_token`, `Set-Cookie`, `Cookie`, `Authorization`, `Bearer`, `token` y `secret`. Ningún valor de `.env` aparece. Las únicas coincidencias son el texto informativo del modal de acceso ("tu sesión se guarda en el servidor con una cookie protegida") y las etiquetas "Contraseña" de los formularios, cuyos campos se ven enmascarados. Además se revisaron todas en hojas de contacto: son capturas de la página, sin herramientas de desarrollo, terminales ni barra de direcciones.
- Resultado: **sin credenciales en las evidencias entregadas.** Revisión hecha con apoyo del asistente, a pedido de Esteban Yanes.

## Material complementario

| Material | Contenido | Versión | Ubicación |
|---|---|---|---|
| Video de demostración (6:47) | Compra completa con pago de prueba, verificación de persistencia con `e3 pedido`, Mis pedidos (GraphQL), boleta y rechazo de un cliente en el panel de despacho | Paquete 4, grabado el 2026-12-08 entre 23:15 y 23:22 (-03:00), **anterior a la corrección de INC01 (Etapa 5)** | Zoom Clips de la cuenta UNAB de Maximiliano Corrotea (enlace entregado al docente); no se versiona en git por su tamaño |

No reemplaza a las evidencias E<nnn>: ninguna conclusión del informe se apoya solo en el video.

## Índice

| Evidencia | RUN | Prueba | Criterio | Fuente | Archivo | Referencia de vinculación (rid, DT-…, PAG-…) |
|---|---|---|---|---|---|---|
| E001 | RUN01 | P01 | CA01 | VUI | RUN01/E001-P01-VUI-carta.png | 2026-12-08T23:10:30-03:00 · 1366×768 |
| E002 | RUN01 | P01 | CA01 | VUI | RUN01/E002-P01-VUI-carta-completa.png | 2026-12-08T23:10:30-03:00 · 1366×768 |
| E003 | RUN01 | P01 | CA01 | VRED | RUN01/E003-P01-VRED-S01.json | 1bba34b7119f |
| E004 | RUN01 | P01 | CA01 | VLOG | RUN01/E004-P01-VLOG-S01.txt | 1bba34b7119f |
| E005 | RUN01 | P01 | CA01 | VAPI | RUN01/E005-P01-VAPI-tres-productos.txt |  |
| E006 | RUN01 | P02 | CA02 | VAPI | RUN01/E006-P02-VAPI-preparacion-S22.txt | 4aae297c9884 |
| E007 | RUN01 | P02 | CA02 | VUI | RUN01/E007-P02-VUI-agotado.png | 2026-12-08T23:10:37-03:00 · 1366×768 |
| E008 | RUN01 | P02 | CA02 | VUI | RUN01/E008-P02-VUI-carta.png | 2026-12-08T23:10:37-03:00 · 1366×768 |
| E009 | RUN01 | P02 | CA02 | VRED | RUN01/E009-P02-VRED-S01-item17.json | 2159d8f20abe |
| E010 | RUN01 | P02 | CA02 | VLOG | RUN01/E010-P02-VLOG-S22-preparacion.txt | 4aae297c9884 |
| E011 | RUN01 | P02 | CA02 | VAPI | RUN01/E011-P02-VAPI-restauracion.txt | 6d1311e3892e |
| E012 | RUN01 | P03 | CA03 | VUI | RUN01/E012-P03-VUI-b-inventory-detenido.png | 2026-12-08T23:10:46-03:00 · 1366×768 |
| E013 | RUN01 | P03 | CA03 | VRED | RUN01/E013-P03-VRED-b-502.json | 54174e9b1240 |
| E014 | RUN01 | P03 | CA03 | VLOG | RUN01/E014-P03-VLOG-b-502.txt | 54174e9b1240 |
| E015 | RUN01 | P03 | CA03 | VUI | RUN01/E015-P03-VUI-b-recuperado.png | 2026-12-08T23:10:50-03:00 · 1366×768 |
| E016 | RUN01 | P03 | CA03 | VUI | RUN01/E016-P03-VUI-a-inventory-demorado.png | 2026-12-08T23:11:47-03:00 · 1366×768 |
| E017 | RUN01 | P03 | CA03 | VRED | RUN01/E017-P03-VRED-a-504.json | 53f85320a430 |
| E018 | RUN01 | P03 | CA03 | VLOG | RUN01/E018-P03-VLOG-a-504.txt | 53f85320a430 |
| E019 | RUN01 | P03 | CA03 | VUI | RUN01/E019-P03-VUI-a-recuperado.png | 2026-12-08T23:11:57-03:00 · 1366×768 |
| E020 | RUN01 | P34 | CA04 | VUI | RUN01/E020-P34-VUI-sin-resultados.png | 2026-12-08T23:11:59-03:00 · 1366×768 |
| E021 | RUN02 | P01 | CA01 | VUI | RUN02/E021-P01-VUI-carta.png | 2026-12-08T23:12:10-03:00 · 390×844 |
| E022 | RUN02 | P01 | CA01 | VUI | RUN02/E022-P01-VUI-carta-completa.png | 2026-12-08T23:12:11-03:00 · 390×844 |
| E023 | RUN02 | P01 | CA01 | VRED | RUN02/E023-P01-VRED-S01.json | 15189baa52ba |
| E024 | RUN02 | P01 | CA01 | VLOG | RUN02/E024-P01-VLOG-S01.txt | 15189baa52ba |
| E025 | RUN02 | P01 | CA01 | VAPI | RUN02/E025-P01-VAPI-tres-productos.txt |  |
| E026 | RUN02 | P02 | CA02 | VAPI | RUN02/E026-P02-VAPI-preparacion-S22.txt | e9aa1a9bc2bc |
| E027 | RUN02 | P02 | CA02 | VUI | RUN02/E027-P02-VUI-agotado.png | 2026-12-08T23:12:18-03:00 · 390×844 |
| E028 | RUN02 | P02 | CA02 | VUI | RUN02/E028-P02-VUI-carta.png | 2026-12-08T23:12:18-03:00 · 390×844 |
| E029 | RUN02 | P02 | CA02 | VRED | RUN02/E029-P02-VRED-S01-item17.json | 1d75d137f29c |
| E030 | RUN02 | P02 | CA02 | VLOG | RUN02/E030-P02-VLOG-S22-preparacion.txt | e9aa1a9bc2bc |
| E031 | RUN02 | P02 | CA02 | VAPI | RUN02/E031-P02-VAPI-restauracion.txt | b647837dabd5 |
| E032 | RUN02 | P03 | CA03 | VUI | RUN02/E032-P03-VUI-b-inventory-detenido.png | 2026-12-08T23:12:27-03:00 · 390×844 |
| E033 | RUN02 | P03 | CA03 | VRED | RUN02/E033-P03-VRED-b-502.json | a2127af2ae71 |
| E034 | RUN02 | P03 | CA03 | VLOG | RUN02/E034-P03-VLOG-b-502.txt | a2127af2ae71 |
| E035 | RUN02 | P03 | CA03 | VUI | RUN02/E035-P03-VUI-b-recuperado.png | 2026-12-08T23:12:32-03:00 · 390×844 |
| E036 | RUN02 | P03 | CA03 | VUI | RUN02/E036-P03-VUI-a-inventory-demorado.png | 2026-12-08T23:13:29-03:00 · 390×844 |
| E037 | RUN02 | P03 | CA03 | VRED | RUN02/E037-P03-VRED-a-504.json | 52087c8860bd |
| E038 | RUN02 | P03 | CA03 | VLOG | RUN02/E038-P03-VLOG-a-504.txt | 52087c8860bd |
| E039 | RUN02 | P03 | CA03 | VUI | RUN02/E039-P03-VUI-a-recuperado.png | 2026-12-08T23:13:39-03:00 · 390×844 |
| E040 | RUN03 | P04 | CA05 | VUI | RUN03/E040-P04-VUI-sesion-iniciada.png | 2026-12-08T23:13:51-03:00 · 1366×768 |
| E041 | RUN03 | P04 | CA05 | VUI | RUN03/E041-P04-VUI-consola.txt |  |
| E042 | RUN03 | P04 | CA05 | VUI | RUN03/E042-P04-VUI-tras-recargar.png | 2026-12-08T23:13:53-03:00 · 1366×768 |
| E043 | RUN03 | P04 | CA05 | VRED | RUN03/E043-P04-VRED-S05-S06.json | 0af48c92dcf8, 2d24bf01cca7 |
| E044 | RUN03 | P04 | CA05 | VLOG | RUN03/E044-P04-VLOG-S05.txt | 0af48c92dcf8 |
| E045 | RUN03 | P05 | CA06 | VUI | RUN03/E045-P05-VUI-clave-incorrecta.png | 2026-12-08T23:13:57-03:00 · 1366×768 |
| E046 | RUN03 | P05 | CA06 | VRED | RUN03/E046-P05-VRED-S05-S06.json | d92a6004a5f2, 8a46c781d49c |
| E047 | RUN03 | P05 | CA06 | VLOG | RUN03/E047-P05-VLOG-S05-401.txt | d92a6004a5f2 |
| E048 | RUN03 | P06 | CA07 | VUI | RUN03/E048-P06-VUI-a-sin-sesion.png | 2026-12-08T23:14:08-03:00 · 1366×768 |
| E049 | RUN03 | P06 | CA07 | VRED | RUN03/E049-P06-VRED-a-S10-401.json |  |
| E050 | RUN03 | P06 | CA07 | VUI | RUN03/E050-P06-VUI-b-sesion-vencida.png | 2026-12-08T23:30:12-03:00 · 1366×768 |
| E051 | RUN03 | P06 | CA07 | VRED | RUN03/E051-P06-VRED-b-S05-S10-401.json | 47132fe79773, c94a3d6ee2a0 |
| E052 | RUN03 | P06 | CA07 | VLOG | RUN03/E052-P06-VLOG-b-login.txt | 47132fe79773 |
| E053 | RUN03 | P06 | CA07 | VLOG | RUN03/E053-P06-VLOG-b-S10-401.txt | c94a3d6ee2a0 |
| E054 | RUN03 | P07 | CA08 | VUI | RUN03/E054-P07-VUI-sesion-cerrada.png | 2026-12-08T23:30:18-03:00 · 1366×768 |
| E055 | RUN03 | P07 | CA08 | VRED | RUN03/E055-P07-VRED-S07-S06.json | 7a5db9d8af66, d3c20a140890 |
| E056 | RUN03 | P07 | CA08 | VLOG | RUN03/E056-P07-VLOG-S07.txt | 7a5db9d8af66 |
| E057 | RUN04 | P04 | CA05 | VUI | RUN04/E057-P04-VUI-sesion-iniciada.png | 2026-12-08T23:30:32-03:00 · 390×844 |
| E058 | RUN04 | P04 | CA05 | VUI | RUN04/E058-P04-VUI-consola.txt |  |
| E059 | RUN04 | P04 | CA05 | VUI | RUN04/E059-P04-VUI-tras-recargar.png | 2026-12-08T23:30:34-03:00 · 390×844 |
| E060 | RUN04 | P04 | CA05 | VRED | RUN04/E060-P04-VRED-S05-S06.json | 81669668a77b, d994fbeedfc5 |
| E061 | RUN04 | P04 | CA05 | VLOG | RUN04/E061-P04-VLOG-S05.txt | 81669668a77b |
| E062 | RUN04 | P05 | CA06 | VUI | RUN04/E062-P05-VUI-clave-incorrecta.png | 2026-12-08T23:30:39-03:00 · 390×844 |
| E063 | RUN04 | P05 | CA06 | VRED | RUN04/E063-P05-VRED-S05-S06.json | d136ce2add64, 0cbcf03ce0bb |
| E064 | RUN04 | P05 | CA06 | VLOG | RUN04/E064-P05-VLOG-S05-401.txt | d136ce2add64 |
| E065 | RUN04 | P07 | CA08 | VUI | RUN04/E065-P07-VUI-sesion-cerrada.png | 2026-12-08T23:30:54-03:00 · 390×844 |
| E066 | RUN04 | P07 | CA08 | VRED | RUN04/E066-P07-VRED-S07-S06.json | 0844bef98828, f8507b0df877 |
| E067 | RUN04 | P07 | CA08 | VLOG | RUN04/E067-P07-VLOG-S07.txt | 0844bef98828 |
| E068 | RUN05 | P09 | CA10 | VAPI | RUN05/E068-P09-VAPI-producto-1-antes.txt |  |
| E069 | RUN05 | P10 | CA10 | VAPI | RUN05/E069-P10-VAPI-producto-9-antes.txt |  |
| E070 | RUN05 | P14 | CA14 | VUI | RUN05/E070-P14-VUI-doble-envio.png | 2026-12-08T23:35:05-03:00 · 1366×768 |
| E071 | RUN05 | P14 | CA14 | VRED | RUN05/E071-P14-VRED-S10.json | a8ef9f46e014 |
| E072 | RUN05 | P14 | CA14 | VAPI | RUN05/E072-P14-VAPI-S11-cliente1.json |  |
| E073 | RUN05 | P13 | CA13 | VUI | RUN05/E073-P13-VUI-a-pagado.png | 2026-12-08T23:35:37-03:00 · 1366×768 |
| E074 | RUN05 | P12 | CA12 | VUI | RUN05/E074-P12-VUI-pago-rechazado.png | 2026-12-08T23:36:35-03:00 · 1366×768 |
| E075 | RUN05 | P12 | CA12 | VRED | RUN05/E075-P12-VRED-S16b-rechazo.json | 89f193c8e090 |
| E076 | RUN05 | P12 | CA12 | VLOG | RUN05/E076-P12-VLOG-S16b-rechazo.txt | 89f193c8e090 |
| E077 | RUN05 | P12 | CA12 | VAPI | RUN05/E077-P12-VAPI-pedido.txt | DT-2A978D8A |
| E078 | RUN05 | P15 | CA16 | VUI | RUN05/E078-P15-VUI-payments-detenido.png | 2026-12-08T23:36:58-03:00 · 1366×768 |
| E079 | RUN05 | P15 | CA16 | VRED | RUN05/E079-P15-VRED-S14-502.json | 32344df831dc |
| E080 | RUN05 | P15 | CA16 | VLOG | RUN05/E080-P15-VLOG-S14-502.txt | 32344df831dc |
| E081 | RUN05 | P15 | CA16 | VUI | RUN05/E081-P15-VUI-recuperado.png | 2026-12-08T23:37:11-03:00 · 1366×768 |
| E082 | RUN05 | P15 | CA16 | VAPI | RUN05/E082-P15-VAPI-pedido.txt | DT-2AB9CC26 |
| E083 | RUN05 | P16 | CA17 | PYTEST | RUN05/E083-P16-PYTEST-webhook-alterado.txt |  |
| E084 | RUN05 | P16 | CA17 | VLOG | RUN05/E084-P16-VLOG-S16-gateway.txt |  |
| E085 | RUN06 | P09 | CA10 | VAPI | RUN06/E085-P09-VAPI-producto-1-antes.txt |  |
| E086 | RUN06 | P09 | CA10 | VUI | RUN06/E086-P09-VUI-fuera-cobertura.png | 2026-12-08T23:37:36-03:00 · 390×844 |
| E087 | RUN06 | P09 | CA10 | VRED | RUN06/E087-P09-VRED-S10-422.json | bbfd57dd182e |
| E088 | RUN06 | P09 | CA10 | VLOG | RUN06/E088-P09-VLOG-S10-422.txt | bbfd57dd182e |
| E089 | RUN06 | P09 | CA10 | VAPI | RUN06/E089-P09-VAPI-producto-1-despues.txt |  |
| E090 | RUN06 | P10 | CA10 | VAPI | RUN06/E090-P10-VAPI-producto-9-antes.txt |  |
| E091 | RUN06 | P10 | CA10 | VUI | RUN06/E091-P10-VUI-sin-stock.png | 2026-12-08T23:37:47-03:00 · 390×844 |
| E092 | RUN06 | P10 | CA10 | VRED | RUN06/E092-P10-VRED-S10-409.json | 07d1b3c1680b |
| E093 | RUN06 | P10 | CA10 | VLOG | RUN06/E093-P10-VLOG-S10-409.txt | 07d1b3c1680b |
| E094 | RUN06 | P10 | CA10 | VAPI | RUN06/E094-P10-VAPI-producto-9-despues.txt |  |
| E095 | RUN06 | P08 | CA09 | VUI | RUN06/E095-P08-VUI-pedido-confirmado.png | 2026-12-08T23:37:54-03:00 · 390×844 |
| E096 | RUN06 | P08 | CA09 | VRED | RUN06/E096-P08-VRED-S10-201.json | 121b532f68e3 |
| E097 | RUN06 | P08 | CA09 | VLOG | RUN06/E097-P08-VLOG-S10.txt | 121b532f68e3 |
| E098 | RUN06 | P08 | CA09 | VAPI | RUN06/E098-P08-VAPI-pedido.txt | DT-E9DA0628 |
| E099 | RUN06 | P08 | CA09 | VAPI | RUN06/E099-P08-VAPI-producto-1.txt |  |
| E100 | RUN06 | P14 | CA14 | VUI | RUN06/E100-P14-VUI-doble-envio.png | 2026-12-08T23:38:06-03:00 · 390×844 |
| E101 | RUN06 | P14 | CA14 | VRED | RUN06/E101-P14-VRED-S10.json | 85bc4f6ce28c |
| E102 | RUN06 | P14 | CA14 | VAPI | RUN06/E102-P14-VAPI-S11-cliente1.json |  |
| E103 | RUN06 | P11 | CA11 | VUI | RUN06/E103-P11-VUI-proveedor-de-prueba.png | 2026-12-08T23:38:07-03:00 · 390×844 |
| E104 | RUN06 | P11 | CA11 | VUI | RUN06/E104-P11-VUI-pago-aprobado.png | 2026-12-08T23:38:07-03:00 · 390×844 |
| E105 | RUN06 | P11 | CA11 | VUI | RUN06/E105-P11-VUI-boleta.png | 2026-12-08T23:38:08-03:00 · 390×844 |
| E106 | RUN06 | P11 | CA11 | VOUT | RUN06/E106-P11-VOUT-correo-boleta.txt | DT-E9DA0628 |
| E107 | RUN06 | P11 | CA15 | VUI | RUN06/E107-P11-VUI-pago-recargado.png | 2026-12-08T23:38:09-03:00 · 390×844 |
| E108 | RUN06 | P11 | CA15 | VUI | RUN06/E108-P11-VUI-mis-pedidos-sesion-nueva.png | 2026-12-08T23:38:14-03:00 · 390×844 |
| E109 | RUN06 | P11 | CA11 | VRED | RUN06/E109-P11-VRED-S14-S16b-S17.json | d120015c8e3f, 6338f83931f1 |
| E110 | RUN06 | P11 | CA11 | VLOG | RUN06/E110-P11-VLOG-S16b.txt | 6338f83931f1 |
| E111 | RUN06 | P11 | CA11 | VAPI | RUN06/E111-P11-VAPI-pedido-pagado.txt | DT-E9DA0628 |
| E112 | RUN06 | P13 | CA13 | VUI | RUN06/E112-P13-VUI-a-pagado.png | 2026-12-08T23:38:20-03:00 · 390×844 |
| E113 | RUN06 | P13 | CA13 | VRED | RUN06/E113-P13-VRED-S14-repetidos-y-S16b.json | 0e34315dc987, 58382ffe90cd, c3315bbec8f1 |
| E114 | RUN06 | P13 | CA13 | VLOG | RUN06/E114-P13-VLOG-b-duplicado.txt | c3315bbec8f1 |
| E115 | RUN06 | P13 | CA13 | VAPI | RUN06/E115-P13-VAPI-pedido-a.txt | DT-21467B5E |
| E116 | RUN06 | P13 | CA13 | VAPI | RUN06/E116-P13-VAPI-pedido-P11.txt | DT-E9DA0628 |
| E117 | RUN06 | P12 | CA12 | VUI | RUN06/E117-P12-VUI-pago-rechazado.png | 2026-12-08T23:38:30-03:00 · 390×844 |
| E118 | RUN06 | P12 | CA12 | VRED | RUN06/E118-P12-VRED-S16b-rechazo.json | 0b4862ea5bf2 |
| E119 | RUN06 | P12 | CA12 | VLOG | RUN06/E119-P12-VLOG-S16b-rechazo.txt | 0b4862ea5bf2 |
| E120 | RUN06 | P12 | CA12 | VAPI | RUN06/E120-P12-VAPI-pedido.txt | DT-1313712C |
| E121 | RUN06 | P15 | CA16 | VUI | RUN06/E121-P15-VUI-payments-detenido.png | 2026-12-08T23:38:43-03:00 · 390×844 |
| E122 | RUN06 | P15 | CA16 | VRED | RUN06/E122-P15-VRED-S14-502.json | 13db19dae485 |
| E123 | RUN06 | P15 | CA16 | VLOG | RUN06/E123-P15-VLOG-S14-502.txt | 13db19dae485 |
| E124 | RUN06 | P15 | CA16 | VUI | RUN06/E124-P15-VUI-recuperado.png | 2026-12-08T23:38:51-03:00 · 390×844 |
| E125 | RUN06 | P15 | CA16 | VAPI | RUN06/E125-P15-VAPI-pedido.txt | DT-1BA2C8C4 |
| E126 | RUN07 | P17 | CA18 | VUI | RUN07/E126-P17-VUI-mis-pedidos.png | 2026-12-08T23:39:10-03:00 · 1366×768 |
| E127 | RUN07 | P17 | CA18 | VRED | RUN07/E127-P17-VRED-G01-miHistorial.json | fdc3e2a20ed8 |
| E128 | RUN07 | P17 | CA18 | VLOG | RUN07/E128-P17-VLOG-G01.txt | fdc3e2a20ed8 |
| E129 | RUN07 | P17 | CA18 | VAPI | RUN07/E129-P17-VAPI-DT-1.txt | DT-B3D313FA |
| E130 | RUN07 | P17 | CA18 | VAPI | RUN07/E130-P17-VAPI-DT-2.txt | DT-3CCB2FE7 |
| E131 | RUN07 | P18 | CA19 | VUI | RUN07/E131-P18-VUI-pedido-ajeno.png | 2026-12-08T23:39:17-03:00 · 1366×768 |
| E132 | RUN07 | P18 | CA19 | VRED | RUN07/E132-P18-VRED-G01-y-S12.json | 0e9719098af9, 431f9efb1710 |
| E133 | RUN07 | P18 | CA19 | VLOG | RUN07/E133-P18-VLOG-G01.txt | 0e9719098af9 |
| E134 | RUN07 | P18 | CA19 | VAPI | RUN07/E134-P18-VAPI-DT-1.txt | DT-B3D313FA |
| E135 | RUN07 | P19 | CA21 | VUI | RUN07/E135-P19-VUI-payments-detenido.png | 2026-12-08T23:39:27-03:00 · 1366×768 |
| E136 | RUN07 | P19 | CA21 | VRED | RUN07/E136-P19-VRED-G01-advertencias.json | 3196ffb3f732 |
| E137 | RUN07 | P19 | CA21 | VLOG | RUN07/E137-P19-VLOG-G01.txt | 3196ffb3f732 |
| E138 | RUN07 | P19 | CA21 | VUI | RUN07/E138-P19-VUI-recuperado.png | 2026-12-08T23:39:34-03:00 · 1366×768 |
| E139 | RUN07 | P20 | CA22 | VRED | RUN07/E139-P20-VRED-G01-profundidad-6.json | 09026e30c27f |
| E140 | RUN07 | P20 | CA22 | VLOG | RUN07/E140-P20-VLOG-G01.txt | 8e78d822f2c4 |
| E141 | RUN07 | P21 | CA23 | VUI | RUN07/E141-P21-VUI-sin-sesion.png | 2026-12-08T23:39:36-03:00 · 1366×768 |
| E142 | RUN07 | P21 | CA23 | VRED | RUN07/E142-P21-VRED-G01-401.json | ec2fd95eae73 |
| E143 | RUN07 | P21 | CA23 | VLOG | RUN07/E143-P21-VLOG-G01-401.txt | ec2fd95eae73 |
| E144 | RUN07 | P22 | CA20 | VRED | RUN07/E144-P22-VRED-G01-por-rol.json | 8b2e989b62f5 |
| E145 | RUN07 | P22 | CA20 | VLOG | RUN07/E145-P22-VLOG-G01-cliente.txt | 8b2e989b62f5 |
| E146 | RUN07 | P22 | CA20 | VLOG | RUN07/E146-P22-VLOG-G01-despacho.txt | 2ca2f147fa91 |
| E147 | RUN08 | P17 | CA18 | VUI | RUN08/E147-P17-VUI-mis-pedidos.png | 2026-12-08T23:40:12-03:00 · 390×844 |
| E148 | RUN08 | P17 | CA18 | VRED | RUN08/E148-P17-VRED-G01-miHistorial.json | 5b3863490700 |
| E149 | RUN08 | P17 | CA18 | VLOG | RUN08/E149-P17-VLOG-G01.txt | 5b3863490700 |
| E150 | RUN08 | P17 | CA18 | VAPI | RUN08/E150-P17-VAPI-DT-1.txt | DT-8883E81C |
| E151 | RUN08 | P17 | CA18 | VAPI | RUN08/E151-P17-VAPI-DT-2.txt | DT-2BF27D80 |
| E152 | RUN08 | P18 | CA19 | VUI | RUN08/E152-P18-VUI-pedido-ajeno.png | 2026-12-08T23:40:19-03:00 · 390×844 |
| E153 | RUN08 | P18 | CA19 | VRED | RUN08/E153-P18-VRED-G01-y-S12.json | c93012f12ddc, adb1df3fdb51 |
| E154 | RUN08 | P18 | CA19 | VLOG | RUN08/E154-P18-VLOG-G01.txt | c93012f12ddc |
| E155 | RUN08 | P18 | CA19 | VAPI | RUN08/E155-P18-VAPI-DT-1.txt | DT-8883E81C |
| E156 | RUN08 | P19 | CA21 | VUI | RUN08/E156-P19-VUI-payments-detenido.png | 2026-12-08T23:40:37-03:00 · 390×844 |
| E157 | RUN08 | P19 | CA21 | VRED | RUN08/E157-P19-VRED-G01-advertencias.json | 09d1c4d0c848 |
| E158 | RUN08 | P19 | CA21 | VLOG | RUN08/E158-P19-VLOG-G01.txt | 09d1c4d0c848 |
| E159 | RUN08 | P19 | CA21 | VUI | RUN08/E159-P19-VUI-recuperado.png | 2026-12-08T23:40:52-03:00 · 390×844 |
| E160 | RUN08 | P21 | CA23 | VUI | RUN08/E160-P21-VUI-sin-sesion.png | 2026-12-08T23:40:53-03:00 · 390×844 |
| E161 | RUN08 | P21 | CA23 | VRED | RUN08/E161-P21-VRED-G01-401.json | 9cb88455e0ef |
| E162 | RUN08 | P21 | CA23 | VLOG | RUN08/E162-P21-VLOG-G01-401.txt | 9cb88455e0ef |
| E163 | RUN09 | P23 | CA24 | VUI | RUN09/E163-P23-VUI-panel-por-llegada.png | 2026-12-08T23:41:15-03:00 · 1366×768 |
| E164 | RUN09 | P23 | CA25 | VUI | RUN09/E164-P23-VUI-avanzado.png | 2026-12-08T23:41:17-03:00 · 1366×768 |
| E165 | RUN09 | P23 | CA25 | VUI | RUN09/E165-P23-VUI-orden-de-despacho.png | 2026-12-08T23:41:18-03:00 · 1366×768 |
| E166 | RUN09 | P23 | CA25 | VUI | RUN09/E166-P23-VUI-vista-cliente.png | 2026-12-08T23:41:23-03:00 · 1366×768 |
| E167 | RUN09 | P23 | CA24 | VRED | RUN09/E167-P23-VRED-S31-S32-S33.json | 46a3fc4fe33c, 7438435ee507, 11fe78cb45dd |
| E168 | RUN09 | P23 | CA25 | VLOG | RUN09/E168-P23-VLOG-S32.txt | 7438435ee507 |
| E169 | RUN09 | P23 | CA25 | VAPI | RUN09/E169-P23-VAPI-DT-3.txt | DT-4DC2F1A4 |
| E170 | RUN09 | P24 | CA27 | VUI | RUN09/E170-P24-VUI-sin-permiso.png | 2026-12-08T23:41:33-03:00 · 1366×768 |
| E171 | RUN09 | P24 | CA27 | VRED | RUN09/E171-P24-VRED-S31-S32-403.json | 4d541cd7ff74, 6fdb1d0495a8 |
| E172 | RUN09 | P24 | CA27 | VLOG | RUN09/E172-P24-VLOG-S32-403.txt | 6fdb1d0495a8 |
| E173 | RUN09 | P24 | CA27 | VAPI | RUN09/E173-P24-VAPI-DT-4.txt | DT-3CACFA69 |
| E174 | RUN09 | P25 | CA26 | VRED | RUN09/E174-P25-VRED-S32-S33-409.json | 6dff6c0135cb, 1523cef0b69d |
| E175 | RUN09 | P25 | CA26 | VLOG | RUN09/E175-P25-VLOG-S32-409.txt | 6dff6c0135cb |
| E176 | RUN09 | P25 | CA26 | VLOG | RUN09/E176-P25-VLOG-S33-409.txt | 1523cef0b69d |
| E177 | RUN09 | P25 | CA26 | VAPI | RUN09/E177-P25-VAPI-DT-4.txt | DT-3CACFA69 |
| E178 | RUN10 | P23 | CA24 | VUI | RUN10/E178-P23-VUI-panel-por-llegada.png | 2026-12-08T23:42:01-03:00 · 390×844 |
| E179 | RUN10 | P23 | CA25 | VUI | RUN10/E179-P23-VUI-avanzado.png | 2026-12-08T23:42:03-03:00 · 390×844 |
| E180 | RUN10 | P23 | CA25 | VUI | RUN10/E180-P23-VUI-orden-de-despacho.png | 2026-12-08T23:42:04-03:00 · 390×844 |
| E181 | RUN10 | P23 | CA25 | VUI | RUN10/E181-P23-VUI-vista-cliente.png | 2026-12-08T23:42:05-03:00 · 390×844 |
| E182 | RUN10 | P23 | CA24 | VRED | RUN10/E182-P23-VRED-S31-S32-S33.json | 47ac83c52679, c80815c78f2a, 8bccdc074be2 |
| E183 | RUN10 | P23 | CA25 | VLOG | RUN10/E183-P23-VLOG-S32.txt | c80815c78f2a |
| E184 | RUN10 | P23 | CA25 | VAPI | RUN10/E184-P23-VAPI-DT-3.txt | DT-7B0C8A1A |
| E185 | RUN10 | P24 | CA27 | VUI | RUN10/E185-P24-VUI-sin-permiso.png | 2026-12-08T23:42:09-03:00 · 390×844 |
| E186 | RUN10 | P24 | CA27 | VRED | RUN10/E186-P24-VRED-S31-S32-403.json | 89efebbd8b4d, 41f6ea470cdb |
| E187 | RUN10 | P24 | CA27 | VLOG | RUN10/E187-P24-VLOG-S32-403.txt | 41f6ea470cdb |
| E188 | RUN10 | P24 | CA27 | VAPI | RUN10/E188-P24-VAPI-DT-4.txt | DT-0AD18CAF |
| E189 | RUN21 | P27 | CA29 | VUI | RUN21/E189-P27-VUI-1366x768-index.png | 2026-12-08T23:42:25-03:00 · 1366×768 |
| E190 | RUN21 | P27 | CA29 | VUI | RUN21/E190-P27-VUI-1366x768-tortas.png | 2026-12-08T23:42:26-03:00 · 1366×768 |
| E191 | RUN21 | P27 | CA29 | VUI | RUN21/E191-P27-VUI-1366x768-pide-aqui.png | 2026-12-08T23:42:28-03:00 · 1366×768 |
| E192 | RUN21 | P27 | CA29 | VUI | RUN21/E192-P27-VUI-1366x768-carrito.png | 2026-12-08T23:42:32-03:00 · 1366×768 |
| E193 | RUN21 | P27 | CA29 | VUI | RUN21/E193-P27-VUI-1366x768-checkout.png | 2026-12-08T23:42:34-03:00 · 1366×768 |
| E194 | RUN21 | P27 | CA29 | VUI | RUN21/E194-P27-VUI-1366x768-pago.png | 2026-12-08T23:42:39-03:00 · 1366×768 |
| E195 | RUN21 | P27 | CA29 | VUI | RUN21/E195-P27-VUI-1366x768-mis-pedidos.png | 2026-12-08T23:42:40-03:00 · 1366×768 |
| E196 | RUN21 | P27 | CA29 | VUI | RUN21/E196-P27-VUI-1366x768-registro.png | 2026-12-08T23:42:47-03:00 · 1366×768 |
| E197 | RUN21 | P27 | CA29 | VUI | RUN21/E197-P27-VUI-1366x768-despacho.png | 2026-12-08T23:42:52-03:00 · 1366×768 |
| E198 | RUN21 | P27 | CA29 | VUI | RUN21/E198-P27-VUI-1366x768-ubicacion.png | 2026-12-08T23:42:56-03:00 · 1366×768 |
| E199 | RUN21 | P27 | CA29 | VUI | RUN21/E199-P27-VUI-1366x768-nosotros.png | 2026-12-08T23:43:01-03:00 · 1366×768 |
| E200 | RUN21 | P27 | CA29 | VUI | RUN21/E200-P27-VUI-1366x768-terminos-y-condiciones.png | 2026-12-08T23:43:05-03:00 · 1366×768 |
| E201 | RUN21 | P27 | CA29 | VUI | RUN21/E201-P27-VUI-1366x768-politica-privacidad.png | 2026-12-08T23:43:12-03:00 · 1366×768 |
| E202 | RUN21 | P27 | CA29 | VUI | RUN21/E202-P27-VUI-1366x768-mi-perfil.png | 2026-12-08T23:43:13-03:00 · 1366×768 |
| E203 | RUN21 | P27 | CA29 | VUI | RUN21/E203-P27-VUI-1366x768-panel-despacho.png | 2026-12-08T23:43:15-03:00 · 1366×768 |
| E204 | RUN21 | P27 | CA29 | VUI | RUN21/E204-P27-VUI-1366x768-admin-productos.png | 2026-12-08T23:43:16-03:00 · 1366×768 |
| E205 | RUN21 | P27 | CA29 | VUI | RUN21/E205-P27-VUI-1366x768-reporte-ventas.png | 2026-12-08T23:43:17-03:00 · 1366×768 |
| E206 | RUN21 | P27 | CA29 | VUI | RUN21/E206-P27-VUI-1366x768-modal-acceso.png | 2026-12-08T23:43:23-03:00 · 1366×768 |
| E207 | RUN21 | P27 | CA29 | VUI | RUN21/E207-P27-VUI-1366x768-error-validacion.png | 2026-12-08T23:43:25-03:00 · 1366×768 |
| E208 | RUN21 | P27 | CA29 | VUI | RUN21/E208-P27-VUI-390x844-index.png | 2026-12-08T23:43:28-03:00 · 390×844 |
| E209 | RUN21 | P27 | CA29 | VUI | RUN21/E209-P27-VUI-390x844-tortas.png | 2026-12-08T23:43:30-03:00 · 390×844 |
| E210 | RUN21 | P27 | CA29 | VUI | RUN21/E210-P27-VUI-390x844-pide-aqui.png | 2026-12-08T23:43:32-03:00 · 390×844 |
| E211 | RUN21 | P27 | CA29 | VUI | RUN21/E211-P27-VUI-390x844-carrito.png | 2026-12-08T23:43:34-03:00 · 390×844 |
| E212 | RUN21 | P27 | CA29 | VUI | RUN21/E212-P27-VUI-390x844-checkout.png | 2026-12-08T23:43:35-03:00 · 390×844 |
| E213 | RUN21 | P27 | CA29 | VUI | RUN21/E213-P27-VUI-390x844-pago.png | 2026-12-08T23:43:36-03:00 · 390×844 |
| E214 | RUN21 | P27 | CA29 | VUI | RUN21/E214-P27-VUI-390x844-mis-pedidos.png | 2026-12-08T23:43:38-03:00 · 390×844 |
| E215 | RUN21 | P27 | CA29 | VUI | RUN21/E215-P27-VUI-390x844-registro.png | 2026-12-08T23:43:40-03:00 · 390×844 |
| E216 | RUN21 | P27 | CA29 | VUI | RUN21/E216-P27-VUI-390x844-despacho.png | 2026-12-08T23:43:41-03:00 · 390×844 |
| E217 | RUN21 | P27 | CA29 | VUI | RUN21/E217-P27-VUI-390x844-ubicacion.png | 2026-12-08T23:43:44-03:00 · 390×844 |
| E218 | RUN21 | P27 | CA29 | VUI | RUN21/E218-P27-VUI-390x844-nosotros.png | 2026-12-08T23:43:45-03:00 · 390×844 |
| E219 | RUN21 | P27 | CA29 | VUI | RUN21/E219-P27-VUI-390x844-terminos-y-condiciones.png | 2026-12-08T23:43:47-03:00 · 390×844 |
| E220 | RUN21 | P27 | CA29 | VUI | RUN21/E220-P27-VUI-390x844-politica-privacidad.png | 2026-12-08T23:43:48-03:00 · 390×844 |
| E221 | RUN21 | P27 | CA29 | VUI | RUN21/E221-P27-VUI-390x844-mi-perfil.png | 2026-12-08T23:43:56-03:00 · 390×844 |
| E222 | RUN21 | P27 | CA29 | VUI | RUN21/E222-P27-VUI-390x844-panel-despacho.png | 2026-12-08T23:43:57-03:00 · 390×844 |
| E223 | RUN21 | P27 | CA29 | VUI | RUN21/E223-P27-VUI-390x844-admin-productos.png | 2026-12-08T23:43:59-03:00 · 390×844 |
| E224 | RUN21 | P27 | CA29 | VUI | RUN21/E224-P27-VUI-390x844-reporte-ventas.png | 2026-12-08T23:44:01-03:00 · 390×844 |
| E225 | RUN21 | P27 | CA29 | VUI | RUN21/E225-P27-VUI-390x844-menu-abierto.png | 2026-12-08T23:44:02-03:00 · 390×844 |
| E226 | RUN21 | P27 | CA29 | VUI | RUN21/E226-P27-VUI-390x844-modal-acceso.png | 2026-12-08T23:44:03-03:00 · 390×844 |
| E227 | RUN21 | P27 | CA29 | VUI | RUN21/E227-P27-VUI-390x844-error-validacion.png | 2026-12-08T23:44:12-03:00 · 390×844 |
| E228 | RUN21 | P28 | CA30 | VUI | RUN21/E228-P28-VUI-a-run-invalido.png | 2026-12-08T23:44:14-03:00 · 1366×768 |
| E229 | RUN21 | P28 | CA30 | VUI | RUN21/E229-P28-VUI-b-verificar.png | 2026-12-08T23:44:15-03:00 · 1366×768 |
| E230 | RUN21 | P28 | CA30 | VOUT | RUN21/E230-P28-VOUT-codigo-enmascarado.txt |  |
| E231 | RUN21 | P28 | CA30 | VUI | RUN21/E231-P28-VUI-c-cuenta-activa.png | 2026-12-08T23:44:15-03:00 · 1366×768 |
| E232 | RUN21 | P28 | CA30 | VUI | RUN21/E232-P28-VUI-e-correo-repetido.png | 2026-12-08T23:44:20-03:00 · 1366×768 |
| E233 | RUN21 | P28 | CA30 | VRED | RUN21/E233-P28-VRED-S03-S04.json | 0558a9183b37, 49beec5568b8, 338a77b2bb7e, b4d7ac9f5178 |
| E234 | RUN21 | P29 | CA31 | VAPI | RUN21/E234-P29-VAPI-preparacion.txt |  |
| E235 | RUN21 | P29 | CA31 | VUI | RUN21/E235-P29-VUI-anulado.png | 2026-12-08T23:44:29-03:00 · 1366×768 |
| E236 | RUN21 | P29 | CA31 | VRED | RUN21/E236-P29-VRED-S13.json | 77aa6289296e, 9b26abfa9fb3 |
| E237 | RUN21 | P29 | CA31 | VLOG | RUN21/E237-P29-VLOG-S13.txt | 77aa6289296e |
| E238 | RUN21 | P29 | CA31 | VAPI | RUN21/E238-P29-VAPI-pedido-anulado.txt | DT-5B1926D1 |
| E239 | RUN21 | P29 | CA31 | VAPI | RUN21/E239-P29-VAPI-producto-1.txt |  |
| E240 | RUN21 | P30 | CA32 | VUI | RUN21/E240-P30-VUI-guardado.png | 2026-12-08T23:44:37-03:00 · 1366×768 |
| E241 | RUN21 | P30 | CA32 | VUI | RUN21/E241-P30-VUI-recargado.png | 2026-12-08T23:44:37-03:00 · 1366×768 |
| E242 | RUN21 | P30 | CA32 | VRED | RUN21/E242-P30-VRED-S09.json | bdb0f2d9a6d7 |
| E243 | RUN21 | P30 | CA32 | VLOG | RUN21/E243-P30-VLOG-S09.txt | bdb0f2d9a6d7 |
| E244 | RUN21 | P31 | CA33 | VUI | RUN21/E244-P31-VUI-panel-productos.png | 2026-12-08T23:44:40-03:00 · 1366×768 |
| E245 | RUN21 | P31 | CA33 | VUI | RUN21/E245-P31-VUI-carta.png | 2026-12-08T23:44:41-03:00 · 1366×768 |
| E246 | RUN21 | P31 | CA33 | VRED | RUN21/E246-P31-VRED-S22.json | a01671f8737b |
| E247 | RUN21 | P31 | CA33 | VAPI | RUN21/E247-P31-VAPI-producto-17.txt |  |
| E248 | RUN21 | P31 | CA33 | VAPI | RUN21/E248-P31-VAPI-restauracion.txt |  |
| E249 | RUN21 | P32 | CA34 | VAPI | RUN21/E249-P32-VAPI-preparacion-tres-pedidos.txt |  |
| E250 | RUN21 | P32 | CA34 | VUI | RUN21/E250-P32-VUI-reporte-dia.png | 2026-12-08T23:45:05-03:00 · 1366×768 |
| E251 | RUN21 | P32 | CA34 | VUI | RUN21/E251-P32-VUI-rango-invertido.png | 2026-12-08T23:45:06-03:00 · 1366×768 |
| E252 | RUN21 | P32 | CA34 | VRED | RUN21/E252-P32-VRED-S34.json | 9e2abf690d4e, 43c5c6b8ee94 |
| E253 | RUN21 | P32 | CA34 | VLOG | RUN21/E253-P32-VLOG-S34.txt | 9e2abf690d4e |
| E254 | RUN21 | P33 | CA35 | PYTEST | RUN21/E254-P33-PYTEST-admin-desde-cliente.txt |  |
| E255 | RUN22 | P09 | CA10 | VAPI | RUN22/E255-P09-VAPI-producto-1-antes.txt |  |
| E256 | RUN22 | P09 | CA10 | VUI | RUN22/E256-P09-VUI-fuera-cobertura.png | 2026-12-08T23:54:21-03:00 · 1366×768 |
| E257 | RUN22 | P09 | CA10 | VRED | RUN22/E257-P09-VRED-S10-422.json | 463d95c2b3a2 |
| E258 | RUN22 | P09 | CA10 | VLOG | RUN22/E258-P09-VLOG-S10-422.txt | 463d95c2b3a2 |
| E259 | RUN22 | P09 | CA10 | VAPI | RUN22/E259-P09-VAPI-producto-1-despues.txt |  |
| E260 | RUN22 | P10 | CA10 | VAPI | RUN22/E260-P10-VAPI-producto-9-antes.txt |  |
| E261 | RUN22 | P10 | CA10 | VUI | RUN22/E261-P10-VUI-sin-stock.png | 2026-12-08T23:54:31-03:00 · 1366×768 |
| E262 | RUN22 | P10 | CA10 | VRED | RUN22/E262-P10-VRED-S10-409.json | c7e60ab3c98a |
| E263 | RUN22 | P10 | CA10 | VLOG | RUN22/E263-P10-VLOG-S10-409.txt | c7e60ab3c98a |
| E264 | RUN22 | P10 | CA10 | VAPI | RUN22/E264-P10-VAPI-producto-9-despues.txt |  |
| E265 | RUN22 | P08 | CA09 | VUI | RUN22/E265-P08-VUI-pedido-confirmado.png | 2026-12-08T23:54:38-03:00 · 1366×768 |
| E266 | RUN22 | P08 | CA09 | VRED | RUN22/E266-P08-VRED-S10-201.json | e744721393ae |
| E267 | RUN22 | P08 | CA09 | VLOG | RUN22/E267-P08-VLOG-S10.txt | e744721393ae |
| E268 | RUN22 | P08 | CA09 | VAPI | RUN22/E268-P08-VAPI-pedido.txt | DT-C96A24A0 |
| E269 | RUN22 | P08 | CA09 | VAPI | RUN22/E269-P08-VAPI-producto-1.txt |  |
| E270 | RUN22 | P14 | CA14 | VUI | RUN22/E270-P14-VUI-doble-envio.png | 2026-12-08T23:54:50-03:00 · 1366×768 |
| E271 | RUN22 | P14 | CA14 | VRED | RUN22/E271-P14-VRED-S10.json | 212ff3cb3e8e |
| E272 | RUN22 | P14 | CA14 | VAPI | RUN22/E272-P14-VAPI-S11-cliente1.json |  |
| E273 | RUN22 | P11 | CA11 | VUI | RUN22/E273-P11-VUI-proveedor-de-prueba.png | 2026-12-08T23:54:51-03:00 · 1366×768 |
| E274 | RUN22 | P11 | CA11 | VUI | RUN22/E274-P11-VUI-pago-aprobado.png | 2026-12-08T23:54:51-03:00 · 1366×768 |
| E275 | RUN22 | P11 | CA11 | VUI | RUN22/E275-P11-VUI-boleta.png | 2026-12-08T23:54:52-03:00 · 1366×768 |
| E276 | RUN22 | P11 | CA11 | VOUT | RUN22/E276-P11-VOUT-correo-boleta.txt | DT-C96A24A0 |
| E277 | RUN22 | P11 | CA15 | VUI | RUN22/E277-P11-VUI-pago-recargado.png | 2026-12-08T23:54:53-03:00 · 1366×768 |
| E278 | RUN22 | P11 | CA15 | VUI | RUN22/E278-P11-VUI-mis-pedidos-sesion-nueva.png | 2026-12-08T23:54:58-03:00 · 1366×768 |
| E279 | RUN22 | P11 | CA11 | VRED | RUN22/E279-P11-VRED-S14-S16b-S17.json | e43e6bb1ebde, b2dc34e3fb46 |
| E280 | RUN22 | P11 | CA11 | VLOG | RUN22/E280-P11-VLOG-S16b.txt | b2dc34e3fb46 |
| E281 | RUN22 | P11 | CA11 | VAPI | RUN22/E281-P11-VAPI-pedido-pagado.txt | DT-C96A24A0 |
| E282 | RUN22 | P13 | CA13 | VUI | RUN22/E282-P13-VUI-a-pagado.png | 2026-12-08T23:55:03-03:00 · 1366×768 |
| E283 | RUN22 | P13 | CA13 | VRED | RUN22/E283-P13-VRED-S14-repetidos-y-S16b.json | 1db847cea2de, ecf64c583478, 8ca9f4123f01 |
| E284 | RUN22 | P13 | CA13 | VLOG | RUN22/E284-P13-VLOG-b-duplicado.txt | 8ca9f4123f01 |
| E285 | RUN22 | P13 | CA13 | VAPI | RUN22/E285-P13-VAPI-pedido-a.txt | DT-1406BD6D |
| E286 | RUN22 | P13 | CA13 | VAPI | RUN22/E286-P13-VAPI-pedido-P11.txt | DT-C96A24A0 |
| E287 | RUN22 | P12 | CA12 | VUI | RUN22/E287-P12-VUI-pago-rechazado.png | 2026-12-08T23:55:13-03:00 · 1366×768 |
| E288 | RUN22 | P12 | CA12 | VRED | RUN22/E288-P12-VRED-S16b-rechazo.json | 2124dce221b9 |
| E289 | RUN22 | P12 | CA12 | VLOG | RUN22/E289-P12-VLOG-S16b-rechazo.txt | 2124dce221b9 |
| E290 | RUN22 | P12 | CA12 | VAPI | RUN22/E290-P12-VAPI-pedido.txt | DT-56C4B65B |
| E291 | RUN22 | P15 | CA16 | VUI | RUN22/E291-P15-VUI-payments-detenido.png | 2026-12-08T23:55:26-03:00 · 1366×768 |
| E292 | RUN22 | P15 | CA16 | VRED | RUN22/E292-P15-VRED-S14-502.json | 5f1b65049f90 |
| E293 | RUN22 | P15 | CA16 | VLOG | RUN22/E293-P15-VLOG-S14-502.txt | 5f1b65049f90 |
| E294 | RUN22 | P15 | CA16 | VUI | RUN22/E294-P15-VUI-recuperado.png | 2026-12-08T23:55:33-03:00 · 1366×768 |
| E295 | RUN22 | P15 | CA16 | VAPI | RUN22/E295-P15-VAPI-pedido.txt | DT-8E414963 |
| E296 | RUN22 | P16 | CA17 | PYTEST | RUN22/E296-P16-PYTEST-webhook-alterado.txt |  |
| E297 | RUN22 | P16 | CA17 | VLOG | RUN22/E297-P16-VLOG-S16-gateway.txt |  |
| E298 | RUN23 | P09 | CA10 | VAPI | RUN23/E298-P09-VAPI-producto-1-antes.txt |  |
| E299 | RUN23 | P09 | CA10 | VUI | RUN23/E299-P09-VUI-fuera-cobertura.png | 2026-12-09T00:11:53-03:00 · 1366×768 |
| E300 | RUN23 | P09 | CA10 | VRED | RUN23/E300-P09-VRED-S10-422.json | 5dbe60882973 |
| E301 | RUN23 | P09 | CA10 | VLOG | RUN23/E301-P09-VLOG-S10-422.txt | 5dbe60882973 |
| E302 | RUN23 | P09 | CA10 | VAPI | RUN23/E302-P09-VAPI-producto-1-despues.txt |  |
| E303 | RUN23 | P10 | CA10 | VAPI | RUN23/E303-P10-VAPI-producto-9-antes.txt |  |
| E304 | RUN23 | P10 | CA10 | VUI | RUN23/E304-P10-VUI-sin-stock.png | 2026-12-09T00:12:24-03:00 · 1366×768 |
| E305 | RUN23 | P10 | CA10 | VRED | RUN23/E305-P10-VRED-S10-409.json | 81848454603e |
| E306 | RUN23 | P10 | CA10 | VLOG | RUN23/E306-P10-VLOG-S10-409.txt | 81848454603e |
| E307 | RUN23 | P10 | CA10 | VAPI | RUN23/E307-P10-VAPI-producto-9-despues.txt |  |
| E308 | RUN23 | P08 | CA09 | VUI | RUN23/E308-P08-VUI-pedido-confirmado.png | 2026-12-09T00:12:52-03:00 · 1366×768 |
| E309 | RUN23 | P08 | CA09 | VRED | RUN23/E309-P08-VRED-S10-201.json | 6f64b6108368 |
| E310 | RUN23 | P08 | CA09 | VLOG | RUN23/E310-P08-VLOG-S10.txt | 6f64b6108368 |
| E311 | RUN23 | P08 | CA09 | VAPI | RUN23/E311-P08-VAPI-pedido.txt | DT-DB2C9875 |
| E312 | RUN23 | P08 | CA09 | VAPI | RUN23/E312-P08-VAPI-producto-1.txt |  |
| E313 | RUN23 | P14 | CA14 | VUI | RUN23/E313-P14-VUI-doble-envio.png | 2026-12-09T00:13:20-03:00 · 1366×768 |
| E314 | RUN23 | P14 | CA14 | VRED | RUN23/E314-P14-VRED-S10.json | 9d4e9447d324 |
| E315 | RUN23 | P14 | CA14 | VAPI | RUN23/E315-P14-VAPI-S11-cliente1.json |  |
| E316 | RUN23 | P11 | CA11 | VUI | RUN23/E316-P11-VUI-proveedor-de-prueba.png | 2026-12-09T00:13:31-03:00 · 1366×768 |
| E317 | RUN23 | P11 | CA11 | VUI | RUN23/E317-P11-VUI-pago-aprobado.png | 2026-12-09T00:13:31-03:00 · 1366×768 |
| E318 | RUN23 | P11 | CA11 | VUI | RUN23/E318-P11-VUI-boleta.png | 2026-12-09T00:13:32-03:00 · 1366×768 |
| E319 | RUN23 | P11 | CA11 | VOUT | RUN23/E319-P11-VOUT-correo-boleta.txt | DT-DB2C9875 |
| E320 | RUN23 | P11 | CA15 | VUI | RUN23/E320-P11-VUI-pago-recargado.png | 2026-12-09T00:13:38-03:00 · 1366×768 |
| E321 | RUN23 | P11 | CA15 | VUI | RUN23/E321-P11-VUI-mis-pedidos-sesion-nueva.png | 2026-12-09T00:13:48-03:00 · 1366×768 |
| E322 | RUN23 | P11 | CA11 | VRED | RUN23/E322-P11-VRED-S14-S16b-S17.json | 7c1bcb399c17, 6e8e72587bfd |
| E323 | RUN23 | P11 | CA11 | VLOG | RUN23/E323-P11-VLOG-S16b.txt | 6e8e72587bfd |
| E324 | RUN23 | P11 | CA11 | VAPI | RUN23/E324-P11-VAPI-pedido-pagado.txt | DT-DB2C9875 |
| E325 | RUN23 | P13 | CA13 | VUI | RUN23/E325-P13-VUI-a-pagado.png | 2026-12-09T00:14:03-03:00 · 1366×768 |
| E326 | RUN23 | P13 | CA13 | VRED | RUN23/E326-P13-VRED-S14-repetidos-y-S16b.json | 5549dccbe411, 3f903535b4f5, 5a2af9629f94 |
| E327 | RUN23 | P13 | CA13 | VLOG | RUN23/E327-P13-VLOG-b-duplicado.txt | 5a2af9629f94 |
| E328 | RUN23 | P13 | CA13 | VAPI | RUN23/E328-P13-VAPI-pedido-a.txt | DT-B68C27CA |
| E329 | RUN23 | P13 | CA13 | VAPI | RUN23/E329-P13-VAPI-pedido-P11.txt | DT-DB2C9875 |
| E330 | RUN23 | P12 | CA12 | VUI | RUN23/E330-P12-VUI-pago-rechazado.png | 2026-12-09T00:14:32-03:00 · 1366×768 |
| E331 | RUN23 | P12 | CA12 | VRED | RUN23/E331-P12-VRED-S16b-rechazo.json | e66626bc9898 |
| E332 | RUN23 | P12 | CA12 | VLOG | RUN23/E332-P12-VLOG-S16b-rechazo.txt | e66626bc9898 |
| E333 | RUN23 | P12 | CA12 | VAPI | RUN23/E333-P12-VAPI-pedido.txt | DT-DF3D35F9 |
| E334 | RUN23 | P15 | CA16 | VUI | RUN23/E334-P15-VUI-payments-detenido.png | 2026-12-09T00:14:58-03:00 · 1366×768 |
| E335 | RUN23 | P15 | CA16 | VRED | RUN23/E335-P15-VRED-S14-502.json | ec4394139c65 |
| E336 | RUN23 | P15 | CA16 | VLOG | RUN23/E336-P15-VLOG-S14-502.txt | ec4394139c65 |
| E337 | RUN23 | P15 | CA16 | VUI | RUN23/E337-P15-VUI-recuperado.png | 2026-12-09T00:15:15-03:00 · 1366×768 |
| E338 | RUN23 | P15 | CA16 | VAPI | RUN23/E338-P15-VAPI-pedido.txt | DT-9C3BFCEF |
| E339 | RUN23 | P16 | CA17 | PYTEST | RUN23/E339-P16-PYTEST-webhook-alterado.txt |  |
| E340 | RUN23 | P16 | CA17 | VLOG | RUN23/E340-P16-VLOG-S16-gateway.txt |  |
| E341 | RUN24 | P09 | CA10 | VAPI | RUN24/E341-P09-VAPI-producto-1-antes.txt |  |
| E342 | RUN24 | P09 | CA10 | VUI | RUN24/E342-P09-VUI-fuera-cobertura.png | 2026-12-09T00:15:56-03:00 · 390×844 |
| E343 | RUN24 | P09 | CA10 | VRED | RUN24/E343-P09-VRED-S10-422.json | 1ea20a342007 |
| E344 | RUN24 | P09 | CA10 | VLOG | RUN24/E344-P09-VLOG-S10-422.txt | 1ea20a342007 |
| E345 | RUN24 | P09 | CA10 | VAPI | RUN24/E345-P09-VAPI-producto-1-despues.txt |  |
| E346 | RUN24 | P10 | CA10 | VAPI | RUN24/E346-P10-VAPI-producto-9-antes.txt |  |
| E347 | RUN24 | P10 | CA10 | VUI | RUN24/E347-P10-VUI-sin-stock.png | 2026-12-09T00:16:36-03:00 · 390×844 |
| E348 | RUN24 | P10 | CA10 | VRED | RUN24/E348-P10-VRED-S10-409.json | 5de08c7830e2 |
| E349 | RUN24 | P10 | CA10 | VLOG | RUN24/E349-P10-VLOG-S10-409.txt | 5de08c7830e2 |
| E350 | RUN24 | P10 | CA10 | VAPI | RUN24/E350-P10-VAPI-producto-9-despues.txt |  |
| E351 | RUN24 | P08 | CA09 | VUI | RUN24/E351-P08-VUI-pedido-confirmado.png | 2026-12-09T00:17:10-03:00 · 390×844 |
| E352 | RUN24 | P08 | CA09 | VRED | RUN24/E352-P08-VRED-S10-201.json | 176c4d3276f9 |
| E353 | RUN24 | P08 | CA09 | VLOG | RUN24/E353-P08-VLOG-S10.txt | 176c4d3276f9 |
| E354 | RUN24 | P08 | CA09 | VAPI | RUN24/E354-P08-VAPI-pedido.txt | DT-54DE19BF |
| E355 | RUN24 | P08 | CA09 | VAPI | RUN24/E355-P08-VAPI-producto-1.txt |  |
| E356 | RUN24 | P14 | CA14 | VUI | RUN24/E356-P14-VUI-doble-envio.png | 2026-12-09T00:17:47-03:00 · 390×844 |
| E357 | RUN24 | P14 | CA14 | VRED | RUN24/E357-P14-VRED-S10.json | 9fa4609c4d4f |
| E358 | RUN24 | P14 | CA14 | VAPI | RUN24/E358-P14-VAPI-S11-cliente1.json |  |
| E359 | RUN24 | P11 | CA11 | VUI | RUN24/E359-P11-VUI-proveedor-de-prueba.png | 2026-12-09T00:18:05-03:00 · 390×844 |
| E360 | RUN24 | P11 | CA11 | VUI | RUN24/E360-P11-VUI-pago-aprobado.png | 2026-12-09T00:18:05-03:00 · 390×844 |
| E361 | RUN24 | P11 | CA11 | VUI | RUN24/E361-P11-VUI-boleta.png | 2026-12-09T00:18:06-03:00 · 390×844 |
| E362 | RUN24 | P11 | CA11 | VOUT | RUN24/E362-P11-VOUT-correo-boleta.txt | DT-54DE19BF |
| E363 | RUN24 | P11 | CA15 | VUI | RUN24/E363-P11-VUI-pago-recargado.png | 2026-12-09T00:18:15-03:00 · 390×844 |
| E364 | RUN24 | P11 | CA15 | VUI | RUN24/E364-P11-VUI-mis-pedidos-sesion-nueva.png | 2026-12-09T00:18:28-03:00 · 390×844 |
| E365 | RUN24 | P11 | CA11 | VRED | RUN24/E365-P11-VRED-S14-S16b-S17.json | af02ad910542, 40674b83e625 |
| E366 | RUN24 | P11 | CA11 | VLOG | RUN24/E366-P11-VLOG-S16b.txt | 40674b83e625 |
| E367 | RUN24 | P11 | CA11 | VAPI | RUN24/E367-P11-VAPI-pedido-pagado.txt | DT-54DE19BF |
| E368 | RUN24 | P13 | CA13 | VUI | RUN24/E368-P13-VUI-a-pagado.png | 2026-12-09T00:18:46-03:00 · 390×844 |
| E369 | RUN24 | P13 | CA13 | VRED | RUN24/E369-P13-VRED-S14-repetidos-y-S16b.json | e05172fb3531, 1133dee9407b, c1f4c7333b34 |
| E370 | RUN24 | P13 | CA13 | VLOG | RUN24/E370-P13-VLOG-b-duplicado.txt | c1f4c7333b34 |
| E371 | RUN24 | P13 | CA13 | VAPI | RUN24/E371-P13-VAPI-pedido-a.txt | DT-ED79AF45 |
| E372 | RUN24 | P13 | CA13 | VAPI | RUN24/E372-P13-VAPI-pedido-P11.txt | DT-54DE19BF |
| E373 | RUN24 | P12 | CA12 | VUI | RUN24/E373-P12-VUI-pago-rechazado.png | 2026-12-09T00:19:21-03:00 · 390×844 |
| E374 | RUN24 | P12 | CA12 | VRED | RUN24/E374-P12-VRED-S16b-rechazo.json | ef887ec2b4e8 |
| E375 | RUN24 | P12 | CA12 | VLOG | RUN24/E375-P12-VLOG-S16b-rechazo.txt | ef887ec2b4e8 |
| E376 | RUN24 | P12 | CA12 | VAPI | RUN24/E376-P12-VAPI-pedido.txt | DT-6C737C96 |
| E377 | RUN24 | P15 | CA16 | VUI | RUN24/E377-P15-VUI-payments-detenido.png | 2026-12-09T00:19:55-03:00 · 390×844 |
| E378 | RUN24 | P15 | CA16 | VRED | RUN24/E378-P15-VRED-S14-502.json | efe70f6cf38d |
| E379 | RUN24 | P15 | CA16 | VLOG | RUN24/E379-P15-VLOG-S14-502.txt | efe70f6cf38d |
| E380 | RUN24 | P15 | CA16 | VUI | RUN24/E380-P15-VUI-recuperado.png | 2026-12-09T00:20:16-03:00 · 390×844 |
| E381 | RUN24 | P15 | CA16 | VAPI | RUN24/E381-P15-VAPI-pedido.txt | DT-05E4CE4E |
| E382 | RUN25 | P17 | CA18 | VUI | RUN25/E382-P17-VUI-mis-pedidos.png | 2026-12-09T00:20:34-03:00 · 1366×768 |
| E383 | RUN25 | P17 | CA18 | VRED | RUN25/E383-P17-VRED-G01-miHistorial.json | 2081485ef881 |
| E384 | RUN25 | P17 | CA18 | VLOG | RUN25/E384-P17-VLOG-G01.txt | 2081485ef881 |
| E385 | RUN25 | P17 | CA18 | VAPI | RUN25/E385-P17-VAPI-DT-1.txt | DT-BA601A96 |
| E386 | RUN25 | P17 | CA18 | VAPI | RUN25/E386-P17-VAPI-DT-2.txt | DT-82E94596 |
| E387 | RUN25 | P18 | CA19 | VUI | RUN25/E387-P18-VUI-pedido-ajeno.png | 2026-12-09T00:20:40-03:00 · 1366×768 |
| E388 | RUN25 | P18 | CA19 | VRED | RUN25/E388-P18-VRED-G01-y-S12.json | 337bce674e6a, e41a0aaeeefe |
| E389 | RUN25 | P18 | CA19 | VLOG | RUN25/E389-P18-VLOG-G01.txt | 337bce674e6a |
| E390 | RUN25 | P18 | CA19 | VAPI | RUN25/E390-P18-VAPI-DT-1.txt | DT-BA601A96 |
| E391 | RUN25 | P19 | CA21 | VUI | RUN25/E391-P19-VUI-payments-detenido.png | 2026-12-09T00:20:51-03:00 · 1366×768 |
| E392 | RUN25 | P19 | CA21 | VRED | RUN25/E392-P19-VRED-G01-advertencias.json | 5294828c5120 |
| E393 | RUN25 | P19 | CA21 | VLOG | RUN25/E393-P19-VLOG-G01.txt | 5294828c5120 |
| E394 | RUN25 | P19 | CA21 | VUI | RUN25/E394-P19-VUI-recuperado.png | 2026-12-09T00:20:58-03:00 · 1366×768 |
| E395 | RUN25 | P20 | CA22 | VRED | RUN25/E395-P20-VRED-G01-profundidad-6.json | 1df5dfb05e61 |
| E396 | RUN25 | P20 | CA22 | VLOG | RUN25/E396-P20-VLOG-G01.txt | 6cf911f6c760 |
| E397 | RUN25 | P21 | CA23 | VUI | RUN25/E397-P21-VUI-sin-sesion.png | 2026-12-09T00:20:59-03:00 · 1366×768 |
| E398 | RUN25 | P21 | CA23 | VRED | RUN25/E398-P21-VRED-G01-401.json | e8e688690044 |
| E399 | RUN25 | P21 | CA23 | VLOG | RUN25/E399-P21-VLOG-G01-401.txt | e8e688690044 |
| E400 | RUN25 | P22 | CA20 | VRED | RUN25/E400-P22-VRED-G01-por-rol.json | 6baccd6766f4 |
| E401 | RUN25 | P22 | CA20 | VLOG | RUN25/E401-P22-VLOG-G01-cliente.txt | 6baccd6766f4 |
| E402 | RUN25 | P22 | CA20 | VLOG | RUN25/E402-P22-VLOG-G01-despacho.txt | 60a8439bcb9c |
| E403 | RUN26 | P17 | CA18 | VUI | RUN26/E403-P17-VUI-mis-pedidos.png | 2026-12-09T00:21:17-03:00 · 390×844 |
| E404 | RUN26 | P17 | CA18 | VRED | RUN26/E404-P17-VRED-G01-miHistorial.json | 950f5984da61 |
| E405 | RUN26 | P17 | CA18 | VLOG | RUN26/E405-P17-VLOG-G01.txt | 950f5984da61 |
| E406 | RUN26 | P17 | CA18 | VAPI | RUN26/E406-P17-VAPI-DT-1.txt | DT-395AA5AE |
| E407 | RUN26 | P17 | CA18 | VAPI | RUN26/E407-P17-VAPI-DT-2.txt | DT-4E5D2E22 |
| E408 | RUN26 | P18 | CA19 | VUI | RUN26/E408-P18-VUI-pedido-ajeno.png | 2026-12-09T00:21:24-03:00 · 390×844 |
| E409 | RUN26 | P18 | CA19 | VRED | RUN26/E409-P18-VRED-G01-y-S12.json | 230772cf2e71, 4b5061c2aba5 |
| E410 | RUN26 | P18 | CA19 | VLOG | RUN26/E410-P18-VLOG-G01.txt | 230772cf2e71 |
| E411 | RUN26 | P18 | CA19 | VAPI | RUN26/E411-P18-VAPI-DT-1.txt | DT-395AA5AE |
| E412 | RUN26 | P19 | CA21 | VUI | RUN26/E412-P19-VUI-payments-detenido.png | 2026-12-09T00:21:35-03:00 · 390×844 |
| E413 | RUN26 | P19 | CA21 | VRED | RUN26/E413-P19-VRED-G01-advertencias.json | af634e68ab7d |
| E414 | RUN26 | P19 | CA21 | VLOG | RUN26/E414-P19-VLOG-G01.txt | af634e68ab7d |
| E415 | RUN26 | P19 | CA21 | VUI | RUN26/E415-P19-VUI-recuperado.png | 2026-12-09T00:21:41-03:00 · 390×844 |
| E416 | RUN26 | P21 | CA23 | VUI | RUN26/E416-P21-VUI-sin-sesion.png | 2026-12-09T00:21:42-03:00 · 390×844 |
| E417 | RUN26 | P21 | CA23 | VRED | RUN26/E417-P21-VRED-G01-401.json | a654cf152db4 |
| E418 | RUN26 | P21 | CA23 | VLOG | RUN26/E418-P21-VLOG-G01-401.txt | a654cf152db4 |
| E419 | RUN27 | P23 | CA24 | VUI | RUN27/E419-P23-VUI-panel-por-llegada.png | 2026-12-09T00:22:03-03:00 · 1366×768 |
| E420 | RUN27 | P23 | CA25 | VUI | RUN27/E420-P23-VUI-avanzado.png | 2026-12-09T00:22:05-03:00 · 1366×768 |
| E421 | RUN27 | P23 | CA25 | VUI | RUN27/E421-P23-VUI-orden-de-despacho.png | 2026-12-09T00:22:06-03:00 · 1366×768 |
| E422 | RUN27 | P23 | CA25 | VUI | RUN27/E422-P23-VUI-vista-cliente.png | 2026-12-09T00:22:07-03:00 · 1366×768 |
| E423 | RUN27 | P23 | CA24 | VRED | RUN27/E423-P23-VRED-S31-S32-S33.json | 394ce4ce1f43, 5cb98a29532b, 004db7466fc6 |
| E424 | RUN27 | P23 | CA25 | VLOG | RUN27/E424-P23-VLOG-S32.txt | 5cb98a29532b |
| E425 | RUN27 | P23 | CA25 | VAPI | RUN27/E425-P23-VAPI-DT-3.txt | DT-890DC9C4 |
| E426 | RUN27 | P24 | CA27 | VUI | RUN27/E426-P24-VUI-sin-permiso.png | 2026-12-09T00:22:11-03:00 · 1366×768 |
| E427 | RUN27 | P24 | CA27 | VRED | RUN27/E427-P24-VRED-S31-S32-403.json | 3bd39b4646aa, 1924a5c3cd2e |
| E428 | RUN27 | P24 | CA27 | VLOG | RUN27/E428-P24-VLOG-S32-403.txt | 1924a5c3cd2e |
| E429 | RUN27 | P24 | CA27 | VAPI | RUN27/E429-P24-VAPI-DT-4.txt | DT-5674643B |
| E430 | RUN27 | P25 | CA26 | VRED | RUN27/E430-P25-VRED-S32-S33-409.json | f6509e30970f, 6090679b350f |
| E431 | RUN27 | P25 | CA26 | VLOG | RUN27/E431-P25-VLOG-S32-409.txt | f6509e30970f |
| E432 | RUN27 | P25 | CA26 | VLOG | RUN27/E432-P25-VLOG-S33-409.txt | 6090679b350f |
| E433 | RUN27 | P25 | CA26 | VAPI | RUN27/E433-P25-VAPI-DT-4.txt | DT-5674643B |
| E434 | RUN28 | P23 | CA24 | VUI | RUN28/E434-P23-VUI-panel-por-llegada.png | 2026-12-09T00:22:39-03:00 · 390×844 |
| E435 | RUN28 | P23 | CA25 | VUI | RUN28/E435-P23-VUI-avanzado.png | 2026-12-09T00:22:41-03:00 · 390×844 |
| E436 | RUN28 | P23 | CA25 | VUI | RUN28/E436-P23-VUI-orden-de-despacho.png | 2026-12-09T00:22:42-03:00 · 390×844 |
| E437 | RUN28 | P23 | CA25 | VUI | RUN28/E437-P23-VUI-vista-cliente.png | 2026-12-09T00:22:43-03:00 · 390×844 |
| E438 | RUN28 | P23 | CA24 | VRED | RUN28/E438-P23-VRED-S31-S32-S33.json | b24485aa36c5, 40a4ed134697, c22b579817d8 |
| E439 | RUN28 | P23 | CA25 | VLOG | RUN28/E439-P23-VLOG-S32.txt | 40a4ed134697 |
| E440 | RUN28 | P23 | CA25 | VAPI | RUN28/E440-P23-VAPI-DT-3.txt | DT-8EE7C264 |
| E441 | RUN28 | P24 | CA27 | VUI | RUN28/E441-P24-VUI-sin-permiso.png | 2026-12-09T00:22:47-03:00 · 390×844 |
| E442 | RUN28 | P24 | CA27 | VRED | RUN28/E442-P24-VRED-S31-S32-403.json | 7076e802198a, 098d16c36268 |
| E443 | RUN28 | P24 | CA27 | VLOG | RUN28/E443-P24-VLOG-S32-403.txt | 098d16c36268 |
| E444 | RUN28 | P24 | CA27 | VAPI | RUN28/E444-P24-VAPI-DT-4.txt | DT-654E2F94 |
| E445 | RUN11 | P01 | CA01 | VUI | RUN11/E445-P01-VUI-carta.png | 2026-12-09T01:30:10-03:00 · 1366×768 |
| E446 | RUN11 | P01 | CA01 | VUI | RUN11/E446-P01-VUI-carta-completa.png | 2026-12-09T01:30:11-03:00 · 1366×768 |
| E447 | RUN11 | P01 | CA01 | VRED | RUN11/E447-P01-VRED-S01.json | d63e5dfc2f15 |
| E448 | RUN11 | P01 | CA01 | VLOG | RUN11/E448-P01-VLOG-S01.txt | d63e5dfc2f15 |
| E449 | RUN11 | P01 | CA01 | VAPI | RUN11/E449-P01-VAPI-tres-productos.txt |  |
| E450 | RUN11 | P02 | CA02 | VAPI | RUN11/E450-P02-VAPI-preparacion-S22.txt | 583fca169a71 |
| E451 | RUN11 | P02 | CA02 | VUI | RUN11/E451-P02-VUI-agotado.png | 2026-12-09T01:30:18-03:00 · 1366×768 |
| E452 | RUN11 | P02 | CA02 | VUI | RUN11/E452-P02-VUI-carta.png | 2026-12-09T01:30:18-03:00 · 1366×768 |
| E453 | RUN11 | P02 | CA02 | VRED | RUN11/E453-P02-VRED-S01-item17.json | b9a81aeed19d |
| E454 | RUN11 | P02 | CA02 | VLOG | RUN11/E454-P02-VLOG-S22-preparacion.txt | 583fca169a71 |
| E455 | RUN11 | P02 | CA02 | VAPI | RUN11/E455-P02-VAPI-restauracion.txt | 5853cbf37a78 |
| E456 | RUN11 | P03 | CA03 | VUI | RUN11/E456-P03-VUI-b-inventory-detenido.png | 2026-12-09T01:30:27-03:00 · 1366×768 |
| E457 | RUN11 | P03 | CA03 | VRED | RUN11/E457-P03-VRED-b-502.json | 0893b63da62f |
| E458 | RUN11 | P03 | CA03 | VLOG | RUN11/E458-P03-VLOG-b-502.txt | 0893b63da62f |
| E459 | RUN11 | P03 | CA03 | VUI | RUN11/E459-P03-VUI-b-recuperado.png | 2026-12-09T01:30:31-03:00 · 1366×768 |
| E460 | RUN11 | P03 | CA03 | VUI | RUN11/E460-P03-VUI-a-inventory-demorado.png | 2026-12-09T01:31:28-03:00 · 1366×768 |
| E461 | RUN11 | P03 | CA03 | VRED | RUN11/E461-P03-VRED-a-504.json | 61f0bead8a97 |
| E462 | RUN11 | P03 | CA03 | VLOG | RUN11/E462-P03-VLOG-a-504.txt | 61f0bead8a97 |
| E463 | RUN11 | P03 | CA03 | VUI | RUN11/E463-P03-VUI-a-recuperado.png | 2026-12-09T01:31:36-03:00 · 1366×768 |
| E464 | RUN12 | P01 | CA01 | VUI | RUN12/E464-P01-VUI-carta.png | 2026-12-09T01:31:48-03:00 · 390×844 |
| E465 | RUN12 | P01 | CA01 | VUI | RUN12/E465-P01-VUI-carta-completa.png | 2026-12-09T01:31:49-03:00 · 390×844 |
| E466 | RUN12 | P01 | CA01 | VRED | RUN12/E466-P01-VRED-S01.json | 97db0ea291a9 |
| E467 | RUN12 | P01 | CA01 | VLOG | RUN12/E467-P01-VLOG-S01.txt | 97db0ea291a9 |
| E468 | RUN12 | P01 | CA01 | VAPI | RUN12/E468-P01-VAPI-tres-productos.txt |  |
| E469 | RUN12 | P02 | CA02 | VAPI | RUN12/E469-P02-VAPI-preparacion-S22.txt | 8662dca58007 |
| E470 | RUN12 | P02 | CA02 | VUI | RUN12/E470-P02-VUI-agotado.png | 2026-12-09T01:31:56-03:00 · 390×844 |
| E471 | RUN12 | P02 | CA02 | VUI | RUN12/E471-P02-VUI-carta.png | 2026-12-09T01:31:56-03:00 · 390×844 |
| E472 | RUN12 | P02 | CA02 | VRED | RUN12/E472-P02-VRED-S01-item17.json | 8d66c9169d65 |
| E473 | RUN12 | P02 | CA02 | VLOG | RUN12/E473-P02-VLOG-S22-preparacion.txt | 8662dca58007 |
| E474 | RUN12 | P02 | CA02 | VAPI | RUN12/E474-P02-VAPI-restauracion.txt | 8fc906d76f32 |
| E475 | RUN12 | P03 | CA03 | VUI | RUN12/E475-P03-VUI-b-inventory-detenido.png | 2026-12-09T01:32:05-03:00 · 390×844 |
| E476 | RUN12 | P03 | CA03 | VRED | RUN12/E476-P03-VRED-b-502.json | 2e55ab580a5a |
| E477 | RUN12 | P03 | CA03 | VLOG | RUN12/E477-P03-VLOG-b-502.txt | 2e55ab580a5a |
| E478 | RUN12 | P03 | CA03 | VUI | RUN12/E478-P03-VUI-b-recuperado.png | 2026-12-09T01:32:09-03:00 · 390×844 |
| E479 | RUN12 | P03 | CA03 | VUI | RUN12/E479-P03-VUI-a-inventory-demorado.png | 2026-12-09T01:33:06-03:00 · 390×844 |
| E480 | RUN12 | P03 | CA03 | VRED | RUN12/E480-P03-VRED-a-504.json | d64692f764d7 |
| E481 | RUN12 | P03 | CA03 | VLOG | RUN12/E481-P03-VLOG-a-504.txt | d64692f764d7 |
| E482 | RUN12 | P03 | CA03 | VUI | RUN12/E482-P03-VUI-a-recuperado.png | 2026-12-09T01:33:15-03:00 · 390×844 |
| E483 | RUN13 | P04 | CA05 | VUI | RUN13/E483-P04-VUI-sesion-iniciada.png | 2026-12-09T01:33:27-03:00 · 1366×768 |
| E484 | RUN13 | P04 | CA05 | VUI | RUN13/E484-P04-VUI-consola.txt |  |
| E485 | RUN13 | P04 | CA05 | VUI | RUN13/E485-P04-VUI-tras-recargar.png | 2026-12-09T01:33:30-03:00 · 1366×768 |
| E486 | RUN13 | P04 | CA05 | VRED | RUN13/E486-P04-VRED-S05-S06.json | 45fc4dc45322, 93b8e0e6c825 |
| E487 | RUN13 | P04 | CA05 | VLOG | RUN13/E487-P04-VLOG-S05.txt | 45fc4dc45322 |
| E488 | RUN13 | P05 | CA06 | VUI | RUN13/E488-P05-VUI-clave-incorrecta.png | 2026-12-09T01:33:33-03:00 · 1366×768 |
| E489 | RUN13 | P05 | CA06 | VRED | RUN13/E489-P05-VRED-S05-S06.json | 91944ddfe868, f692f42d213c |
| E490 | RUN13 | P05 | CA06 | VLOG | RUN13/E490-P05-VLOG-S05-401.txt | 91944ddfe868 |
| E491 | RUN13 | P07 | CA08 | VUI | RUN13/E491-P07-VUI-sesion-cerrada.png | 2026-12-09T01:33:38-03:00 · 1366×768 |
| E492 | RUN13 | P07 | CA08 | VRED | RUN13/E492-P07-VRED-S07-S06.json | 9f572e36fb79, e494666da3cd |
| E493 | RUN13 | P07 | CA08 | VLOG | RUN13/E493-P07-VLOG-S07.txt | 9f572e36fb79 |
| E494 | RUN14 | P04 | CA05 | VUI | RUN14/E494-P04-VUI-sesion-iniciada.png | 2026-12-09T01:33:51-03:00 · 390×844 |
| E495 | RUN14 | P04 | CA05 | VUI | RUN14/E495-P04-VUI-consola.txt |  |
| E496 | RUN14 | P04 | CA05 | VUI | RUN14/E496-P04-VUI-tras-recargar.png | 2026-12-09T01:33:53-03:00 · 390×844 |
| E497 | RUN14 | P04 | CA05 | VRED | RUN14/E497-P04-VRED-S05-S06.json | e2e9d0007e4a, 5bafe603318e |
| E498 | RUN14 | P04 | CA05 | VLOG | RUN14/E498-P04-VLOG-S05.txt | e2e9d0007e4a |
| E499 | RUN14 | P05 | CA06 | VUI | RUN14/E499-P05-VUI-clave-incorrecta.png | 2026-12-09T01:33:57-03:00 · 390×844 |
| E500 | RUN14 | P05 | CA06 | VRED | RUN14/E500-P05-VRED-S05-S06.json | b681c5b09c80, 61d62b75c9b4 |
| E501 | RUN14 | P05 | CA06 | VLOG | RUN14/E501-P05-VLOG-S05-401.txt | b681c5b09c80 |
| E502 | RUN14 | P07 | CA08 | VUI | RUN14/E502-P07-VUI-sesion-cerrada.png | 2026-12-09T01:34:02-03:00 · 390×844 |
| E503 | RUN14 | P07 | CA08 | VRED | RUN14/E503-P07-VRED-S07-S06.json | 61b400bb24a3, d3ef97fea7b5 |
| E504 | RUN14 | P07 | CA08 | VLOG | RUN14/E504-P07-VLOG-S07.txt | 61b400bb24a3 |
| E505 | RUN15 | P09 | CA10 | VAPI | RUN15/E505-P09-VAPI-producto-1-antes.txt |  |
| E506 | RUN15 | P09 | CA10 | VUI | RUN15/E506-P09-VUI-fuera-cobertura.png | 2026-12-09T01:34:22-03:00 · 1366×768 |
| E507 | RUN15 | P09 | CA10 | VRED | RUN15/E507-P09-VRED-S10-422.json | d3e97a34ec6f |
| E508 | RUN15 | P09 | CA10 | VLOG | RUN15/E508-P09-VLOG-S10-422.txt | d3e97a34ec6f |
| E509 | RUN15 | P09 | CA10 | VAPI | RUN15/E509-P09-VAPI-producto-1-despues.txt |  |
| E510 | RUN15 | P10 | CA10 | VAPI | RUN15/E510-P10-VAPI-producto-9-antes.txt |  |
| E511 | RUN15 | P10 | CA10 | VUI | RUN15/E511-P10-VUI-sin-stock.png | 2026-12-09T01:34:33-03:00 · 1366×768 |
| E512 | RUN15 | P10 | CA10 | VRED | RUN15/E512-P10-VRED-S10-409.json | 43b21fc2bfa7 |
| E513 | RUN15 | P10 | CA10 | VLOG | RUN15/E513-P10-VLOG-S10-409.txt | 43b21fc2bfa7 |
| E514 | RUN15 | P10 | CA10 | VAPI | RUN15/E514-P10-VAPI-producto-9-despues.txt |  |
| E515 | RUN15 | P08 | CA09 | VUI | RUN15/E515-P08-VUI-pedido-confirmado.png | 2026-12-09T01:34:40-03:00 · 1366×768 |
| E516 | RUN15 | P08 | CA09 | VRED | RUN15/E516-P08-VRED-S10-201.json | 8b22e44135dd |
| E517 | RUN15 | P08 | CA09 | VLOG | RUN15/E517-P08-VLOG-S10.txt | 8b22e44135dd |
| E518 | RUN15 | P08 | CA09 | VAPI | RUN15/E518-P08-VAPI-pedido.txt | DT-1251E7EE |
| E519 | RUN15 | P08 | CA09 | VAPI | RUN15/E519-P08-VAPI-producto-1.txt |  |
| E520 | RUN15 | P14 | CA14 | VUI | RUN15/E520-P14-VUI-doble-envio.png | 2026-12-09T01:34:52-03:00 · 1366×768 |
| E521 | RUN15 | P14 | CA14 | VRED | RUN15/E521-P14-VRED-S10.json | c67091cb78af |
| E522 | RUN15 | P14 | CA14 | VAPI | RUN15/E522-P14-VAPI-S11-cliente1.json |  |
| E523 | RUN15 | P11 | CA11 | VUI | RUN15/E523-P11-VUI-proveedor-de-prueba.png | 2026-12-09T01:34:53-03:00 · 1366×768 |
| E524 | RUN15 | P11 | CA11 | VUI | RUN15/E524-P11-VUI-pago-aprobado.png | 2026-12-09T01:34:53-03:00 · 1366×768 |
| E525 | RUN15 | P11 | CA11 | VUI | RUN15/E525-P11-VUI-boleta.png | 2026-12-09T01:34:53-03:00 · 1366×768 |
| E526 | RUN15 | P11 | CA11 | VOUT | RUN15/E526-P11-VOUT-correo-boleta.txt | DT-1251E7EE |
| E527 | RUN15 | P11 | CA15 | VUI | RUN15/E527-P11-VUI-pago-recargado.png | 2026-12-09T01:34:55-03:00 · 1366×768 |
| E528 | RUN15 | P11 | CA15 | VUI | RUN15/E528-P11-VUI-mis-pedidos-sesion-nueva.png | 2026-12-09T01:35:00-03:00 · 1366×768 |
| E529 | RUN15 | P11 | CA11 | VRED | RUN15/E529-P11-VRED-S14-S16b-S17.json | 94ea9b8f1946, b2852c2dc124 |
| E530 | RUN15 | P11 | CA11 | VLOG | RUN15/E530-P11-VLOG-S16b.txt | b2852c2dc124 |
| E531 | RUN15 | P11 | CA11 | VAPI | RUN15/E531-P11-VAPI-pedido-pagado.txt | DT-1251E7EE |
| E532 | RUN15 | P13 | CA13 | VUI | RUN15/E532-P13-VUI-a-pagado.png | 2026-12-09T01:35:05-03:00 · 1366×768 |
| E533 | RUN15 | P13 | CA13 | VRED | RUN15/E533-P13-VRED-S14-repetidos-y-S16b.json | 9c5f5b56742f, 44cdcce5c158, 78be9066d405 |
| E534 | RUN15 | P13 | CA13 | VLOG | RUN15/E534-P13-VLOG-b-duplicado.txt | 78be9066d405 |
| E535 | RUN15 | P13 | CA13 | VAPI | RUN15/E535-P13-VAPI-pedido-a.txt | DT-96A97989 |
| E536 | RUN15 | P13 | CA13 | VAPI | RUN15/E536-P13-VAPI-pedido-P11.txt | DT-1251E7EE |
| E537 | RUN15 | P12 | CA12 | VUI | RUN15/E537-P12-VUI-pago-rechazado.png | 2026-12-09T01:35:15-03:00 · 1366×768 |
| E538 | RUN15 | P12 | CA12 | VRED | RUN15/E538-P12-VRED-S16b-rechazo.json | 98c4046f6090 |
| E539 | RUN15 | P12 | CA12 | VLOG | RUN15/E539-P12-VLOG-S16b-rechazo.txt | 98c4046f6090 |
| E540 | RUN15 | P12 | CA12 | VAPI | RUN15/E540-P12-VAPI-pedido.txt | DT-98D27B6D |
| E541 | RUN15 | P15 | CA16 | VUI | RUN15/E541-P15-VUI-payments-detenido.png | 2026-12-09T01:35:28-03:00 · 1366×768 |
| E542 | RUN15 | P15 | CA16 | VRED | RUN15/E542-P15-VRED-S14-502.json | fff125e6f323 |
| E543 | RUN15 | P15 | CA16 | VLOG | RUN15/E543-P15-VLOG-S14-502.txt | fff125e6f323 |
| E544 | RUN15 | P15 | CA16 | VUI | RUN15/E544-P15-VUI-recuperado.png | 2026-12-09T01:35:36-03:00 · 1366×768 |
| E545 | RUN15 | P15 | CA16 | VAPI | RUN15/E545-P15-VAPI-pedido.txt | DT-D5E0A9D1 |
| E546 | RUN15 | P16 | CA17 | PYTEST | RUN15/E546-P16-PYTEST-webhook-alterado.txt |  |
| E547 | RUN15 | P16 | CA17 | VLOG | RUN15/E547-P16-VLOG-S16-gateway.txt |  |
| E548 | RUN16 | P09 | CA10 | VAPI | RUN16/E548-P09-VAPI-producto-1-antes.txt |  |
| E549 | RUN16 | P09 | CA10 | VUI | RUN16/E549-P09-VUI-fuera-cobertura.png | 2026-12-09T01:36:00-03:00 · 390×844 |
| E550 | RUN16 | P09 | CA10 | VRED | RUN16/E550-P09-VRED-S10-422.json | 1ef6d373e1c5 |
| E551 | RUN16 | P09 | CA10 | VLOG | RUN16/E551-P09-VLOG-S10-422.txt | 1ef6d373e1c5 |
| E552 | RUN16 | P09 | CA10 | VAPI | RUN16/E552-P09-VAPI-producto-1-despues.txt |  |
| E553 | RUN16 | P10 | CA10 | VAPI | RUN16/E553-P10-VAPI-producto-9-antes.txt |  |
| E554 | RUN16 | P10 | CA10 | VUI | RUN16/E554-P10-VUI-sin-stock.png | 2026-12-09T01:36:10-03:00 · 390×844 |
| E555 | RUN16 | P10 | CA10 | VRED | RUN16/E555-P10-VRED-S10-409.json | e285435d8aca |
| E556 | RUN16 | P10 | CA10 | VLOG | RUN16/E556-P10-VLOG-S10-409.txt | e285435d8aca |
| E557 | RUN16 | P10 | CA10 | VAPI | RUN16/E557-P10-VAPI-producto-9-despues.txt |  |
| E558 | RUN16 | P08 | CA09 | VUI | RUN16/E558-P08-VUI-pedido-confirmado.png | 2026-12-09T01:36:18-03:00 · 390×844 |
| E559 | RUN16 | P08 | CA09 | VRED | RUN16/E559-P08-VRED-S10-201.json | dd7fe766035c |
| E560 | RUN16 | P08 | CA09 | VLOG | RUN16/E560-P08-VLOG-S10.txt | dd7fe766035c |
| E561 | RUN16 | P08 | CA09 | VAPI | RUN16/E561-P08-VAPI-pedido.txt | DT-0C675AE2 |
| E562 | RUN16 | P08 | CA09 | VAPI | RUN16/E562-P08-VAPI-producto-1.txt |  |
| E563 | RUN16 | P14 | CA14 | VUI | RUN16/E563-P14-VUI-doble-envio.png | 2026-12-09T01:36:29-03:00 · 390×844 |
| E564 | RUN16 | P14 | CA14 | VRED | RUN16/E564-P14-VRED-S10.json | 0b3924d40c5d |
| E565 | RUN16 | P14 | CA14 | VAPI | RUN16/E565-P14-VAPI-S11-cliente1.json |  |
| E566 | RUN16 | P11 | CA11 | VUI | RUN16/E566-P11-VUI-proveedor-de-prueba.png | 2026-12-09T01:36:30-03:00 · 390×844 |
| E567 | RUN16 | P11 | CA11 | VUI | RUN16/E567-P11-VUI-pago-aprobado.png | 2026-12-09T01:36:31-03:00 · 390×844 |
| E568 | RUN16 | P11 | CA11 | VUI | RUN16/E568-P11-VUI-boleta.png | 2026-12-09T01:36:31-03:00 · 390×844 |
| E569 | RUN16 | P11 | CA11 | VOUT | RUN16/E569-P11-VOUT-correo-boleta.txt | DT-0C675AE2 |
| E570 | RUN16 | P11 | CA15 | VUI | RUN16/E570-P11-VUI-pago-recargado.png | 2026-12-09T01:36:32-03:00 · 390×844 |
| E571 | RUN16 | P11 | CA15 | VUI | RUN16/E571-P11-VUI-mis-pedidos-sesion-nueva.png | 2026-12-09T01:36:38-03:00 · 390×844 |
| E572 | RUN16 | P11 | CA11 | VRED | RUN16/E572-P11-VRED-S14-S16b-S17.json | b8127339dfc3, b41feb138449 |
| E573 | RUN16 | P11 | CA11 | VLOG | RUN16/E573-P11-VLOG-S16b.txt | b41feb138449 |
| E574 | RUN16 | P11 | CA11 | VAPI | RUN16/E574-P11-VAPI-pedido-pagado.txt | DT-0C675AE2 |
| E575 | RUN16 | P13 | CA13 | VUI | RUN16/E575-P13-VUI-a-pagado.png | 2026-12-09T01:36:43-03:00 · 390×844 |
| E576 | RUN16 | P13 | CA13 | VRED | RUN16/E576-P13-VRED-S14-repetidos-y-S16b.json | af83d2a18725, 86336f15d9e4, 3ab6ba714f43 |
| E577 | RUN16 | P13 | CA13 | VLOG | RUN16/E577-P13-VLOG-b-duplicado.txt | 3ab6ba714f43 |
| E578 | RUN16 | P13 | CA13 | VAPI | RUN16/E578-P13-VAPI-pedido-a.txt | DT-2CA0DAC8 |
| E579 | RUN16 | P13 | CA13 | VAPI | RUN16/E579-P13-VAPI-pedido-P11.txt | DT-0C675AE2 |
| E580 | RUN16 | P12 | CA12 | VUI | RUN16/E580-P12-VUI-pago-rechazado.png | 2026-12-09T01:36:53-03:00 · 390×844 |
| E581 | RUN16 | P12 | CA12 | VRED | RUN16/E581-P12-VRED-S16b-rechazo.json | e46788d06ae7 |
| E582 | RUN16 | P12 | CA12 | VLOG | RUN16/E582-P12-VLOG-S16b-rechazo.txt | e46788d06ae7 |
| E583 | RUN16 | P12 | CA12 | VAPI | RUN16/E583-P12-VAPI-pedido.txt | DT-19DBDD3B |
| E584 | RUN16 | P15 | CA16 | VUI | RUN16/E584-P15-VUI-payments-detenido.png | 2026-12-09T01:37:06-03:00 · 390×844 |
| E585 | RUN16 | P15 | CA16 | VRED | RUN16/E585-P15-VRED-S14-502.json | a77abb22b2ca |
| E586 | RUN16 | P15 | CA16 | VLOG | RUN16/E586-P15-VLOG-S14-502.txt | a77abb22b2ca |
| E587 | RUN16 | P15 | CA16 | VUI | RUN16/E587-P15-VUI-recuperado.png | 2026-12-09T01:37:14-03:00 · 390×844 |
| E588 | RUN16 | P15 | CA16 | VAPI | RUN16/E588-P15-VAPI-pedido.txt | DT-2D5B6928 |
| E589 | RUN17 | P17 | CA18 | VUI | RUN17/E589-P17-VUI-mis-pedidos.png | 2026-12-09T01:37:33-03:00 · 1366×768 |
| E590 | RUN17 | P17 | CA18 | VRED | RUN17/E590-P17-VRED-G01-miHistorial.json | a6a98c52914c |
| E591 | RUN17 | P17 | CA18 | VLOG | RUN17/E591-P17-VLOG-G01.txt | a6a98c52914c |
| E592 | RUN17 | P17 | CA18 | VAPI | RUN17/E592-P17-VAPI-DT-1.txt | DT-BDB16097 |
| E593 | RUN17 | P17 | CA18 | VAPI | RUN17/E593-P17-VAPI-DT-2.txt | DT-E3155556 |
| E594 | RUN17 | P18 | CA19 | VUI | RUN17/E594-P18-VUI-pedido-ajeno.png | 2026-12-09T01:37:40-03:00 · 1366×768 |
| E595 | RUN17 | P18 | CA19 | VRED | RUN17/E595-P18-VRED-G01-y-S12.json | b4a5a3ccb749, eb00642ec525 |
| E596 | RUN17 | P18 | CA19 | VLOG | RUN17/E596-P18-VLOG-G01.txt | b4a5a3ccb749 |
| E597 | RUN17 | P18 | CA19 | VAPI | RUN17/E597-P18-VAPI-DT-1.txt | DT-BDB16097 |
| E598 | RUN17 | P19 | CA21 | VUI | RUN17/E598-P19-VUI-payments-detenido.png | 2026-12-09T01:37:51-03:00 · 1366×768 |
| E599 | RUN17 | P19 | CA21 | VRED | RUN17/E599-P19-VRED-G01-advertencias.json | 120c8fcb3081 |
| E600 | RUN17 | P19 | CA21 | VLOG | RUN17/E600-P19-VLOG-G01.txt | 120c8fcb3081 |
| E601 | RUN17 | P19 | CA21 | VUI | RUN17/E601-P19-VUI-recuperado.png | 2026-12-09T01:37:57-03:00 · 1366×768 |
| E602 | RUN17 | P20 | CA22 | VRED | RUN17/E602-P20-VRED-G01-profundidad-6.json | 3d886e2f1fa0 |
| E603 | RUN17 | P20 | CA22 | VLOG | RUN17/E603-P20-VLOG-G01.txt | 683b7c7d6f1c |
| E604 | RUN17 | P21 | CA23 | VUI | RUN17/E604-P21-VUI-sin-sesion.png | 2026-12-09T01:37:59-03:00 · 1366×768 |
| E605 | RUN17 | P21 | CA23 | VRED | RUN17/E605-P21-VRED-G01-401.json | 9c7f2d46f463 |
| E606 | RUN17 | P21 | CA23 | VLOG | RUN17/E606-P21-VLOG-G01-401.txt | 9c7f2d46f463 |
| E607 | RUN18 | P17 | CA18 | VUI | RUN18/E607-P17-VUI-mis-pedidos.png | 2026-12-09T01:38:15-03:00 · 390×844 |
| E608 | RUN18 | P17 | CA18 | VRED | RUN18/E608-P17-VRED-G01-miHistorial.json | 5822ac36f129 |
| E609 | RUN18 | P17 | CA18 | VLOG | RUN18/E609-P17-VLOG-G01.txt | 5822ac36f129 |
| E610 | RUN18 | P17 | CA18 | VAPI | RUN18/E610-P17-VAPI-DT-1.txt | DT-4075FD11 |
| E611 | RUN18 | P17 | CA18 | VAPI | RUN18/E611-P17-VAPI-DT-2.txt | DT-7C3C423E |
| E612 | RUN18 | P18 | CA19 | VUI | RUN18/E612-P18-VUI-pedido-ajeno.png | 2026-12-09T01:38:22-03:00 · 390×844 |
| E613 | RUN18 | P18 | CA19 | VRED | RUN18/E613-P18-VRED-G01-y-S12.json | c3c9a5d7556a, a59f70b93af4 |
| E614 | RUN18 | P18 | CA19 | VLOG | RUN18/E614-P18-VLOG-G01.txt | c3c9a5d7556a |
| E615 | RUN18 | P18 | CA19 | VAPI | RUN18/E615-P18-VAPI-DT-1.txt | DT-4075FD11 |
| E616 | RUN18 | P19 | CA21 | VUI | RUN18/E616-P19-VUI-payments-detenido.png | 2026-12-09T01:38:33-03:00 · 390×844 |
| E617 | RUN18 | P19 | CA21 | VRED | RUN18/E617-P19-VRED-G01-advertencias.json | a513105212ef |
| E618 | RUN18 | P19 | CA21 | VLOG | RUN18/E618-P19-VLOG-G01.txt | a513105212ef |
| E619 | RUN18 | P19 | CA21 | VUI | RUN18/E619-P19-VUI-recuperado.png | 2026-12-09T01:38:40-03:00 · 390×844 |
| E620 | RUN18 | P21 | CA23 | VUI | RUN18/E620-P21-VUI-sin-sesion.png | 2026-12-09T01:38:41-03:00 · 390×844 |
| E621 | RUN18 | P21 | CA23 | VRED | RUN18/E621-P21-VRED-G01-401.json | c94221ccc1b9 |
| E622 | RUN18 | P21 | CA23 | VLOG | RUN18/E622-P21-VLOG-G01-401.txt | c94221ccc1b9 |
| E623 | RUN19 | P23 | CA24 | VUI | RUN19/E623-P23-VUI-panel-por-llegada.png | 2026-12-09T01:39:02-03:00 · 1366×768 |
| E624 | RUN19 | P23 | CA25 | VUI | RUN19/E624-P23-VUI-avanzado.png | 2026-12-09T01:39:04-03:00 · 1366×768 |
| E625 | RUN19 | P23 | CA25 | VUI | RUN19/E625-P23-VUI-orden-de-despacho.png | 2026-12-09T01:39:05-03:00 · 1366×768 |
| E626 | RUN19 | P23 | CA25 | VUI | RUN19/E626-P23-VUI-vista-cliente.png | 2026-12-09T01:39:06-03:00 · 1366×768 |
| E627 | RUN19 | P23 | CA24 | VRED | RUN19/E627-P23-VRED-S31-S32-S33.json | 36b7dfbeeb18, ef64e41e5525, af3a97eee430 |
| E628 | RUN19 | P23 | CA25 | VLOG | RUN19/E628-P23-VLOG-S32.txt | ef64e41e5525 |
| E629 | RUN19 | P23 | CA25 | VAPI | RUN19/E629-P23-VAPI-DT-3.txt | DT-1001300D |
| E630 | RUN19 | P24 | CA27 | VUI | RUN19/E630-P24-VUI-sin-permiso.png | 2026-12-09T01:39:10-03:00 · 1366×768 |
| E631 | RUN19 | P24 | CA27 | VRED | RUN19/E631-P24-VRED-S31-S32-403.json | f855ebed19ab, 899f103484a2 |
| E632 | RUN19 | P24 | CA27 | VLOG | RUN19/E632-P24-VLOG-S32-403.txt | 899f103484a2 |
| E633 | RUN19 | P24 | CA27 | VAPI | RUN19/E633-P24-VAPI-DT-4.txt | DT-1FBC82FB |
| E634 | RUN19 | P25 | CA26 | VRED | RUN19/E634-P25-VRED-S32-S33-409.json | fe3d35325eff, 2e4a37592bc0 |
| E635 | RUN19 | P25 | CA26 | VLOG | RUN19/E635-P25-VLOG-S32-409.txt | fe3d35325eff |
| E636 | RUN19 | P25 | CA26 | VLOG | RUN19/E636-P25-VLOG-S33-409.txt | 2e4a37592bc0 |
| E637 | RUN19 | P25 | CA26 | VAPI | RUN19/E637-P25-VAPI-DT-4.txt | DT-1FBC82FB |
| E638 | RUN20 | P23 | CA24 | VUI | RUN20/E638-P23-VUI-panel-por-llegada.png | 2026-12-09T01:39:38-03:00 · 390×844 |
| E639 | RUN20 | P23 | CA25 | VUI | RUN20/E639-P23-VUI-avanzado.png | 2026-12-09T01:39:39-03:00 · 390×844 |
| E640 | RUN20 | P23 | CA25 | VUI | RUN20/E640-P23-VUI-orden-de-despacho.png | 2026-12-09T01:39:41-03:00 · 390×844 |
| E641 | RUN20 | P23 | CA25 | VUI | RUN20/E641-P23-VUI-vista-cliente.png | 2026-12-09T01:39:42-03:00 · 390×844 |
| E642 | RUN20 | P23 | CA24 | VRED | RUN20/E642-P23-VRED-S31-S32-S33.json | 6ce4472e7cef, 93e97de77df1, 4d8c2ca3eadd |
| E643 | RUN20 | P23 | CA25 | VLOG | RUN20/E643-P23-VLOG-S32.txt | 93e97de77df1 |
| E644 | RUN20 | P23 | CA25 | VAPI | RUN20/E644-P23-VAPI-DT-3.txt | DT-591C1E7B |
| E645 | RUN20 | P24 | CA27 | VUI | RUN20/E645-P24-VUI-sin-permiso.png | 2026-12-09T01:39:45-03:00 · 390×844 |
| E646 | RUN20 | P24 | CA27 | VRED | RUN20/E646-P24-VRED-S31-S32-403.json | 60938ce021a1, 47756ecec230 |
| E647 | RUN20 | P24 | CA27 | VLOG | RUN20/E647-P24-VLOG-S32-403.txt | 47756ecec230 |
| E648 | RUN20 | P24 | CA27 | VAPI | RUN20/E648-P24-VAPI-DT-4.txt | DT-B8928982 |
