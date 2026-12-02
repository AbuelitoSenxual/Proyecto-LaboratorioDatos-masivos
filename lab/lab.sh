#!/bin/bash
# Script sencillo para manejar el laboratorio Hadoop + Hive + Spark + Jupyter
# Uso:
# ./lab.sh start    -> Inicia todos los servicios
# ./lab.sh stop     -> Detiene todos los servicios (pero conserva los datos)
# ./lab.sh restart  -> Reinicia servicios (conserva los datos)
# ./lab.sh status   -> Muestra estado de contenedores
# ./lab.sh reset    -> Detiene y borra datos (elimina volúmenes) ⚠️

CMD=$1

case "$CMD" in
  start)
    echo "Iniciando laboratorio..."
    docker compose up -d
    ;;
  stop)
    echo "Deteniendo laboratorio (datos preservados)..."
    docker compose down
    ;;
  restart)
    echo "Reiniciando laboratorio..."
    docker compose down
    docker compose up -d
    ;;
  status)
    echo "Estado de los contenedores:"
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    ;;
  reset)
    echo "Esto borrará todos los datos de HDFS y volúmenes persistentes."
    read -p "¿Seguro que quieres continuar? (yes/no): " CONFIRM
    if [ "$CONFIRM" == "yes" ]; then
      docker compose down -v
      echo "Entorno reseteado completamente."
    else
      echo "Operación cancelada."
    fi
    ;;
  *)
    echo "Uso: $0 {start|stop|restart|status|reset}"
    ;;
esac
