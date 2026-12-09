# Etapa 6 — Cálculo de indicadores (generado)

> Archivo generado por `e3 indicadores` el 2026-12-09T03:06:33+00:00 sobre la versión `e3-ejecucion-1.1-2-g044bafe-dirty`. **No editar a mano**: se sobrescribe. El análisis y las conclusiones van en `06-resultados.md`.

## Indicadores

| Indicador | Numerador | Denominador | Resultado | Cuidado de interpretación |
|---|---|---|---|---|
| Cobertura del diseño | 17 requisitos con criterios y pruebas | 17 requisitos en alcance | 100.0 % | Mide planificación, no logro funcional |
| Ejecución del plan | 33 pruebas distintas aprobadas o fallidas | 34 pruebas planificadas | 97.1 % | Bloqueadas: **1** · No ejecutadas: **0** (no se eliminan del plan) |
| Aprobación observada | 32 aprobadas | 33 ejecutadas | 97.0 % | Fallidas: **1**. Ejecuciones individuales: 57 de 101 planificadas con resultado (5 reemplazadas por repetición) |
| Logro demostrado | 4 requisitos demostrados | 17 requisitos en alcance | 23.5 % | Parciales: **11** · No demostrados: **2** |

Los porcentajes describen esta validación, no la probabilidad de éxito en producción.

**Criterio de consolidación.** Consolidación de repeticiones (por prueba distinta): **fallida** si al menos una ejecución falló; **aprobada** si al menos una aprobó y ninguna falló; **bloqueada** si ninguna aprobó ni falló y al menos una quedó bloqueada; **no ejecutada** en otro caso. Una prueba aprobada es **completa** solo si aprobaron todas sus ejecuciones planificadas (cada viewport y cada repetición) y cada una cita evidencias. Una ejecución bloqueada por un error de la herramienta de prueba y repetida completa en otra RUN se marca "Reemplazada por RUNnn" en la planilla: queda a la vista, pero cuenta su repetición. Una ejecución **fallida** por un defecto del sistema que se corrigió en la Etapa 5 se marca "Corregida y revalidada en RUNnn": cuenta la revalidación sobre la versión corregida, y la falla original se informa aparte en "Antes de la corrección".

**Criterio de logro.** Un requisito cuenta como **demostrado** solo si todas las pruebas de todos sus criterios están aprobadas y completas. Si hay alguna fallida es **no demostrado**; en cualquier otro caso (aprobadas incompletas, bloqueadas o sin ejecutar) es **parcial** y no suma al indicador, como exige la pauta.

## Pruebas distintas

| Prueba | Ejecuciones planificadas | Aprobadas | Fallidas | Bloqueadas | No ejecutadas | Consolidado | Completa |
|---|---|---|---|---|---|---|---|
| P01 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P02 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P03 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P04 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P05 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P06 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P07 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P08 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P09 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P10 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P11 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P12 | 5 | 3 | 0 | 0 | 2 | aprobada | no |
| P13 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P14 | 5 | 3 | 0 | 0 | 2 | aprobada | no |
| P15 | 5 | 3 | 0 | 0 | 2 | aprobada | no |
| P16 | 3 | 2 | 0 | 0 | 1 | aprobada | no |
| P17 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P18 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P19 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P20 | 2 | 0 | 1 | 0 | 1 | fallida | no |
| P21 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P22 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P23 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P24 | 4 | 2 | 0 | 0 | 2 | aprobada | no |
| P25 | 2 | 1 | 0 | 0 | 1 | aprobada | no |
| P26 | 1 | 0 | 0 | 1 | 0 | bloqueada | no |
| P27 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P28 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P29 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P30 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P31 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P32 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P33 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P34 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |

## Requisitos

