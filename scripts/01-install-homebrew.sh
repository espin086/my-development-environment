#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos

if have_cmd brew; then
  log "Homebrew already installed."
  ensure_brew_shellenv
  brew --version | head -n 1
  exit 0
fi

log "Installing Homebrew..."
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

ensure_brew_shellenv
log "Homebrew installed."
brew --version | head -n 1
