#!/usr/bin/env bash
# Run the full watchtower pipeline once (handy for cron).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

export PATH="$ROOT/.venv/bin:$HOME/go/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

if [ -x "$ROOT/.venv/bin/python" ]; then
  PY="$ROOT/.venv/bin/python"
else
  PY="$(command -v python3)"
fi

"$PY" "$ROOT/programs/watch_sync_programs.py"
"$PY" "$ROOT/enum/watch_enum_all.py"
"$PY" "$ROOT/ns/watch_ns_all.py"
"$PY" "$ROOT/dns/watch_dns_full_all.py"
"$PY" "$ROOT/http/watch_http_all.py"
"$PY" "$ROOT/ports/watch_ports_all.py"
"$PY" "$ROOT/nuclei/watch_nuclei_all.py"
