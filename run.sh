#!/usr/bin/env bash
# Start the watchtower v2 web UI on http://localhost:5050
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

PY="$ROOT/.venv/bin/python"
if [ ! -x "$PY" ]; then
  PY="$(command -v python3)"
  echo "! .venv not found — run ./install.sh first for the full setup"
fi

export PATH="$ROOT/.venv/bin:$HOME/go/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

# Best-effort: bring MongoDB up if it is not listening.
if ! "$PY" - <<'PY' >/dev/null 2>&1
import socket, sys
s = socket.socket(); s.settimeout(1)
try:
    s.connect(("127.0.0.1", 27017)); sys.exit(0)
except Exception:
    sys.exit(1)
PY
then
  if [ "$(uname -s)" = "Darwin" ]; then
    if command -v brew >/dev/null 2>&1 && brew list mongodb-community >/dev/null 2>&1; then
      brew services start mongodb-community >/dev/null 2>&1 || true
    fi
    if [ -f /opt/homebrew/etc/mongod.conf ] && command -v mongod >/dev/null 2>&1; then
      mongod --config /opt/homebrew/etc/mongod.conf --fork >/dev/null 2>&1 || true
    fi
    sleep 1
  fi
fi

echo "▸ watchtower UI → http://localhost:5050  (Ctrl+C to stop)"
exec "$PY" "$ROOT/app.py"
