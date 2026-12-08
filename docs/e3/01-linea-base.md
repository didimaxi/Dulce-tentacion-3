# Etapa 1 — Línea base y alcance

Versión del documento: 1.0 · Fecha: 2026-11-29 (America/Santiago) · Etiqueta evaluada: `e3-linea-base`

Este documento registra el estado del sistema **antes** de cualquier cambio de la Evaluación 3. Todo lo que aquí figura como "estado inicial" se observó leyendo el código de la versión etiquetada; ninguna línea de este documento es resultado de una ejecución. Las ejecuciones se registran desde la Etapa 4 con identificadores RUN.

## 1. Identificación

| Campo | Valor |
|---|---|
| Caso | N° 19 «Sistema de Ventas On-line Fukusuke Sushi-Delivery», adaptado a Dulce Tentación (pastelería) |
| Integrantes | Maximiliano Corrotea · Esteban Yanes |
| Docente | Ernesto Vivanco |
| Unidad anterior | Evaluación 2, entregada el 2026-11-09 (informe de arquitectura + backend) |

### Versiones iniciales

| Componente | Origen | Identificador |
|---|---|---|
| Repositorio de la Evaluación 3 | Este repositorio | etiqueta `e3-linea-base` → commit `18c4d031529f77b3312b8427f2c1c885b1b29406` |
| Backend | `dulce-tentacion-backend_5.zip` (archivos del 2026-11-08), copiado sin cambios en `backend/` | commit `1726cb8ee21839a676bc7e6fce82c2869726c1c6`; sha256 del zip comienza con `d4e5260a757a232e` |
| Frontend | Repositorio `github.com/yaneskl/dulce-tentacion`, rama `main`, copiado con su historial en `frontend/` | commit `75b89e97de6ed02104c4dee89119d8c118bb6574` (2026-09-22) |
| Frontend descartado como base | `evaluacion1.zip` (archivos del 2026-10-31): `carta.html`, `api.js` simulado, `productos.json` | No se incorpora. Se reutilizarán ideas de su `api.js` y formulario de checkout, citándolo |

> Nota sobre hashes: si el equipo recrea el repositorio en vez de usar el entregado, los hashes de los commits propios cambian; el del frontend (`75b89e9…`) se conserva porque se importó su historial.

## 2. Decisiones de alcance

| ID | Decisión | Estado | Consecuencia |
|---|---|---|---|
| D01 | El catálogo oficial es el del informe de la Evaluación 2: 18 productos en 6 categorías (tortas, pasteles, calientes, frías, sándwich, galletas), que es exactamente `backend/seed/productos.json`. Los 28 productos escritos en el HTML del frontend se reemplazan por los que entrega S01 | **Confirmada** por el equipo el 2026-12-08 (sustituye la recomendación provisoria de usar la carta del frontend) | Sin cambios en el backend ni en sus pruebas. En el incremento I01 la Carta, Inicio y Tortas pasan a mostrar los productos de S01; los nombres y precios visibles cambian respecto de la línea base. El seed solo trae `emoji`, no imágenes: la presentación visual se resuelve en el frontend sin cambiar el contrato |
| D02 | Pantallas internas: panel de despacho en prioridad 1; administración de productos y reporte de ventas en prioridad 2; mantenedores de clientes y usuarios internos en prioridad 3 (verificación solo por API, declarada) | **Provisoria** | RF09 y parte de RF08 podrían quedar "parcialmente demostrados" si no se integran en pantalla |
| D03 | El botón "Enviar pedido por WhatsApp" se mantiene sin cambios como canal alternativo, fuera del alcance validado | **Provisoria** (no se eliminan funcionalidades sin autorización) | No se emiten conclusiones sobre ese canal |
| D04 | Administrador de secretos real: Vault 1.17 en modo desarrollo mediante Docker Compose. El modo local (variables `SECRET_*`) se usa para desarrollo, no para acreditar el requisito | **Pendiente**: confirmar qué integrante dispone de Docker Desktop | Si no hay Docker, alternativa: binario de Vault en modo dev en Windows |
| D05 | Frontend base: repositorio git, commit `75b89e9` | **Confirmada** por el equipo el 2026-11-29 | El informe de la Evaluación 2 se refería a una "v1.0" distinta; ver §4 |
| D06 | Analítica y gRPC: se mantiene el ADR-001 de la Unidad 2 (no se implementan) | **Confirmada** (sin cambios en el contexto que la justificó) | Se respaldará con una ejecución registrada del reporte S34, que es el criterio de revisión del propio ADR |

