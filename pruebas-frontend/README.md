# Pruebas de integración del frontend

Cargan las páginas reales que sirve el gateway, ejecutan su JavaScript con jsdom y llaman al backend real. No reemplazan las pruebas manuales en el navegador (capturas, viewport móvil); sirven para detectar regresiones rápido y de forma repetible.

## Requisitos
Node 18 o superior. Una vez: `npm install` dentro de esta carpeta.

## Uso (con `run_all.py --reset --seed` en marcha)
- `node test_i01.js normal`: CA01 (catálogo = S01), CA04 (búsqueda sin resultados), carrito por productoId, destacados, tortas, descarte de ítems antiguos y nombre con HTML mostrado como texto.
- `node test_i01.js agotado`: antes, `python scripts/e3_verificar.py preparar-stock 17 20 --no-disponible` (desde `backend/`); comprueba CA02. Después restaurar con `preparar-stock 17 20`.
- `node test_i02.js` (I02): necesita las variables `DEMO_PASSWORD` (de `backend/.env`) y `OUTBOX` (ruta de `backend/data/outbox`). Comprueba CA05–CA08 y CA30: limpieza de las cuentas simuladas, login, cookie HttpOnly, persistencia, logout, aviso de sesión requerida y registro con verificación. Crea la cuenta `nuevo.e3@ejemplo.cl`, así que debe partir de `--reset`.
- `node test_i03.js` (I03, RC2): checkout sin sesión, fuera de cobertura (P09), sin stock (P10, requiere `preparar-stock 9 2`), doble envío (P14), pedido y total del servidor (P08), idempotencia del pago (P13), aprobación y boleta (P11), persistencia (CA15), rechazo y reintento (P12) y payments caído con recuperación (P15). Para P15 necesita que alguien detenga e inicie payments cuando la prueba lo pide (archivos de señal); `ejecutar_i03.sh` lo coordina en Linux.
- `node test_i04.js DT1 DT2 DT3` (I04, RC3): recibe un pedido pagado, uno pendiente y otro pagado (crear con `e3_verificar.py crear-pedido … --pagar`). Comprueba P17–P22 y P29. P19 detiene e inicia payments con archivos de señal (`ejecutar_i04.sh`).
- `node test_i05.js DT3 DT4 DT5` (I05, RC4): recibe dos pedidos pagados (DT3 antes que DT4) y uno pendiente. Comprueba P23–P25, el avance concurrente (409 y recarga), el filtro de estado, la dueña en solo lectura y el acceso sin sesión. `ejecutar_i05.sh` crea los pedidos.
- `node test_p2.js` (I06, prioridad 2): necesita tres pedidos pagados hoy (los crea `ejecutar_p2.sh`). Comprueba Mi perfil (CA32), productos y stock (CA33: disponibilidad, 409 por reservas, crear con nombre que contiene HTML, editar y retirar) y el reporte (CA34: total = pedidos pagados, agrupación por producto y rango invertido), además de los permisos por rol.
- `ejecutar_regresion.sh`: vuelve a correr I01, I02 y pytest en sesiones limpias.
- `node test_i01.js caido`: requiere detener inventory y volver a iniciarlo durante la prueba (CA03). En Linux lo coordina `ejecutar_i01.sh`, que usa `levantar.sh`; en Windows hacerlo a mano en la consola de `run_all.py` o seguir la ficha P03.

`ejecutar_i01.sh` y `levantar.sh` son los scripts con que el asistente ejecutó la pre-verificación en la VM Linux; esperan un entorno virtual en `$HOME/work/venv312` y deben adaptarse si se usan en otro equipo.
