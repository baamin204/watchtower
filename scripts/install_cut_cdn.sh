#!/usr/bin/env bash
# Install cut-cdn from a patched copy.
#
# Upstream v1.0.31 panics in its update check when github.com is slow/blocked:
#   panic: runtime error: index out of range [1] with length 0  (checkUpdate)
# The ns stage then gets no output. This script installs upstream and, when the
# known checkUpdate block is present, rebuilds a patched binary that stays quiet
# on network errors. If upstream ever changes the code, the upstream binary is
# kept and utils/get_ip_tag.py still falls back to public/private tagging.
set -euo pipefail

export PATH="$HOME/go/bin:$PATH"

MODULE="github.com/ImAyrix/cut-cdn"

echo "▸ installing $MODULE@latest"
go install "$MODULE@latest" >/dev/null 2>&1 || {
  echo "  (go install failed — keeping any existing binary)"
}

GOMODCACHE="$(go env GOMODCACHE)"
SRC="$(find "$GOMODCACHE/github.com" -maxdepth 2 -type d -name 'cut-cdn@*' 2>/dev/null | sort -V | tail -1 || true)"

if [ -z "$SRC" ] || [ ! -f "$SRC/main.go" ]; then
  echo "  cut-cdn source not found in module cache; using upstream binary as-is"
  exit 0
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cp -R "$SRC/." "$TMP/"
chmod -R u+w "$TMP"

if python3 - "$TMP/main.go" <<'PY'
# -*- coding: utf-8 -*-
import io
import sys

path = sys.argv[1]
src = io.open(path, "r", encoding="utf-8").read()

if "func checkUpdate" not in src:
    print("  checkUpdate() not found — upstream changed; keeping upstream binary")
    sys.exit(2)

if "if err != nil || resp == nil" in src:
    sys.exit(0)  # already patched

old = '''func checkUpdate(isSilent bool) {
	// Check Updates
	resp, err := http.Get("https://github.com/ImAyrix/cut-cdn")
	checkError(err)

	respByte, err := io.ReadAll(resp.Body)
	checkError(err)
	body := string(respByte)

	re, e := regexp.Compile(`cut-cdn\\s+v(\\d\\.\\d\\.\\d+)`)
	checkError(e)

	if re.FindStringSubmatch(body)[1] != VERSION {'''

new = '''func checkUpdate(isSilent bool) {
	// Check Updates
	resp, err := http.Get("https://github.com/ImAyrix/cut-cdn")
	if err != nil || resp == nil {
		return
	}
	defer resp.Body.Close()

	respByte, err := io.ReadAll(resp.Body)
	if err != nil {
		return
	}
	body := string(respByte)

	re, e := regexp.Compile(`cut-cdn\\s+v(\\d\\.\\d\\.\\d+)`)
	if e != nil {
		return
	}

	matches := re.FindStringSubmatch(body)
	if len(matches) > 1 && matches[1] != VERSION {'''

if old not in src:
    print("  checkUpdate() body differs from the known v1.0.31 one; keeping upstream binary")
    sys.exit(2)

io.open(path, "w", encoding="utf-8").write(src.replace(old, new, 1))
print("  patched checkUpdate() to ignore network errors")
PY
then
  ( cd "$TMP" && go install . >/dev/null 2>&1 ) && echo "✓ cut-cdn installed (patched)" || echo "  (rebuild failed — keeping upstream binary)"
else
  status=$?
  if [ "$status" -eq 0 ]; then
    echo "✓ cut-cdn already patched"
  else
    echo "  (kept upstream cut-cdn; get_ip_tag.py will fall back if it panics)"
  fi
fi
