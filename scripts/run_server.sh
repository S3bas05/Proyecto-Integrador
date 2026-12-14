#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -f .env ]] || { echo "Ejecuta primero ./scripts/setup_demo.sh"; exit 1; }
set -a; source .env; set +a
cd app-go
go run ./cmd/server
