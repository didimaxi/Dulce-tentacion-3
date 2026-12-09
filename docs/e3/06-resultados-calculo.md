# Etapa 6 — Cálculo de indicadores (generado)

> Archivo generado por `e3 indicadores` el 2026-12-09T01:45:40-03:00 sobre la versión `e3-ejecucion-2-1-ga3a0698`. **No editar a mano**: se sobrescribe. El análisis y las conclusiones van en `06-resultados.md`.

## Indicadores

| Indicador | Numerador | Denominador | Resultado | Cuidado de interpretación |
|---|---|---|---|---|
| Cobertura del diseño | 17 requisitos con criterios y pruebas | 17 requisitos en alcance | 100.0 % | Mide planificación, no logro funcional |
| Ejecución del plan | 33 pruebas distintas aprobadas o fallidas | 34 pruebas planificadas | 97.1 % | Bloqueadas: **1** · No ejecutadas: **0** (no se eliminan del plan) |
| Aprobación observada | 33 aprobadas | 33 ejecutadas | 100.0 % | Fallidas: **0**. Ejecuciones individuales: 131 de 132 planificadas con resultado (5 reemplazadas por repetición; 1 corregidas y revalidadas) |
| Logro demostrado | 15 requisitos demostrados | 17 requisitos en alcance | 88.2 % | Parciales: **1** · No demostrados: **1** |

Los porcentajes describen esta validación, no la probabilidad de éxito en producción.

**Criterio de consolidación.** Consolidación de repeticiones (por prueba distinta): **fallida** si al menos una ejecución falló; **aprobada** si al menos una aprobó y ninguna falló; **bloqueada** si ninguna aprobó ni falló y al menos una quedó bloqueada; **no ejecutada** en otro caso. Una prueba aprobada es **completa** solo si aprobaron todas sus ejecuciones planificadas (cada viewport y cada repetición) y cada una cita evidencias. Una ejecución bloqueada por un error de la herramienta de prueba y repetida completa en otra RUN se marca "Reemplazada por RUNnn" en la planilla: queda a la vista, pero cuenta su repetición. Una ejecución **fallida** por un defecto del sistema que se corrigió en la Etapa 5 se marca "Corregida y revalidada en RUNnn": cuenta la revalidación sobre la versión corregida, y la falla original se informa aparte en "Antes de la corrección".

**Criterio de logro.** Un requisito cuenta como **demostrado** solo si todas las pruebas de todos sus criterios están aprobadas y completas. Si hay alguna fallida es **no demostrado**; en cualquier otro caso (aprobadas incompletas, bloqueadas o sin ejecutar) es **parcial** y no suma al indicador, como exige la pauta.

## Antes de la corrección

Ejecuciones que fallaron por un defecto del sistema, corregido en la Etapa 5 y revalidado sobre la versión nueva. Siguen en la planilla y en las fichas de sus RUN originales.

| RUN | Prueba | Estado original | Incidencia | Evidencias | Revalidación |
|---|---|---|---|---|---|
| RUN07 | P20 | fallida | INC01 | E139, E140 | Corregida y revalidada en RUN25 (e3-correccion-1, INC01): aprobada, rid 6cf911f6c760, E395 y E396 |

## Pruebas distintas

