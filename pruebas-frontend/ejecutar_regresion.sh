source $HOME/work/verif.sh
export DEMO_PASSWORD=$(grep ^DEMO_PASSWORD .env | cut -d= -f2) OUTBOX=$B/data/outbox
echo "I01: $(node $HOME/work/jsd/test_i01.js normal | grep -c '^OK') OK, $(node $HOME/work/jsd/test_i01.js normal | grep -c FALLA) FALLA"
echo "I02: $(node $HOME/work/jsd/test_i02.js | tee $HOME/work/i02.out | grep -c '^OK') OK"; grep -E 'FALLA|ERROR' $HOME/work/i02.out
ctl salir 3; wait; exec 3>&-
source $HOME/work/verif.sh
echo "pytest: $($PY -m pytest tests -q -p no:cacheprovider 2>&1 | tail -1)"
ctl salir 3; wait
