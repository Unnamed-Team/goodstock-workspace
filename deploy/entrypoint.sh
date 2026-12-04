#!/bin/sh
set -eu

LISTEN_PORT="${PORT:-7860}"
mkdir -p /tmp/nginx_client_body /tmp/nginx_proxy /tmp/nginx_fastcgi /tmp/nginx_uwsgi /tmp/nginx_scgi
sed "s/__PORT__/${LISTEN_PORT}/g" /app/deploy/nginx.conf.template > /tmp/nginx.conf

uvicorn src.api.http_app:create_app --factory --host 127.0.0.1 --port 8000 --workers 1 &
CORE_PID=$!

PORT=3000 HOSTNAME=127.0.0.1 NODE_ENV=production node /app/web/server.js &
WEB_PID=$!

cleanup() {
    kill "${CORE_PID}" "${WEB_PID}" 2>/dev/null || true
    wait "${CORE_PID}" "${WEB_PID}" 2>/dev/null || true
}
trap cleanup TERM INT EXIT

nginx -e /dev/stderr -c /tmp/nginx.conf -g "daemon off;" &
NGINX_PID=$!

while kill -0 "${CORE_PID}" 2>/dev/null && kill -0 "${WEB_PID}" 2>/dev/null && kill -0 "${NGINX_PID}" 2>/dev/null; do
    sleep 2
done

exit 1
