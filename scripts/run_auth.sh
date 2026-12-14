#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -f .env ]] || { echo "Ejecuta primero ./scripts/setup_demo.sh"; exit 1; }
set -a; source .env; set +a
python3 -m uvicorn app.main:app --app-dir auth-service --host 127.0.0.1 --port 8000
