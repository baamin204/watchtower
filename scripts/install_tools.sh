#!/usr/bin/env bash
# Install / update every external recon tool watchtower uses.
# Usage: bash scripts/install_tools.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Make sure Go is available (Homebrew on macOS, apt on Debian/Ubuntu).
if ! command -v go >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    echo "▸ installing Go via Homebrew"
    brew install go
    if [ -x /opt/homebrew/bin/brew ]; then eval "$(/opt/homebrew/bin/brew shellenv)"; fi
    if [ -x /usr/local/bin/brew ]; then eval "$(/usr/local/bin/brew shellenv)"; fi
  elif command -v apt-get >/dev/null 2>&1; then
    echo "▸ installing Go via apt-get"
    sudo apt-get update -y
    sudo apt-get install -y golang-go
  else
    echo "Go is required to install the recon tools."
    echo "Install it from https://go.dev/dl/ (or via your package manager) and re-run ./install.sh"
    exit 1
  fi
fi

export PATH="/usr/local/go/bin:$HOME/go/bin:$PATH"
mkdir -p "$HOME/go/bin"

GO_TOOLS=(
  "github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest"
  "github.com/projectdiscovery/dnsx/cmd/dnsx@latest"
  "github.com/projectdiscovery/httpx/cmd/httpx@latest"
  "github.com/projectdiscovery/naabu/v2/cmd/naabu@latest"
  "github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest"
  "github.com/lc/gau/v2/cmd/gau@latest"
  "github.com/tomnomnom/waybackurls@latest"
  "github.com/tomnomnom/unfurl@latest"
)

for mod in "${GO_TOOLS[@]}"; do
  echo "▸ go install ${mod%@*}"
  go install "$mod"
done

# cut-cdn needs a small patch to stop its update check from panicking.
bash "$SCRIPT_DIR/install_cut_cdn.sh"

# nuclei templates live in ~/nuclei-templates; refresh them best-effort.
if command -v nuclei >/dev/null 2>&1; then
  echo "▸ updating nuclei templates (best effort)"
  nuclei -update-templates -silent >/dev/null 2>&1 || true
fi

echo "✓ recon tools ready in $HOME/go/bin"
