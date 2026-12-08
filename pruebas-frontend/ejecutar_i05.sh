source $HOME/work/verif.sh
export DEMO_PASSWORD=$(grep ^DEMO_PASSWORD .env | cut -d= -f2)
DT3=$($PY scripts/e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 1 --pagar | grep '^listo' | cut -d' ' -f2)
sleep 1.1
DT4=$($PY scripts/e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 1 --pagar | grep '^listo' | cut -d' ' -f2)
DT5=$($PY scripts/e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 1 | grep '^listo' | cut -d' ' -f2)
echo "preparación: DT3=$DT3 (pagado) DT4=$DT4 (pagado después) DT5=$DT5 (pendiente)"
node $HOME/work/jsd/test_i05.js $DT3 $DT4 $DT5
ctl salir 3; wait