## 3. Convención de identificadores

La pauta pide mantener los identificadores de requisitos y servicios de la Unidad 2. Para evitar choques con los que propone la pauta (P = prueba, F = flujo), las pantallas cambian de prefijo.

| Prefijo | Significado | Origen |
|---|---|---|
| `RF01`–`RF11` | Requisito funcional | Informe E2 §0.4 (se conserva) |
| `S01`–`S34`, `S16b`, `G01` | Ruta del API Gateway | Informe E2 §1.2 y tabla `RUTAS` (se conserva) |
| `PAN01`–`PAN14` | Pantalla | Informe E2 §1.1 usaba `P01`–`P14`; se renombra (equivalencia en §6) |
| `F01`… | Flujo de usuario | Esta evaluación |
| `CA01`… | Criterio de aceptación | Etapa 2 |
| `P01`… | Prueba | Etapa 2 |
| `RUN01`… | Ejecución | Etapa 4 |
| `E01`… | Evidencia | Etapa 4 |
| `INC01`… | Incidencia | Etapa 5 |
| `A01`–`A26` | Problema conocido en la línea base | Diagnóstico técnico del 2026-11-29 (§5) |
| `D01`… | Decisión de alcance | Este documento |
| `I00`… | Incremento de la bitácora | Etapa 3 |

## 4. Estado inicial

### 4.1 Lo integrado

Nada. El frontend no consume ninguna de las 35 rutas del gateway: no hay `fetch` ni `XMLHttpRequest` en `frontend/dulceTentacion/js/`. Los servicios del backend sí operan entre ellos (según las evidencias de la Evaluación 2, que no se reutilizan como evidencia de esta evaluación por no tener fecha, versión ni ejecutor).

### 4.2 Lo que funciona solo de forma simulada o local

| Funcionalidad | Implementación inicial | Archivo |
|---|---|---|
| Catálogo | 28 productos escritos en el HTML, imágenes de Unsplash | `index.html`, `tortas.html`, `pide-aqui.html` |
| Búsqueda | Filtro de texto sobre el DOM | `js/main.js` `inicializarBuscadorCarta` |
| Carrito | `localStorage["dulceTentacionCarrito"]`, ítems identificados por nombre, precio del navegador | `js/carrito.js` |
| Registro | `localStorage["dulceTentacionUsuarios"]`, 3 campos, **contraseña en texto plano**, mínimo 4 caracteres | `js/main.js` `registrarUsuario` |
| Sesión | `localStorage["dulceTentacionSesion"]`, sin vencimiento | `js/main.js` |
| Compra | Enlace `wa.me` con el detalle del carrito | `js/carrito.js` |

### 4.3 Lo que no existe en el frontend

Registro completo y verificación de correo (PAN03, PAN04), checkout (PAN06), pago (PAN07, incluida la página `pago.html` que el backend ya referencia), Mis pedidos (PAN08), administración (PAN09–PAN11), panel de despacho (PAN12), reporte de ventas (PAN13), perfil (PAN14).

El informe de la Evaluación 2 (§1.1) describe estas pantallas como derivadas del "frontend v1.0"; en el código de ninguno de los dos frontends existen. Fueron diseñadas en el informe y quedan como trabajo de integración de esta evaluación.

### 4.4 Problemas conocidos

Se heredan del diagnóstico técnico del 2026-11-29. Los marcados con † ya estaban declarados en el informe de la Evaluación 2 (§10.7).

