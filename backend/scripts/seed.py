"""Crea usuarios de prueba (con los servicios en marcha). Uso: python scripts/seed.py"""
import os, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common.lib import call
PW = os.environ["DEMO_PASSWORD"]
INTERNOS = [("admin@dulce.cl", "Ana Administradora", "admin"), ("despacho@dulce.cl", "Diego Despacho", "despacho"), ("dueno@dulce.cl", "Daniela Dueña", "dueno")]
CLIENTES = [("cliente1@ejemplo.cl", "María Pérez Soto", "12345678-5"), ("cliente2@ejemplo.cl", "Juan Rojas Díaz", "11111111-1")]
for correo, nombre, rol in INTERNOS:
    r = call("auth", "POST", "/internal/usuarios", json={"correo": correo, "nombre": nombre, "roles": [rol], "clave": PW, "estado": "ACTIVO"})
    print(correo, r.status_code)
for correo, nombre, run in CLIENTES:
    r = call("auth", "POST", "/internal/usuarios", json={"correo": correo, "nombre": nombre, "roles": ["cliente"], "clave": PW, "estado": "ACTIVO"})
    if r.status_code == 201:
        call("clients", "POST", "/internal/clients", json={"id": r.json()["id"], "run": run, "correo": correo, "nombreCompleto": nombre, "direccion": "Calle Falsa 123",
             "comuna": "Providencia", "provincia": "Santiago", "region": "Metropolitana", "fechaNacimiento": "1995-04-12", "sexo": "F", "telefono": "+56911112222"})
    print(correo, r.status_code)
print("Clave de todas las cuentas de prueba: valor de DEMO_PASSWORD en .env")
