source $HOME/work/verif.sh
N=$HOME/work/jsd; rm -f $HOME/work/listo_reintentar $HOME/work/inventory_arriba
echo "== fase normal"; node $N/test_i01.js normal
echo "== fase agotado"; $PY scripts/e3_verificar.py preparar-stock 17 20 --no-disponible | tail -1; node $N/test_i01.js agotado; $PY scripts/e3_verificar.py preparar-stock 17 20 | tail -1
echo "== fase caido"; ctl "detener inventory"
node $N/test_i01.js caido & NP=$!
for i in $(seq 1 60); do [ -f $HOME/work/listo_reintentar ] && break; sleep 0.25; done
ctl "iniciar inventory" 4; touch $HOME/work/inventory_arriba; wait $NP
echo "== regresión pytest"; $PY -m pytest tests -q -p no:cacheprovider 2>&1 | tail -1
grep -h ' S01 ' $L/gateway.log | awk '{print $6,$9}' | sort | uniq -c
ctl salir 3; wait
