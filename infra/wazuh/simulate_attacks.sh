#!/usr/bin/env bash
# =============================================================================
# Simulador Seguro de Incidentes de Seguridad para Auditoria Continua (Wazuh)
# Ejecuta eventos controlados UNICAMENTE dentro del contenedor aislado
# auditoria_victim_srv (srv-empresa-prod-01) sin afectar el host Oracle.
# =============================================================================
set -euo pipefail

CONTAINER="${VICTIM_CONTAINER:-auditoria_victim_srv}"
ATTACKER_IP="${SIMULATED_ATTACKER_IP:-185.220.101.42}"
NOW_SYSLOG=$(date "+%b %e %H:%M:%S")
NOW_APACHE=$(date "+%d/%b/%Y:%H:%M:%S +0000")

echo "=== 1. Simulando Ataque de Fuerza Bruta SSH (A.5.15, A.8.5, A.8.15, A.8.20) ==="
docker exec "$CONTAINER" bash -c "
for i in \$(seq 1 12); do
  echo '${NOW_SYSLOG} srv-empresa-prod-01 sshd[410'\$i']: Failed password for invalid user admin from ${ATTACKER_IP} port 541'\$i' ssh2' >> /var/log/auth.log
done
echo '${NOW_SYSLOG} srv-empresa-prod-01 sshd[4199]: Failed password for root from ${ATTACKER_IP} port 54199 ssh2' >> /var/log/auth.log
"

echo "=== 2. Simulando Ataque Web SQL Injection & Path Traversal (A.8.20, A.8.25, A.8.28) ==="
docker exec "$CONTAINER" bash -c "
cat >> /var/log/nginx/access.log <<EOF
${ATTACKER_IP} - - [${NOW_APACHE}] \"GET /api/v1/clientes?id=1%20UNION%20SELECT%20username,password%20FROM%20users-- HTTP/1.1\" 403 162 \"-\" \"sqlmap/1.8\"
${ATTACKER_IP} - - [${NOW_APACHE}] \"GET /api/v1/clientes?id=1%27%20OR%20%271%27=%271 HTTP/1.1\" 403 162 \"-\" \"sqlmap/1.8\"
${ATTACKER_IP} - - [${NOW_APACHE}] \"GET /../../../../etc/passwd HTTP/1.1\" 403 162 \"-\" \"Mozilla/5.0\"
EOF
"

echo "=== 3. Simulando Creacion de Usuario No Autorizado / Escalamiento Sudo (A.5.16, A.8.2) ==="
docker exec "$CONTAINER" bash -c "
echo '${NOW_SYSLOG} srv-empresa-prod-01 useradd[5201]: new user: name=svc_backdoor_demo, UID=1099, GID=1099, home=/home/svc_backdoor_demo, shell=/bin/bash' >> /var/log/auth.log
echo '${NOW_SYSLOG} srv-empresa-prod-01 sudo:   deploy : 3 incorrect password attempts ; TTY=pts/1 ; PWD=/etc/empresa_app ; USER=root ; COMMAND=/bin/bash' >> /var/log/auth.log
"

echo "=== 4. Simulando Alteracion No Autorizada de Archivo Critico FIM (A.8.9, A.8.32) ==="
docker exec "$CONTAINER" bash -c "
echo '# MODIFICACION NO AUTORIZADA SIMULADA $(date -u +%Y-%m-%dT%H:%M:%SZ)' >> /etc/empresa_app/database.conf
echo 'TLS_REQUIRED=false' >> /etc/empresa_app/database.conf
"

echo "=== Simulaciones inyectadas en ${CONTAINER}. Espera 10-15 segundos y pulsa 'Sincronizar Wazuh' en la web ==="
