#!/usr/bin/env bash
# watchtower v2 — one-shot installer
#
#   ./install.sh                     install everything (idempotent; safe to re-run)
#   ./install.sh --skip-tools        skip Go recon tools
#   ./install.sh --skip-mongo        skip MongoDB check/start
#   ./install.sh --update            same as plain ./install.sh (also updates tools)
#
# What it does:
#   1. makes sure Homebrew (macOS) / base packages exist
#   2. finds Python 3.10+, creates .venv, installs requirements.txt
#   3. creates config/.env from config/.env.example (WATCH_DIR filled in)
#   4. installs/starts MongoDB (brew on macOS, or docker compose)
#   5. installs/updates Go recon tools: subfinder, dnsx, httpx, naabu, nuclei,
#      gau, waybackurls, unfurl, cut-cdn
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

CYAN=$'\033[1;36m'; GREEN=$'\033[1;32m'; YELLOW=$'\033[1;33m'; RESET=$'\033[0m'
say()  { printf '%s▸ %s%s\n' "$CYAN" "$*" "$RESET"; }
ok()   { printf '%s✓ %s%s\n' "$GREEN" "$*" "$RESET"; }
warn() { printf '%s! %s%s\n' "$YELLOW" "$*" "$RESET"; }
die()  { printf '%s✗ %s%s\n' "$YELLOW" "$*" "$RESET" >&2; exit 1; }

SKIP_TOOLS=0
SKIP_MONGO=0
for arg in "$@"; do
  case "$arg" in
    --skip-tools) SKIP_TOOLS=1 ;;
    --skip-mongo) SKIP_MONGO=1 ;;
    --update) ;;
    -h|--help) sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) die "unknown option: $arg (try --help)" ;;
  esac
done

OS="$(uname -s)"
say "watchtower v2 installer — $ROOT ($OS)"

# ---------------------------------------------------------------- 1. package manager
if [ "$OS" = "Darwin" ]; then
  if ! command -v brew >/dev/null 2>&1; then
    say "Homebrew not found — installing it (may ask for your password)"
    NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  fi
  if [ -x /opt/homebrew/bin/brew ]; then eval "$(/opt/homebrew/bin/brew shellenv)"
  elif [ -x /usr/local/bin/brew ]; then eval "$(/usr/local/bin/brew shellenv)"; fi
elif command -v apt-get >/dev/null 2>&1; then
  if ! command -v curl >/dev/null 2>&1 || ! command -v git >/dev/null 2>&1 || ! command -v dig >/dev/null 2>&1; then
    say "installing base packages with apt-get"
    sudo apt-get update -y
    sudo apt-get install -y curl git dnsutils ca-certificates
  fi
else
  warn "unsupported OS for auto-install ($OS) — checking requirements only"
fi

mongo_running() {
  "$ROOT/.venv/bin/python" - <<'PY' >/dev/null 2>&1
import socket, sys
s = socket.socket(); s.settimeout(1)
try:
    s.connect(("127.0.0.1", 27017))
    sys.exit(0)
except Exception:
    sys.exit(1)
PY
}

# ---------------------------------------------------------------- 2. Python >= 3.10
python_ok() {
  [ -n "${1:-}" ] && command -v "$1" >/dev/null 2>&1 && \
    "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1
}

find_python() {
  local c
  for c in python3.14 python3.13 python3.12 python3.11 python3.10 python3; do
    if python_ok "$c"; then command -v "$c"; return 0; fi
  done
  for c in \
    /Library/Frameworks/Python.framework/Versions/3.1*/bin/python3 \
    /Library/Frameworks/Python.framework/Versions/3.1*/bin/python3.1* \
    /opt/homebrew/opt/python@3.*/bin/python3.* \
    /usr/local/opt/python@3.*/bin/python3.* \
    /opt/homebrew/bin/python3.* \
    /usr/local/bin/python3.*; do
    [ -x "$c" ] || continue
    case "$c" in *-config) continue ;; esac
    if "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
      echo "$c"; return 0
    fi
  done
  return 1
}

