# I02 — Sesión y registro reales: qué cambió y por qué

| Archivo | Cambio | Por qué |
|---|---|---|
| `js/main.js` | La sesión ya no se simula: login con S05, estado con S06 (`/auth/me`) al cargar cada página, cierre con S07. Se borran del navegador las claves `dulceTentacionUsuarios` y `dulceTentacionSesion` de la versión anterior | La versión simulada guardaba contraseñas en texto plano en `localStorage` (A01). RF10, CA05–CA08 |
| `js/api.js` | Si una acción protegida recibe 401 `NO_AUTENTICADO`, emite el evento `dt:sesion-requerida`; `main.js` abre el modal con el aviso "Tu sesión expiró…" sin tocar el carrito | CA07 (sesión vencida o inexistente) |
| 9 páginas | Modal de acceso nuevo, igual en todas: login real; la pestaña "Crear cuenta" lleva a `registro.html`; textos que ya no dicen "sin servidor" | El registro necesita 11 campos, que no caben bien en un modal |
| `registro.html` + `js/registro.js` (nuevos) | Paso 1 registro (S03), paso 2 código de verificación (S04), paso 3 listo. Validación en el navegador de RUN (módulo 11), correo, teléfono y clave ≥ 10; errores del servidor junto al campo | RF05, CA30. Resuelve A04 (contrato de registro incompatible) |

## Cómo funciona la sesión (para explicarlo en la defensa)

1. El navegador envía correo y clave a S05. El gateway reenvía a auth, que compara con el hash scrypt.
2. Si coincide, auth crea un token aleatorio y guarda solo su SHA-256. El gateway lo entrega en una cookie `session_token` **HttpOnly** y `SameSite=Lax`, que dura 15 minutos.
3. El JavaScript nunca ve el token (`document.cookie` no lo muestra) y no guarda nada de la sesión: en cada página pregunta a S06 quién es el usuario. Por eso un script inyectado no podría robar la sesión.
4. Cerrar sesión (S07) revoca el token en auth y borra la cookie.

## Preguntas probables

- **¿Por qué la consola del navegador muestra un error 401 al abrir el sitio sin sesión?** Es la consulta a S06 cuando no hay sesión. El navegador registra toda respuesta 4xx como "Failed to load resource"; el código lo trata como "sin sesión", que es lo esperado.
- **¿Por qué validar el RUN en el navegador si el backend ya lo valida?** Para avisar de inmediato. El backend sigue siendo la autoridad: la prueba P28 comprueba aparte que el servidor rechaza un RUN inválido.
- **¿Por qué el mensaje de login no dice si falló el correo o la clave?** Para no revelar qué correos están registrados.
- **¿Dónde llega el código de verificación?** A `backend/data/outbox`, un doble de prueba del correo declarado en la línea base. Con `SMTP_HOST` configurado se enviaría por correo real.
- **¿Qué pasa tras 5 intentos de login fallidos?** La cuenta se bloquea 5 minutos (429 `BLOQUEADO`) y el modal muestra el mensaje del servidor.