| ID | Prioridad | Resumen |
|---|---|---|
| A01 | Crítica | Frontend sin conexión al backend; login, registro y compra simulados |
| A02 | Crítica | Catálogos distintos: 28 productos en el frontend, 18 en el seed (decisión tomada en D01; se resuelve en I01) |
| A03 | Crítica | `payments` devuelve `urlPago=/pago.html`, página inexistente |
| A04 | Crítica | Contrato de registro incompatible: 3 campos y clave ≥ 4 en el front; 11 campos, clave ≥ 10 y verificación en el back |
| A05 † | Crítica | Vault solo en Docker Compose, nunca probado |
| A06 † | Alta | El `rid` no llega al navegador; logs solo en consola y sin hora; rechazos del gateway sin log; orders y payments generan `rid` nuevo al llamar a otros servicios |
| A07 | Alta | Límite 20/min de `/auth/*` incluye `/auth/me` y `logout` |
| A08 | Alta | La suite pytest no es repetible sin restaurar datos; restaurar es manual |
| A09 | Alta | `run_all.py` detiene todos los servicios si uno cae |
| A10 † | Alta | Límite de profundidad GraphQL (4) inalcanzable con el esquema actual |
| A11 | Alta | GraphQL no advierte cuando una dependencia responde 5xx |
| A12 | Alta | Backend sin control de versiones (resuelto por este repositorio) |
| A13 | Media | `POST /orders` sin idempotencia |
| A14 | Media | `Idempotency-Key` de pagos opcional y no ligada al pedido |
| A15 † | Media | Pago rechazado puede aprobarse luego; pago aprobado sobre pedido anulado queda en 409 |
| A16 † | Media | Reservas sin vencimiento |
| A17 † | Media | Secreto por destino, no por llamador; todos los procesos leen todos los secretos; sin registro de recuperación |
| A18 | Media | `despacho.html` promete toda la RM y costo fijo; el backend acepta 6 comunas sin costo |
| A19 | Media | `innerHTML` con nombres de producto en `carrito.js` |
| A20 | Media | Tras 5 códigos erróneos no hay reenvío y el re-registro da 409 |
| A21 | Baja | Pruebas no ejecutables contra Docker |
| A22 | Baja | Horas sin zona horaria |
| A23 | Baja | Bootstrap, fuentes e imágenes por CDN |
| A24 † | Baja | Sandbox de pagos activa por defecto |
| A25 | Alta | Ambigüedad sobre el frontend de referencia (resuelta por D05) |
| A26 | Media | Choque de identificadores entre E2 y la pauta (resuelto por §3) |
| A27 | Media | S33 (orden de despacho) arma HTML con nombre, teléfono y dirección del cliente **sin escapar**: abierto directamente en una pestaña del sitio, un valor con HTML se ejecutaría con la sesión del personal. Detectado por revisión de código durante el I05, no explotado. Mitigado en la interfaz (iframe con `sandbox` vacío); la corrección en el backend queda para la Etapa 5 |

Política para estos problemas: los que impiden medir (A06–A09) se corrigen antes de ejecutar, en la preparación del entorno. Los defectos funcionales del backend (A10, A11, A13–A15) se mantienen hasta que una prueba planificada los confirme; entonces se registran como incidencia citando este origen, se corrigen y se reejecuta.

## 5. Clasificación de componentes y dependencias

| Componente | Tipo | Alcance de lo que se puede concluir |
|---|---|---|
| API Gateway, auth, clients, inventory, orders, payments, graphql | Real (código propio, se ejecuta) | Comportamiento del sistema en el entorno evaluado |
| SQLite por servicio | Real | Persistencia local; no se concluye sobre otro motor |
| HashiCorp Vault 1.17 | Real, en **modo desarrollo** (almacenamiento en memoria, token root) y solo en Docker Compose | Recuperación de secretos desde un administrador; no acredita políticas ni configuración de producción |
| Variables `SECRET_*` en `.env` | Alternativa local del administrador de secretos | No acredita el requisito de administrador de secretos |
| Proveedor de pagos | **Doble de prueba**: la ruta S16b genera el evento dentro del propio backend y lo procesa con la misma verificación que el aviso firmado (S16) | Solo el contrato simulado; no demuestra interoperabilidad con un proveedor real |
| Servicio de correo | **Doble de prueba**: archivos en `data/outbox/` (SMTP real opcional, no configurado) | Que el sistema genera el mensaje correcto; no la entrega real |
| WhatsApp (`wa.me`) | Externo real, fuera del alcance validado (D03) | Ninguna |
| Bootstrap, Google Fonts, Unsplash (CDN) | Externo real, presentación | Requiere internet durante las pruebas y la defensa |
| Navegador de escritorio | Real | — |
| Navegador móvil | Emulación en DevTools (a declarar en cada RUN) | No equivale a dispositivos físicos |
| Analítica y gRPC | No aplica (D06, ADR-001) | — |