| Requisito | Descripción | Criterios | Pruebas | Estado | Motivo |
|---|---|---|---|---|---|
| RF01 | Armar un pedido con productos disponibles | CA01, CA04, CA09, CA10, CA14, CA15 | P01, P08, P09, P10, P11, P14, P34 | parcial | pendiente: P01 (aprobada, incompleta), P08 (aprobada, incompleta), P09 (aprobada, incompleta), P10 (aprobada, incompleta), P11 (aprobada, incompleta), P14 (aprobada, incompleta) |
| RF02 | Preparar la orden solo después de confirmar el pago | CA11, CA12, CA13, CA17, CA25, CA26 | P11, P12, P13, P16, P23, P25 | parcial | pendiente: P11 (aprobada, incompleta), P12 (aprobada, incompleta), P13 (aprobada, incompleta), P16 (aprobada, incompleta), P23 (aprobada, incompleta), P25 (aprobada, incompleta) |
| RF03 | Anular la compra indicando motivo | CA31 | P29 | demostrado | todas las pruebas aprobadas y completas |
| RF04 | Venta de pedidos de clientes registrados en caja virtual | CA11, CA13 | P11, P13 | parcial | pendiente: P11 (aprobada, incompleta), P13 (aprobada, incompleta) |
| RF05 | Registro de clientes por web o por administrador, con validación real del correo | CA30, CA32 | P28, P30 | demostrado | todas las pruebas aprobadas y completas |
| RF06 | Consultar y actualizar la disponibilidad de productos | CA01, CA02, CA33 | P01, P02, P31 | parcial | pendiente: P01 (aprobada, incompleta), P02 (aprobada, incompleta) |
| RF07 | Boleta digital por venta enviada al correo del cliente | CA11, CA18 | P11, P17 | parcial | pendiente: P11 (aprobada, incompleta), P17 (aprobada, incompleta) |
| RF08 | Reporte de ventas por período para el dueño | CA34 | P32 | demostrado | todas las pruebas aprobadas y completas |
| RF09 | Mantenedores de productos, usuarios y clientes | CA33, CA35 | P31, P33 | parcial | pruebas aprobadas, pero CA35 está cubierto solo en parte: la creación de usuarios (S28) y clientes (S24) no tiene prueba; P33 solo prueba la denegación |
| RF10 | Autenticación y acceso según perfil | CA05, CA06, CA08 | P04, P05, P07 | parcial | pendiente: P04 (aprobada, incompleta), P05 (aprobada, incompleta), P07 (aprobada, incompleta) |
| RF11 | Órdenes de despacho para cocina en orden de llegada | CA24, CA25, CA26 | P23, P25 | parcial | pendiente: P23 (aprobada, incompleta), P25 (aprobada, incompleta) |
| RI01 | Las pantallas operan con los servicios reales a través del API Gateway, sin datos locales que sustituyan respuestas del backend | CA01, CA05, CA09, CA11, CA15 | P01, P04, P08, P11 | parcial | pendiente: P01 (aprobada, incompleta), P04 (aprobada, incompleta), P08 (aprobada, incompleta), P11 (aprobada, incompleta) |
| RI02 | Identidad y permisos se respetan de extremo a extremo: sin sesión, sesión expirada, rol sin permiso y recurso ajeno se rechazan sin modificar datos | CA07, CA19, CA23, CA27 | P06, P18, P21, P24 | parcial | pendiente: P18 (aprobada, incompleta), P21 (aprobada, incompleta), P24 (aprobada, incompleta) |
| RI03 | Ante una dependencia privada indisponible o demorada, la interfaz informa de forma comprensible, no deja estados inconsistentes y se recupera | CA03, CA16, CA21 | P03, P15, P19 | parcial | pendiente: P03 (aprobada, incompleta), P15 (aprobada, incompleta), P19 (aprobada, incompleta) |
| RI04 | GraphQL agrega al menos dos subsistemas en una pantalla real, respeta la autorización de campos y recursos, trata errores parciales y rechaza consultas que exceden el límite | CA18, CA19, CA20, CA21, CA22 | P17, P18, P19, P20, P22 | no demostrado | fallida: P20 |
| RI05 | Los componentes obtienen sus secretos del administrador de secretos sin exponer sus valores | CA28 | P26 | no demostrado | sin pruebas aprobadas todavía (P26: bloqueada) |
| RI06 | Los recorridos críticos funcionan en escritorio y móvil contra el mismo backend | CA29 | P27 | demostrado | todas las pruebas aprobadas y completas |

## Matriz de conclusiones (esqueleto)

Las columnas marcadas con ✎ las redacta el equipo en `06-resultados.md`; el resto sale de las ejecuciones. Evitar afirmaciones universales ("sin errores", "totalmente seguro", "listo para producción").

