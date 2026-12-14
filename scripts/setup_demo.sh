#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -c 'import argon2, fastapi, jwt' >/dev/null 2>&1 || { echo "Instala primero: pip install -r auth-service/requirements.txt"; exit 1; }
if [[ -f .env ]]; then
  echo "Ya existe .env. No se sobrescribió. Si deseas reiniciar las cuentas, elimina .env y app-go/data/users.json y vuelve a ejecutar este script."
  exit 0
fi
if command -v openssl >/dev/null 2>&1; then
  SECRET="$(openssl rand -hex 32)"
else
  SECRET="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
fi
DEMO_PASSWORD="$(python3 -c 'import secrets; print(secrets.token_urlsafe(16))')"
ADMIN_PASSWORD="$(python3 -c 'import secrets; print(secrets.token_urlsafe(16))')"
cat > .env <<ENV
IMAGEFLOW_JWT_SECRET=${SECRET}
IMAGEFLOW_AUTH_DB=./app-go/data/users.json
IMAGEFLOW_AUTH_URL=http://localhost:8000
IMAGEFLOW_SERVER_URL=http://localhost:8080
ENV
chmod 600 .env
# Crea usuarios usando temporalmente las contraseñas en el entorno del proceso.
PYTHONPATH=auth-service IMAGEFLOW_AUTH_DB=./app-go/data/users.json python3 - "$DEMO_PASSWORD" "$ADMIN_PASSWORD" <<'PY'
import sys
from app.store import seed_user
seed_user("demo", sys.argv[1], "user")
seed_user("admin", sys.argv[2], "admin")
PY
printf '\nConfiguración creada. .env contiene el secreto JWT, no las contraseñas.\n'
printf 'Usuario demo: demo\nContraseña demo (guárdala): %s\n' "$DEMO_PASSWORD"
printf 'Usuario administrador: admin\nContraseña administrador (guárdala): %s\n' "$ADMIN_PASSWORD"
printf '\nLas contraseñas se generaron aleatoriamente y users.json guarda únicamente hashes Argon2id.\n'
