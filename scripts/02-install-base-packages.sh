#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos
ensure_brew_shellenv

if ! have_cmd brew; then
  echo "Homebrew is required. Run ./scripts/01-install-homebrew.sh first." >&2
  exit 1
fi

log "Updating Homebrew metadata..."
brew update

brew_install_formulae \
  git \
  curl \
  node \
  pyenv \
  pyenv-virtualenv \
  pipx \
  tmux

log "Ensuring pipx path is configured..."
pipx ensurepath >/dev/null || true

log "Base packages installed."
