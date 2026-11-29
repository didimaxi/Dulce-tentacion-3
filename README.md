# Dulce Tentación — Evaluación 3

Integración del frontend responsivo con el backend seguro de microservicios, y su validación basada en evidencias. Caso 19 adaptado a una pastelería.

Integrantes: Maximiliano Corrotea · Esteban Yanes · Docente: Ernesto Vivanco

## Estructura

| Carpeta | Contenido |
|---|---|
| `backend/` | API Gateway, auth, clients, inventory, orders, payments, graphql (FastAPI + SQLite), Docker Compose con Vault, scripts y pruebas. Ver `backend/README.md` |
| `frontend/dulceTentacion/` | Sitio HTML, CSS, JavaScript y Bootstrap. El gateway lo sirve en el mismo origen |
| `docs/e3/` | Expediente de validación de la Evaluación 3: línea base, criterios, bitácora, ejecuciones, evidencias, incidencias y resultados |

La línea base, sin cambios de código, está en la etiqueta `e3-linea-base`.

## Inicio rápido (Windows PowerShell)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/gen_env.py                  # solo la primera vez: crea .env con secretos aleatorios
python scripts/run_all.py --reset --seed   # estado inicial + cuentas de prueba; dejar la ventana abierta
```

Abrir http://localhost:8000. Las cuentas de prueba están en `docs/e3/01-linea-base.md` §8.3; su clave es `DEMO_PASSWORD` de `backend/.env` y no debe aparecer en capturas ni documentos.

Pruebas automatizadas, en otra terminal con el entorno activado: `python -m pytest tests -q` desde `backend/`.