| Prueba | Ejecuciones planificadas | Aprobadas | Fallidas | Bloqueadas | No ejecutadas | Consolidado | Completa |
|---|---|---|---|---|---|---|---|
| P01 | 4 | 4 | 0 | 0 | 0 | aprobada | sí |
| P02 | 4 | 4 | 0 | 0 | 0 | aprobada | sí |
| P03 | 4 | 4 | 0 | 0 | 0 | aprobada | sí |
| P04 | 4 | 4 | 0 | 0 | 0 | aprobada | sí |
| P05 | 4 | 4 | 0 | 0 | 0 | aprobada | sí |
| P06 | 1 | 1 | 0 | 0 | 0 | aprobada | sí |
| P07 | 4 | 4 | 0 | 0 | 0 | aprobada | sí |
| P08 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P09 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P10 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P11 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P12 | 7 | 7 | 0 | 0 | 0 | aprobada | sí |
| P13 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P14 | 7 | 7 | 0 | 0 | 0 | aprobada | sí |
| P15 | 7 | 7 | 0 | 0 | 0 | aprobada | sí |
| P16 | 4 | 4 | 0 | 0 | 0 | aprobada | sí |
| P17 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P18 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P19 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P20 | 2 | 2 | 0 | 0 | 0 | aprobada | sí |
| P21 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P22 | 2 | 2 | 0 | 0 | 0 | aprobada | sí |
| P23 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P24 | 6 | 6 | 0 | 0 | 0 | aprobada | sí |
| P25 | 3 | 3 | 0 | 0 | 0 | aprobada | sí |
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
| RF01 | Armar un pedido con productos disponibles | CA01, CA04, CA09, CA10, CA14, CA15 | P01, P08, P09, P10, P11, P14, P34 | demostrado | todas las pruebas aprobadas y completas |
| RF02 | Preparar la orden solo después de confirmar el pago | CA11, CA12, CA13, CA17, CA25, CA26 | P11, P12, P13, P16, P23, P25 | demostrado | todas las pruebas aprobadas y completas |
| RF03 | Anular la compra indicando motivo | CA31 | P29 | demostrado | todas las pruebas aprobadas y completas |
| RF04 | Venta de pedidos de clientes registrados en caja virtual | CA11, CA13 | P11, P13 | demostrado | todas las pruebas aprobadas y completas |
| RF05 | Registro de clientes por web o por administrador, con validación real del correo | CA30, CA32 | P28, P30 | demostrado | todas las pruebas aprobadas y completas |
| RF06 | Consultar y actualizar la disponibilidad de productos | CA01, CA02, CA33 | P01, P02, P31 | demostrado | todas las pruebas aprobadas y completas |
| RF07 | Boleta digital por venta enviada al correo del cliente | CA11, CA18 | P11, P17 | demostrado | todas las pruebas aprobadas y completas |
| RF08 | Reporte de ventas por período para el dueño | CA34 | P32 | demostrado | todas las pruebas aprobadas y completas |
| RF09 | Mantenedores de productos, usuarios y clientes | CA33, CA35 | P31, P33 | parcial | pruebas aprobadas, pero CA35 está cubierto solo en parte: la creación de usuarios (S28) y clientes (S24) no tiene prueba; P33 solo prueba la denegación |
| RF10 | Autenticación y acceso según perfil | CA05, CA06, CA08 | P04, P05, P07 | demostrado | todas las pruebas aprobadas y completas |
| RF11 | Órdenes de despacho para cocina en orden de llegada | CA24, CA25, CA26 | P23, P25 | demostrado | todas las pruebas aprobadas y completas |
| RI01 | Las pantallas operan con los servicios reales a través del API Gateway, sin datos locales que sustituyan respuestas del backend | CA01, CA05, CA09, CA11, CA15 | P01, P04, P08, P11 | demostrado | todas las pruebas aprobadas y completas |
| RI02 | Identidad y permisos se respetan de extremo a extremo: sin sesión, sesión expirada, rol sin permiso y recurso ajeno se rechazan sin modificar datos | CA07, CA19, CA23, CA27 | P06, P18, P21, P24 | demostrado | todas las pruebas aprobadas y completas |
| RI03 | Ante una dependencia privada indisponible o demorada, la interfaz informa de forma comprensible, no deja estados inconsistentes y se recupera | CA03, CA16, CA21 | P03, P15, P19 | demostrado | todas las pruebas aprobadas y completas |
| RI04 | GraphQL agrega al menos dos subsistemas en una pantalla real, respeta la autorización de campos y recursos, trata errores parciales y rechaza consultas que exceden el límite | CA18, CA19, CA20, CA21, CA22 | P17, P18, P19, P20, P22 | demostrado | todas las pruebas aprobadas y completas |
| RI05 | Los componentes obtienen sus secretos del administrador de secretos sin exponer sus valores | CA28 | P26 | no demostrado | sin pruebas aprobadas todavía (P26: bloqueada) |
| RI06 | Los recorridos críticos funcionan en escritorio y móvil contra el mismo backend | CA29 | P27 | demostrado | todas las pruebas aprobadas y completas |