## 6. Inventario de flujos

Criticidad según el efecto de un fallo: **Crítica** = dinero, stock o pedidos inconsistentes; **Alta** = exposición de datos personales o acceso indebido, o bloqueo de la compra; **Media** = funcionalidad interna sin efecto directo sobre clientes; **Baja** = presentación.

Prioridad de validación: **1** = recorrido crítico con validación profunda (3 escenarios, 2 corridas, escritorio y móvil); **2** = integrado en pantalla con prueba básica; **3** = verificado por API, sin pantalla (se declara).

El inventario completo con los 13 campos que pide la pauta está en [`inventario-flujos.csv`](inventario-flujos.csv) (se abre en Excel). Resumen:

| ID | Flujo | RF | Rol | Pantalla | Rutas | Criticidad | Estado inicial | Prioridad |
|---|---|---|---|---|---|---|---|---|
| F01 | Consultar catálogo y categorías | RF01, RF06 | Visitante | PAN01 | S01, S02 | Alta | Local (HTML fijo) | 1 (RC1) |
| F02 | Buscar y filtrar | RF01 | Visitante | PAN01 | S01 | Baja | Local (DOM) | 2 |
| F03 | Registrarse y verificar correo | RF05 | Visitante | PAN03, PAN04 | S03, S04 | Alta | Simulado (localStorage) | 2 |
| F04 | Iniciar y cerrar sesión | RF10 | Cliente, personal | PAN05 | S05, S06, S07 | Alta | Simulado (localStorage) | 1 (parte de RC2–RC4) |
| F05 | Armar el carrito | RF01 | Visitante, cliente | PAN02 | — (local) | Media | Local, por nombre | 1 (parte de RC2) |
| F06 | Confirmar pedido | RF01 | Cliente | PAN06 | S10 | Crítica | No existe (WhatsApp) | 1 (RC2) |
| F07 | Pagar y recibir boleta | RF02, RF04, RF07 | Cliente | PAN07, PAN08 | S14, S16b, S15, S17 | Crítica | No existe | 1 (RC2) |
| F08 | Ver mis pedidos (GraphQL) | RF01, RF07 | Cliente | PAN08 | G01, S11, S12 | Alta | No existe | 1 (RC3) |
| F09 | Anular pedido | RF03 | Cliente, admin | PAN08 | S13 | Alta | No existe | 2 |
| F10 | Gestionar despacho | RF11, RF02 | Despacho, admin | PAN12 | S31, S32, S33, G01 | Alta | No existe | 1 (RC4) |
| F11 | Ver y editar mi perfil | RF05 | Cliente | PAN14 | S08, S09 | Media | No existe | 2 |
| F12 | Mantener productos y disponibilidad | RF06, RF09 | Admin, dueño | PAN09 | S18–S22 | Media | No existe | 2 (D02) |
| F13 | Mantener clientes | RF05, RF09 | Admin | PAN10 | S23–S26 | Media | No existe | 3 (D02) |
| F14 | Mantener usuarios internos | RF09, RF10 | Admin | PAN11 | S27–S30 | Media | No existe | 3 (D02) |
| F15 | Reporte de ventas | RF08 | Dueño, admin | PAN13 | S34 | Media | No existe | 2 (D02, D06) |
| F16 | Recibir aviso del proveedor de pagos | RF02 | Proveedor (máquina) | — | S16 | Crítica | Backend listo; proveedor = doble | 1 (parte de RC2, por API) |
| F17 | Pedir por WhatsApp | — | Visitante | PAN02 | externo | Baja | Existente | Fuera de alcance (D03) |
| F18 | Leer información (despacho, ubicación, nosotros, términos, privacidad) | — | Visitante | 5 páginas | — | Baja | Existente, estático | 3 (revisión responsiva; A18) |

