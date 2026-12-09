"""Pruebas unitarias de las correcciones de la Etapa 5 (no necesitan el sistema en ejecución)."""
import importlib.util, pathlib, sys

import pytest
from graphql import parse, validate

BACKEND = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))


def cargar(servicio):
    nombre = f"svc_{servicio}"
    spec = importlib.util.spec_from_file_location(nombre, BACKEND / "services" / servicio / "main.py")
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = modulo
    spec.loader.exec_module(modulo)
    return modulo


@pytest.fixture(scope="module")
def gql():
    return cargar("graphql")


@pytest.fixture(scope="module")
def orders():
    return cargar("orders")


def errores(gql, consulta):
    return [e.message for e in validate(gql.schema._schema, parse(consulta), [gql.LimiteProfundidad])]


def test_inc01_introspeccion_profunda_se_rechaza(gql):
    assert errores(gql, "{__schema{types{fields{type{ofType{name}}}}}}")


def test_inc01_fragmentos_no_esquivan_el_limite(gql):
    assert errores(gql, "fragment F on __Type{fields{type{ofType{name}}}} query Q {__schema{types{...F}}}")


def test_inc01_consultas_de_la_aplicacion_siguen_aceptadas(gql):
    campos = "id estado total creado entrega { tipo direccion comuna } items { nombre cantidad precioUnitario } pago { estado } advertencias"
    assert not errores(gql, "query H($first: Int!, $offset: Int!) { miHistorial(first: $first, offset: $offset) { %s } }" % campos)
    assert not errores(gql, '{ resumenPedido(id:"x"){ id cliente{ nombreCompleto telefono } } }')
    assert not errores(gql, "{__schema{types{fields{type{name}}}}}")  # profundidad 4: dentro del límite


def test_c12_boleta_escapa_nombres_de_producto(orders):
    html = orders.boleta_html({"id": "P1", "total": 12500,
                               "items": [{"nombre": "<img src=x onerror=alert(1)>", "cantidad": 2, "precioUnitario": 6250}]}, 7)
    assert "<img" not in html and "&lt;img src=x onerror=alert(1)&gt;" in html
    assert "$6.250" in html and "Total: $12.500" in html


def test_c11_esc_neutraliza_comillas_y_etiquetas(orders):
    assert orders.esc('"><script>x</script>') == "&quot;&gt;&lt;script&gt;x&lt;/script&gt;"
    assert orders.esc(None) == ""