PY="$(find_python || true)"
if [ -z "$PY" ]; then
  if [ "$OS" = "Darwin" ] && command -v brew >/dev/null 2>&1; then
    say "Python 3.10+ not found — installing python@3.12 via Homebrew"
    brew install python@3.12
    for c in python3.12 python3; do
      if python_ok "$c"; then PY="$(command -v "$c")"; break; fi
    done
    if [ -z "$PY" ] && [ -x /opt/homebrew/opt/python@3.12/bin/python3.12 ]; then
      PY=/opt/homebrew/opt/python@3.12/bin/python3.12
    fi
  elif command -v apt-get >/dev/null 2>&1; then
    say "Python 3.10+ not found — installing python3 via apt-get"
    sudo apt-get update -y
    sudo apt-get install -y python3 python3-venv python3-pip
    PY="$(find_python || true)"
  fi
fi
[ -n "$PY" ] || die "Python 3.10+ is required. Install it from https://www.python.org/downloads/ and re-run ./install.sh"
ok "Python: $("$PY" --version 2>&1) — $PY"

# ---------------------------------------------------------------- 3. virtualenv + deps
if [ ! -x "$ROOT/.venv/bin/python" ]; then
  say "creating virtualenv .venv"
  "$PY" -m venv "$ROOT/.venv" || die "could not create .venv (on Debian/Ubuntu: sudo apt-get install python3-venv)"
fi

"$ROOT/.venv/bin/python" -m pip install --quiet --upgrade pip wheel
say "installing Python requirements"
"$ROOT/.venv/bin/python" -m pip install --quiet -r "$ROOT/requirements.txt"
ok "Python packages installed"

# ---------------------------------------------------------------- 4. config/.env
if [ ! -f "$ROOT/config/.env" ]; then
  say "creating config/.env from config/.env.example"
  cp "$ROOT/config/.env.example" "$ROOT/config/.env"
  "$ROOT/.venv/bin/python" - "$ROOT" <<'PY'
import sys
root = sys.argv[1].rstrip("/") + "/"
p = "config/.env"
s = open(p).read()
s = s.replace("\nWATCH_DIR=\n", "\nWATCH_DIR=" + root + "\n", 1)
open(p, "w").write(s)
PY
  ok "config/.env created (WATCH_DIR=$ROOT/)"
else
  ok "config/.env already exists — kept as-is"
fi
mkdir -p "$ROOT/data/runs" "$ROOT/programs"

# ---------------------------------------------------------------- 5. MongoDB
if [ "$SKIP_MONGO" = "0" ]; then
  if ! command -v mongod >/dev/null 2>&1; then
    if [ "$OS" = "Darwin" ] && command -v brew >/dev/null 2>&1; then
      say "installing MongoDB Community via Homebrew"
      brew tap mongodb/brew >/dev/null 2>&1 || true
      brew install mongodb-community
    elif command -v docker >/dev/null 2>&1; then
      say "starting MongoDB with docker compose"
      docker compose -f "$ROOT/database/docker-compose.yml" up -d
    else
      warn "MongoDB is not installed. Install mongod, or run: docker compose -f database/docker-compose.yml up -d"
    fi
  fi

  if command -v mongod >/dev/null 2>&1; then
    if mongo_running; then
      ok "MongoDB already listening on 127.0.0.1:27017"
    else
      say "starting MongoDB"
      if [ "$OS" = "Darwin" ] && command -v brew >/dev/null 2>&1 && brew list mongodb-community >/dev/null 2>&1; then
        brew services start mongodb-community >/dev/null 2>&1 || true
      fi
      sleep 2
      if ! mongo_running && [ -f /opt/homebrew/etc/mongod.conf ] && command -v mongod >/dev/null 2>&1; then
        mongod --config /opt/homebrew/etc/mongod.conf --fork >/dev/null 2>&1 || true
        sleep 2
      fi
      if mongo_running; then ok "MongoDB is running"; else warn "MongoDB did not start — start it manually before ./run.sh"; fi
    fi
  fi
fi

# ---------------------------------------------------------------- 6. Go recon tools
if [ "$SKIP_TOOLS" = "0" ]; then
  say "installing / updating recon tools (subfinder, dnsx, httpx, naabu, nuclei, gau, waybackurls, unfurl, cut-cdn)"
  bash "$ROOT/scripts/install_tools.sh"
fi

chmod +x "$ROOT/install.sh" "$ROOT/run.sh" "$ROOT/watch.sh" \
         "$ROOT/scripts/install_tools.sh" "$ROOT/scripts/install_cut_cdn.sh" 2>/dev/null || true

echo
ok "All set! Start the web UI with:  ./run.sh"
echo "   then open http://localhost:5050"
