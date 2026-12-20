#!/bin/bash
# Runs every time the Zeppelin container starts.
set -euo pipefail

# 1. Folders on the persistent volume.
mkdir -p /data/notebooks /data/files

# 2. Copy the starter notebook on the very first start only. The marker file
#    remembers that, so your edits are never overwritten (and a deleted
#    starter notebook does not come back).
if [ ! -e /data/.starter-notebook-copied ]; then
  cp -n /opt/workbench/notebooks/*.zpln /data/notebooks/
  touch /data/.starter-notebook-copied
fi

# 3. Point the %python, %sh and %postgres paragraphs at the right things.
#    (The full path is the image's own Python, not the one you install into.)
/usr/local/bin/python3 /opt/workbench/configure_interpreters.py

# 4. Inside the container Zeppelin always listens on 8080. The port you use in
#    the browser is chosen in docker-compose.yml / .env.
export ZEPPELIN_PORT=8080

# 5. Which web pages may talk to this server. Zeppelin always allows
#    http://localhost on any port; 127.0.0.1 has to be listed with its port.
host_port="${ZEPPELIN_HOST_PORT:-8080}"
export ZEPPELIN_ALLOWED_ORIGINS="http://127.0.0.1,http://127.0.0.1:${host_port}"

# 6. Start in /data/files, so files you create in a notebook land there.
cd /data/files
exec /opt/zeppelin/bin/zeppelin.sh