| Requisito | Afirmación ✎ | Criterios | Ejecuciones y evidencias | Resultado | Límite de validez ✎ | Riesgo pendiente ✎ | Próxima acción ✎ |
|---|---|---|---|---|---|---|---|
| RF01 | | CA01, CA04, CA09, CA10, CA14, CA15 | RUN01, RUN02, RUN05, RUN06, RUN22; E001, E002, E003, E004, E005, E020, E021, E022, E023, E024, E025, E070, E071, E072, E085, E086, E087, E088, E089, E090, E091, E092, E093, E094, E095, E096, E097, E098, E099, E100, E101, E102, E103, E104, E105, E106, E107, E108, E109, E110, E111, E255, E256, E257, E258, E259, E260, E261, E262, E263, E264, E265, E266, E267, E268, E269, E270, E271, E272, E273, E274, E275, E276, E277, E278, E279, E280, E281 | parcial | | | |
| RF02 | | CA11, CA12, CA13, CA17, CA25, CA26 | RUN05, RUN06, RUN09, RUN10, RUN22; E074, E075, E076, E077, E083, E084, E103, E104, E105, E106, E107, E108, E109, E110, E111, E112, E113, E114, E115, E116, E117, E118, E119, E120, E163, E164, E165, E166, E167, E168, E169, E174, E175, E176, E177, E178, E179, E180, E181, E182, E183, E184, E273, E274, E275, E276, E277, E278, E279, E280, E281, E282, E283, E284, E285, E286, E287, E288, E289, E290, E296, E297 | parcial | | | |
| RF03 | | CA31 | RUN21; E234, E235, E236, E237, E238, E239 | demostrado | | | |
| RF04 | | CA11, CA13 | RUN06, RUN22; E103, E104, E105, E106, E107, E108, E109, E110, E111, E112, E113, E114, E115, E116, E273, E274, E275, E276, E277, E278, E279, E280, E281, E282, E283, E284, E285, E286 | parcial | | | |
| RF05 | | CA30, CA32 | RUN21; E228, E229, E230, E231, E232, E233, E240, E241, E242, E243 | demostrado | | | |
| RF06 | | CA01, CA02, CA33 | RUN01, RUN02, RUN21; E001, E002, E003, E004, E005, E006, E007, E008, E009, E010, E011, E021, E022, E023, E024, E025, E026, E027, E028, E029, E030, E031, E244, E245, E246, E247, E248 | parcial | | | |
| RF07 | | CA11, CA18 | RUN06, RUN07, RUN08, RUN22; E103, E104, E105, E106, E107, E108, E109, E110, E111, E126, E127, E128, E129, E130, E147, E148, E149, E150, E151, E273, E274, E275, E276, E277, E278, E279, E280, E281 | parcial | | | |
| RF08 | | CA34 | RUN21; E249, E250, E251, E252, E253 | demostrado | | | |
| RF09 | | CA33, CA35 | RUN21; E244, E245, E246, E247, E248, E254 | parcial | | | |
| RF10 | | CA05, CA06, CA08 | RUN03, RUN04; E040, E041, E042, E043, E044, E045, E046, E047, E054, E055, E056, E057, E058, E059, E060, E061, E062, E063, E064, E065, E066, E067 | parcial | | | |
| RF11 | | CA24, CA25, CA26 | RUN09, RUN10; E163, E164, E165, E166, E167, E168, E169, E174, E175, E176, E177, E178, E179, E180, E181, E182, E183, E184 | parcial | | | |
| RI01 | | CA01, CA05, CA09, CA11, CA15 | RUN01, RUN02, RUN03, RUN04, RUN06, RUN22; E001, E002, E003, E004, E005, E021, E022, E023, E024, E025, E040, E041, E042, E043, E044, E057, E058, E059, E060, E061, E095, E096, E097, E098, E099, E103, E104, E105, E106, E107, E108, E109, E110, E111, E265, E266, E267, E268, E269, E273, E274, E275, E276, E277, E278, E279, E280, E281 | parcial | | | |
| RI02 | | CA07, CA19, CA23, CA27 | RUN03, RUN07, RUN08, RUN09, RUN10; E048, E049, E050, E051, E052, E053, E131, E132, E133, E134, E141, E142, E143, E152, E153, E154, E155, E160, E161, E162, E170, E171, E172, E173, E185, E186, E187, E188 | parcial | | | |
| RI03 | | CA03, CA16, CA21 | RUN01, RUN02, RUN05, RUN06, RUN07, RUN08, RUN22; E012, E013, E014, E015, E016, E017, E018, E019, E032, E033, E034, E035, E036, E037, E038, E039, E078, E079, E080, E081, E082, E121, E122, E123, E124, E125, E135, E136, E137, E138, E156, E157, E158, E159, E291, E292, E293, E294, E295 | parcial | | | |
| RI04 | | CA18, CA19, CA20, CA21, CA22 | RUN07, RUN08; E126, E127, E128, E129, E130, E131, E132, E133, E134, E135, E136, E137, E138, E139, E140, E144, E145, E146, E147, E148, E149, E150, E151, E152, E153, E154, E155, E156, E157, E158, E159 | no demostrado | | | |
| RI05 | | CA28 | RUN21; — | no demostrado | | | |
| RI06 | | CA29 | RUN21; E189, E190, E191, E192, E193, E194, E195, E196, E197, E198, E199, E200, E201, E202, E203, E204, E205, E206, E207, E208, E209, E210, E211, E212, E213, E214, E215, E216, E217, E218, E219, E220, E221, E222, E223, E224, E225, E226, E227 | demostrado | | | |
