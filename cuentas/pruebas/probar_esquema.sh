#!/bin/sh
# Levanta un Postgres temporal, aplica el esquema dos veces y corre las pruebas.
set -e
aqui=$(cd "$(dirname "$0")" && pwd); d=$(mktemp -d); bin=$(ls -d /usr/lib/postgresql/*/bin | tail -1)
cp "$aqui"/*.sql "$aqui/../esquema.sql" "$aqui/../muro.sql" "$d"; chmod -R a+rX "$d"
como=""; if [ "$(id -u)" = 0 ]; then chown -R postgres "$d"; como="runuser -u postgres --"; fi
$como "$bin/initdb" -D "$d/pg" -A trust > /dev/null
$como "$bin/pg_ctl" -D "$d/pg" -o "-k $d -c listen_addresses=" -l "$d/log" -w start > /dev/null
trap '$como "$bin/pg_ctl" -D "$d/pg" -m immediate stop > /dev/null; rm -rf "$d"' EXIT
for f in base_falsa esquema esquema muro muro probar_esquema probar_muro; do
  $como psql -h "$d" -d postgres -v ON_ERROR_STOP=1 -q -f "$d/$f.sql" 2>&1 | grep -v "already exists, skipping" | grep -E "ok:|ERROR|BIEN|ESPERABA|NO FALL|WARNING" || true
done