Equivalencia de pantallas con el informe de la Evaluación 2: `PANnn` = `Pnn` para nn = 01…14.

### 6.1 Recorridos críticos seleccionados

| Recorrido | Flujos | Cubre | Subsistemas |
|---|---|---|---|
| RC1 | F01 | Lectura | inventory |
| RC2 | F04, F05, F06, F07, F16 | Cambio persistente de estado | orders, inventory, payments, clients (correo de boleta) |
| RC3 | F04, F08 | Acceso protegido + agregación GraphQL | orders, inventory, payments (vía graphql) |
| RC4 | F04, F10 | Acceso protegido por rol interno | orders, clients |

Los escenarios de éxito, rechazo y límite/recuperación de cada recorrido se definen en la Etapa 2.

## 7. Recorrido de las solicitudes

Arquitectura objetivo de la integración. En la línea base solo existe la parte a la derecha del navegador.

```mermaid
flowchart LR
  B["Navegador<br/>frontend/dulceTentacion"] -- "HTTPS/HTTP mismo origen<br/>cookie session_token HttpOnly" --> G["API Gateway :8000<br/>RUTAS · roles · límite · Origin · timeout 5 s"]
  PP["Proveedor de pagos<br/>(doble: S16b)"] -. "aviso firmado HMAC (S16)" .-> G
  G -- "introspect" --> AU["auth :9100"]
  G -- "X-Internal-Secret + identidad + X-Request-Id" --> CL["clients :9101"]
  G --> IN["inventory :9102"]
  G --> OR["orders :9103"]
  G --> PA["payments :9104"]
  G --> GQ["graphql :9105"]
  CL -- "alta de credencial" --> AU
  OR -- "reservas" --> IN
  OR -- "datos de contacto" --> CL
  PA -- "pedido y payment-approved" --> OR
  GQ --> OR & IN & PA & CL
  V[("Vault dev<br/>secret/dulce-tentacion")] -. "secretos al iniciar" .-> G & AU & CL & IN & OR & PA & GQ
  AU --- D1[("auth.db")]
  CL --- D2[("clients.db")]
  IN --- D3[("inventory.db")]
  OR --- D4[("orders.db")]
  PA --- D5[("payments.db")]
  OR -. "boleta (doble: data/outbox)" .-> M["Correo"]
  AU -. "código de verificación" .-> M
```

Secuencia del recorrido RC2 tal como la implementa el backend (rutas y servicios verificados en el código):

```mermaid
sequenceDiagram
  actor C as Cliente (navegador)
  participant G as Gateway
  participant A as auth
  participant O as orders
  participant I as inventory
  participant P as payments
  participant K as clients
  C->>G: POST /api/v1/orders (S10) + cookie
  G->>A: /introspect
  A-->>G: user_id, roles
  G->>O: POST /orders (identidad verificada)
  O->>I: POST /reservations
  I-->>O: precios del servidor
  O-->>C: 201 pedido PENDIENTE_PAGO
  C->>G: POST /api/v1/orders/{id}/payments (S14) + Idempotency-Key
  G->>P: POST /orders/{id}/payments
  P->>O: GET /internal/orders/{id}
  P-->>C: 201 pagoId, urlPago
  C->>G: POST /api/v1/payments/sandbox/{pago}/aprobar (S16b, doble)
  G->>P: procesar evento
  P->>O: POST /internal/orders/{id}/payment-approved
  O->>I: POST /reservations/{id}/commit (descuenta stock)
  O->>K: GET /internal/clients/{id} (correo de boleta)
  P-->>C: 200
  C->>G: GET /api/v1/orders/{id} (S12) → PAGADO
```

## 8. Entorno reproducible

### 8.1 Ficha del entorno

