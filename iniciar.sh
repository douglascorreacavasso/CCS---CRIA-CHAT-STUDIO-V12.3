#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
command -v python3 >/dev/null && command -v node >/dev/null || { echo 'Python 3 e Node.js necessários para execução fonte.'; exit 1; }
echo 'Abra http://127.0.0.1:8765 no navegador.'
exec python3 PROGRAMA_V1/studio_server.py
