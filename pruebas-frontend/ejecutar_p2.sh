source $HOME/work/verif.sh
export DEMO_PASSWORD=$(grep ^DEMO_PASSWORD .env | cut -d= -f2)
# Tres pedidos pagados hoy (para el reporte, CA34): totales distintos y productos distintos
for x in "cliente1@ejemplo.cl 1 1" "cliente2@ejemplo.cl 9 2" "cliente1@ejemplo.cl 17 3"; do
  $PY scripts/e3_verificar.py crear-pedido $x --pagar | grep '^listo'
done
node $HOME/work/jsd/test_p2.js
ctl salir 3; wait
