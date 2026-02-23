#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos
ensure_brew_shellenv

if ! have_cmd pipx; then
  echo "pipx is required. Run ./scripts/02-install-base-packages.sh first." >&2
  exit 1
fi

pipx_install_or_upgrade poetry
pipx_install_or_upgrade thefuck
pipx_install_or_upgrade autopep8

log "Python CLI tools installed."
