#!/usr/bin/env bash
# Ephemeral Docker Compose project. No host SNMP port or persistent password.
set -euo pipefail
cd "$(dirname "$0")"
export LAB_DB=$(openssl rand -hex 24)
export LAB_READ=$(openssl rand -hex 16)
export COMPOSE_PROJECT_NAME="pretorialab$$"
cleanup(){ docker compose down -v --remove-orphans; }
trap cleanup EXIT
docker compose up --build -d
export LAB_PORT=$(docker compose port web 8080 | awk -F: '{print $NF}')
export LAB_IP=$(docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$(docker compose ps -q router)")
python3 commission.py
