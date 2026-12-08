source $HOME/work/verif.sh
export DEMO_PASSWORD=$(grep ^DEMO_PASSWORD .env | cut -d= -f2)
rm -f $HOME/work/{detener_payments,payments_abajo,iniciar_payments,payments_arriba}
$PY scripts/e3_verificar.py preparar-stock 9 2 | tail -1
node $HOME/work/jsd/test_i03.js > $HOME/work/i03.out 2>&1 & NP=$!
for i in $(seq 1 120); do [ -f $HOME/work/detener_payments ] && break; sleep 0.25; done
ctl "detener payments" 2; touch $HOME/work/payments_abajo
for i in $(seq 1 120); do [ -f $HOME/work/iniciar_payments ] && break; sleep 0.25; done
ctl "iniciar payments" 5; touch $HOME/work/payments_arriba
wait $NP; cat $HOME/work/i03.out | grep -v '^PEDIDO'
OID=$(grep PEDIDO_PAGADO $HOME/work/i03.out | cut -d= -f2); echo "== V-API/V-DB del pedido pagado $OID"; $PY scripts/e3_verificar.py pedido $OID | grep -E '^pedido|ventas|boletas|pagos |eventos|outbox'
ctl salir 3; wait
