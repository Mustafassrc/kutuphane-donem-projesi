#!/bin/sh
# Sunucuyu ve istemciyi birlikte başlatır. Durdurmak için Ctrl+C.
cd "$(dirname "$0")" || exit 1

(cd sunucu && exec ./.venv/bin/uvicorn app.main:app --reload --port 8000) &
SUNUCU=$!
trap 'kill $SUNUCU 2>/dev/null' EXIT INT TERM

cd istemci && npm run dev
