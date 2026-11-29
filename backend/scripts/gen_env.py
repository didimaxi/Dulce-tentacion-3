"""Crea .env con secretos aleatorios (no se sube a git). Uso: python scripts/gen_env.py"""
import secrets, pathlib
f = pathlib.Path(__file__).resolve().parent.parent / ".env"
if f.exists():
    print(".env ya existe; no se modifica")
else:
    refs = ["auth_in", "clients_in", "inventory_in", "orders_in", "payments_in", "graphql_in", "webhook_hmac"]
    lineas = [f"SECRET_{r.upper()}={secrets.token_urlsafe(32)}" for r in refs]
    lineas += ["DEMO_PASSWORD=" + secrets.token_urlsafe(12) + "A1", "PAYMENTS_SANDBOX=1", "COBERTURA_COMUNAS=Providencia,Santiago,Ñuñoa,Las Condes,Recoleta,Independencia"]
    f.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(".env creado")
