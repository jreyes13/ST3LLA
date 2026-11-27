#!/usr/bin/env bash
set -euo pipefail

# ST3LLA 2.0 — One-Click Sync & Production Deployer (st3lla.jreyes13.net)
cd "$(dirname "$0")/.."

echo "🚀 Syncing ST3LLA 2.0 to IONOS VPS (st3lla.jreyes13.net)..."
rsync -avz --exclude="raw_arrays" -e "ssh -i ~/.ssh/id_ionos_vps" \
  index.html app.html README.md assets data \
  root@212.227.90.9:/var/www/vhosts/jreyes13.net/st3lla/

ssh -i ~/.ssh/id_ionos_vps root@212.227.90.9 \
  "chown -R jreyes169:psacln /var/www/vhosts/jreyes13.net/st3lla/index.html /var/www/vhosts/jreyes13.net/st3lla/app.html /var/www/vhosts/jreyes13.net/st3lla/README.md /var/www/vhosts/jreyes13.net/st3lla/data /var/www/vhosts/jreyes13.net/st3lla/assets && chown jreyes169:psaserv /var/www/vhosts/jreyes13.net/st3lla"

echo "✅ Deployed successfully to https://st3lla.jreyes13.net"
