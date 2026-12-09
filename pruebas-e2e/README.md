# Suite E2E (Etapa 4, ejecución 1 automatizada)

Ejecuta las fichas del protocolo ([docs/e3/02-criterios-y-protocolos.md](../docs/e3/02-criterios-y-protocolos.md) §5) con un **navegador real** (Google Chrome o Microsoft Edge, controlados con Playwright) contra el backend real levantado con `run_all.py --reset --seed`. Por cada RUN del plan deja:
- la ficha `docs/e3/evidencias/RUNnn/ficha.md`, con el resultado observado, el rid, las evidencias y el estado de cada prueba;
- las evidencias con su número E y la fila correspondiente en el índice;
- los logs de la sesión;
- la fila de la planilla y del resumen.

Al final ejecuta `e3 indicadores`.

Una función por ficha en [e2e_bloques.py](e2e_bloques.py): `P01` … `P34`. Quien revisa el protocolo puede comparar cada función con su ficha.

## Cómo se ejecuta (Windows)

1. Haber ejecutado alguna vez `backend\iniciar-windows.bat` y **cerrar** su ventana (escribir `salir`).
2. El protocolo debe estar en **versión 1.0**; si no, la suite se niega a hacer corridas formales.
3. Doble clic en `ejecutar-suite-e2e.bat`, en la raíz del repositorio. Pide un nombre, que queda en cada ficha como quien lanzó la suite, y ejecuta RUN01–RUN10 y RUN21, en alrededor de una hora. Para ver el navegador mientras trabaja: `set E2E_VER=1` antes de lanzarlo desde cmd.
4. Al terminar, revisar las capturas (el script no puede revisar imágenes) y hacer commit de `docs/e3`.

Una RUN que ya tiene ficha no se vuelve a ejecutar: un resultado registrado no se sobrescribe.

## Cómo decide el estado

Cada prueba hace comprobaciones concretas (códigos HTTP, códigos de error, textos de la pantalla, valores leídos como admin en S12, S15 y S18, y conteos en SQLite) y escribe **lo que vio** (✔ o ✘). Con todas en ✔ la prueba queda **aprobada**; con alguna en ✘, **fallida**, y el motivo es la comprobación que no se cumplió. Si la suite misma falla (por ejemplo, un elemento que no aparece por un cambio de pantalla), la prueba queda **bloqueada**, con la traza y una captura en `RUNnn-Pnn-error-de-la-suite.*`, y debe repetirse a mano: no se presenta como resultado del sistema.

## Qué protege

- La clave de prueba se lee de `backend/.env` en memoria y solo se escribe en el formulario de acceso.
- Las evidencias de red no guardan cabeceras, solo `x-request-id` y `content-type`, así que tampoco guardan cookies. Tampoco guardan los cuerpos de login, registro ni verificación.
- La clave de la cuenta nueva de P28 se genera al azar y no se guarda, y el código de verificación se enmascara.
- `e3 cerrar` busca en las evidencias de texto los valores de `.env`, `session_token`, `Set-Cookie` y `Cookie`.

## Diferencias con la ejecución manual (declaradas en el protocolo 0.5)

- Las capturas son del navegador controlado: no muestran el reloj de Windows. La hora de cada captura está en el índice de evidencias.
- P27 mide automáticamente el desplazamiento horizontal (`scrollWidth` frente a `clientWidth`) en 17 páginas y 2 tamaños, y guarda las capturas. La legibilidad se confirma mirándolas.
- P26 (Vault) queda bloqueada: la suite no automatiza `docker compose`.
- P32 vuelve a EI antes de crear sus tres pedidos, porque su ficha exige solo esos pedidos en el día.
- La única solicitud que la suite intercepta es S14 (Pagar): la reenvía y entrega la misma respuesta, para poder leer el `pagoId` antes de que la página navegue a `pago.html`.

## Ensayos (no son evidencia)

`python pruebas-e2e/e2e.py RUN05 --ensayo` escribe todo en `ensayos-e2e/`, que git ignora, y no toca el expediente. Solo con `--ensayo` se permiten `--pruebas P01,P02`, `--omitir-espera` y `--espera-min N`.

En la VM del asistente se usaron además:
- `E2E_CHROMIUM` (Chromium sin ventana);
- `E2E_CDN_LOCAL` (Bootstrap 5.3.8 desde npm, porque esa red no permite el CDN);
- `E2E_PYTHON`.

## Autoría

Suite escrita por el asistente de IA (Claude) a pedido del equipo. Lanzarla, revisar sus resultados y responder por ellos le corresponde al integrante que figura como ejecutor.
