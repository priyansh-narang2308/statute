#!/bin/bash
# Start the local GST-Audit web app on http://127.0.0.1:8765 (this computer only).
cd "$(dirname "$0")/.."
export PYTHONPATH=src
exec python -m uvicorn app.server:app --host 127.0.0.1 --port "${PORT:-8765}"
