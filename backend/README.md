# Dulce Tentación – Backend seguro (Evaluación 2)

Backend de microservicios privados detrás de un API Gateway para el sitio de ventas y despacho de una pastelería.
Las pantallas, flujos y datos del frontend (Evaluación 1) definen sus servicios. El frontend integrado se entrega en la Evaluación 3.
Caso de referencia: Caso 19 (autorizado por el profesor), adaptado a Dulce Tentación.

## Arquitectura

```
Cliente HTTP ──cookie HttpOnly──▶ API Gateway :8000 (único punto público)
                                   │  introspección + autorización por ruta + identidad verificada
        ┌──────────┬───────────┬───┴───────┬──────────┬───────────┐
     Auth :9100  Clients :9101  Inventory :9102  Orders :9103  Payments :9104  GraphQL :9105  (todos privados)
        └────────── SQLite por servicio (data/*.db) · secretos desde Vault o variables SECRET_* ──────────┘
```

| Sistema | Responsabilidad y datos propios |
|---|---|
| auth | Credenciales (hash scrypt con sal), verificación de correo, sesiones con token opaco, usuarios internos |
| clients | Perfil y datos personales del cliente (RUN, dirección, etc.) |
| inventory | Catálogo, disponibilidad, stock y reservas |
| orders | Pedidos, estados, anulaciones, ventas en caja virtual, boletas, despacho y reportes |
| payments | Pagos, aviso firmado del proveedor (idempotente) y proveedor de prueba |
| graphql | Agregación `resumenPedido` y `miHistorial` (orders + inventory + payments + clients) |

Detalle de módulos, permisos, rutas, secretos y ADR: `docs/arquitectura.md`.

## Cómo ejecutarlo en Windows (sin Docker)

Requiere Python 3.11 o superior.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/gen_env.py          # crea .env con secretos aleatorios (no se sube a git)
python scripts/run_all.py --reset --seed   # estado inicial limpio + cuentas de prueba; deja esta ventana abierta
```

En otra ventana PowerShell (con el entorno activado):

```powershell
python -m pytest tests -q          # pruebas de integración
```

Cuentas de prueba (clave en `DEMO_PASSWORD` dentro de `.env`):
`admin@dulce.cl`, `despacho@dulce.cl`, `dueno@dulce.cl`, `cliente1@ejemplo.cl`, `cliente2@ejemplo.cl`.

Para ver los flujos principales funcionando sin frontend: `python scripts/demo.py` (imprime cada paso con su código HTTP). Las salidas de referencia están en `docs/evidencias/`.

Ejemplo con curl (la sesión viaja en una cookie):
```
curl -c cookies.txt -H "Content-Type: application/json" -d '{"correo":"cliente1@ejemplo.cl","clave":"<DEMO_PASSWORD>"}' http://localhost:8000/api/v1/auth/login
curl -b cookies.txt http://localhost:8000/api/v1/orders
curl http://localhost:8000/api/v1/products?limit=3
```

Para detener todo: `salir` o Ctrl+C en la ventana de `run_all.py`. Para volver al estado inicial: `python scripts/run_all.py --reset --seed` (borra `data/` y vuelve a sembrar).

Opciones para pruebas de falla controlada (Evaluación 3): `--excluir payments` no inicia ese servicio; `--demorar inventory=6000` lo hace responder con 6 s de demora. Con el sistema en marcha, escribir `detener <servicio>` o `iniciar <servicio>` en la ventana de `run_all.py`.

Registros: cada sesión crea `logs/AAAAMMDD-HHMMSS/` con un `.log` por servicio (hora con zona, `rid`, verbo, ruta, código y duración; nunca cuerpos, cookies ni secretos), `seed.log` y `entorno.txt` (commit, versión de Python y paquetes). El gateway devuelve el `rid` al navegador en la cabecera `X-Request-Id`.

**Correos en modo prueba:** el código de verificación y la boleta se guardan como archivos en `data/outbox/`. Si defines `SMTP_HOST` se envían por SMTP real.
**Pagos en modo prueba:** `pago.html` simula al proveedor; el aviso pasa por la misma verificación de firma e idempotencia que el webhook real.

## Con Docker (opcional)

```
python scripts/gen_env.py
docker compose up --build
docker compose run --rm seed
```
Solo el gateway publica el puerto 8000. Los demás servicios y Vault quedan en una red interna. (No probado en esta entrega: no había Docker disponible.)

## Secretos

Ningún secreto está en el código. `SecretProvider` (`common/lib.py`) los lee de Vault (`secret/dulce-tentacion`) si hay `VAULT_ADDR` y `VAULT_TOKEN`, y si no, de variables `SECRET_<REFERENCIA>` en `.env`.

| Referencia | Consumidor → destino | Finalidad |
|---|---|---|
| auth_in | gateway, clients, orders → auth | Introspección, logout y creación de usuarios |
| clients_in | gateway, orders, graphql → clients | Datos de clientes |
| inventory_in | gateway, orders, graphql → inventory | Catálogo y reservas |
| orders_in | gateway, payments → orders | Pedidos y confirmación de pago |
| payments_in | gateway, graphql → payments | Pagos |
| graphql_in | gateway → graphql | Consultas agregadas |
| webhook_hmac | payments (verifica) y proveedor (firma) | Firma de avisos de pago |

Rotación: cambiar el valor en Vault o `.env` y reiniciar los servicios. Si se filtra uno, se rota ese solo; los demás no se afectan.

## Rutas

La lista completa (ID, verbo, ruta, roles, destino) está en la tabla `RUTAS` de `services/gateway/main.py`. Todo lo que no está en esa tabla devuelve 404.

## Estructura

`common/` utilidades · `services/*/main.py` microservicios y gateway · `seed/` catálogo inicial · `scripts/` ejecución, datos de prueba y demostración · `tests/` pruebas · `docs/` arquitectura y evidencias. El gateway sirve el frontend en http://localhost:8000 desde `FRONTEND_DIR`, `backend/Frontend/` o `../frontend/dulceTentacion/` (el primero que exista).
