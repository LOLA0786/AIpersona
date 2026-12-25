#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install -r panel/requirements.txt
.venv/bin/python -m panel.build
npm ci --no-audit --no-fund
npm run build
exec .venv/bin/python -m uvicorn panel.web:app --host 127.0.0.1 --port "${PORT:-8000}"
