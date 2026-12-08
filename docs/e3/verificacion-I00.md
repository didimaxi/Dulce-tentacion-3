# Verificación del incremento I00 — entorno reproducible y trazable

I00 no integra pantallas: prepara el entorno para que las pruebas de la Etapa 4 sean repetibles y sus evidencias correlacionables. Estos chequeos son **diagnósticos** (validan la herramienta de medición), no pruebas de aceptación P; su resultado se anota en la bitácora.

Estado: **pre-verificado por el asistente en Linux** (ver §Pre-verificación); **pendiente la ejecución del equipo en Windows**, que es la que cuenta para el expediente (tabla siguiente).

Ejecutar desde `backend/` en Windows PowerShell, con el entorno virtual activado y `pip install -r requirements.txt` hecho.

| # | Paso | Resultado esperado | Resultado observado |
|---|---|---|---|
| V1 | `python scripts/gen_env.py` (solo la primera vez) y luego `python scripts/run_all.py --reset --seed` | Mensajes "datos borrados", "servicios activos", "seed terminado con código 0". Se crea `logs/<fecha-hora>/` | |
| V2 | Abrir `logs/<fecha-hora>/entorno.txt` | Fecha con zona, Python, commit, `version` con la etiqueta o el hash, lista de paquetes; **ningún valor de secreto** | |
| V3 | Abrir http://localhost:8000 en el navegador | Se ve la página de inicio de Dulce Tentación (servida por el gateway) y `gateway.log` dice "frontend servido desde …frontend\dulceTentacion" | |
| V4 | En otra terminal: `python -m pytest tests -q` | 13 pruebas aprobadas | |
| V5 | Repetir V4 inmediatamente | 13 aprobadas (antes de I00, repeticiones seguidas podían recibir 429) | |
| V6 | DevTools → Red: abrir http://localhost:8000/api/v1/products?limit=3 | Respuesta 200 con cabecera `X-Request-Id`; el mismo valor aparece en `gateway.log` y en `inventory.log` | |
| V7 | Abrir http://localhost:8000/api/v1/orders sin sesión | 401 con `X-Request-Id`; `gateway.log` tiene una línea con ese rid y `401` (antes de I00 los rechazos no se registraban) | |
| V8 | Esperar al menos 1 minuto después de V5 (o reiniciar `run_all.py`), ejecutar `python scripts/demo.py` y buscar en los logs el rid de una creación de pedido (`S10 POST`) | El mismo rid aparece en `gateway.log`, `orders.log` **y** `inventory.log` (`POST /reservations`): correlación de punta a punta | |
| V9 | Buscar "secreto ref=" en los logs | Líneas como `secreto ref=orders_in origen=env` en los servicios que lo usan, sin el valor | |
| V10 | En la ventana de `run_all.py`: `detener payments`; luego `estado` | payments "detenido a propósito"; los demás siguen activos | |
| V11 | Con payments detenido: en la otra terminal iniciar sesión como cliente1 con `demo.py` o curl e intentar iniciar un pago | 502 `SERVICIO_NO_DISPONIBLE` con `X-Request-Id`; el sistema no cae | |
| V12 | `iniciar payments`, repetir V11 | El pago se inicia (201) | |
| V13 | `salir`; luego `python scripts/run_all.py --demorar inventory=6000`; pedir `/api/v1/products` | 504 `TIEMPO_AGOTADO` tras unos 5 s; `inventory.log` muestra "FALLA CONTROLADA ACTIVA" | |
| V14 | `salir`; `python scripts/run_all.py --reset --seed` dos veces seguidas, con `pytest` entre ellas | Ambas corridas de pytest con 13 aprobadas: el estado inicial se restaura | |
| V15 | Revisar `git status` | `logs/`, `data/` y `.env` no aparecen (están ignorados) | |

Registrar al final: fecha y hora con zona, integrante que ejecutó, equipo y sistema operativo, carpeta de logs usada. Si algún paso falla, no corregir en silencio: anotar el resultado observado y abrir una incidencia.

## Nota sobre el límite de inicio de sesión

El gateway acepta 20 solicitudes por minuto por IP en login, registro y verificación (S03–S05). Dos corridas de pytest seguidas más `demo.py` dentro del mismo minuto superan ese límite y producen 429 en los logins de `demo.py`. Es el comportamiento diseñado (protección contra fuerza bruta), no un defecto: entre bloques que inician muchas sesiones hay que esperar un minuto o reiniciar `run_all.py`, que vacía el contador. Esto también aplica a la planificación de las ejecuciones de la Etapa 4.

## Pre-verificación del asistente

Ejecutada el 2026-12-08 entre 20:53 y 20:56 UTC por el asistente (Claude), en la máquina virtual Linux del PC de Esteban (Python 3.12.16, dependencias de `requirements.txt`), sobre el commit `5256796` más la corrección de `entorno.txt` de este mismo commit. Sirve para detectar defectos antes de la ejecución del equipo; **no reemplaza** la ejecución en Windows ni se usa como evidencia de logro.

| # | Resultado observado |
|---|---|
| V1 | `datos borrados`, `servicios activos`, `seed terminado con código 0`; carpeta `logs/20261208-205339/` creada |
| V2 | `entorno.txt` con fecha y zona, sistema, Python, commit y versión; 0 coincidencias con valores de `.env`. La lista de paquetes salía vacía con un entorno creado con `uv` (sin pip): **corregido** en este commit (usa `importlib.metadata`); comprobado después con 28 paquetes listados |
| V3 | `GET /` devuelve la página "Dulce Tentación | Pastelería y cafetería"; `gateway.log`: "frontend servido desde …/frontend/dulceTentacion" (sin navegador: comprobado con curl) |
| V4 | 13 passed |
| V5 | 13 passed (inmediatamente después de V4) |
| V6 | `X-Request-Id: 842b8c356c9c`; el mismo rid en `gateway.log` e `inventory.log` |
| V7 | 401 con `x-request-id`; `gateway.log` registra `S11 GET /api/v1/orders -> orders 401` |
| V8 | Primera vez: pasos 07 y 08 con 429 (límite de login, ver nota). En sesión nueva: 24/24 pasos; el rid `0a9f77c3d5bd` de S10 aparece en gateway, auth (`/introspect`), orders (`POST /orders`) e inventory (`POST /reservations`) |
| V9 | Cada servicio registra `secreto ref=<x>` (origen no mostrado aquí); 0 valores de secretos en los logs |
| V10 | `payments detenido a propósito`; los demás siguen activos |
| V11 | Pedido `DT-061C322A` creado; pago → 502 `SERVICIO_NO_DISPONIBLE` con `x-request-id`; `e3_verificar.py pedido` confirma `PENDIENTE_PAGO` |
| V12 | `payments iniciado`; el pago del mismo pedido → 201 `INICIADO` |
| V13 | 504 `TIEMPO_AGOTADO` a los 5,0 s; `inventory.log`: "FALLA CONTROLADA ACTIVA" |
| V14 | Dos sesiones `--reset --seed` seguidas: 13 passed en ambas |
| V15 | `git status` sin `logs/`, `data/` ni `.env` |

Diferencias del entorno respecto de Windows: zona horaria UTC (en Windows debe verse `-03:00`), Linux en vez de Windows y sin navegador (V3 y V6 se comprobaron con curl, no con DevTools).
