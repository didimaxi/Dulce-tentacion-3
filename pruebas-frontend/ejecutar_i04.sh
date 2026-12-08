source $HOME/work/verif.sh
export DEMO_PASSWORD=$(grep ^DEMO_PASSWORD .env | cut -d= -f2)
rm -f $HOME/work/{detener_payments,payments_abajo,iniciar_payments,payments_arriba}
DT1=$($PY scripts/e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 2 --pagar | grep '^listo' | cut -d' ' -f2)
DT2=$($PY scripts/e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 1 | grep '^listo' | cut -d' ' -f2)
DT3=$($PY scripts/e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 1 --pagar | grep '^listo' | cut -d' ' -f2)
echo "preparación: DT1=$DT1 (pagado) DT2=$DT2 (pendiente) DT3=$DT3 (pagado)"
node $HOME/work/jsd/test_i04.js $DT1 $DT2 $DT3 > $HOME/work/i04.out 2>&1 & NP=$!
for i in $(seq 1 160); do [ -f $HOME/work/detener_payments ] && break; sleep 0.25; done
ctl "detener payments" 2; touch $HOME/work/payments_abajo
for i in $(seq 1 160); do [ -f $HOME/work/iniciar_payments ] && break; sleep 0.25; done
ctl "iniciar payments" 5; touch $HOME/work/payments_arriba
wait $NP; grep -v '^RID_P20' $HOME/work/i04.out
R=$(grep RID_P20 $HOME/work/i04.out | cut -d= -f2); echo "== logs del rid de P20 ($R):"; grep -h "rid=$R " $L/*.log | cut -d' ' -f2-
ctl salir 3; wait
