#!/bin/bash
# Verificación I00 dentro de una sola ejecución: levanta, verifica, detiene.
B=$HOME/work/repo/backend; PY=$HOME/work/venv312/bin/python; OUT=$HOME/work/run_all.out
cd $B; rm -f $HOME/work/ctl; mkfifo $HOME/work/ctl
exec 3<>$HOME/work/ctl
$PY scripts/run_all.py --reset --seed "$@" <&3 > $OUT 2>&1 &
for i in $(seq 1 40); do grep -q "seed terminado\|servicios activos" $OUT && grep -q "seed terminado" $OUT && break; sleep 1; done
L=$(ls -d logs/*/ | tail -1)
ctl(){ echo "$1" >&3; sleep ${2:-2}; }