## Matriz de conclusiones (esqueleto)

Las columnas marcadas con ✎ las redacta el equipo en `06-resultados.md`; el resto sale de las ejecuciones. Evitar afirmaciones universales ("sin errores", "totalmente seguro", "listo para producción").

| Requisito | Afirmación ✎ | Criterios | Ejecuciones y evidencias | Resultado | Límite de validez ✎ | Riesgo pendiente ✎ | Próxima acción ✎ |
|---|---|---|---|---|---|---|---|
| RF01 | | CA01, CA04, CA09, CA10, CA14, CA15 | RUN01, RUN02, RUN05, RUN06, RUN11, RUN12, RUN15, RUN16, RUN22, RUN23, RUN24; E001, E002, E003, E004, E005, E020, E021, E022, E023, E024, E025, E070, E071, E072, E085, E086, E087, E088, E089, E090, E091, E092, E093, E094, E095, E096, E097, E098, E099, E100, E101, E102, E103, E104, E105, E106, E107, E108, E109, E110, E111, E255, E256, E257, E258, E259, E260, E261, E262, E263, E264, E265, E266, E267, E268, E269, E270, E271, E272, E273, E274, E275, E276, E277, E278, E279, E280, E281, E298, E299, E300, E301, E302, E303, E304, E305, E306, E307, E308, E309, E310, E311, E312, E313, E314, E315, E316, E317, E318, E319, E320, E321, E322, E323, E324, E341, E342, E343, E344, E345, E346, E347, E348, E349, E350, E351, E352, E353, E354, E355, E356, E357, E358, E359, E360, E361, E362, E363, E364, E365, E366, E367, E445, E446, E447, E448, E449, E464, E465, E466, E467, E468, E505, E506, E507, E508, E509, E510, E511, E512, E513, E514, E515, E516, E517, E518, E519, E520, E521, E522, E523, E524, E525, E526, E527, E528, E529, E530, E531, E548, E549, E550, E551, E552, E553, E554, E555, E556, E557, E558, E559, E560, E561, E562, E563, E564, E565, E566, E567, E568, E569, E570, E571, E572, E573, E574 | demostrado | | | |
| RF02 | | CA11, CA12, CA13, CA17, CA25, CA26 | RUN05, RUN06, RUN09, RUN10, RUN15, RUN16, RUN19, RUN20, RUN22, RUN23, RUN24, RUN27, RUN28; E074, E075, E076, E077, E083, E084, E103, E104, E105, E106, E107, E108, E109, E110, E111, E112, E113, E114, E115, E116, E117, E118, E119, E120, E163, E164, E165, E166, E167, E168, E169, E174, E175, E176, E177, E178, E179, E180, E181, E182, E183, E184, E273, E274, E275, E276, E277, E278, E279, E280, E281, E282, E283, E284, E285, E286, E287, E288, E289, E290, E296, E297, E316, E317, E318, E319, E320, E321, E322, E323, E324, E325, E326, E327, E328, E329, E330, E331, E332, E333, E339, E340, E359, E360, E361, E362, E363, E364, E365, E366, E367, E368, E369, E370, E371, E372, E373, E374, E375, E376, E419, E420, E421, E422, E423, E424, E425, E430, E431, E432, E433, E434, E435, E436, E437, E438, E439, E440, E523, E524, E525, E526, E527, E528, E529, E530, E531, E532, E533, E534, E535, E536, E537, E538, E539, E540, E546, E547, E566, E567, E568, E569, E570, E571, E572, E573, E574, E575, E576, E577, E578, E579, E580, E581, E582, E583, E623, E624, E625, E626, E627, E628, E629, E634, E635, E636, E637, E638, E639, E640, E641, E642, E643, E644 | demostrado | | | |
| RF03 | | CA31 | RUN21; E234, E235, E236, E237, E238, E239 | demostrado | | | |
| RF04 | | CA11, CA13 | RUN06, RUN15, RUN16, RUN22, RUN23, RUN24; E103, E104, E105, E106, E107, E108, E109, E110, E111, E112, E113, E114, E115, E116, E273, E274, E275, E276, E277, E278, E279, E280, E281, E282, E283, E284, E285, E286, E316, E317, E318, E319, E320, E321, E322, E323, E324, E325, E326, E327, E328, E329, E359, E360, E361, E362, E363, E364, E365, E366, E367, E368, E369, E370, E371, E372, E523, E524, E525, E526, E527, E528, E529, E530, E531, E532, E533, E534, E535, E536, E566, E567, E568, E569, E570, E571, E572, E573, E574, E575, E576, E577, E578, E579 | demostrado | | | |
| RF05 | | CA30, CA32 | RUN21; E228, E229, E230, E231, E232, E233, E240, E241, E242, E243 | demostrado | | | |
| RF06 | | CA01, CA02, CA33 | RUN01, RUN02, RUN11, RUN12, RUN21; E001, E002, E003, E004, E005, E006, E007, E008, E009, E010, E011, E021, E022, E023, E024, E025, E026, E027, E028, E029, E030, E031, E244, E245, E246, E247, E248, E445, E446, E447, E448, E449, E450, E451, E452, E453, E454, E455, E464, E465, E466, E467, E468, E469, E470, E471, E472, E473, E474 | demostrado | | | |
| RF07 | | CA11, CA18 | RUN06, RUN07, RUN08, RUN15, RUN16, RUN17, RUN18, RUN22, RUN23, RUN24, RUN25, RUN26; E103, E104, E105, E106, E107, E108, E109, E110, E111, E126, E127, E128, E129, E130, E147, E148, E149, E150, E151, E273, E274, E275, E276, E277, E278, E279, E280, E281, E316, E317, E318, E319, E320, E321, E322, E323, E324, E359, E360, E361, E362, E363, E364, E365, E366, E367, E382, E383, E384, E385, E386, E403, E404, E405, E406, E407, E523, E524, E525, E526, E527, E528, E529, E530, E531, E566, E567, E568, E569, E570, E571, E572, E573, E574, E589, E590, E591, E592, E593, E607, E608, E609, E610, E611 | demostrado | | | |
| RF08 | | CA34 | RUN21; E249, E250, E251, E252, E253 | demostrado | | | |
| RF09 | | CA33, CA35 | RUN21; E244, E245, E246, E247, E248, E254 | parcial | | | |
| RF10 | | CA05, CA06, CA08 | RUN03, RUN04, RUN13, RUN14; E040, E041, E042, E043, E044, E045, E046, E047, E054, E055, E056, E057, E058, E059, E060, E061, E062, E063, E064, E065, E066, E067, E483, E484, E485, E486, E487, E488, E489, E490, E491, E492, E493, E494, E495, E496, E497, E498, E499, E500, E501, E502, E503, E504 | demostrado | | | |
| RF11 | | CA24, CA25, CA26 | RUN09, RUN10, RUN19, RUN20, RUN27, RUN28; E163, E164, E165, E166, E167, E168, E169, E174, E175, E176, E177, E178, E179, E180, E181, E182, E183, E184, E419, E420, E421, E422, E423, E424, E425, E430, E431, E432, E433, E434, E435, E436, E437, E438, E439, E440, E623, E624, E625, E626, E627, E628, E629, E634, E635, E636, E637, E638, E639, E640, E641, E642, E643, E644 | demostrado | | | |
| RI01 | | CA01, CA05, CA09, CA11, CA15 | RUN01, RUN02, RUN03, RUN04, RUN06, RUN11, RUN12, RUN13, RUN14, RUN15, RUN16, RUN22, RUN23, RUN24; E001, E002, E003, E004, E005, E021, E022, E023, E024, E025, E040, E041, E042, E043, E044, E057, E058, E059, E060, E061, E095, E096, E097, E098, E099, E103, E104, E105, E106, E107, E108, E109, E110, E111, E265, E266, E267, E268, E269, E273, E274, E275, E276, E277, E278, E279, E280, E281, E308, E309, E310, E311, E312, E316, E317, E318, E319, E320, E321, E322, E323, E324, E351, E352, E353, E354, E355, E359, E360, E361, E362, E363, E364, E365, E366, E367, E445, E446, E447, E448, E449, E464, E465, E466, E467, E468, E483, E484, E485, E486, E487, E494, E495, E496, E497, E498, E515, E516, E517, E518, E519, E523, E524, E525, E526, E527, E528, E529, E530, E531, E558, E559, E560, E561, E562, E566, E567, E568, E569, E570, E571, E572, E573, E574 | demostrado | | | |
| RI02 | | CA07, CA19, CA23, CA27 | RUN03, RUN07, RUN08, RUN09, RUN10, RUN17, RUN18, RUN19, RUN20, RUN25, RUN26, RUN27, RUN28; E048, E049, E050, E051, E052, E053, E131, E132, E133, E134, E141, E142, E143, E152, E153, E154, E155, E160, E161, E162, E170, E171, E172, E173, E185, E186, E187, E188, E387, E388, E389, E390, E397, E398, E399, E408, E409, E410, E411, E416, E417, E418, E426, E427, E428, E429, E441, E442, E443, E444, E594, E595, E596, E597, E604, E605, E606, E612, E613, E614, E615, E620, E621, E622, E630, E631, E632, E633, E645, E646, E647, E648 | demostrado | | | |
| RI03 | | CA03, CA16, CA21 | RUN01, RUN02, RUN05, RUN06, RUN07, RUN08, RUN11, RUN12, RUN15, RUN16, RUN17, RUN18, RUN22, RUN23, RUN24, RUN25, RUN26; E012, E013, E014, E015, E016, E017, E018, E019, E032, E033, E034, E035, E036, E037, E038, E039, E078, E079, E080, E081, E082, E121, E122, E123, E124, E125, E135, E136, E137, E138, E156, E157, E158, E159, E291, E292, E293, E294, E295, E334, E335, E336, E337, E338, E377, E378, E379, E380, E381, E391, E392, E393, E394, E412, E413, E414, E415, E456, E457, E458, E459, E460, E461, E462, E463, E475, E476, E477, E478, E479, E480, E481, E482, E541, E542, E543, E544, E545, E584, E585, E586, E587, E588, E598, E599, E600, E601, E616, E617, E618, E619 | demostrado | | | |
| RI04 | | CA18, CA19, CA20, CA21, CA22 | RUN07, RUN08, RUN17, RUN18, RUN25, RUN26; E126, E127, E128, E129, E130, E131, E132, E133, E134, E135, E136, E137, E138, E144, E145, E146, E147, E148, E149, E150, E151, E152, E153, E154, E155, E156, E157, E158, E159, E382, E383, E384, E385, E386, E387, E388, E389, E390, E391, E392, E393, E394, E395, E396, E400, E401, E402, E403, E404, E405, E406, E407, E408, E409, E410, E411, E412, E413, E414, E415, E589, E590, E591, E592, E593, E594, E595, E596, E597, E598, E599, E600, E601, E602, E603, E607, E608, E609, E610, E611, E612, E613, E614, E615, E616, E617, E618, E619 | demostrado | | | |
| RI05 | | CA28 | RUN21; — | no demostrado | | | |
| RI06 | | CA29 | RUN21; E189, E190, E191, E192, E193, E194, E195, E196, E197, E198, E199, E200, E201, E202, E203, E204, E205, E206, E207, E208, E209, E210, E211, E212, E213, E214, E215, E216, E217, E218, E219, E220, E221, E222, E223, E224, E225, E226, E227 | demostrado | | | |