| Elemento | Valor declarado | Valor observado |
|---|---|---|
| Sistema operativo | Windows 10/11 (equipo); Linux para Docker | Se registra en cada RUN |
| Python | 3.11 o superior | Se registra en cada RUN (`python --version`) |
| Dependencias | `backend/requirements.txt`: fastapi 0.162.0, uvicorn 0.54.0, httpx 0.28.1, pydantic 2.14.2, strawberry-graphql 0.339.0, pytest 9.2.0 | `pip freeze` adjunto a la primera RUN |
| Docker (modo Vault) | Docker Desktop con Compose v2; imagen `hashicorp/vault:1.17`, `python:3.12-slim` | Pendiente (D04) |
| Navegador | Chrome o Edge actual | Versión en cada RUN |
| Viewports | Escritorio 1366×768; móvil 390×844 emulado (DevTools) | En cada RUN |
| Zona horaria | America/Santiago | En cada RUN |
| Puertos | 8000 público; 9100–9105 privados | — |
| Migraciones | No hay herramienta; cada servicio crea su esquema con `create table if not exists` al iniciar | — |
| Datos ficticios | `backend/seed/productos.json` (catálogo, stock 20 c/u) cargado por inventory al iniciar; `backend/scripts/seed.py` (cuentas) | — |

### 8.2 Configuración sin secretos

`backend/scripts/gen_env.py` crea `backend/.env` con valores aleatorios para `SECRET_AUTH_IN`, `SECRET_CLIENTS_IN`, `SECRET_INVENTORY_IN`, `SECRET_ORDERS_IN`, `SECRET_PAYMENTS_IN`, `SECRET_GRAPHQL_IN`, `SECRET_WEBHOOK_HMAC` y `DEMO_PASSWORD`. El archivo está excluido de git. Plantilla: `backend/.env.example`. Variables opcionales: `VAULT_ADDR`, `VAULT_TOKEN`, `SMTP_*`, `COOKIE_SECURE`, `ALLOWED_ORIGINS`, `FRONTEND_DIR`, `PAYMENTS_SANDBOX`, `COBERTURA_COMUNAS`.

### 8.3 Cuentas por rol (contraseña = `DEMO_PASSWORD` de `.env`, nunca se escribe en documentos ni capturas)

| Cuenta | Rol | Datos ficticios |
|---|---|---|
| `admin@dulce.cl` | admin | Ana Administradora |
| `despacho@dulce.cl` | despacho | Diego Despacho |
| `dueno@dulce.cl` | dueno | Daniela Dueña |
| `cliente1@ejemplo.cl` | cliente | María Pérez Soto, RUN 12345678-5, Providencia |
| `cliente2@ejemplo.cl` | cliente | Juan Rojas Díaz, RUN 11111111-1, Providencia |

### 8.4 Inicio y restauración en la línea base

Procedimiento tal como existe en `e3-linea-base` (Windows PowerShell, desde `backend/`):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/gen_env.py
python scripts/run_all.py          # ventana 1, queda abierta
python scripts/seed.py             # ventana 2
```

Restauración del estado inicial: detener `run_all.py` (Ctrl+C), borrar la carpeta `backend/data/` y repetir los dos últimos comandos. Es manual (A08); se automatiza en el incremento I00 (§8.5).

El frontend de la línea base se abre directamente como archivos HTML; no se sirve desde el gateway porque el gateway busca `backend/Frontend/`, que no existe en esta estructura.

### 8.5 Inicio y restauración desde el incremento I00

Desde el commit `4fcef0a` el procedimiento es (desde `backend/`):

```powershell
python scripts/gen_env.py                  # solo la primera vez
python scripts/run_all.py --reset --seed   # borra data/, inicia los 7 servicios y siembra las cuentas
```

Volver al estado inicial = `salir` en la ventana de `run_all.py` y repetir el segundo comando. Cada sesión deja sus registros en `backend/logs/AAAAMMDD-HHMMSS/` (un `.log` por servicio, `seed.log`, `entorno.txt` con commit y paquetes). El frontend queda disponible en http://localhost:8000. Verificación pendiente: [verificacion-I00.md](verificacion-I00.md).

### 8.6 Criterio para avanzar

Otro integrante debe poder, solo con este documento: clonar el repositorio, identificar la etiqueta, iniciar el backend, sembrar las cuentas y volver al estado inicial. Se registra quién lo comprobó y cuándo:

| Fecha | Integrante que lo comprobó | Equipo y SO | Resultado | Observaciones |
|---|---|---|---|---|
| | | | Pendiente | |
