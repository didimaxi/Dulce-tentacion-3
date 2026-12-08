source $HOME/work/verif.sh
export DEMO_PASSWORD=$(grep ^DEMO_PASSWORD .env | cut -d= -f2) OUTBOX=$B/data/outbox
echo "== I02"; node $HOME/work/jsd/test_i02.js
ctl salir 3; wait; exec 3>&-
source $HOME/work/verif.sh
echo "== regresión I01"; node $HOME/work/jsd/test_i01.js normal | grep -c "^OK" | sed "s/^/OK: /"
echo "== regresión pytest"; $PY -m pytest tests -q -p no:cacheprovider 2>&1 | tail -1
ctl salir 3; wait
