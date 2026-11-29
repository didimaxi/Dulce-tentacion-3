"""Levanta todos los servicios en local (sin Docker). Uso: python scripts/run_all.py"""
import subprocess, sys, time, pathlib, signal
ROOT = pathlib.Path(__file__).resolve().parent.parent
SERVICIOS = [("auth", 9100), ("clients", 9101), ("inventory", 9102), ("orders", 9103), ("payments", 9104), ("graphql", 9105), ("gateway", 8000)]
procs = [subprocess.Popen([sys.executable, "-m", "uvicorn", f"services.{n}.main:app", "--host", "127.0.0.1", "--port", str(p), "--log-level", "warning"], cwd=ROOT) for n, p in SERVICIOS]
print("Servicios iniciados. Abre http://localhost:8000  (Ctrl+C para detener)")
try:
    while all(p.poll() is None for p in procs):
        time.sleep(1)
except KeyboardInterrupt:
    pass
for p in procs:
    p.terminate()
