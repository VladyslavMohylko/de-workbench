#!/bin/bash
# Runs every time the Zeppelin container starts.
set -euo pipefail

# 1. Folders on the persistent volume.
mkdir -p /data/notebooks /data/files

# 2. Copy each notebook that comes with the project, once. The file
#    /data/.shipped-notebooks lists the ones already copied, so your edits are
#    never overwritten and a notebook you deleted does not come back. A notebook
#    added to the project later (git pull, then make start) is copied on the
#    next start.
shipped_list=/data/.shipped-notebooks
if [ ! -e "$shipped_list" ]; then
  : > "$shipped_list"
  # Volumes made before this list existed got only "Start Here", on their first
  # start (they have the old marker file). Do not bring it back if deleted.
  if [ -e /data/.starter-notebook-copied ]; then
    echo "Start Here_2STARTHER.zpln" >> "$shipped_list"
  fi
fi
for src in /opt/workbench/notebooks/*.zpln; do
  [ -e "$src" ] || continue
  file=$(basename "$src")
  grep -qxF "$file" "$shipped_list" && continue
  base=${file%.zpln}   # files are named "<notebook name>_<note id>.zpln"
  name=${base%_*}
  id=${base##*_}
  # Zeppelin cannot load two notes with the same id, or two with the same name
  # in one folder. If yours clashes, wait: it is copied once you rename yours.
  clash=$(find /data/notebooks -path /data/notebooks/.git -prune -o -name "*_${id}.zpln" -print -quit)
  for have in /data/notebooks/*.zpln; do
    [ -n "$clash" ] && break
    [ -e "$have" ] || continue
    have_base=$(basename "$have" .zpln)
    [ "${have_base%_*}" = "$name" ] && clash=$have
  done
  if [ -n "$clash" ]; then
    echo "Not copying the notebook \"$name\": it clashes with $clash"
    continue
  fi
  cp "$src" "/data/notebooks/$file"
  echo "$file" >> "$shipped_list"
  echo "Copied the notebook \"$name\""
done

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
